# 路线高程研究

先看 [算法思路和历史选择](METHOD.md)、[实验结论与后续方向](ROADMAP.md)。已有资料可查 [历史索引](history/README.md)，采集和换机见 [数据手册](DATA.md)。

## 直接开始训练

Windows x64 在仓库根目录打开 PowerShell。人和自动化代理共用同一个入口。以下命令独立可选。

~~~powershell
.\train.cmd
.\train.cmd setup
.\train.cmd test
.\train.cmd train --library "D:\RouteData"
~~~

- 无参数使用合成数据，各训练一轮并读回候选。可在空白环境运行，成绩只说明流程可用。
- `setup` 只准备和检查环境。`test` 跑离线回归。
- `train` 读取指定原料库，生成当前数据集，从 324C 各续训一轮并评测。缺少原料库时会报错。可改用环境变量 `ROUTE_DATA` 指定根目录。若需沿用历史开发对照，加 `--profile 1.5`。当前划分会把部分旧评测路线用于训练，两个模式的结果不能直接比较。
- 训练默认用 CPU。可加 `--device cuda` 使用 CUDA 12.8 版 PyTorch，需兼容的 NVIDIA 驱动。加 `--epochs 36 48` 指定两级轮数，`--start scratch` 改为随机初始化。模型输出到独立实验目录，正式权重保持原样。

反复实验时先生成一次数据集，复制控制台打印的 `dataset.json` 路径。同一轮比较始终复用相同划分。

~~~powershell
$env:ROUTE_DATA = 'D:\RouteData'
.\train.cmd prepare
$set = 'temp\research\datasets\实际批次目录\dataset.json'
.\train.cmd train --dataset $set --device cuda --epochs 1 1
.\train.cmd replay --dataset $set
~~~

进程退出码为 0 且有 `temp/research/runs/<实验>/report.json` 表示训练或复算完成。查看 `plan.json` 的 `synthetic` 区分合成与真实实验。手工清单、候选对比和自定义学习率见下方分步入口。

### 首次启动和依赖恢复

Windows 优先复用本工程的便携 Python 或兼容的 64 位 CPython 3.12–3.14 和 pip（排除 3.14.1）。缺少时从 Python 官网与 PyPI 下载并校验便携 Python 3.14.3 和 pip，放入 `tools/python/`。数值库放在 `tools/base/`，地理库放在 `tools/geo/`，PyTorch 放在 `tools/ml/`。安装版本见 [versions.json](bootstrap/versions.json)。已有兼容的 CUDA 包可直接跑 CPU。若原目录的版本不兼容，另装在 `tools/managed/`，保留已有文件。整组依赖丢失后再次运行 `setup` 即可恢复。

首次缺包时从 PyPI 和 PyTorch 官方源安装，仅使用二进制包。离线部署可将 `ROUTE_WHEELS` 指向匹配平台、Python 和设备的本地 wheel 目录。没有 Python 的 Windows 机器还需在其中放入 `python-3.14.3-embed-amd64.zip` 和 `pip-26.0.1-py3-none-any.whl`。依赖齐全后可离线使用。原料库单独保管，启动器不下载路线或测绘。

Windows x64 默认校验 [预编译研究库](prebuilt/windows-x86_64/bridge.json) 的 C++ 源码摘要、编译参数和 DLL 摘要。普通续训、换原料、换兼容权重均可复用。修改 `bridge.cpp`、`src/elevation15.cpp`、`src/detail/*.hpp` 或 `include/elevation15.hpp` 后，启动器按新摘要编译到 `temp/research/build/` 并复用。原有预编译文件保留。校验失败会停止。

如需从源码构建，设置 `CXX` 为编译器可执行文件完整路径，或写入本机 `tools/compiler/cxx.txt`，也可使用 PATH 中的 g++ 或 clang++。Windows 用 LLVM-MinGW。运行 `.\train.cmd setup --rebuild` 可强制构建。已有其他可信构建时用 `--bridge 路径` 显式指定，自行确保源码一致。Linux 和 macOS 可用 `python -B research/start.py` 加相同参数，需要兼容的 Python、pip、C++17 编译器和平台可用的依赖包。

## 分步操作

