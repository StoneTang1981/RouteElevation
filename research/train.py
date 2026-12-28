"""Train a layout-compatible two-stage candidate. No product weights are modified."""
import os
import struct
import sys
import zlib
import numpy as np

from lab_paths import PACKAGES
from native import require

# Keep the local PyTorch package and its lazy imports in this process only.
_ml = PACKAGES['ml']
if (_ml / 'torch' / '__init__.py').is_file():
    sys.path.insert(0, str(_ml))

os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG', ':4096:8')
import torch
from torch import nn
import torch.nn.functional as F

SEED = 4231
FORMAT = struct.pack('<8sII', b'E15C0001', 0xffffffff, SEED)


def unpack(blob):
    require(len(blob) == 134012 and blob[:16] == FORMAT and
            zlib.crc32(blob[:-4]) == int.from_bytes(blob[-4:], 'little'), 'expected C container')
    a = np.frombuffer(blob, '<f8', count=16749, offset=16).copy()
    require(np.isfinite(a).all() and (a[49:98] > 0).all() and (a[7739:7939] >= .07).all(),
            'invalid normalization')
    return a


def export(a):
    b = FORMAT + np.asarray(a, dtype='<f8').tobytes()
    b += struct.pack('<I', zlib.crc32(b))
    require(np.array_equal(unpack(b), a), 'pack round-trip failed')
    return b


def layers(net, a, read=False):
    i = 0
    for layer in net:
        for t in (layer.weight.T, layer.bias):
            j = i+t.numel()
            if read:
                with torch.no_grad():
                    t.copy_(torch.as_tensor(a[i:j].reshape(t.shape)))
            else:
                a[i:j] = t.detach().cpu().numpy().ravel()
            i = j
    require(i == len(a), 'model layout mismatch')


def inputs(p, f, a):
    x, y = f[:, 0], f[:, 58]
    def edges(v):
        return np.arcsinh((np.column_stack((np.r_[v[0], v[:-1]], np.r_[v[1:], v[-1]]))
                           - v[:, None])/3)
    i = np.arange(len(x))
    d = p[np.minimum(i+3, len(i)-1)]-p[np.maximum(i-3, 0)]
    d[:, 0] *= np.cos(np.radians(p[:, 1]))
    d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-10)
    side = np.arcsinh((f[:, 1:9]-x[:, None]) / np.repeat([4., 10.], 4))
    tex = np.clip((f[:, 9:58]-a[:49])/a[49:98], -5., 5.)/np.sqrt(3.)
    return np.column_stack((np.arcsinh(x/1000), side, edges(x), d, np.arcsinh((y-x)/3),
                            edges(y), tex)).astype('f4')


def stage1(net, x):
    rev = x.clone()
    rev[:, [9, 10, 14, 15]] = x[:, [10, 9, 15, 14]]
    rev[:, 11:13] *= -1
    h = (F.silu(net[0](x))+F.silu(net[0](rev)))*.5
    for k, layer in enumerate(net[1:-1]):
        n = 1 << k
        left = torch.cat([h[:n], h[:-n]])
        right = torch.cat([h[n:], h[-n:]])
        f = F.silu(layer(torch.cat([left, h, right], 1)))
        b = F.silu(layer(torch.cat([right, h, left], 1)))
        h = h+.35*(f+b)
    return net[-1](h).flatten()


def local_rates(net, x):
    h = F.silu(net[0](x))
    pools = [h]
    for r in (4, 16):
        pools.append(F.avg_pool1d(h.T[None], 2*r+1, 1, r, count_include_pad=False)[0].T)
    return net[2](F.silu(net[1](torch.cat(pools, 1))))


def losses(net, sample, second):
    x, aux, gold, km = sample
    if second:
        # First output is excess half-variation per km, second supervises 3D length.
        rate = local_rates(net, x)
        return F.smooth_l1_loss(rate[:, 0]*10*aux, gold[:, 0], beta=.5) + .15*F.smooth_l1_loss(
            rate[:, 1]*10*aux, gold[:, 1], beta=.5)
    v = stage1(net, x)
    y, lo, hi, fade = aux.T
    dz = torch.diff(y+torch.clamp(8*torch.tanh(.25*v)*fade, min=lo, max=hi))
    pred = torch.stack([F.relu(dz), F.relu(-dz)], 1)
    diff = pred-gold
    scale = .025*gold.sum()*.5 + .38*km
    line = torch.sqrt(1+(diff.sum(0)/scale).square()).mean()-1
    # Approximately 500 m; keep the last partial block.
    blocks = F.pad(diff, (0, 0, 0, (-len(diff)) % 25)).reshape(-1, 25, 2).sum(1)
    worst = torch.sqrt(1+(blocks.abs().amax(1)/1.7).square()).mean()-1
    return line+.65*worst+.03*F.smooth_l1_loss(pred, gold)