| 手头条件 | 入口 | 能验证的内容 |
|---|---|---|
| 刚检出代码，没有数据 | 生成合成示例，独立训练 | 构图、分组、两级随机初始化训练、导出、正式引擎回读 |
| 有自采路线和独立测绘 | 用外部清单替代示例 | 评测新地区、重训候选、比较原 C 和候选 |
| 有路线原料库 | [从原件生成数据集](#从原料库生成数据集) | 按当前库重划训练和验证集，或复现 1.5 的 685 / 831 条两级训练集和 667 条开发对照 |

产品用根目录的 CMake 项目。研究库单独构建，只供本地实验使用。产品 SDK 和客户端均无需安装训练依赖。研究临时文件统一放在工程根目录的 `temp/research/` 下，整个 `temp/` 已由 Git 忽略。训练、复算和测试均不联网。

省略 `--out` 时，训练和复算会在 `temp/research/runs/` 下按时间、动作和随机后缀创建新目录，控制台打印完整路径。示例中给出固定名称，方便下一条命令引用。重跑时换一个新名称或省略 `--out`，已有目录不会被覆盖。显式输出可选择根目录的 `temp/` 下或工程外的新目录，不能写入输入目录。构建使用 `build/`，合成样例使用 `practice/`，进程临时文件使用 `runtime/`，均位于 `temp/research/`。已有示例可直接复用。

## 1　准备研究环境

从仓库根目录执行。需要 Python 3.11 或更高版本、C++17 编译器、CMake 和 Ninja。默认选 CPU，CUDA 为可选配置。

训练和测试会优先加载仓库根目录 `tools/ml/` 下的 PyTorch，无需设置 `PYTHONPATH`。这个目录由本机维护，已被 Git 忽略。请只放入可信且与当前 Python 和平台兼容的包。没有本地包时使用当前 Python 环境中的 PyTorch。单独执行 `replay` 无需 PyTorch。

本机已有 `tools/ml/` 和 NumPy、SciPy、Pillow 时可跳过第一行安装命令。新环境可先按平台安装所需的 PyTorch 版本，再安装其余依赖。

~~~powershell
python -m pip install -r research/requirements.txt
$work = Join-Path (Get-Location).Path 'temp/research'
cmake -S research -B "$work/build" -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build "$work/build"
$bridge = (Get-ChildItem -LiteralPath "$work/build" -File | Where-Object Name -Match '^(lib)?elevation_lab\.(dll|dylib|so)$').FullName
~~~

Windows 也可用已配置好的 Clang 或 MinGW 直接构建同一个库，确保编译器运行库在进程的 PATH 中。开发机后台执行时使用现有受保护启动器。下面三行供没有使用上述 CMake 构建的环境使用。

~~~powershell
[void][System.IO.Directory]::CreateDirectory($work)
$bridge = Join-Path $work 'elevation_lab.dll'
g++ -std=c++17 -O3 -ffp-contract=off -shared -Iinclude research/bridge.cpp -o $bridge
~~~

Linux 或 macOS 可使用同一组 CMake 命令，将后续的 `$bridge` 指向生成的动态库。桥接层仅从当前检出的源码构建，内部接口会随源码变化，不能跨版本混用。Python 用 ctypes 加载本地可信构建。

## 2　空白环境先跑一个完整实验

~~~powershell
python -B research/demo.py
$manifest = "$work/practice/manifest.json"
python -B research/prepare.py $manifest
python -B research/run.py train --manifest $manifest --bridge $bridge --independent --epochs 2 2 --out "$work/runs/cold-01"
python -B research/run.py replay --manifest $manifest --bridge $bridge --independent --candidate "$work/runs/cold-01/candidate.e15" --out "$work/runs/readback-01"
python -B research/tests.py --bridge $bridge --manifest $manifest
~~~

示例动态生成四条虚构路线、一幅模拟地形和独立解析曲线。一级用两条，二级增加一条，留一条用于回读。测试还会检查空间隔离、缺图、禁区、坏包、重复下载保护、评分权重和编码器数值。示例分数只能证明流程工作。真实实验换用 [自己的清单](DATA.md)。`--independent` 不加载 B、C 的权重包，仍使用引擎内置的 1.0 先验和约束。去掉该选项后会同线计算 1.0、B、C 与候选。

## 从原料库生成数据集

将 `$env:ROUTE_DATA` 指向含有 `数据/` 的路线原料库根目录。沿用上面的 `$work` 和 `$bridge`。生成阶段优先加载本机 `tools/geo/` 中的投影和影像库，首次配置可执行 `python -m pip install --target tools/geo -r research/preprocessing/requirements.txt`。已有本地包时跳过安装。

~~~powershell
$source = @('--bridge', $bridge, '--library', $env:ROUTE_DATA)
$set = "$work/datasets/current-01"
python -B research/prepare_dataset.py @source --out $set
$inputs = $source + @('--dataset', "$set/dataset.json")
python -B research/run.py replay @inputs
python -B research/run.py train @inputs --start C --epochs 1 1
~~~

新增原料后再生成一次，改用新目录或省略 `--out`。同一轮对比复用同一个 `dataset.json`。如果要沿用 1.5 固定样本和划分，改用下面这组命令。两种模式都直接读取原料库，生成后仍需原料库提供地形图幅。见 [预处理与分组规则](preprocessing/README.md)。

## 3　接续 1.5.0

~~~powershell
$source = @('--bridge', $bridge, '--library', $env:ROUTE_DATA)
$set = "$work/datasets/frozen-01"
python -B research/prepare_dataset.py @source --profile 1.5 --out $set
$inputs = $source + @('--dataset', "$set/dataset.json")
python -B research/run.py replay @inputs --out "$work/runs/replay-01"
python -B research/run.py train @inputs --start C --epochs 1 1 --lr 0.00003 --short-only --out "$work/runs/follow-01"
python -B research/run.py replay @inputs --candidate "$work/runs/follow-01/candidate.e15" --short-only --out "$work/runs/check-01"
~~~

若仅做下一轮实验，训练命令已包含完整复算，可跳过单独的两次 replay。模型读取会校验包格式、摘要或 CRC，正式 1.0、B、C 的主要评分与冻结汇总核对，容差为 0.00001。每轮使用单独的结果目录。

| 选项 | 约定 |
|---|---|
| `--start C` | 导入 324C 的两级参数并保持其归一化，默认学习率 0.00003，优化器从头建立 |
| `--start scratch` | 默认选项。两级随机初始化，在各级训练子集重估归一化，默认学习率 0.001 |
| `--epochs N M` | 一级与二级轮数。默认 36 和 48，快速验证建议显式指定 1 和 1 |
| `--device cpu` | 默认 CPU，可用兼容的 PyTorch 环境另测 cuda |
| `--short-only` | 多报一列，不足 10 km 取候选整条输出，其他路线用冻结 C，不改变引擎 |
| `--candidate` | 在 replay 中比较单独提供的 .e15 包，实验输出始终与正式模型分开 |

## 4　判断一次实验是否完成

只在进程退出码为 0 且成功生成 `report.json` 后采用结果。冻结复算还要看到 `frozen_metrics_verified` 为 true。只看到模型文件意味着已导出，评估可能尚未完成。

| 文件 | 用途 |
|---|---|
| plan.json | 方案、源码、输入清单、桥接库摘要、样本数和训练参数 |
| training.json | 各级样本数、损失曲线、运行设备、种子和 PyTorch 版本 |
| candidate.e15 | 134,012 字节单套研究候选，可由正式 C++ Model::read 读取 |
| models.json | 读入引擎的各个模型的 SHA-256 |
| report.json | 算法列顺序、各分组汇总、图幅摘要和基线核验状态 |

每次变更先定假设，再固定分组、训练轮数、学习率和比较对象。保留失败实验的结论。真实原料库和测绘归档留在工程外。研究构建、合成样例、临时预测和候选权重放在 `temp/research/`，无需提交。清理前先把有价值的研究结论和复算步骤写入文档。

## 源码定位

- [prepare_dataset.py](prepare_dataset.py) 是原料库入口，[preprocessing/](preprocessing/) 负责读取原件、测绘取样、划分和缓存。
- [prepare.py](prepare.py) 登记或核验外部文件，[fresh.py](fresh.py) 构建新样本并检查隔离，[dataset.py](dataset.py) 读取冻结资料。
- [bridge.cpp](bridge.cpp) 复用正式取样、特征和推理，[native.py](native.py) 管理图幅、模型句柄与数值检查。
- [train.py](train.py) 训练和打包，[metrics.py](metrics.py) 计算族等权指标，[run.py](run.py) 组织实验。
- [tests.py](tests.py) 运行离线回归，[demo.py](demo.py) 生成示例。历史卷只用于查找原始思路、旧损失函数和失败记录。