def fit(net, samples, epochs, lr, second):
    require(samples and epochs >= 1, 'empty training set or epoch count')
    opt = torch.optim.AdamW(net.parameters(), lr=lr)
    order = np.random.default_rng(SEED)
    trace = []
    for epoch in range(epochs):
        total = 0.
        indices = order.permutation(len(samples))
        for start in range(0, len(indices), 12):
            opt.zero_grad(set_to_none=True)
            idx = indices[start:start+12]
            loss = torch.stack([losses(net, samples[i], second) for i in idx]).mean()
            require(bool(torch.isfinite(loss)), 'nonfinite loss')
            loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(), 1., error_if_nonfinite=True)
            opt.step()
            total += float(loss.detach())*len(idx)
        trace.append(total/len(samples))
        print('stage', 1+int(second), 'epoch', epoch+1, 'loss', round(trace[-1], 7), flush=True)
    return trace


def build(engine, tiles, rows, warm, epochs, device, lr):
    torch.manual_seed(SEED)
    torch.set_num_threads(1)
    torch.use_deterministic_algorithms(True)
    net = nn.ModuleList([nn.Linear(65, 20), *[nn.Linear(60, 20) for _ in range(5)],
                         nn.Linear(20, 1)]).to(device)
    local = nn.ModuleList([nn.Linear(200, 32), nn.Linear(96, 24), nn.Linear(24, 2)]).to(device)
    if warm:
        a = unpack(warm)
        layers(net, a[98:7539], True)
        layers(local, a[7939:], True)
    else:
        a = np.zeros(16749)
        a[7739:7939] = 1.
    train = [r for r in rows if r.role in ('train', 'second') and len(r.p) >= 52]
    require(train and any(r.role == 'train' for r in train), 'no usable stage-one routes')
    fields = [engine.fields(r, tiles) for r in train]
    first = [(r, f) for r, f in zip(train, fields) if r.role == 'train']
    if not warm:
        raw = np.vstack([f[:, 9:58] for r, f in first])
        a[:49], a[49:98] = raw.mean(0), np.maximum(.07, raw.std(0))
        del raw

    def tensors(x, aux, target, km):
        return (*(torch.as_tensor(v, dtype=torch.float32, device=device)
                  for v in (x, aux, target)), km)

    samples = []
    for r, f in first:
        g = np.diff(r.z).reshape(-1, 2)
        gold = np.column_stack((np.maximum(g, 0).sum(1), np.maximum(-g, 0).sum(1)))
        fade = np.minimum(np.arange(len(f)), np.arange(len(f))[::-1]).clip(0, 3)/3
        samples.append(tensors(inputs(r.p, f, a), np.column_stack((f[:, 58:], fade)), gold, r.meters/1000))
    trace1 = fit(net, samples, epochs[0], lr, False)
    layers(net, a[98:7539])
    del samples
    blocks = []
    for r, f in zip(train, fields):
        y, x = engine.local(r, f, a)
        dy, dz = np.diff(y), np.diff(r.z).reshape(-1, 2)
        start = np.arange(0, len(dy), 5)
        step = r.meters/len(dy)
        e = .5*(np.abs(dy)-np.abs(dz).sum(1))
        l = np.hypot(step, dy)-np.hypot(step/2, dz).sum(1)
        target = np.add.reduceat(np.column_stack((e, l)), start, axis=0)
        lengths = np.diff(np.r_[start, len(dy)])*step/1000
        blocks.append((x, lengths, target))
    if not warm:
        raw = np.vstack([x for x, _, _ in blocks])
        a[7539:7739], a[7739:7939] = raw.mean(0), np.maximum(.07, raw.std(0))
    samples = [tensors(np.clip((x-a[7539:7739])/a[7739:7939], -5., 5.), w, y, w.sum())
               for x, w, y in blocks]
    trace2 = fit(local, samples, epochs[1], lr, True)
    layers(local, a[7939:])
    return export(a), dict(stage1=len(first), stage2=len(train), loss=[trace1, trace2],
                           torch=torch.__version__, seed=SEED, device=device)
