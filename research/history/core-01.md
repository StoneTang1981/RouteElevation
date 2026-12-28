# 通用实验和研究脚本 · 2

[档案索引](README.md) · [当前研究入口](../README.md)

历史记录已脱敏。请按当前研究入口运行实验。

## 后期/index348.py

原文 SHA-256 9dc4302c2c367e06e23b454ca55eb7379535c681aacbd2e4c5ace68fe11ba8f7

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [["1.5.0研究-88","研究清单339.json","04c5aa36d4e8eb694841cc0c9778e017fe93a20a9bd38e28a93e37e7920c8241"],["1.5.0研究-89","研究清单348.json","f58021c51ef5d810bff8d883549e18b7abe68b7bcb07581c82f778d79e56594b"],["1.5.0研究-90","研究清单347.json","2fd2371b076241c62694e1850eba0aece3785895a2261d44a5808dca8c4cb795"],["采集接续-540","接续清单540.json","07bbfe170c8fb50ea979557590f82eaed02885fb93eb1e3545ac9ef5eb8d02e4"]]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

  for k,(rel,h)in ref.get('old',{}).items():assert sha(D/rel/k)==h
 extend('研究进度.md','26eebfd72a3b9cbcef890989da5cf495b073f4ee02756877e27b9556fbaac9c9',"""
## 2026-12-27　研究 88–90 和法国测绘

[研究 88](1.5.0研究-88/研究记录339.md) 等家族标准化诊断未见大规模漂移，未启动相应重训。337B 联合正反方向的百米组，JAXA 常规 P90 为 8.82%、8.55%、8.38%，短线 11.38%、10.97%、11.05%。

[研究 89](1.5.0研究-89/研究记录348.md) 给 274R 第二层增加 8 个空间家族的 135 条外区地面监督，十折训练并集从 685 增至 820。341E 的 JAXA 常规 P90 为 8.40%、8.31%、8.33%，短线 10.98%、10.30%、10.30%。三个种子都改善，但最差五分之一短线家族中两次退化，家族等权共同偏差下降也未得到支持。NASA 常规为 9.19%、9.77%、9.58%。另对四个既有模型各自的三个种子计算整线凸组合的理论乐观下界，常规仍有 7.29% 至 7.61%。该结论限于这些权重及组合方式，无法据此判定 JAXA 的极限。

[研究 90](1.5.0研究-90/研究记录347.md) 346H 固定权重的保形插值，JAXA 常规 P90 为 8.58%、9.16%、8.58%，短线 10.90%、11.56%、10.78%。无站点或整线回退。三项均未入围。未改生产、既有门槛、原分母或正式预留。

[接续 540](采集接续-540/采集接续540.md) 暂存 149 增加 6 条法国西北公开步道，5 条低起伏，一个合并家族。150 为九条困难路线关联 17 幅地面格网，复用 12 幅。旧地面下 8 条超限，换用格网后仍有 7、6、6 条超限。保留两套来源及所有原分母。
""")
 extend('独立使用说明.md','5bb3b7de905a3c2f053544f6887573f734e0b4530a517290597096c781d5b263',"""
## 研究 88–90 与接续 540

在高程研究目录下复查，保留相对目录及同级原料库。337B 冻结权重为 4a49b2496863e3697a6480f9727f71213294d39c12787a18e165c593a3f5fb4c，341E 为 c554eadfb7c8d5998b2dc8eb477c3ce11885e2398966249daaa9c54f0734e6e3。346H 复用 274R 旧权重，各自两源封存摘要可在对应研究记录查阅。

- [1.5.0研究-88](1.5.0研究-88/研究清单339.json) 04c5aa36d4e8eb694841cc0c9778e017fe93a20a9bd38e28a93e37e7920c8241
- [1.5.0研究-89](1.5.0研究-89/研究清单348.json) f58021c51ef5d810bff8d883549e18b7abe68b7bcb07581c82f778d79e56594b
- [1.5.0研究-90](1.5.0研究-90/研究清单347.json) 2fd2371b076241c62694e1850eba0aece3785895a2261d44a5808dca8c4cb795
- [采集接续-540](采集接续-540/接续清单540.json) 07bbfe170c8fb50ea979557590f82eaed02885fb93eb1e3545ac9ef5eb8d02e4

```text
python -B 1.5.0研究-88/audit333.py 4a56cf939d9d8845bd8fb55f9af9493119e25cb958e2c039cd9e277f38b870dd
python -B 1.5.0研究-88/audit339.py 74d43b3623bc51965e662b3720b6c6bf7cb1e2637b09ec897135a149c7238088
python -B 1.5.0研究-89/audit343.py 718a7aa155aba47acf3b900482e2f959e7ad0497874ec9e1e29830748a031b2a
python -B 1.5.0研究-89/audit345.py 64835cd591c18d4c5c92e2792b9b77cab598b02957ef91fa352cc23378956abe
python -B 1.5.0研究-89/audit348.py e3a7682ac827507f28cd88423ee82f2ee67036dc74fc9c494f18e8c350881b5e
python -B 1.5.0研究-90/audit347.py 9b684f9e8df7535a38b62c4809bc952bb9af00c2bff677ced057da555ebd8e2a
python -B 采集接续-540/audit535.py 2c5e9ba5630d6137b0c13973116d47146c892453fb761adf9cc9cd6dfdab4422
python -B 采集接续-540/audit539.py 757f7493ed41fb26726e29aec4f9bbe3b1564a4ef2c01c8b263db4f8fd9fe3f2
```
""")
 extend('官方数据异常台账.md','92d9c397259c9dcecbf1d7e2856670a926061da05393a1f7850170225573a8c1',"""
## 2026-12-27　双向分组、扩区、保形与法国地面复查

[337B](1.5.0研究-88/JAXA双向组公告339.csv)、[341E](1.5.0研究-89/JAXA增域组公告343.csv)、[346H](1.5.0研究-90/JAXA保形公告347.csv) 原分母均为 264，实际对照 255，保护缺项 9。各自三个种子的 WGS84 三维距离相对二维更接近公告的条数依次为 240/239/240、240/240/240、240/239/240。对同线地面斜距均有 255 条更近。

[法国西北六条](采集接续-540/西北测绘535.csv) 中 VCO12574 发布爬升 109 米，40、80、120 米口径的 IGN 地面对应 106.24、79.44、66.24 米。VCO20421 发布升降 388/392 米，80 米口径 291.50/297.92 米。保留发布定义，未推定发布方算法或改动监督尺度。[困难复测](采集接续-540/困难复测539.csv) 中 AHP189044 两个地面口径相差约 28 米，原件提示存在临崖步道、楼梯及关闭的运河隧道，尚无法确认具体路段通行高度或判定公告错误。
""")
~~~~~

## 后期/index356.py

原文 SHA-256 485cc6c0f3c2dbf4327544ec7e71a67352d55cc3eb01a08d377bd03c56813c1e

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [["1.5.0研究-91","研究清单353.json","c0babc7bff730d3bbfc4fee476a1c2e6305361ed34188aab7998631b71007c30"],["1.5.0研究-92","研究清单356.json","5a1b7b8f355bbd3a69f19a76774188a257e3251108b41b0d4a6cdc947c0c2a74"],["并行诊断-01","并行清单.json","5217477116a84eb4fd0a057d617935243986abfe6bae8a56e787f89e757db334"],["采集接续-548","接续清单548.json","0a86f39ae66bbc22539c50e6395d0fbbd5e1a91a9bdc08725e754476bf583317"]]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

  for k,(rel,h)in ref.get('old',{}).items():assert sha(D/rel/k)==h

 extend('研究进度.md','94a3516cd4816e92c79f5a14ed8da8eb67b5af4ca218b3048add1d9ae01cf5fe',"""
## 2026-12-27　研究 91、92 与外区迁移

- [研究 91](1.5.0研究-91/研究记录353.md) 对 274R 的全线与局部梯度分解，终态抵消约 0.107%。350F 的 30 个网络在实际验证线上与同一个固定扩散式相符，JAXA 常规 P90 为 10.98%，短线 13.95%，否决。
- [研究 92](1.5.0研究-92/研究记录356.md) 保留 224T，只去除第二层绝对海拔。JAXA 常规 P90 为 8.43%、8.73%、8.50%，短线 11.61%、10.58%、10.43%。三个种子未一致改善。两轮都保留 13 条缺项，不动原分母和正式预留。
- [并行复查](并行诊断-01/并行诊断说明.md) 将几何位置、短线幅度反例和追加独立地面分开。52 条外区公共线路共 11 族，两源共 6240 份实际剖面。341E 相对 274R 的 JAXA 常规 P90 从 7.01% 到 7.41%，短线从 13.79% 到 12.46%，后者仅 7 条两族。开发外推未通过。
- [采集接续 548](采集接续-548/采集接续548.md) 意大利前两场 7 条原件已补测绘关联及两源复查，场间方向不一致。西班牙计时地图坐标一致但转换文件摘要不同，未重复建版本。新增关联不等于新增训练原线。
""")
 extend('独立使用说明.md','a590eb5ec2514b5d4582224ef7bf747ca80c4211cdf2db2becb9b2b361cb9949',"""
## 2026-12-27　梯度、扩散、绝对海拔与独立复查

按此前顺序保留 224T、274R、341E 和原掩码依赖。研究 92 的 354V 仅在第二层屏蔽两列，权重 77639f63372da89f8cde5086f0af9e5ed65f90e1357b0216f080be9214fc3901，双源封存 7801302cabc770ad96aba8f8e12e8c8789d32c6ae03c986d587bdb4700e78928。并行诊断原样保留各自子目录，复核时按说明解析相对目录。意大利 TINITALY 为混合来源的十米地面，仅供敏感性检查。

- [1.5.0研究-91](1.5.0研究-91/研究清单353.json) c0babc7bff730d3bbfc4fee476a1c2e6305361ed34188aab7998631b71007c30
- [1.5.0研究-92](1.5.0研究-92/研究清单356.json) 5a1b7b8f355bbd3a69f19a76774188a257e3251108b41b0d4a6cdc947c0c2a74
- [并行诊断-01](并行诊断-01/并行清单.json) 5217477116a84eb4fd0a057d617935243986abfe6bae8a56e787f89e757db334
- [采集接续-548](采集接续-548/接续清单548.json) 0a86f39ae66bbc22539c50e6395d0fbbd5e1a91a9bdc08725e754476bf583317

```text
python -B 1.5.0研究-91/audit349.py dccc97bcfe2871d16341f33b40931e3d04d63af856f4a375e1e21baa2cffa505
python -B 1.5.0研究-91/audit352.py 156bd3dbe29057da66ea78ddfb7e10bacc85bfefea18b916e2dc1687bb89a78c
python -B 1.5.0研究-91/verify353.py 76e4fe1fbf335b121bfddf4f42bb1df58350bfa8322fa21796c144fc1317a84f
python -B 1.5.0研究-92/audit356.py 5eedafb2e8b6009f9b3d6c7f286b03cf7694374fde9b9d96d823152290225d71
python -B 采集接续-548/audit547.py 48565 5fa08d7e00dde2652507c96993959914ccbd09cdc4d822aef48567beeab13d49
python -B 采集接续-548/audit547.py 50540 7d46c92aba56117b7a4e394c2554cec7818e94865b6f753229505ce2ce7d8480
```
""")
 extend('官方数据异常台账.md','bedeb4f348ad3e6fc0534a4ecd5bcb853cf42884f1b017c84001dcb87fe6aa7a',"""
## 2026-12-27　边通量、绝对海拔消融与意大利赛道

[350F](1.5.0研究-91/JAXA边通量公告352.csv) 和 [354V](1.5.0研究-92/JAXA相对组公告356.csv) 原分母各 264，保护缺项 9，可比 255。三个种子各自 WGS84 斜距更接近公告的条数，前者均为 237，后者均为 240。对同线地面斜距均为 255 条更近。

[意大利首场](采集接续-548/意赛测绘546_48565.csv) 848e00 报 510 米，40 至 120 米尺度下地面仍有 570 至 601 米。另一路 2a4364 在 40 米尺度接近公告。[第二场](采集接续-548/意赛汇总546_50540.csv) WWT 公布升降各 2923 米，地面约 3023 米，发布 42.304 公里，地面斜距约 42.044 公里，比平距更近。保留地面来源、通行面、距离和统计尺度的不确定性，不据此认定发布错误。
""")
~~~~~

## 后期/index362x.py

原文 SHA-256 01e70f18a656ec5a4cfffe441cb2c89d9cb1f6b57235dbeab4bf8a3ad75b3167

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [["1.5.0研究-93","研究清单359.json","9a6e8ebf8b660082c99c8a619b9518ce874698825a0d564a4646175653519d47"],["1.5.0研究-94","研究清单362.json","55eef8690626f13c1e08a8924012b677c7b859645b5e5c52413a357da5fce7e4"],["并行诊断-02","并行清单.json","b6dfd4cc2f8d14ea5c9664274ccb57d9d4ffdeee992b8b0642c576ed6118ffb2"]]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

  for k,(rel,h)in ref.get('old',{}).items():assert sha(D/rel/k)==h

 extend('研究进度.md','a76ebb746da17684f262eb4f85cde0d09f1d9c73da2916b5e8b0d3258eaff78c',"""
## 2026-12-27　研究 93、94 与同地段独立复核

- [同地诊断](并行诊断-02/并行诊断说明02.md) 在 50 族常规配对上，同地误差方向的一致率比同供体远处匹配段高 35.39 至 42.18 个百分点。训练侧单独按掩码重算，核对全部 4154 个训练实例。[357M](1.5.0研究-93/研究记录359.md) 调整线内局部监督权重，JAXA 常规 P90 为 9.00%、8.89%、8.74%，三个种子均高于 274R，停止。
- [研究 94](1.5.0研究-94/研究记录362.md) 两项均为已知答案的诊断，不能当算法成绩。整线只求总量时常规短线原家族 P90 小于 1%，同时保护站高、分段和斜距后为 7.24% 至 8.23%。按真实局部站高引导调节，原家族短线 P90 为 4.71% 至 5.29%，合并家族为 7.27% 至 9.21%，不满足假设。不能由此断言 JAXA 到达精度上限。原分母、正式预留和工程门槛不变。
""")
 extend('独立使用说明.md','5a37f53eb1598ec54fe5360be91d6ac6db479a1897ca3e6911f02bb99227ff65',"""
## 2026-12-27　研究 93 与 94

永久归档可直接按下列命令从高程研究根目录复核。沿用 15、39、60、72 及既有前置档案。357M 权重 17e34d2a3003826347dcb118420fd46341676a8f4d405ec64e402b259e3b4815，两源合锁 2eca8d45cde682684eef031a01de12e6a1086f097a002a656ac05ab27b46e706。360 的两源仅含无标签基底，361 和 362 为事后可行性检查。旧瑞士编号 362 的脚本与结论仍独立保存。

- [1.5.0研究-93](1.5.0研究-93/研究清单359.json) 9a6e8ebf8b660082c99c8a619b9518ce874698825a0d564a4646175653519d47
- [1.5.0研究-94](1.5.0研究-94/研究清单362.json) 55eef8690626f13c1e08a8924012b677c7b859645b5e5c52413a357da5fce7e4
- [并行诊断-02](并行诊断-02/并行清单.json) b6dfd4cc2f8d14ea5c9664274ccb57d9d4ffdeee992b8b0642c576ed6118ffb2

```text
python -B 1.5.0研究-93/audit359.py be3ec8054f24e36a4efb371860c5ea4bb9c33646c143f351d6496d8f563ab977
python -B 1.5.0研究-94/audit361.py 04dd52bfb2e7626b33656235ffe8a6271d02dee040939dd11a5640011ed1c086
python -B 1.5.0研究-94/auditLocal362.py d1ffa5a7cbb1808faafbd8bcab5ec4b65f800ff47edf76db664291e868d14935
```
""")
 extend('官方数据异常台账.md','6fbcad58e4a3c5e919ce3ca00257eac3fed31ce5303ac90e5b0eda4f9f9bf668',"""
## 2026-12-27　同地段局部监督

[357M 公告对照](1.5.0研究-93/JAXA同地组公告359.csv) 原分母 264，可比 255，缺 9。WGS84 三维相对二维更接近公告的条数分别为 240、239、240，对同线地面斜距均为 255。两个已知地面答案的调节诊断均不与公告比较，不计为可部署估计。
""")
~~~~~

## 后期/index370x.py

原文 SHA-256 cbbf8a3de26e84c9abade123701dd7e85f7daface9e33983bdff382263d7c30c

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [["1.5.0研究-95","研究清单365.json","c673a42e92384de206f1f7fcaac24303712d48ac3cdf033e3b11ea89b38d0b42"],["1.5.0研究-96","研究清单369.json","f0e014bead6b9ba167f57ad5f98ad5fa3d1a7ccc39a189dda70a27ddf7097544"],["1.5.0研究-97","研究清单370.json","4abf1ebc6b9bcf819929cfe41e7a95cec3b667ad05c41eaee6603bc258422dc8"],["采集接续-560","接续清单560.json","ce05c17fc14a3045e8695792383d4738df6c730b7acfbd2c11d6afb180ac79c5"],["并行诊断-03","并行清单.json","c9d5eaa0ddce470bb9cadab8a0b2aceba8a215cd9caa283980094fd05c74991f"]]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

  for k,(rel,h)in ref.get('old',{}).items():assert sha(D/rel/k)==h

 extend('研究进度.md','a7dc8087308771fd96a34a114b5ff4f2004a1ca862fb0ddce62df05280740dbc',"""
## 2026-12-27　研究 95–97 与加拿大、卢森堡、北海道增量

- [研究 95](1.5.0研究-95/研究记录365.md) 将第一层 20 个卷积响应交给第二层。仅一个种子同时改善常规与短线 P90，未通过局部保护。
- [研究 96](1.5.0研究-96/研究记录369.md) 146 条实收 0.5–1 米新增测绘监督路线，第二层训练并集 831 条。JAXA 常规 P90 为 8.04%、8.41%、8.00%，均优于 274R。相对更接近的扩区对照 341E，常规短线的原族与合并家族 P90 三个种子均退化。常规未过 6%，保留原有基线。未启用正式预留。
- [研究 97](1.5.0研究-97/研究记录370.md) 固定每段误差幅度，精确枚举短线误差符号。500 米分段下，合并家族的预期超限率仍达 22.72% 至 24.00%。不能把这个已知答案的机制诊断用作产品精度或 JAXA 极限。[并行诊断](并行诊断-03/并行诊断说明03.md) 还否决了峰谷翻转，困难短线三种子均恶化。
- [采集及外区回放](采集接续-560/采集接续560.md) 000153 与 000154 分别补加拿大既有赛事的 14 个地面关联和卢森堡 1 个公共步道版本。两条外区线路分属挑战、低起伏。北海道 000155 另新增八条原件，只有两条全线 DEM5A。日本国土地理院 DEM-z14 是 DEM10B 等高线产品。历史第 77 轮独立的 12 条及 282 北海道 14 条均属该档，保留历史分母，禁止把它们当成激光地面样本。对应 341E 等模型仍按原训练清单解释。
""")
 extend('独立使用说明.md','cc5e8617c94658027d6a862e9ee035f6181fc77bdd2f7b0e951c6f1e84160cff',"""
## 研究 95–97 与采集接续 560

以下为已从归档复算的只读入口。在高程研究根目录依次使用已具备 NumPy 的研究环境。三项研究沿用先前封存的开发输入、分区及基线。单次复核不需重新下载或训练。

```powershell
python -B 1.5.0研究-95/audit365.py 6c02e58b6efb11d22f4a5dba91a84aff861cecbad128bc912900c190da40c637
python -B 1.5.0研究-95/relief365.py 365 6c02e58b6efb11d22f4a5dba91a84aff861cecbad128bc912900c190da40c637
python -B 1.5.0研究-96/audit369.py 18075c6c16e2277b162f1d9d2caf1a2e9571f939c937277d51a62e6d973ef994
python -B 1.5.0研究-95/relief365.py 369 18075c6c16e2277b162f1d9d2caf1a2e9571f939c937277d51a62e6d973ef994
python -B 1.5.0研究-97/audit370.py d2c1a2c3f7ff376a5b8744c63a96eea19fef1c8a1bd334154ec6d30a4b1f614b
python -B 采集接续-560/audit560.py 8c2389e7a41e132172dd4566e436178c046faf62851fc783260a939e36b9055a
```

- [1.5.0研究-95](1.5.0研究-95/研究清单365.json) 清单 c673a42e92384de206f1f7fcaac24303712d48ac3cdf033e3b11ea89b38d0b42
- [1.5.0研究-96](1.5.0研究-96/研究清单369.json) 清单 f0e014bead6b9ba167f57ad5f98ad5fa3d1a7ccc39a189dda70a27ddf7097544
- [1.5.0研究-97](1.5.0研究-97/研究清单370.json) 清单 4abf1ebc6b9bcf819929cfe41e7a95cec3b667ad05c41eaee6603bc258422dc8
- [采集接续-560](采集接续-560/接续清单560.json) 清单 ce05c17fc14a3045e8695792383d4738df6c730b7acfbd2c11d6afb180ac79c5
- [并行诊断-03](并行诊断-03/并行清单.json) 清单 c9d5eaa0ddce470bb9cadab8a0b2aceba8a215cd9caa283980094fd05c74991f
""")
 extend('官方数据异常台账.md','90457bb54aba9430bb445e97ae971fca72f1e1300f21dc7873950b8f41c73060',"""
## 2026-12-27　Boréalys、北海道与同线斜距

- Boréalys P’tite 5K 公告 5.856 公里、升 379 米、降 377 米。WGS84 平面 5.73022 公里，同线独立地面斜距 5.79443 公里。统一 80 米尺度的升降约 366.17、366.20 米。斜距解释部分差距，尚不足以认定公告有误。详见[测绘范围与外区回放](采集接续-560/采集接续560.md)。
- 北海道公共冬季路线 Hobetsu 页面 8 公里，原线约 14.211 公里，Nakagoya 页面 2 公里，原线约 1.757 公里。两例均为发布者页面与原线差异，保留原件，未断定是否往返、分段或标示问题。雪面与裸地也需区分。
- [研究 96 距离对照](1.5.0研究-96/JAXA精域组里程369.csv) 255 条同版公示中，WGS84 斜距较平面更接近公告者三个种子均为 240 条。对同线独立地面斜距为 255 条。另 9 条受保护，未补值。官方数字不入训。
""")
~~~~~

## 后期/index379x.py

原文 SHA-256 ec05d6292ad2296974cf665b3e91cf352b4ceb79442e977ae7cbfe229a2f43ef

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [["1.5.0研究-98","研究清单373.json","e9ca1f7c7432eadc3c33d40e9fcc244d8d104d8de30a08c264a0473acebea16c"],["1.5.0研究-99","研究清单377.json","8fba3ea783490fc5d9b5e44b402dafba77912f37b1ab0e703ed6c93b66d7f7aa"],["1.5.0研究-100","研究清单379.json","36584f2542d8db7c23dbca77f87c3d3e7c3b61e3b0f7843b5868d1784b04d1eb"],["采集接续-565","接续清单565.json","9f33d613dc988f86070edbef29c48db7e5bd011b778a3c82df3027143e733da8"],["采集接续-567","接续清单567.json","a178e185af4da0132728603340731f44cd8d345e676a80a41c4b5c9326577959"]]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

  for k,(rel,h)in ref.get('old',{}).items():assert sha(D/rel/k)==h
 extend('研究进度.md','f79b78c87ea16eaca2a03471c1806ac9206edadb710c07bd6c6c71e55b88fdab',"""
## 2026-12-27　研究 98–100 与北海道、意大利外区复核

- [研究 98](1.5.0研究-98/研究记录373.md) 371Q 的 500 米局部误差平方和降低，常规 P90 为 8.81%、9.02%、8.40%，常规短线为 11.48%、10.41%、11.61%。三种子均未保护好尾部家族。升降、斜距由统一剖面计算。保留 1.4.0，未启用正式预留。
- [研究 99](1.5.0研究-99/研究记录377.md) 146 条扩充路线使 36 个常规短线合并家族中的一部分更接近训练集。接近程度改善最大的 12 族误差反增约 0.49–0.61 个百分点。该相似度单独用于决定补采顺序的证据不足。
- [研究 100](1.5.0研究-100/研究记录379.md) 6,000 项训练尺度变化均未触发预设的大幅偏移标准。371Q 的分段交叉项变化只在六项中的一项通过，另查共享参数反向抵消均不足 0.5%，不据此重训。
- [北海道](采集接续-565/采集接续565.md) 暂存 155 增加 8 条原版，其中 2 条可用连续 DEM5A 核验。两条同一发布家族，均属挑战线。另 6 条仅作等高线对照。[意大利及美国](采集接续-567/采集接续567.md) 暂存 156 新增一份 TINITALY 原件，覆盖两版。意大利三场仅一场满足预设增益条件。567 行文勘误见[异常台账](官方数据异常台账.md)，10K 公告净差为 +7 米。美国两版原来源编号未通过 1.0.1 格式校验，40 个图幅关联尚未入库。
""")
 extend('独立使用说明.md','9b935aca2fbed2c9fd8d9b297e95d380f3b5729da57bde1f24c90a63e70b290e',"""
## 研究 98–100 与接续 565、567

按各包记录末尾的命令在原目录只读核验，沿用前序包和路线原料库正式及暂存层。核对以下清单 SHA-256 后再逐件核对所列文件。

- [1.5.0研究-98](1.5.0研究-98/研究清单373.json) 清单 e9ca1f7c7432eadc3c33d40e9fcc244d8d104d8de30a08c264a0473acebea16c
- [1.5.0研究-99](1.5.0研究-99/研究清单377.json) 清单 8fba3ea783490fc5d9b5e44b402dafba77912f37b1ab0e703ed6c93b66d7f7aa
- [1.5.0研究-100](1.5.0研究-100/研究清单379.json) 清单 36584f2542d8db7c23dbca77f87c3d3e7c3b61e3b0f7843b5868d1784b04d1eb
- [采集接续-565](采集接续-565/接续清单565.json) 清单 9f33d613dc988f86070edbef29c48db7e5bd011b778a3c82df3027143e733da8
- [采集接续-567](采集接续-567/接续清单567.json) 清单 a178e185af4da0132728603340731f44cd8d345e676a80a41c4b5c9326577959
""")
 extend('官方数据异常台账.md','da4665fbcffcc2c141204efa253e5c6e069d002352087b7bbb65de1253b7695e',"""
## 2026-12-27　北海道雪季与 Lavaredo 两版

- [北海道](采集接续-565/采集接续565.md) Takenoko 与 Sandan 发布者标注 3、6.2 公里，爬升 315、730 米，下降均未给。80 米尺度地面爬升 361.69、730.72 米。WGS84 水平与斜距为 2.562 / 2.694、6.176 / 6.384 公里。雪面、裸地、往返范围和取整均可能造成差异。
- [Lavaredo](采集接续-567/采集接续567.md) 2024 20K 与 2025 10K 公告爬升减下降为 −51、+7 米（395 减 388），同线测绘首尾高差约 +0.14、+0.11 米。10K 的 341E 平均爬升 395.01 米，贴近公告 395 米，同线 80 米口径测绘仅 370.62 米。原包所述 10K 净差 −7 米的符号有误，以本处和原表为准。格网混合来源，仅作差异登记，需核查届次和统计区间。公告不参与训练或门槛判断。
""")
~~~~~

## 后期/index400x.py

原文 SHA-256 f7e309ce36386956d3d16bef18919b25b9b161b262def3d635b79c320eab4657

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [["1.5.0研究-101","研究清单384.json","d633ba64ca079ba95d57984b78533993cf8426b989e32e4530559acdd698950b"],["1.5.0研究-102","研究清单389.json","77268e42c32e2fd4494ce848d20f766247faa79c273e11cfb0ecbc9c81f49b67"],["1.5.0研究-103","研究清单398.json","65f51f7dd0f5436876bf540aeffce1e77cd16ebdfa86b9bf17964c36c4421d4a"],["1.5.0研究-104","研究清单400.json","b3045c40f2b317196845c918c992de7514452517072a2f609aaf1fdde2b65a47"],["并行诊断-04","并行清单.json","5195ceb431302a753623c7cc02b25e58cd536d9ddb7cfa62f13b0a666f1cdffd"]]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

  for k,(rel,h)in ref.get('old',{}).items():assert sha(D/rel/k)==h
 extend('研究进度.md','4007b4a0b90cd3f99080900dcd3f9ff560907db80627c37fa64865cb37edabda',"""
## 2026-12-27　分母、邻域重建与旧版长线复核

- [研究 101](1.5.0研究-101/研究记录384.md) 用起始起伏作损失分母，常规 P90 为 8.48%、8.74%、8.32%，短线并非三次均改善。独立分解初测遇到变量同名，修正后复核。
- [并行诊断 04](并行诊断-04/并行诊断说明04.md) 法国纹理配对的格网相位仍有偏差，未开启该配对的测绘数值。近远圈坡向差异未见稳定收益。归档前首次清点与复核文件增加同时发生，摘要变化被拦截，按最终清单重验。
- [研究 102](1.5.0研究-102/研究记录389.md) 神经网络对缺失中心的均方误差有小幅改善，未证明残差与地形误差稳定相关。
- [研究 103](1.5.0研究-103/研究记录398.md) 三地区七家族 3069 个独立网格窗口。去中心、联立重建和恢复中心信息的方案均在坡折漏判上退化，香港高差误差也增加。单格内移动至最佳位置不能解释半数误差。复核通过，保留为局部诊断。
- [研究 104](1.5.0研究-104/研究记录400.md) 同样的 782 条常规路线，1.4.0 的 P90 为 10.53%，367D 降至 8.00%–8.41%，中位数、长线和挑战退步。长线三次共同新增 14 条超差，大部分新增在第一层已超差。历史基线仍有接触偏差。保留 1.4.0，未达 1.5.0 发布条件，预留未启用。
""")
 extend('独立使用说明.md','28b906fe9ff9bf1af512884c24d67731505ac25386344aea29840865b7c34d27',"""
## 研究 101–104 与并行诊断 04

沿用已校验的原料库和前序研究包，先按下列 SHA-256 核对清单，再按清单逐一核对。103 内保留 short_bias_agent 子目录层次，可直接执行 review398/replay398.py --check、alignment399/diagnose.py --check、alignment399/verify.py --check。104 内直接执行 long400.py。保持 Python -B，Windows 下使用受保护入口。

- [1.5.0研究-101](1.5.0研究-101/研究清单384.json) 清单 d633ba64ca079ba95d57984b78533993cf8426b989e32e4530559acdd698950b
- [1.5.0研究-102](1.5.0研究-102/研究清单389.json) 清单 77268e42c32e2fd4494ce848d20f766247faa79c273e11cfb0ecbc9c81f49b67
- [1.5.0研究-103](1.5.0研究-103/研究清单398.json) 清单 65f51f7dd0f5436876bf540aeffce1e77cd16ebdfa86b9bf17964c36c4421d4a
- [1.5.0研究-104](1.5.0研究-104/研究清单400.json) 清单 b3045c40f2b317196845c918c992de7514452517072a2f609aaf1fdde2b65a47
- [并行诊断-04](并行诊断-04/并行清单.json) 清单 5195ceb431302a753623c7cc02b25e58cd536d9ddb7cfa62f13b0a666f1cdffd
""")
~~~~~

## 后期/index410x.py

原文 SHA-256 8ba26552eee77c185d333b1df1cd3dabd0bab2cc5ed2a86d65da13483a64b32e

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [["1.5.0研究-104","研究清单400.json","caa9e47b862c475b13c5e938b1b3c4dcbb8310bdc68ea11308a27485069793dd"],["1.5.0研究-105","研究清单403.json","38cc837947672e87c1a40f2e6c6993c6d027622b57fe3dac5a2445d43fab2536"],["1.5.0研究-106","研究清单407.json","aefca745b8ed5c00f4081e8869bfcc753ad114f38773cbd011713e8fbc046040"],["1.5.0研究-107","研究清单410.json","b0eacf76bbbb2f1fa508addcd8fc5646dd0b0f20456cc1c21b93d62d206ab950"],["采集接续-579","接续清单579.json","de73f8aacf38619c34fd34ba1568fdf0737cdefc773f062629493e7b2ff50e1a"]]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

  for k,(rel,h)in ref.get('old',{}).items():assert sha(D/rel/k)==h
 extend('研究进度.md','abac219aba59b3d725ecc3915ddc62afbb952a902a8be72cece5a7beb6f9d47f',"""
## 2026-12-27　网络深度与坡形证据，暂存 157–158

- [104 统计更正](1.5.0研究-104/研究记录400.md) 挑战中位数是 1.4.0 的 1.06% 与 367D 的 1.41%–1.53%，两者都小于 5%。4.85% 和 5.36%–5.58% 为 P90。只改表头和补行，数字产物摘要不变。首次运行原打包入口因目标已存在而停止，随后按原始摘要核实后只更正正文、清单和索引。
- [105 同参数对照](1.5.0研究-105/研究记录403.md) 两组各 6,536 参数。一维第一层五个非线性阶段加至十个，常规 P90 按同种子从 10.46、10.94、10.47 变为 10.82、10.52、10.78%，超过 6% 的净增 5、5、7 条。不能借此推断所有网络的深度上限。省略缺测亦不能过 6%。
- [106 二维窗口与一维响应](1.5.0研究-106/研究记录407.md) 二维加深后高差平均误差小幅下降 0.004 米，仍未保护真实坡折。一维合成输入中，含 95% 响应能量的半径中位数由约 280 米降为 180 米。绝对远端响应下降的强度随种子变化。
- [107 远邻与弯道](1.5.0研究-107/研究记录410.md) 在最后模块只用本站代替两侧远邻，常规长线 P90 六次均下降，但十层困难短线 P90 三次上升。拐弯偏移与横向坡度的投影对局部残差的偏相关在 JAXA 常规短线区间均跨零，停止该方向。
- [接续 579](采集接续-579/采集接续579.md) 157 新增 3 条奥地利赛事原版及精细地面，158 补 2 条加拿大长线地面。增量累计 4352 个可见版本，未改变正式库。两个赛事家族、五条线，两源共 1500 个实际剖面。十层相对五层只通过 1/15 个 JAXA 路线与种子组合。非正式预留。保留 1.4.0。
""")
 extend('独立使用说明.md','a232325b1ac5eb3ef012df1efb24531af73a50bfe2387c2047dc28f9ae67a375',"""
## 研究 105–107 和采集接续 579

研究 104 勘误前清单 b3045c40f2b317196845c918c992de7514452517072a2f609aaf1fdde2b65a47 已由上节的新摘要取代。按以下 SHA-256 核对新目录清单和逐项内容，复算入口见各目录记录。Windows 继续使用受保护入口。接续 579 内的 new_ground_agent/line575/audit575.py 初次从独立目录运行缺少 pyproj，复用既有 pyproj 3.8.0 所在依赖目录（仅在运行该命令的进程设 PYTHONPATH），48 份测绘资源和两条线路摘要通过。无需重新采集。不要把训练与模型的 1,500 次复用当作独立样本数量。

- [1.5.0研究-105](1.5.0研究-105/研究清单403.json) 清单 38cc837947672e87c1a40f2e6c6993c6d027622b57fe3dac5a2445d43fab2536
- [1.5.0研究-106](1.5.0研究-106/研究清单407.json) 清单 aefca745b8ed5c00f4081e8869bfcc753ad114f38773cbd011713e8fbc046040
- [1.5.0研究-107](1.5.0研究-107/研究清单410.json) 清单 b0eacf76bbbb2f1fa508addcd8fc5646dd0b0f20456cc1c21b93d62d206ab950
- [采集接续-579](采集接续-579/接续清单579.json) 清单 de73f8aacf38619c34fd34ba1568fdf0737cdefc773f062629493e7b2ff50e1a
""")
 extend('官方数据异常台账.md','5e1c01d5b24f40dcdbf65f34103f26cb57972df276046177fc389793af22fb87',"""
## 2026-12-27　Boréalys 长线与 Hochkönig

- [两条线的地图与 GPX 对照](采集接续-579/官网对照579.json) Odyssée 官方 81.089 公里、升降 4020 / 4018 米。按原版 GPX、WGS84 和独立地面 80 米尺度，斜距 78.466 公里、升降 3741.05 / 3741.05 米。Tremblante 官方 46.463 公里、2612 / 2610 米，对应斜距 44.987 公里、2464.18 / 2464.18 米。两版地图也保留约 430 米的共同稀疏边。沿两种折线双向抽查，最大横向距离不到 0.7 米。地图折线的水平长度分别多出约 940 米和 497 米，不能解释全部里程差。GPX 文件名 2026，网页提及 2027。保留风险，不定性为官方误报。
- [奥地利三条](采集接续-579/新家族测绘578.csv) Vertical Race 页面另述爬升 1080 米，同线地面 1095.94 米。Sprint 和 Team 的 310、120 hm 未明确为累计上升，地面分别 352.87、114.51 米。官网无单列下降。2027 计划线路不能当作已完赛版本。
""")
~~~~~

## 后期/index426x.py

原文 SHA-256 c6f8a8160e6536f910a575eb76144841b87119544100e514f401897f2404527b

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [["1.5.0研究-108","研究清单414.json","f8e6cc8b76c5106562734cdfd3f9e0dceff5f2c0039a01a7f1663e64ce5ed2d0"],["1.5.0研究-109","研究清单418.json","636b0d8df2d01a7b62038d2f95a89d04ba6540bde6d55605ef2c7c97e41e22c8"],["1.5.0研究-110","研究清单426.json","7a4f07e3f9b522583bceace343d5f4181eab8a1230a4065cc6a53b65b3010ac1"],["采集接续-583","接续清单583.json","adfb2a9f92ccb8afbd8935083e68f675909b09a8a4f61dca05e7bfd2460f626c"]]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

  for k,(rel,h)in ref.get('old',{}).items():assert sha(D/rel/k)==h
 extend('研究进度.md','fd4c5c1293d7d18cbe1d58eb80061e2116af3470e95d1e057d9196c049656b5a',"""
## 2026-12-27　局部监督、扩训与原生高差，暂存 159

- [108](1.5.0研究-108/研究记录414.md) 五模块第三、第五段共享输出。相对 224T 常规 P90 略降至 10.49%–10.67%，困难短线三次变差。首版合成梯度核对误判全零分支，修正后才开训。
- [109](1.5.0研究-109/研究记录418.md) 第一阶段保持 36 轮，训练并集由 685 增至 838 条，低起伏米每公里降至 1.98–2.10，常规短线 P90 却从 12.23%–13.11% 升至 13.07%–14.27%。不进入第二阶段。七条已用于训练的原外测线保留旧权重的历史结论。
- [110](1.5.0研究-110/研究记录426.md) 新增 475 个完整地面窗，四区九族共 3,544 窗。小型二维卷积联合学习相邻高差与升降距离，香港高差退化，各地漏判真实坡折。JAXA 和 NASA 分开复核后均无一组通过全项。香港漏失的真实坡折中约 42%–45% 两腿至少 2 米且方向已消失或反转，向外追踪坡势未稳定区分。
- [接续 583](采集接续-583/采集接续583.md) 香港官方 KML 众多分线中的一条按原版入暂存 159，累计 4,353 版。空间上与既有开发线重合。荷兰缺 45 站且确认无效 10 站，无新增独立训练样本。以上都是开发实验，1.4.0 保留，1.5.0 尚未达标，未启用正式预留。
""")
 extend('独立使用说明.md','c02d3ccc8b15047fec02d08a1aa25a594d0b626b836d85cbc6c8e7029e94b016',"""
## 研究 108–110 与采集接续 583

按下列清单逐项核验。先读取各包研究记录中的复算命令。110 的卷积复演按 103、109 既有窗口和开发分组、156 库存原件与锁定权重完成。独立数值复核、逐区计分、漏判坡折分解和外段配对已经从归档重跑。583 在采集接续目录内用 python -B bundle583.py --verify 只读检查，不重新取网或写入暂存。

- [1.5.0研究-108](1.5.0研究-108/研究清单414.json) 清单 f8e6cc8b76c5106562734cdfd3f9e0dceff5f2c0039a01a7f1663e64ce5ed2d0
- [1.5.0研究-109](1.5.0研究-109/研究清单418.json) 清单 636b0d8df2d01a7b62038d2f95a89d04ba6540bde6d55605ef2c7c97e41e22c8
- [1.5.0研究-110](1.5.0研究-110/研究清单426.json) 清单 7a4f07e3f9b522583bceace343d5f4181eab8a1230a4065cc6a53b65b3010ac1
- [采集接续-583](采集接续-583/接续清单583.json) 清单 adfb2a9f92ccb8afbd8935083e68f675909b09a8a4f61dca05e7bfd2460f626c
""")
~~~~~

## 后期/index441x.py

原文 SHA-256 381481b689216687a9d6d11981c2286123b6e5504c68a0270dd7cf8a8c7c1a45

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [["1.5.0研究-111","研究清单429.json","c0faa9fad30ddcae452d4019fb01becde3c7076fe496d348a61bc2113bc956eb"],["1.5.0研究-112","研究清单437.json","41a2e2bf635f07d61ba34ca7af49265801fd0c9e2e1c8a3c883fb0bec0644762"],["1.5.0研究-113","研究清单441.json","4907cb6fad13ab7e9320e7577d69dfd3a2e75c2cdb7587c979eb592d5c664885"],["采集接续-589","接续清单589.json","9b89f560937665903b976f06587d00655b8061b64e10746a91f0b5560d4c1ed3"]]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

  for k,(rel,h)in ref.get('old',{}).items():assert sha(D/rel/k)==h
 extend('研究进度.md','b23f89804bb913819aad9d31754651a22149be80a1cfa86e9b595429573ddc71',"""
## 2026-12-27　网络深度、坡折监督与地面资料查证

- [111](1.5.0研究-111/研究记录429.md) 367D 困难短线中低估的 30 条，未匹配显著坡折的净项占 4.74–5.89 个百分点。10 米至 20 米抽稀影响约 −0.457 个百分点。原五层与十层共 1,176 个实际反向批次，十层未发生严重梯度消失。
- [112](1.5.0研究-112/研究记录437.md) 617 条同线在训练、家族与空间留出两种状态下核对。常规和常规短线各三种子中，加深带来的平均误差变化区间全部跨零。尚无证据把瓶颈归为层数不足。
- [113](1.5.0研究-113/研究记录441.md) 在 224T 增加每 500 米上下部折返差监督，三种子均改善局部目标。JAXA 常规 P90 10.50%–10.87%，长线与三维距离均退化，停止此方案。继续保留完整候选 367D 和 1.4.0 基线，未使用正式预留。
- [接续 584–589](采集接续-589/采集接续589.md) 美国、德国和斯洛文尼亚暂未取得合规新配对。暂存 159 不变，仍为 4,353 版。
""")
 extend('独立使用说明.md','fc9d0267ccb90a555a65c47e0b50a3d47128064a9ea8907f5e2c1febd4974bd3',"""
## 研究 111–113 与采集接续 589

先按清单核实本包及既有依赖。各包研究记录列有只读复算入口。111 的梯度核对使用修正非空批次后的 flow428c.py。112 的配对只解释训练与留出差，113 的评分以两源剖面合锁为前提。589 运行 python -B bundle589.py --verify 只读核验。

- [1.5.0研究-111](1.5.0研究-111/研究清单429.json) 清单 c0faa9fad30ddcae452d4019fb01becde3c7076fe496d348a61bc2113bc956eb
- [1.5.0研究-112](1.5.0研究-112/研究清单437.json) 清单 41a2e2bf635f07d61ba34ca7af49265801fd0c9e2e1c8a3c883fb0bec0644762
- [1.5.0研究-113](1.5.0研究-113/研究清单441.json) 清单 4907cb6fad13ab7e9320e7577d69dfd3a2e75c2cdb7587c979eb592d5c664885
- [采集接续-589](采集接续-589/接续清单589.json) 清单 9b89f560937665903b976f06587d00655b8061b64e10746a91f0b5560d4c1ed3
""")
~~~~~

## 后期/index454x.py

原文 SHA-256 3945430a951d2b80223ff486b2f459c7614ee68ed7cbf21aca2089ad1f92018e

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [["1.5.0研究-114","研究清单446.json","56daa7b20760cec61b22d9ffac004ba6ec06818cb4211fe1fc858470b52c754c"],["1.5.0研究-115","研究清单450.json","14d886ef6561f689bfa1b89a51f63869852e11d7d92c007193b64bc506c6c7b3"],["1.5.0研究-116","研究清单454.json","8ad85600d89367508d208030c5ab4493e58860e6b8b3ca1c7827cf3c506c226d"]]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

  for k,(rel,h)in ref.get('old',{}).items():assert sha(D/rel/k)==h
 extend('研究进度.md','4a99fa6c8d2b1209558d392b8dc2356bc2900d4bae35856b15e4c41addd927eb',"""
## 2026-12-27　局部地形、第二级深度与可调范围

- [114](1.5.0研究-114/研究记录446.md) 训练侧高估假折与低估漏折实际触发覆盖率中位数分别为 59.20%、32.24%。以测绘位置检查 367D 低估短线，在九列中分别择优可见足量起伏约 72%–81%，保守联合下界约 42%–54%，不能视为识别率。整区格网中香港新增误差 84%–86% 由局部变化解释，斜向峰谷追踪仅加拿大过线。
- [115](1.5.0研究-115/研究记录450.md) 在完整 367D 第二级，等参数 9,410 项时增加一次非线性。30 组同折配对有 15 组训练损失下降。JAXA 常规 P90 三个种子从线性臂 7.897%、8.369%、8.073% 变为 7.923%、8.469%、8.080%，短线同样全部退化。两源 15,408 份剖面和 108 份独立 CPU 抽验复核完成，停止这一改动。
- [116](1.5.0研究-116/研究记录454.md) 允许第二级提出任意逐段请求，仍能证明部分困难短线无法满足 6%。直接给出百米测绘目标，实际造剖面后 JAXA 常规 P90 为 4.36%–4.68%，困难短为 11.56%–12.20%。两项都是已知答案后的诊断，不属于可部署算法成绩。1.5.0 未达标，候选保留 367D，无正式预留使用或生产改动。
""")
 extend('独立使用说明.md','a65874a8567e37f9bab807eaaf1640a375f54e2e87a34b7c42fafa4b5df4af56',"""
## 研究 114–116

按研究记录的顺序只读复算。114 复用研究 110、111 的开发观测。115 的训练入口为 start447.py，包含非零分支的真实批预检，正式只读核验使用 audit450.py 和 replay450.py。116 的独立两源抽验还需要 115 的 replay450.py。各项均已从归档复核，原始线路和 DEM 仍按原料库已有索引定位。禁止将 453 的测绘目标代入作为预测。

- [1.5.0研究-114](1.5.0研究-114/研究清单446.json) 清单 56daa7b20760cec61b22d9ffac004ba6ec06818cb4211fe1fc858470b52c754c
- [1.5.0研究-115](1.5.0研究-115/研究清单450.json) 清单 14d886ef6561f689bfa1b89a51f63869852e11d7d92c007193b64bc506c6c7b3
- [1.5.0研究-116](1.5.0研究-116/研究清单454.json) 清单 8ad85600d89367508d208030c5ab4493e58860e6b8b3ca1c7827cf3c506c226d
""")
~~~~~

## 后期/index459x.py

原文 SHA-256 06f197d618757e44a41d9d9e182ff5d16de83791b9c4396f322db7e3f74ea776

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [["1.5.0研究-117","研究清单457.json","7dd849cf3db19baca04120cf0d10cb4ff03706ed885a6a30ec70285302e5eb8c"],["1.5.0研究-118","研究清单459.json","bdd6091ab05ce87bde9c493fc08729051686f8d05e4000994e3fe8b56940c5ef"],["采集接续-593","接续清单593.json","9b20f8c232da092906a3c5ea0f4f5ba863903724205fa8f203e736a9ae7fda80"]]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

  for k,(rel,h)in ref.get('old',{}).items():assert sha(D/rel/k)==h
 assert sha(D/'1.5.0研究-118/restore459.py')=='7a60f9cc7cf27efde994eab55186a624f673a5f01dad4a255124e04e7f4cba52'
 extend('研究进度.md','b2828771af9421da66f6cddc83ec22650825b04da15287d07e48bacbf88019a2',"""
## 2026-12-27　边界与分段内误差

- [117](1.5.0研究-117/研究记录457.md) 在同一套 367D 权重下，将 147,126 处公里边界中的 37,670 处挪离强峰谷。JAXA 常规 P90 改善不足 0.009 个百分点，常规短线两个种子变差，一个不变。停止该修改。
- [118](1.5.0研究-118/研究记录459.md) 百米测绘目标代入后，单看造剖面时跨过 6% 的短线，现行坡形与保护环节在超差方向贡献约 7 个百分点。每种方向仅 6–9 个家族，未满足预设数量，不能用于调参。归档复算入口见[只读脚本](1.5.0研究-118/restore459.py)。
- [采集 590–594](采集接续-593/采集接续593.md) 复用 11 份香港测绘，为两条现有 6K 关联 16 项。暂存 160 层 4,353 版，测绘关联的原件及官方步道 2,752/3,202。法国 Martigues 两线找到测绘目录，尚未计新样本。保留 367D，常规 P90 仍高于 6%，未用正式预留。
""")
 extend('独立使用说明.md','1722c7d9a0adc6c9fa5a86a856828255bb43db602a0e6abe3c1fd55359b400f3',"""
## 研究 117–118 及采集接续 593

117 按研究记录只读核验。118 首次直接从归档运行 grade459.py 找不到研究 116 的 review452。进入 1.5.0研究-118 后，第一条命令改用 python -B restore459.py 以只读方式核验并加载 116 的既有依赖，第二条独立复核命令不变。两步均已在归档通过。补充[只读入口](1.5.0研究-118/restore459.py) 的 SHA-256 为 7a60f9cc7cf27efde994eab55186a624f673a5f01dad4a255124e04e7f4cba52，单独记载，保留原清单。采集按回执核验，无需重新下载或写库。

- [1.5.0研究-117](1.5.0研究-117/研究清单457.json) 清单 7dd849cf3db19baca04120cf0d10cb4ff03706ed885a6a30ec70285302e5eb8c
- [1.5.0研究-118](1.5.0研究-118/研究清单459.json) 清单 bdd6091ab05ce87bde9c493fc08729051686f8d05e4000994e3fe8b56940c5ef
- [采集接续-593](采集接续-593/接续清单593.json) 清单 9b20f8c232da092906a3c5ea0f4f5ba863903724205fa8f203e736a9ae7fda80
""")
~~~~~

## 后期/index462x.py

原文 SHA-256 cf4cfaa9621f80e0322229c70c3acb4eba892b99f7fad6b1acd12274c004d44f

~~~~~python
from index90 import *
if __name__=='__main__':
 for name,key,seal in [["1.5.0研究-96","研究清单369.json","f0e014bead6b9ba167f57ad5f98ad5fa3d1a7ccc39a189dda70a27ddf7097544"],["采集接续-593","接续清单593.json","9b20f8c232da092906a3c5ea0f4f5ba863903724205fa8f203e736a9ae7fda80"],["1.5.0研究-119","研究清单462.json","c965332a052cf2d06f21ba66f4ef504a82409a00218b339b911e2474882152cd"]]:
  f=D/name/key
  assert __debug__ and f.resolve()==f and sha(f)==seal
  ref=json.loads(f.read_bytes())
  for k,h in ref.get('files',ref).items():assert sha(f.parent/k)==h

  for k,(rel,h)in ref.get('old',{}).items():assert sha(D/rel/k)==h

 import csv
 assert __debug__ and D.resolve()==D and D.is_dir()
 fn='高程算法与路线采集交接_20261227.md'
 src=Path(__file__).resolve().parent/fn
 dst=D/fn
 assert src.is_file() and src.resolve()==src and dst.resolve()==dst and not dst.exists()
 payload=src.read_bytes()
 h=sha(src)
 assert hashlib.sha256(payload).hexdigest()==h
 text=payload.decode('utf8')
 refs=re.findall(r'\]\(([^)]+)\)',text)
 for v in refs:
  f=(D/v).resolve()
  assert f.is_relative_to(D.parent)and f.is_file(),v
 for rel,digest in re.findall(r'\]\(([^)]+)\) \| `([0-9a-f]{64})`',text):
  assert sha(D/rel)==digest,rel
 metrics=[("常规","p50"),("常规","p90"),("常规","over"),("常规短","p90"),("常规中","p90"),("常规长","p90"),("挑战","p50"),("挑战","p90"),("低","rate"),("十折内困难短","p90")]
 with (D/'1.5.0研究-96/JAXA精域组分层369.csv').open(encoding='utf-8-sig')as g:
  data={(r['mask'],r['tag']):r for r in csv.DictReader(g)}
 table=[line.split('|')[1:-1]for line in text.splitlines()if re.match(r'^\| [^|]+ \| [0-9]+/[0-9]+ \|',line)]
 assert len(table)==len(metrics)
 for (mask,key),line in zip(metrics,table,strict=True):
  rows=[data[mask,tag] for tag in ['base','367Ds4231','367Ds4321','367Ds4379']]
  assert all(r['n']+'/'+r['total']==line[1].strip()for r in rows)
  expect=[r[key] if key=='over'else format(float(r[key]),'.2f') for r in rows]
  assert [x.strip()for x in line[2:]]==expect,(line,expect)
 prior={'研究进度.md':'71376dd4dc560836614c6020619d2c53bffdf3ec0f7e40d899d802b16ca441e4','独立使用说明.md':'e7b1bec468a49bd8467d329cc2d14a4aef007ab986b3ea346541ccd096ea6fb5'}
 for k,v in prior.items():assert (D/k).resolve()==D/k and sha(D/k)==v
 print(len(refs),len(table),len(payload),h)
 if len(sys.argv)==1:sys.exit()
 assert sys.argv[1:]==['--apply',h]
 with dst.open('xb')as g:g.write(payload)
 assert sha(dst)==h
 extend('研究进度.md',prior['研究进度.md'],"""
## 2026-12-27　研究 119 收尾，算法暂停，原料采集继续

[完整交接](高程算法与路线采集交接_20261227.md) · [119 记录](1.5.0研究-119/研究记录462.md) · [两源判定](1.5.0研究-119/中点判定462.csv)

460C 将原线真实中点与直弦中点的单源高程差，经固定平滑和约束叠加。三个种子的 JAXA 常规短 P90 改善 0.15–0.45 个百分点，常规 P90 退步 0.07–0.16 个百分点，配对区间跨零。停止直接叠加。367D 仅作研究对照，常规 P90 仍为 8.00%–8.41%，未达 6%。保留 1.4.0 的限定范围。未开正式预留，未改产品。采集 561、595 的现场状态按交接第 7 节查询，收件和训练分开。
""")
 extend('独立使用说明.md',prior['独立使用说明.md'],f"""
## 研究 119 与交接

- [交接文档](高程算法与路线采集交接_20261227.md) 的第 7 节为采集只读状态，第 8 节为研究 96 及 119 的受保护复算入口。文档 SHA-256 为 {h}。
- [119 清单](1.5.0研究-119/研究清单462.json) SHA-256 为 c965332a052cf2d06f21ba66f4ef504a82409a00218b339b911e2474882152cd。48 件归档均已核验。audit462.py 全量重算 7,704 份剖面和 928 行分层。独立 replay462.py 检查剖面并从 8 份原件重放 48 组正反样本。两者都已直接从归档执行。复核通过只表示证据一致，模型未通过开发筛选。
""")
 print(sha(dst))
~~~~~

## 后期/inspect329.py

原文 SHA-256 d72cc908a5e837844c4b54f553d2a8f43c9d72f33323a779fe3d87ffc3e74552

~~~~~python
"""Keep only the publisher's unchanged official public 2026 out-and-back GPX."""
from published327 import *
import time,requests,urllib.robotparser as rp
from urllib.parse import unquote
from lxml import etree
from common87 import index87,write
def run():
 r,h=page(327,'w')
 assert r['sha']=='2b14ee277e9ab121c1f9eaca39eb91fece0fe99a8c343dd7236aac75a0b6ed0a'
 line=' '.join(h.text_content().split());assert 'ELEVATION GAIN 23,000+ ft'in line and 'double passage through the 2.5-mile Snoqualmie Pass Tunnel'in line
 url,=[urljoin(r['url'],s)for s in h.xpath('//a/@href')if s.endswith('.gpx')]
 name='2026_Cascade_Crest_100.gpx';assert url=='https://www.cascadecrest100.com/s/'+name
 assert not any('cascadecrest'in str(v).lower()for v in index87('路线来源',125))
 folder=root318(329);assert folder.is_dir();trace=[]
 s=requests.Session();s.auth=lambda x:x
 for _ in range(3):
  o=urlsplit(url);host=o.netloc
  if o.scheme!='https'or o.query or o.fragment or host not in ['www.cascadecrest100.com','static1.squarespace.com','static.squarespace.com','images.squarespace-cdn.com'] or not unquote(o.path).endswith('/'+name):
   print('unverified redirect',host,unquote(o.path).split('/')[-1][:70]);break
  with s.get('https://'+host+'/robots.txt',timeout=(9,20),allow_redirects=False)as x:
   if x.status_code not in (200,404):print('rules',x.status_code);break
   bot=rp.RobotFileParser();bot.parse(x.text.splitlines()if x.status_code==200 and '<html'not in x.text.lower()else [])
   if not bot.can_fetch('*',url):print('robots');break
  time.sleep(max(4,bot.crawl_delay('*')or 0))
  with s.head(url,stream=True,timeout=(10,35),allow_redirects=False)as z:
   trace.append([url,z.status_code]);print(host,z.status_code,flush=True)
   if z.status_code in (301,302,303,307,308):url=urljoin(url,z.headers['Location']);continue
   if z.status_code!=200:break
   target=folder/name;assert target.resolve()==target and target.stat().st_size==130756
   b=target.read_bytes();print('HEAD',[(k,z.headers.get(k))for k in ['Content-Length','Content-Encoding','Last-Modified','ETag','Content-Type','Content-MD5']]);return
   assert len(b)<=12000000 and b'<gpx'in b[:2000]and b'<!DOCTYPE'not in b.upper()and b'<!ENTITY'not in b.upper()
   root=etree.fromstring(b,parser=etree.XMLParser(no_network=True,resolve_entities=False))
   pts=root.findall('.//{*}trkpt');assert len(pts)>100

   print(len(b),len(pts),len(root.findall('.//{*}trkseg')),[a.text[:80]for a in root.findall('.//{*}trk/{*}name')if a.text][:3])
   write('华盛顿原件329.json',dict(recovery='GET 日志记录前缺少 write 导入，保留已存原件。采用 HEAD 核对重定向链和原文件，未重新下载。',src=r['url'],hash=r['sha'],file=name,sha=web.sha(target),steps=trace))
   return
if __name__=='__main__':run()
~~~~~

## 后期/issuer55.py

原文 SHA-256 ce940594ca408a8a3385badbf43219696d1ac10dac3c0c0d941f4676e5f15b3d

~~~~~python
from west54 import *
def proof():
 g=folder(59);u=pages54['hardrock'];p=file(C,'hardrock.html')
 doc=html.fromstring(p.read_bytes())
 links=[urljoin(u,a.get('href')) for a in doc.xpath('//a[@href]') if 'gpx file - clockwise 2026' in a.text_content().lower()]
 assert links==['https://hardrock100.com/files/course/HR100-Course-Clockwise.gpx']
 seg='The course is 101.8 miles long, has a cumulative vertical gain of 33,441 feet of climb and 33,441 feet of descent'
 assert seg in ' '.join(doc.text_content().split())
 g.mkdir(exist_ok=True)
 f=file(g,'hardrock.html')
 if not f.exists():
  with f.open('xb') as x:x.write(p.read_bytes())
 assert sha(f)==sha(p)
 download(g,{links[0]:'HR100-Course-Clockwise.gpx','https://www.highlonesome100.com/course':'hi-course.html','https://www.highlonesome100.com/':'hi-root.html'})
 original=next(r for r in load(H/'赛事待核55.json')['美国'] if 'Hardrock' in r['name'])
 test=file(g,'HR100-Course-Clockwise.gpx')
 print('match',test.exists() and sha(test)==original['hash'])
 for s in ['hi-course.html','hi-root.html']:
  ff=file(g,s)
  if ff.exists():
   x=html.fromstring(ff.read_bytes());print(s,sorted(set(a.get('href').split('?')[0] for a in x.xpath('//a[@href]') if re.search('course|gpx|[.]pdf',a.get('href'),re.I)))[:8])
if __name__=='__main__':proof()
~~~~~

## 后期/jaxa335.py

原文 SHA-256 68e3d01edb0f7f40bc167fe8fc130db91a873972be975d80c35c9bd39c4b8bca

~~~~~python
"""Read only the published product description and the current user guide. Respect robots redirects."""
from quality334 import *
from urllib.parse import urljoin
from pathlib import Path
import re
def run():
 st=root318(334)/'stac.json';assert sha(st)==json.loads((H/'地表产品说明334.json').read_bytes())['stac']['sha']
 pdf,=re.findall(r'\((https://[^ ]+?\.pdf)\)',json.loads(st.read_bytes())['description'])
 assert pdf.startswith('https://www.eorc.jaxa.jp/ALOS/en/aw3d30/')
 folder=root318(335);assert not folder.exists()
 rec={};s=web318();bots={}
 def allowed(link):
  v=urlsplit(link)
  return v.scheme=='https'and not(v.port or v.query or v.fragment) and v.netloc in ('www.eorc.jaxa.jp','earth.jaxa.jp','www.earth.jaxa.jp')
 def rules(link):
  host=urlsplit(link).netloc
  if host in bots:return bots[host]
  u='https://'+host+'/robots.txt';bot=None
  for _ in range(4):
   if not allowed(u):break
   with s.get(u,allow_redirects=False,timeout=(8,23))as r:
    print('policy',urlsplit(u).netloc,r.status_code,flush=True)
    if r.status_code in (301,302,307,308):
     u=urljoin(u,r.headers['location']);continue
    if r.status_code in (200,404):
     robot=rp.RobotFileParser();robot.parse(r.text.splitlines()if r.status_code==200 and '<html'not in r.text.lower()else [])
     bot=robot
    break
  bots[host]=bot;return bot
 for name,link in [('product.pdf',pdf),('index.html',pages['aw3d'])]:
  u=link
  try:
   for _ in range(4):
    if not allowed(u):break
    rule=rules(u)
    if not rule or not rule.can_fetch('*',u):print('stop',name);break
    time.sleep(max(5,rule.crawl_delay('*')or 0))
    with s.get(u,allow_redirects=False,timeout=(8,33),stream=True)as r:
     print(name,urlsplit(u).netloc,r.status_code,flush=True)
     if r.status_code in (301,302,307,308):
      u=urljoin(u,r.headers['location']);continue
     if r.status_code!=200:break
     b=r.raw.read(12000001,decode_content=True)
     if len(b)>12000000 or (name.endswith('pdf')and not b.startswith(b'%PDF'))or(name.endswith('html')and b'AW3D30'not in b):break
     if not folder.exists():folder.mkdir()
     f=folder/name
     with f.open('xb')as g:g.write(b)
     rec[name]=dict(url=u,source=link,sha=sha(f),length=len(b));break
  except requests.RequestException as e:print(name,type(e).__name__,flush=True)
 write('地表说明335.json',rec)
if __name__=='__main__':run()
~~~~~

## 后期/jaxa340.py

原文 SHA-256 b7116cd76984423216b8a4d31feeebe896c4de68718525d107085ff4cb1265c9

~~~~~python
"""Read only the published product description and the current user guide. Respect robots redirects."""
from quality334 import *
from urllib.parse import urljoin
from pathlib import Path
import re
def run():
 st=root318(334)/'stac.json';assert sha(st)==json.loads((H/'地表产品说明334.json').read_bytes())['stac']['sha']
 pdf,=re.findall(r'\((https://[^ ]+?\.pdf)\)',json.loads(st.read_bytes())['description'])
 assert pdf.startswith('https://www.eorc.jaxa.jp/ALOS/en/aw3d30/')
 from guide318 import T
 folder=T/'terrain-20261227-340';assert folder.resolve()==folder and folder.parent==T and not folder.exists()
 rec={};s=web318();bots={}
 def allowed(link):
  v=urlsplit(link)
  return v.scheme=='https'and not(v.port or v.query or v.fragment) and v.netloc in ('www.eorc.jaxa.jp','earth.jaxa.jp','www.earth.jaxa.jp')
 def rules(link):
  host=urlsplit(link).netloc
  if host in bots:return bots[host]
  u='https://'+host+'/robots.txt';bot=None
  for _ in range(4):
   if not allowed(u):print('stop',urlsplit(u).hostname,urlsplit(u).path[:60]);break
   with s.get(u,allow_redirects=False,timeout=(8,23))as r:
    print('policy',urlsplit(u).netloc,r.status_code,flush=True)
    if r.status_code in (301,302,307,308):
     u=urljoin(u,r.headers['location']);print('to',urlsplit(u).hostname,urlsplit(u).path[:60],flush=True);continue
    if r.status_code in (200,404):
     robot=rp.RobotFileParser();robot.parse(r.text.splitlines()if r.status_code==200 and '<html'not in r.text.lower()else [])
     bot=robot
    break
  bots[host]=bot;return bot
 for name,link in [('policy.html','https://earth.jaxa.jp/policy/'),('product.pdf',pdf),('index.html',pages['aw3d'])]:
  u=link
  try:
   for _ in range(4):
    if not allowed(u):break
    rule=rules(u)
    if not rule or not rule.can_fetch('*',u):print('stop',name);break
    time.sleep(max(5,rule.crawl_delay('*')or 0))
    with s.get(u,allow_redirects=False,timeout=(8,33),stream=True)as r:
     print(name,urlsplit(u).netloc,r.status_code,flush=True)
     if r.status_code in (301,302,307,308):
      u=urljoin(u,r.headers['location']);continue
     if r.status_code!=200:break
     b=r.raw.read(12000001,decode_content=True)
     if len(b)>12000000 or (name.endswith('pdf')and not b.startswith(b'%PDF'))or(name=='index.html'and b'AW3D30'not in b):break
     if not folder.exists():folder.mkdir()
     f=folder/name
     with f.open('xb')as g:g.write(b)
     rec[name]=dict(url=u,source=link,sha=sha(f),length=len(b));break
  except requests.RequestException as e:print(name,type(e).__name__,flush=True)
 write('地表说明340.json',rec)
if __name__=='__main__':run()
~~~~~

## 后期/jaxa341.py

原文 SHA-256 3487f862829ecfe5972cda81afc10c8452b8321d92756ff976e5558fe66691fe

~~~~~python
"""Read only the published product description and the current user guide. Respect robots redirects."""
from quality334 import *
from urllib.parse import urljoin
from pathlib import Path
import re
def run():
 st=root318(334)/'stac.json';assert sha(st)==json.loads((H/'地表产品说明334.json').read_bytes())['stac']['sha']
 pdf,=re.findall(r'\((https://[^ ]+?\.pdf)\)',json.loads(st.read_bytes())['description'])
 assert pdf.startswith('https://www.eorc.jaxa.jp/ALOS/en/aw3d30/')
 from guide318 import T
 folder=T/'terrain-20261227-341';assert folder.resolve()==folder and folder.parent==T and not folder.exists()
 rec={};s=web318();bots={}
 def allowed(link):
  v=urlsplit(link)
  return v.scheme=='https'and not(v.port or v.query or v.fragment) and v.netloc in ('www.eorc.jaxa.jp','earth.jaxa.jp','www.earth.jaxa.jp')
 def rules(link):
  host=urlsplit(link).netloc
  if host in bots:return bots[host]
  u='https://'+host+'/robots.txt';bot=None
  for _ in range(4):
   if not allowed(u):print('stop',urlsplit(u).hostname,urlsplit(u).path[:60]);break
   with s.get(u,allow_redirects=False,timeout=(8,23))as r:
    print('policy',urlsplit(u).netloc,r.status_code,flush=True)
    if r.status_code in (301,302,307,308):
     u=urljoin(u,r.headers['location']);print('to',urlsplit(u).hostname,urlsplit(u).path[:60],flush=True);continue
    if r.status_code in (200,404):
     robot=rp.RobotFileParser();robot.parse(r.text.splitlines()if r.status_code==200 and '<html'not in r.text.lower()else [])
     bot=robot
    break
  bots[host]=bot;return bot
 for name,link in [('en.html','https://earth.jaxa.jp/policy/en.html')]:
  u=link
  try:
   for _ in range(4):
    if not allowed(u):break
    rule=rules(u)
    if not rule or not rule.can_fetch('*',u):print('stop',name);break
    time.sleep(max(5,rule.crawl_delay('*')or 0))
    with s.get(u,allow_redirects=False,timeout=(8,33),stream=True)as r:
     print(name,urlsplit(u).netloc,r.status_code,flush=True)
     if r.status_code in (301,302,307,308):
      u=urljoin(u,r.headers['location']);continue
     if r.status_code!=200:break
     b=r.raw.read(12000001,decode_content=True)
     if len(b)>12000000 or (name.endswith('pdf')and not b.startswith(b'%PDF'))or(name=='index.html'and b'AW3D30'not in b):break
     if not folder.exists():folder.mkdir()
     f=folder/name
     with f.open('xb')as g:g.write(b)
     rec[name]=dict(url=u,source=link,sha=sha(f),length=len(b));break
  except requests.RequestException as e:print(name,type(e).__name__,flush=True)
 write('地表说明341.json',rec)
if __name__=='__main__':run()
~~~~~

## 后期/job574.py

原文 SHA-256 9a39ee42037a7db2d9d6dd41ae32ffc9f190607027ce39d47ab2921844929699

~~~~~python
"""Hochkönig original data and BEV native COG, limited to three verified linked files."""
from at572 import *
from lxml import html
from urllib.parse import urlsplit
PIN572='1479550f944f4239cf80d8257531bda633314c575cea0d50d419e454952315fc'
LOG='f9b9db2d9affbb265d22ad16725b20f07afe90cfb4b33f4d52da6155984addb7'
JOB=S.D.parent/'terrain-20261227-574.collect.json'
items574=[
 ('hochkoenig_ultraks_vertical','Vertical Race','2026','GPX 内部版本名 HK Vertical V2_final_01062026 指向 2026，按原件版本年。官网 2027-06-04 仍提供此件。路径 /25/ 与 2025-10-23 为历史目录和导出时间，不推断赛事实际使用。','Dieser steile, technische Uphill-Trail','5,9 km Distanz 1080 hm Höhendifferenz','4. Juni 2027'),
 ('hochkoenig_ultraks_sprint','HK-SPRINT','2027','按官网当前同组赛程推定。链接含 /2026/，GPX 注明 Trace de Trail 制图，内部时间自 2025-05-22 起，均不能确定实际赛事届次。','Der HK Sprint bietet auf 10 km und 310 Hm Trailrunning pur','10,0 km Distanz 310 hm Höhendifferenz','5. Juni 2027'),
 ('hochkoenig_ultraks_team','Raiffeisen Team Trail','2027','文件内部无届次，按官网同组 2027 年赛事页推定。/25/ 目录不作年份依据。','Actionreicher 3er-Team Fun-Run in Maria Alm','3,6 km Distanz 120 hm Höhendifferenz','4. Juni 2027')]
def material():
 pin,tab,parts=plan()
 assert pin==PIN572 and sha(H/'奥地利响应247_at572a.jsonl')==LOG
 _,tables,needed,resources=bytes107()
 log=list(map(json.loads,(H/'奥地利响应247_at572a.jsonl').read_bytes().splitlines()))
 assert len(log)==len(parts)==16 and tab['nodata']==-9999
 for q,r in zip(parts,log,strict=True):
  assert [q[a]for a in ('sheet','lo','hi')]==[r[a]for a in ('sheet','lo','hi')]
  assert r['status']==206 and all(tab[a]==r[a]for a in ('etag','origin','sheet','size','file_id'))
  assert r['content']==f"bytes {q['lo']}-{q['hi']}/{tab['size']}"and r['path']==f"{STAMP}_{q['lo']}_{q['hi']}.bin"
  f=file(base(572),r['path']);assert sha(f)==r['sha'] and f.stat().st_size==q['size']
  assert set(j for j,b in boundaries247(f.read_bytes(),q,tab))==set(q['ids'])
  for t in q['ids']:
   assert (STAMP,t)not in needed
   needed[STAMP,t]=(q,r)
  resources[r['path']]=r
 return tab,tables,needed,resources
def job():
 L=S.D.parent
 assert JOB.resolve()==JOB and JOB.parent==L and L.name=='路线原料库'
 tab,tables,needed,resources=material()
 stock,seen=existing();rows=index87('路线来源',156)
 assert not {r['来源编号']for r in rows}&{s[0]for s in items574}
 paths={Path(v).stem:k for k,v in files().items()if v.endswith('.gpx')}
 cfg=load(H/'供给查询570.json')
 def lookup(r):
  k=r['path']
  if k in seen:return S.locate(seen[k]['路径'])
  return file(base(572),k)
 items=[];fresh={};audit=[]
 for i,(k,f,xy,q,km,pos)in enumerate(read571()):
  sid,title,year,why,sport,stat,day=items574[i];doc=cfg[k];link=paths[k]
  page=file(base(570),doc['file']);assert sha(page)==doc['sha']
  g=html.fromstring(page.read_text('utf8'))
  text=' '.join(' '.join(g.xpath('//body//text()[not(ancestor::script or ancestor::style or ancestor::svg or ancestor::footer or ancestor::nav)]')).split())
  assert all(v in text for v in [sport,stat,day])
  if i==2:
   assert 'Gemeinsam zum Ziel im Staffelformat'in text and 'Trailrunning Maria Alm'in g.xpath('//meta[@name="keywords"]/@content')[0]
   sport+=' / Gemeinsam zum Ziel im Staffelformat / 网页项目关键词 Trailrunning Maria Alm'
  evidence=dict(来源=doc['url'],页面摘要=doc['sha'],摘录=' / '.join([sport,stat,day]))
  vals,touched,used=interp107(pos,tables,needed,lookup)
  assert np.isfinite(vals).all()and used[STAMP]==load(H/'奥地利需求572.json')['who'][k]['tiles']
  refs=[]
  for name in sorted(touched):
   r=resources[name];assert sha(lookup(r))==r['sha']
   v=attachment107(r,seen)
   v['关联依据']+=' 同核全体原始轨迹点。'
   if '文件'in v:
    path='其他数据源/独立测绘/奥地利/BEV/ALS-DTM-1m/20250915/原件/'+name
    if path in fresh:
     assert fresh[path]==v['SHA256']
     v=dict(资源路径=path,关联依据=v['关联依据'])
    else:
     fresh[path]=v['SHA256'];v['文件']=lookup(r).relative_to(L).as_posix()
   refs.append(v)
  basis='同组官网原文 '+sport+'。'+('三人接力，按原件单条保存。'if i==2 else '')
  note='原链接文件名 '+Path(urlsplit(link).path).name+'。官网赛程 '+day+'，'+stat+'，未单列累计下降。页面与文件历史并存，未确认完赛线路。'+('Vertical 另载 1.080 m Anstieg。'if i==0 else 'hm 为官网标示高差，未明确等同累计爬升。')
  items.append(dict(来源类型='赛事原版',来源编号=sid,年份=year,年份依据=why,赛事或发布机构='Hochkönig Ultraks',组别或线路=title,国家或地区='奥地利',运动类型='越野跑',运动依据=basis,来源页=doc['url'],下载地址=link,文件=f.relative_to(L).as_posix(),SHA256=sha(f),已核对=True,证据=[evidence],补充证据=note,独立测绘=refs))
  audit.append(dict(id=sid,n=len(xy),stations=len(q),low=float(vals.min()),high=float(vals.max()),km=km,pieces=len(refs)))
 assert len(fresh)==16 and len(items)==3
 value=dict(items=items)
 b=(json.dumps(value,ensure_ascii=False,indent=1)+'\n').encode()
 digest=hashlib.sha256(b).hexdigest()
 if len(sys.argv)>1:
  assert sys.argv[1:]==[digest,'--prepare']and not JOB.exists()and not(L/'待导入/写入.lock').exists()
  with JOB.open('xb')as dst:dst.write(b)
  assert sha(JOB)==digest
 print(audit,flush=True);print(digest)
if __name__=='__main__':job()
~~~~~

## 后期/job574b.py

原文 SHA-256 a0dfd292a7255c6f9dabadf0c8863e8f5402aa75f553e82f52addcac86f0b575

~~~~~python
"""Hochkönig original data and BEV native COG, limited to three verified linked files."""
from at572 import *
from at570b import target397
from lxml import html
from urllib.parse import urlsplit
PIN572='1479550f944f4239cf80d8257531bda633314c575cea0d50d419e454952315fc'
LOG='f9b9db2d9affbb265d22ad16725b20f07afe90cfb4b33f4d52da6155984addb7'
JOB=S.D.parent/'terrain-20261227-574.collect.json'
items574=[
 ('hochkoenig_ultraks_vertical','Vertical Race','2026','GPX 内部版本名 HK Vertical V2_final_01062026 指向 2026，按原件版本年。官网 2027-06-04 仍提供此件。路径 /25/ 与 2025-10-23 为历史目录和导出时间，不推断赛事实际使用。','Dieser steile, technische Uphill-Trail','5,9 km Distanz 1080 hm Höhendifferenz','4. Juni 2027'),
 ('hochkoenig_ultraks_sprint','HK-SPRINT','2027','按官网当前同组赛程推定。链接含 /2026/，GPX 注明 Trace de Trail 制图，内部时间自 2025-05-22 起，均不能确定实际赛事届次。','Der HK Sprint bietet auf 10 km und 310 Hm Trailrunning pur','10,0 km Distanz 310 hm Höhendifferenz','5. Juni 2027'),
 ('hochkoenig_ultraks_team','Raiffeisen Team Trail','2027','文件内部无届次，按官网同组 2027 年赛事页推定。/25/ 目录不作年份依据。','Actionreicher 3er-Team Fun-Run in Maria Alm','3,6 km Distanz 120 hm Höhendifferenz','4. Juni 2027')]
def material():
 pin,tab,parts=plan()
 assert pin==PIN572 and sha(H/'奥地利响应247_at572a.jsonl')==LOG
 _,tables,needed,resources=bytes107()
 log=list(map(json.loads,(H/'奥地利响应247_at572a.jsonl').read_bytes().splitlines()))
 assert len(log)==len(parts)==16 and tab['nodata']==-9999
 for q,r in zip(parts,log,strict=True):
  assert [q[a]for a in ('sheet','lo','hi')]==[r[a]for a in ('sheet','lo','hi')]
  assert r['status']==206 and all(tab[a]==r[a]for a in ('etag','origin','sheet','size','file_id'))
  assert r['content']==f"bytes {q['lo']}-{q['hi']}/{tab['size']}"and r['path']==f"{STAMP}_{q['lo']}_{q['hi']}.bin"
  f=file(base(572),r['path']);assert sha(f)==r['sha'] and f.stat().st_size==q['size']
  assert set(j for j,b in boundaries247(f.read_bytes(),q,tab))==set(q['ids'])
  for t in q['ids']:
   assert (STAMP,t)not in needed
   needed[STAMP,t]=(q,r)
  resources[r['path']]=r
 return tab,tables,needed,resources
def job():
 L=S.D.parent
 assert JOB.resolve()==JOB and JOB.parent==L and L.name=='路线原料库'
 tab,tables,needed,resources=material()
 stock,seen=existing();rows=index87('路线来源',156)
 assert not {r['来源编号']for r in rows}&{s[0]for s in items574}
 paths={Path(v).stem:k for k,v in files().items()if v.endswith('.gpx')}
 cfg=load(H/'供给查询570.json')
 def lookup(r):
  k=r['path']
  if k in seen:return S.locate(seen[k]['路径'])
  return file(base(572),k)
 items=[];fresh={};audit=[]
 for i,(k,f,xy,q,km,pos)in enumerate(read571()):
  sid,title,year,why,sport,stat,day=items574[i];doc=cfg[k];link=paths[k]
  page=file(target397(570),doc['file']);assert sha(page)==doc['sha']
  g=html.fromstring(page.read_text('utf8'))
  text=' '.join(' '.join(g.xpath('//body//text()[not(ancestor::script or ancestor::style or ancestor::svg or ancestor::footer or ancestor::nav)]')).split())
  assert all(v in text for v in [sport,stat,day])
  if i==2:
   assert 'Gemeinsam zum Ziel im Staffelformat'in text and 'Trailrunning Maria Alm'in g.xpath('//meta[@name="keywords"]/@content')[0]
   sport+=' / Gemeinsam zum Ziel im Staffelformat / 网页项目关键词 Trailrunning Maria Alm'
  evidence=dict(来源=doc['url'],页面摘要=doc['sha'],摘录=' / '.join([sport,stat,day]))
  vals,touched,used=interp107(pos,tables,needed,lookup)
  assert np.isfinite(vals).all()and used[STAMP]==load(H/'奥地利需求572.json')['who'][k]['tiles']
  refs=[]
  for name in sorted(touched):
   r=resources[name];assert sha(lookup(r))==r['sha']
   v=attachment107(r,seen)
   v['关联依据']+=' 同核全体原始轨迹点。'
   if '文件'in v:
    path='其他数据源/独立测绘/奥地利/BEV/ALS-DTM-1m/20250915/原件/'+name
    if path in fresh:
     assert fresh[path]==v['SHA256']
     v=dict(资源路径=path,关联依据=v['关联依据'])
    else:
     fresh[path]=v['SHA256'];v['文件']=lookup(r).relative_to(L).as_posix()
   refs.append(v)
  basis='同组官网原文 '+sport+'。'+('三人接力，按原件单条保存。'if i==2 else '')
  note='原链接文件名 '+Path(urlsplit(link).path).name+'。官网赛程 '+day+'，'+stat+'，未单列累计下降。页面与文件历史并存，未确认完赛线路。'+('Vertical 另载 1.080 m Anstieg。'if i==0 else 'hm 为官网标示高差，未明确等同累计爬升。')
  items.append(dict(来源类型='赛事原版',来源编号=sid,年份=year,年份依据=why,赛事或发布机构='Hochkönig Ultraks',组别或线路=title,国家或地区='奥地利',运动类型='越野跑',运动依据=basis,来源页=doc['url'],下载地址=link,文件=f.relative_to(L).as_posix(),SHA256=sha(f),已核对=True,证据=[evidence],补充证据=note,独立测绘=refs))
  audit.append(dict(id=sid,n=len(xy),stations=len(q),low=float(vals.min()),high=float(vals.max()),km=km,pieces=len(refs)))
 assert len(fresh)==16 and len(items)==3
 value=dict(items=items)
 b=(json.dumps(value,ensure_ascii=False,indent=1)+'\n').encode()
 digest=hashlib.sha256(b).hexdigest()
 if len(sys.argv)>1:
  assert sys.argv[1:]==[digest,'--prepare']and not JOB.exists()and not(L/'待导入/写入.lock').exists()
  with JOB.open('xb')as dst:dst.write(b)
  assert sha(JOB)==digest
 print(audit,flush=True);print(digest)
if __name__=='__main__':job()
~~~~~

## 后期/legal212.py

原文 SHA-256 1bc4c7093efb45b1d738b00c4e95bfbec0a27b38962bf235150d060a56887399

~~~~~python
"""Guadeloupe attribution, terms and example page prior to GPX acquisition."""
from geodirect200 import *
from search134 import browse134
import search134
from lxml import html
def survey212():
 rec=load(H/'供给查询199.json')['g68'];g=group170(199);a=g/rec['file'];assert sha(a)==rec['sha']
 urls={};links={urljoin(rec['url'],url)for url in html.fromstring(a.read_bytes()).xpath('//a/@href')}
 for k,u in [('mentions','https://www.guadeloupe-parcnational.fr/fr/mentions-legales'),('credits','https://www.randoguadeloupe.gp/information/6-Conception-&-credits')]:
  assert u in links;urls[k]=u
 search134.input125=later
 browse134(212,urls)
 itinerary=sorted(u for u in links if u.startswith('https://www.randoguadeloupe.gp/trek/'))
 if itinerary:browse134(213,{'example':itinerary[0]})
if __name__=='__main__':survey212()
~~~~~

## 后期/links350.py

原文 SHA-256 bedb50640c904c47dedc2cc94cd5d7624054562c270f08c5d83746513bff59eb

~~~~~python
"""Read-only staged CLI receipt verification for LINZ native byte ranges."""
from hkreceipt150 import *
from common87 import staged87,ROOT87
import sys
libroot=S.D.parent
kitroot=libroot/'工具/基础/1.0.1'
assert kitroot.resolve()==kitroot and (kitroot/'rkcore.py').is_file()
sys.path.insert(0,str(kitroot))
import rkcore
# Validate one previously agreed batch. Count SHA-distinct associations separately from new files.
JOBS={
 127:("terrain-20261226-271/job.json","2ac016fe8a52f2f7d5e861a6c7d8b9b454d483c49cb9d9b3298d6635706398d6",3,0),
 128:("terrain-20261226-153/job_3.json","63a6514b9675a50ac7d27d38f86f9668603544204e9186c8ef18d1ca6b98c778",3,-1),
 129:("terrain-20261227-320/job.json","58808da9a00e961cc4c5381bb9e2dafd353a07c84afeb9caa05d473858a7a87a",2,14),
 130:("terrain-20261227-329/job.json","3ceb58063bf521d0612966fce2bfecdbe191e76bcd6e9fa89f0117976c74f1e9",1,18)}
JOBS[132]=('terrain-20261227-usgs350.json','234cc15646eef9176035f8884b0bc629f47efe11408109b051ff112e2cb7d95b',3,38)
def verify(stage):
 assert stage==132
 assert __debug__ and rkcore.KIT==rkcore.SPEC=='1.0.1'
 m=S.D/'SHA256SUMS.txt'
 assert sha(m)==ROOT87
 files=rkcore.parse(m.read_bytes())
 for j,folder in enumerate(staged87(stage)):
  status=folder.parent/'状态.json';a=load(status)
  assert a['基线']==ROOT87 and a['前次']==rkcore.sha(rkcore.manifest(files)),j
  files.update(a['写入'])
 for k,h in a['写入'].items():
  path=folder/k
  assert path==path.resolve()and path.is_relative_to(folder)and sha(path)==h
 task,lock,number,ground=JOBS[stage];job=libroot/'待导入/采集任务'/task
 assert job.resolve()==job and sha(job)==lock
 tasks=load(job)['items'];assert len(tasks)==number
 src,vers,res,refs=state150(stage);report=[];used={};seen=set()
 for t in tasks:
  k=t['来源编号'];sid=src[k]['版本ID'];a0=vers[sid];path=a0['目标路径']
  assert a0['SHA256']==t['SHA256']==files[path]==sha(S.locate(path))
  assert path not in a['写入']and a0['来源类型']==t['来源类型'] and a0['国家或地区']==t['国家或地区']
  hits=[x for x in refs[sid]if x['路线摘要']==t['SHA256']]
  linked={x['资源路径']:x['资源摘要']for x in hits}
  for name,h in linked.items():
   assert files[name]==h==res[name]['SHA256']
   if name not in used:
    assert sha(S.locate(name))==h
    used[name]=h
  matched={h for name,h in linked.items()if res[name]['类别']=='独立测绘'}
  expected={x['SHA256']if '文件'in x else res[x['资源路径']]['SHA256']for x in t.get('独立测绘',[])}
  assert matched==expected and any(v['version']==sid and v['key']==k for v in read(H/'美国覆盖350.csv'))
  seen|=matched
  count=Counter(res[name]['类别']for name in linked)
  assert count['JAXA']and count['NASA']
  report.append(dict(key=k,sid=sid,raw=a0['SHA256'],jaxa=count['JAXA'],nasa=count['NASA'],survey=len(matched),survey_new=sum(n in a['写入']for n,h in linked.items()if h in matched)))
 if ground>=0:assert len(seen)==ground
 output=H/f'美国补充回查350_{stage}.json'
 doc=dict(stage=stage,verify=sha(H/'links350.py'),kit=sha(kitroot/'rkcore.py'),lock=lock,status=sha(status),base=ROOT87,rows=report,used=used,new=[n for n in used if n in a['写入']])
 if not output.exists():write(output.name,doc)
 assert load(output)==doc
 print(stage,number,len(seen),len(used),len(doc['new']),sha(output),flush=True)
if __name__=='__main__':
 for k in sys.argv[1:]:verify(int(k))
~~~~~

## 后期/low189.py

原文 SHA-256 19d1a5bc3bb339fc0229a8af8e35d31d36ace3940dfd13e8129c6bb777ca63f7

~~~~~python
"""Public walking or cycling organisations and terrain authority landing pages. No location queries."""
from public171 import web,group170,sys
portals={
 189:{'pdok':'https://www.pdok.nl/','ahn':'https://www.ahn.nl/','staat':'https://www.staatsbosbeheer.nl/','natuur':'https://www.natuurmonumenten.nl/','wandel':'https://www.wandel.nl/','park':'https://www.hogeveluwe.nl/','zee':'https://www.zeeland.com/','klomp':'https://klompenpaden.nl/','fr':'https://www.friesland.nl/','limburg':'https://www.visitgroningen.nl/','brabant':'https://www.visitbrabant.com/','route':'https://www.routesinbrabant.nl/','utr':'https://www.routesinutrecht.nl/','zhl':'https://www.zuidhollandslandschap.nl/','veluwe':'https://www.visitveluwe.nl/','drente':'https://www.drenthe.nl/','fietser':'https://www.fietsersbond.nl/'},
 190:{'cl':'https://www.visitluxembourg.com/','geo':'https://map.geoportail.lu/','opendata':'https://data.public.lu/','muller':'https://www.mullerthal-trail.lu/','visit':'https://www.visitmoselle.lu/','south':'https://www.visitminett.lu/','walk':'https://www.visit-eislek.lu/','bel':'https://www.visitwallonia.be/','wallon':'https://geoportail.wallonie.be/','flanders':'https://www.vlaanderen.be/','cap':'https://www.visitflanders.com/','ant':'https://www.visitantwerpen.be/','swiss':'https://schweizmobil.ch/','swisstopo':'https://www.swisstopo.admin.ch/','schweiz':'https://www.schweizer-wanderwege.ch/','schwarz':'https://www.myswitzerland.com/'}
}
if __name__=='__main__':
 web.input125=group170
 for num in sys.argv[1:]:
  n=int(num);web.browse134(n,portals[n])
~~~~~

## 后期/more46.py

原文 SHA-256 fe9c74ff2047104d320245fda41c90a17a8684e5512af528f0e4e9d9d2f2441a

~~~~~python
from organizer46 import *
def follow():
 top=load(H/'主办方线索46.json');out={}
 for k in ['org338449','org352987','org367755']:
  p=C/(k+'.html');u=top[k]
  doc=html.fromstring(p.read_bytes().decode('utf8',errors='replace'))
  links=sorted({urljoin(u,x.get('href')).split('#')[0] for x in doc.xpath('//a[@href]') if re.search('course|コース|マップ|ルート|about|大会概要',x.get('href')+x.text_content(),re.I)})
  for j,t in enumerate(links):
   if urlsplit(t).netloc==urlsplit(u).netloc and t!=u and urlsplit(t).scheme=='https' and not urlsplit(t).query and not re.search('[.]pdf|register|login|entry',t,re.I):out[k+'x'+str(j)]=t
 extra=choices()
 seen={urlsplit(v).netloc for v in top.values()}
 for u,vs in extra.items():
  if len(out)>=19:break
  h=urlsplit(u).netloc
  if h not in seen and vs[0]['国家'] in ['JP','US'] and re.fullmatch('[a-z0-9.-]+[.](com|jp|org|net)',h):
   out['other'+vs[0]['赛道ID']]=u;seen.add(h)
 assert len(out)<=20;write('主办方补充46.json',out)
 groups=defaultdict(dict)
 for k,u in out.items():groups[urlsplit(u).netloc][u]=k+'.html'
 with ThreadPoolExecutor(3) as tp:list(tp.map(lambda a:download(C,a),groups.values()))
def report():
 for k,u in load(H/'主办方补充46.json').items():
  f=file(C,k+'.html')
  if not f.is_file():continue
  doc=html.fromstring(f.read_bytes().decode('utf8',errors='replace'))
  urls=[(urljoin(u,x.get('href')),' '.join(x.text_content().split())[:28]) for x in doc.xpath('//a[@href]') if 'gpx' in (x.get('href')+x.text_content()).lower()]
  if urls:print(k,urlsplit(u).netloc,len(urls),[v for _,v in urls][:6],flush=True)
if __name__=='__main__':
 if 'fetch' in sys.argv:follow()
 report()
~~~~~

## 后期/more61.py

原文 SHA-256 8cb81660d3da34ac5503c5e9b6c725dd0dd3c36899f768cc8628bbf6b3e3be39

~~~~~python
from directory60 import *
def pages(start,stop):
 g=folder(65)
 for h in range(6):
  d={k:v for k,v in find_pages(g).items() if not file(g,v).exists() and start<=int(k.split('/')[-1])<=stop}
  if not d:break
  download(g,dict(list(d.items())[:7]),delay=2.3)
  if not any(file(g,v).exists() for v in d.values()):break
 a=list60(g)
 print('all',len(a),len({r['municipality'] for r in a.values()}),len(list(g.glob('index*.html'))),flush=True)
 write('西班牙目录候选61-'+str(stop)+'.json',dict(inputs=a,docs={p.name:sha(p) for p in g.glob('index*.html')}))
if __name__=='__main__':pages(int(sys.argv[1]),int(sys.argv[2]))
~~~~~

## 后期/more195.py

原文 SHA-256 1f7b719e209baf1efd10c52361e8fb0ac3bddcac7af6bb2ab812496884208ad2

~~~~~python
"""Read-only search for downloadable government GPX; respect published origin and transporter rights."""
from public194 import *
from fetch40 import download
from urllib.parse import urlencode
def expand195():
 docs={};g=group170(195)
 args=[dict(format='gpx',page_size=100),dict(q='randonnée',page=2,page_size=100),dict(format='kml',q='sentier',page_size=50),dict(q='itinéraires cyclables',page_size=65)]
 urls={'<source-url> i,q in enumerate(args)}
 download(g,urls,5.)
 for u,name in urls.items():
  f=g/name
  if f.exists():
   x=load(f);print(name,x['total'],len(x['data']),flush=True)
   docs[name]=dict(sha=sha(f),url=u,n=x['total'])
 write('公开补充195.json',docs)
if __name__=='__main__':expand195()
~~~~~

## 后期/open159.py

原文 SHA-256 14731ea3f2363858e303a3ae3d6c0caab475f382e6dd3e3da1b3d4c46e90ad75

~~~~~python
"""Read documented, first-party Opendatasoft and GIS catalogs from data.gouv.fr landing pages."""
from csdi146 import *
from urllib.parse import urlencode
def discover159():
 g=input146(159);base='<source-url>
 queries=[dict(q='randonnée',page_size=100),dict(q='randonnées',page_size=100),dict(q='rando',page_size=100),dict(q='sentiers',page_size=100),dict(q='circuits',page_size=100)]
 pairs={base+urlencode(q):'query'+str(i)+'.json' for i,q in enumerate(queries)}
 download(g,pairs,delay=5)
 data={}
 for u,s in pairs.items():
  a=file(g,s)
  if not a.is_file():continue
  doc=load(a);data[s]=dict(url=u,sha=sha(a));print(s,doc['total'],len(doc['data']),flush=True)
 write('法国扩展目录159.json',data)
def loc160(i):
 path=file(input146(155),'fr2.json')
 assert sha(path)==load(H/'公用目录155.json')['fr2.json']['sha']
 v=load(path)['data'][i]
 assert v['license']=='lov2'
 n={2:160,3:161,4:162,7:163,8:164}[i];g=input146(n)
 if i==2:
  endpoint=next(t['url'] for t in v['resources']if t['format']=='arcgis geoservices rest api')
  assert endpoint=='https://services-eu1.arcgis.com/Nt9PzCzX9tz2k5Lq/arcgis/rest/services/Itineraires_Rando_PDESI_CD76_20210510/FeatureServer/0'
  pairs={endpoint+'?f=json':'info.json'}
 else:
  url=next(t['url']for t in v['resources']if t['format']=='csv')
  assert re.fullmatch(r'<source-url>
  endpoint=url.split('/exports/')[0]
  pairs={endpoint:'info.json',endpoint+'/records?limit=2':'record.json'}
 download(g,pairs,delay=4.)
 q={}
 for u,s in pairs.items():
  f=file(g,s)
  if not f.exists():continue
  x=load(f);q[s]=dict(url=u,sha=sha(f))
  if s=='info.json':
   print(n,x.get('geometryType',x.get('has_records')),x.get('metas',{}).get('default',{}).get('records_count'),[a['name']for a in x.get('fields',[])][:12],flush=True)
  if s=='record.json':print(n,x.get('total_count'),len(str(x.get('results',[]))),flush=True)
 write(f'政府数据分发{n}.json',dict(catalog=sha(path),id=v['id'],license=v['license'],agency=v['organization']['name'],title=v['title'],endpoint=endpoint,actual=q))
if __name__=='__main__':
 with ThreadPoolExecutor(3)as pool:list(pool.map(lambda i:loc160(i)if i else discover159(),[0,3,4,7,8,2]))
~~~~~

## 后期/open193.py

原文 SHA-256 d9515ede0cae0cca69c9ff3c4b8f911abe16ec28b1506b5f3d627fc1126d357d

~~~~~python
"""Query public read-only catalogue names and licences at data.public.lu using its documented interface."""
from index170 import group170
from fetch40 import download,load,H,sha,write
from lxml import html
from urllib.parse import urlencode
def discover193():
 g=group170(193);r=load(H/'供给查询191.json')['opendata0'];f=group170(191)/r['file'];assert sha(f)==r['sha']
 api,=html.fromstring(f.read_bytes()).xpath('//meta[@name="api-specs"]/@content')
 assert api=='https://data.public.lu/api/1/swagger.json'
 download(g,{api:'service.json'},3)
 if not (g/'service.json').exists():return
 svc=load(g/'service.json')
 assert '/datasets/'in svc['paths']and 'get'in svc['paths']['/datasets/']
 vals=['lidar','gpx','randonnée','sentiers','modèle numérique de terrain','walking','autopédestres']
 cat={api.removesuffix('swagger.json')+'datasets/?'+urlencode(dict(q=k,page_size=30)):'liste'+str(i)+'.json'for i,k in enumerate(vals)}
 download(g,cat,3.)
 docs={};seen={}
 for url,name in cat.items():
  z=g/name
  if z.exists():
   x=load(z)
   docs[name]=dict(sha=sha(z),url=url,n=x['total'])
   for row in x['data']:
    seen[row['id']]=dict(slug=row['slug'],title=row['title'],licence=row.get('license'),publisher=(row.get('organization')or{}).get('name'),n=len(row['resources']),formats=sorted({r['format']or'unknown'for r in row['resources']}))
 print(len(seen),[(k,z['n'])for k,z in docs.items()])
 write('开放数据核查193.json',dict(docs=docs,items=seen))
if __name__=='__main__':discover193()
~~~~~

## 后期/oregon330.py

原文 SHA-256 c3aec560648112448ebab15da24585374f7bf2e82ac36451028fe33c87ceb82f

~~~~~python
"""Keep only the publisher's unchanged official public Daybreak 8K GPX."""
from published327 import *
import time,requests,urllib.robotparser as rp
from urllib.parse import unquote
from lxml import etree
from common87 import index87,write
def run():
 r,h=page(328,'or')
 assert r['sha']=='b018648d5ba2658093de19b4bb78ff6f6b4daf7a988d2dc54c907e71be171b30'
 line=' '.join(h.text_content().split());assert "850' of gain and 850' of loss"in line and "July 25, 2027"in line
 url,=[urljoin(r['url'],s)for s in h.xpath('//a/@href')if s.endswith('.gpx')]
 name='WTF-8K-w-elev-data.gpx';assert url=='https://www.daybreakracing.com/s/'+name
 assert not any('wtf-8k'in str(v).lower()for v in index87('路线来源',125))
 folder=root318(330);assert not folder.exists();trace=[]
 s=requests.Session();s.auth=lambda x:x
 for _ in range(3):
  o=urlsplit(url);host=o.netloc
  if o.scheme!='https'or o.query or o.fragment or host not in ['www.daybreakracing.com','static1.squarespace.com','static.squarespace.com','images.squarespace-cdn.com'] or not unquote(o.path).endswith('/'+name):
   print('unverified redirect',host,unquote(o.path).split('/')[-1][:70]);break
  with s.get('https://'+host+'/robots.txt',timeout=(9,20),allow_redirects=False)as x:
   if x.status_code not in (200,404):print('rules',x.status_code);break
   bot=rp.RobotFileParser();bot.parse(x.text.splitlines()if x.status_code==200 and '<html'not in x.text.lower()else [])
   if not bot.can_fetch('*',url):print('robots');break
  time.sleep(max(4,bot.crawl_delay('*')or 0))
  with s.get(url,stream=True,timeout=(10,35),allow_redirects=False)as z:
   trace.append([url,z.status_code]);print(host,z.status_code,flush=True)
   if z.status_code in (301,302,303,307,308):url=urljoin(url,z.headers['Location']);continue
   if z.status_code!=200:break
   b=z.raw.read(12000001,decode_content=True)
   assert len(b)<=12000000 and b'<gpx'in b[:2000]and b'<!DOCTYPE'not in b.upper()and b'<!ENTITY'not in b.upper()
   root=etree.fromstring(b,parser=etree.XMLParser(no_network=True,resolve_entities=False))
   pts=root.findall('.//{*}trkpt');assert len(pts)>100
   folder.mkdir();target=folder/name
   with target.open('xb')as w:w.write(b)
   print(len(b),len(pts),len(root.findall('.//{*}trkseg')),[a.text[:80]for a in root.findall('.//{*}trk/{*}name')if a.text][:3])
   write('俄勒冈原件330.json',dict(src=r['url'],hash=r['sha'],file=name,sha=web.sha(target),steps=trace))
   return
if __name__=='__main__':run()
~~~~~

## 后期/organizer46.py

原文 SHA-256 86e07ea73f9d43cf116ba16dbd8782d1b07db26435dbcf4d1f2fb2e1617eabf0

~~~~~python
from catalog40 import *
from collections import defaultdict
def choices():
 v=read(R/'扩样-01/赛历线索.csv');a=defaultdict(list)
 for r in v:
  u=r['赛事网站']
  if r['国家'] not in ('US','JP') or not re.fullmatch('https://[a-zA-Z0-9.-]+/[a-zA-Z0-9_./-]*',u+'/'):continue
  if re.search('register|signup|facebook|entry|youtube|tracedetrail|instagram|utmb[.]world',u):continue
  a[u].append(r)
 return a
def go():
 known=choices()
 select=['www.mammothtrailfest.com','www.massifrunning.com','santaclaritatrailrace.com','trter.com','leavenworthtrailfestival.com','onagawa-100trails-running.com','go-trail.net','npo-sup.org','www.otari-shionomichi-trail.com','www.centralalps-kmpn.com','www.deepjapanultra.com','s-mountain.com','www.lamontee.net','silverstatestriders.com','www.aravaiparunning.com','www.rednewtracing.com']
 q={}
 for h in select:
  a=[u for u in known if urlsplit(u).netloc==h]
  if not a:continue
  u=a[0];q['org'+known[u][0]['赛道ID']]=u
 write('主办方线索46.json',q)
 assert len(q)<=20
 with ThreadPoolExecutor(3) as tp:list(tp.map(page40,q.items()))
def scan():
 for k,u in load(H/'主办方线索46.json').items():
  if not file(C,k+'.html').is_file():continue
  doc=html.fromstring(file(C,k+'.html').read_bytes().decode('utf8',errors='replace'))
  links=[(urljoin(u,t.get('href')),' '.join(t.text_content().split())[:48]) for t in doc.xpath('//a[@href]')]
  gpx=[(a,b) for a,b in links if '.gpx' in a.lower() or 'gpx' in b.lower()]
  nexts=[a for a,b in links if re.search('course|map|コース|マップ|ルート',a+b,re.I) and urlsplit(a).netloc==urlsplit(u).netloc]
  print(k,urlsplit(u).netloc,len(gpx),[b for a,b in gpx][:4],len(set(nexts)),flush=True)
if __name__=='__main__':
 if 'go' in sys.argv:go()
 scan()
~~~~~

## 后期/otari46.py

原文 SHA-256 d3cd86225f244c102983539ce53a2cae9a318ab85f6e83ae350ecc7381ae9db7

~~~~~python
from catalog40 import *
from urllib.parse import parse_qs
import fetch40
fn=lambda k:'小谷塩の道トレイル2026_'+k.lower()+'_.gpx'
def namejp(d,n):
 assert d==g and n in [fn(k) for k in links] and (d/n).resolve().parent==d
 return d/n
from lxml import etree as xml
import shutil
g=folder(58)
p=file(C,'org360314.html');u=load(H/'主办方线索46.json')['org360314']
assert u.startswith('https://www.otari-shionomichi-trail.com')
doc=html.fromstring(p.read_text('utf8'))
body=' '.join(' '.join(doc.xpath('//body//text()[not(ancestor::script) and not(ancestor::style)]')).split())
links={' '.join(a.text_content().split()).replace(' GPX',''):a.get('href') for a in doc.xpath('//a[@href]') if 'GPX' in a.text_content()}
assert set(links)=={'80K','40K','7K'} and len(set(links.values()))==3
for k,v in links.items():
 assert re.fullmatch('<source-url> and parse_qs(urlsplit(v).query)=={'dn':[fn(k)]}
if __name__=='__main__':
 if 'get' in sys.argv:
  fetch40.file=namejp
  download(g,{v:fn(k) for k,v in links.items()})
  dest=file(g,'source.html')
  if not dest.exists():shutil.copyfile(p,dest)
  assert sha(dest)==sha(p)
 for k,v in links.items():
  f=namejp(g,fn(k))
  if not f.is_file():continue
  q=xml.parse(str(f),xml.XMLParser(no_network=True,resolve_entities=False))
  print(k,len(q.findall('.//{*}trkseg')),len(q.findall('.//{*}trkpt')),q.findtext('.//{*}trk/{*}name','')[:50],{x.tag.split('}')[-1] for x in q.iter() if isinstance(x.tag,str)})
~~~~~

## 后期/outdoors57.py

原文 SHA-256 21738b05e34bfff5318a5119126ed34f676c073ceeaf94c5a02182bedd7fb04c

~~~~~python
from west54 import *
regions={'hikingup':'https://www.hikingupward.com/','midat':'https://www.midatlantichikes.com/','hikingproj':'https://www.hikingproject.com/','oregon':'https://www.oregonhikers.org/field_guide/Main_Page','postholer':'https://www.postholer.com/','runthe':'https://www.runtrails.org/','florida':'https://floridahikes.com/','adkhike':'https://www.cnyhiking.com/','nhtrail':'https://www.newenglandtrail.org/','hikeaz':'https://www.aztrail.org/','twin':'https://www.twincitiesoutdoors.com/','bajr':'https://www.bawue-wandern.de/','washington':'https://www.wta.org/go-outside','peak':'https://www.14ers.com/','raceva':'https://www.vhtrc.org/','sierra':'https://www.sierranevadaalliance.org/','sportde':'https://www.schwarzwaldverein.de/','utah':'https://www.utah.com/things-to-do/hiking/','adirondack':'https://adk.org/','earth':'https://www.nps.gov/subjects/trails/index.htm'}
if __name__=='__main__':
 if 'get' in sys.argv:
  with ThreadPoolExecutor(3) as p:list(p.map(page40,regions.items()))
 find(regions)
~~~~~

## 后期/park44.py

原文 SHA-256 fc4052d2774f9ad55db52c5fba28669e01004242dea308785f1b1a8d57f6b9af

~~~~~python
from directory44 import *
def entries():
 sources=[x['properties'] for x in load(C/'portals.json')['features']]
 for i in [1,2,4,7,8,10,12,15,16,19,23,24,25,31,35,37,42,47,48,52,53,54,55,57,58,60,61,62,63,64,65,66,67,69,70,75,77,80]:
  u=sources[i]['website'].replace('http://','https://').rstrip('/')+'/'
  assert re.fullmatch('https://[a-z0-9.-]+[.](fr|org|eu|com|net)/',u)
  yield 'geo'+str(i),u
if __name__=='__main__':
 with ThreadPoolExecutor(3) as pool:
  tasks=[(k,u) for k,u in entries() if int(k[3:]) in list(map(int,sys.argv[1:]))]
  print('count',len(tasks))
  list(pool.map(page40,tasks))
~~~~~

## 后期/partial185.py

原文 SHA-256 3e48609cdbeaf5adaa342c89f15c1fe4a2d89be4a28bbd3c1a15791da8564d98

~~~~~python
"""Reuse existing survey40 validation and switch the catalog source only at its published continuation."""
from fetch40 import *
from bike179 import group170,docs179,PROVIDERS
from windows68 import exclusion68
def folder(n):
 assert n in PROVIDERS
 return group170(n)
from lxml import etree as xml
import cev37 as geo
def build(n):
 assert n in (185,186) and '--get'not in sys.argv
 g=folder(n);a=load(H/f'候选{n}.json')
 docs=T/a['folder'];assert docs.resolve().parent==T
 assert a['script']==sha(H/'bike179.py')
 proper,_,_,sp=docs179(n)
 assert proper['doc']==a['doc']and proper['sports']==a['sports']and a['practice']==sp
 def table(k):
  f=file(group170(170)if k=='index'and n==186 else docs,k+'.json');assert sha(f)==a['doc'][k+'.json']['sha']
  return {x['id']:x for x in load(f)['results']}
 catalog=table('index');sports=table('practice')
 seen={v['SHA256'] for v in lib.lib.lastindex('路线分类')};existing={v['来源编号'] for v in lib.lib.lastindex('路线来源')}
 rows=[];bad=[]
 for r in a['routes']:
  k=r['key'];f=file(g,r['link'].split('/')[-1]);z=catalog[r['id']]
  assert z['gpx']==r['link'] and z['practice']==r['sport'] and z['name']['fr'].strip()==r['title']
  if not f.is_file() or k in existing or sha(f) in seen:bad.append([k,'missing/duplicate']);continue
  assert b'<!DOCTYPE'not in f.read_bytes().upper()
  tree=xml.parse(str(f),xml.XMLParser(no_network=True,resolve_entities=False))
  title=tree.findtext('.//{*}trk/{*}name','').removeprefix('[Trek] ').removeprefix('[Itinéraire] ').strip()
  if not title or title not in {s.strip() for s in z['name'].values() if s} or {t.tag.split('}')[-1] for t in tree.iter() if isinstance(t.tag,str)}-{'gpx','name','trk','trkpt','wpt','trkseg','desc','ele'}:bad.append([k,'title/tags']);continue
  try:
   tags,pts,km,xy=lib.lib.gridset(f,lib.lib.U);p,m=lib.points(f)
   assert not exclusion68(p).any()and km>=2 and abs(km*1000/r['length']-1)<=.03 and abs(m-km)<1e-6 and len(pts)==len(p)
  except (AssertionError,ValueError):bad.append([k,'geometry']);continue
  seen.add(sha(f));rows.append(dict(r,hash=sha(f),km=km,samples=len(p),grids=sorted(tags)))
 def address(k):
  i,j=map(int,k.split('_'));b=[q*512/10800 for q in (i,j,i+1,j+1)]
  assert -5<b[0]<9 and 42<b[1]<51.3
  return '<source-url> for s in b),WIDTH=512,HEIGHT=512,FORMAT='image/x-bil;bits=32'))
 def validate(b):
  assert len(b)==512*512*4
  z=np.frombuffer(b,'<f4')
  ok=np.isfinite(z)&(z>-500)&(z<5000)
  if not ok.all():
   print('invalid off-route cells',int((~ok).sum()),np.unique(z[~ok])[:4],flush=True)
   assert np.all(~np.isfinite(z[~ok])|(z[~ok]<=-9999))
  assert ok.any() and z[ok].min()<z[ok].max()
 geo.validate=validate
 geo.url=address;geo.folder=g
 tags=sorted({t for r in rows for t in r['grids']})
 geo.missing=[k for k in tags if address(k) not in geo.existing and not geo.grid(k).is_file()]
 print('routes',len(rows),bad,'tiles',len(tags),'need',len(geo.missing),flush=True)
 assert 0<len(rows)<=20
 locked=dict(inputs=rows,excluded=bad,source=a['source'],folder=g.name,tiles=tags)
 if not (H/f'采集核对{n}.json').exists():write(f'采集核对{n}.json',locked)
 assert load(H/f'采集核对{n}.json')==locked
 if '--get' in sys.argv:geo.download()
 if '--job' not in sys.argv:return
 def ev(k,s):
  meta=a['doc'][k+'.json'];return dict(来源=meta['url'],页面摘要=meta['sha'],摘录=json.dumps(s,ensure_ascii=False,separators=(',',':')))
 items=[]
 cover=[]
 for r in rows:
  refs=[]
  masks,points,km,xy=lib.lib.gridset(file(g,r['link'].split('/')[-1]),lib.lib.U)
  valid=np.ones(len(points),bool)
  blocked={'55_944','56_944','64_930'}&set(r['grids'])
  assert blocked=={'51329':{'55_944','56_944'},'52078':{'64_930'},'50248':{'64_930'}}.get(r['key'],set())
  for t in r['grids']:
   if t in blocked:
    assert t in geo.missing
    for idx,iy,ix in masks[t]:valid[idx]=False
    continue
   u=address(t);why='法国 IGN Géoplateforme 高程 WMS，RGE ALTI 区域，格网 '+t+'。CRS:84，512×512，步长 1/10800 度，像元中心，Float32 小端 BIL 原响应，首行北。按约 10 米原线核对四邻，批次为采集标识。'
   if blocked:why+='此路线其他格有待补部分，关联本格不等于全程覆盖。'
   if u in geo.existing:
    v=geo.existing[u];f=lib.lib.locate(v['路径']);assert sha(f)==v['SHA256'];refs.append(dict(资源路径=v['路径'],关联依据=why))
   else:
    f=geo.grid(t);assert f.resolve().parent==g and f.is_file(),t
    refs.append(dict(文件=f.name,SHA256=sha(f),来源=u,发布机构='IGN',产品='RGE-ALTI',地区='法国',批次='20261226-'+str(n),关联依据=why))
   geo.validate(f.read_bytes())
   arr=np.frombuffer(f.read_bytes(),'<f4').reshape(512,512)
   for idx,iy,ix in masks[t]:
    b=arr[iy,ix]
    valid[idx]&=np.isfinite(b)&(b>-500)&(b<5000)
  cover.append(dict(key=r['key'],samples=len(valid),valid=int(valid.sum()),gaps=int((~valid).sum())))
  if not valid.all():print('reference gaps',r['key'],int((~valid).sum()),flush=True)
  v=catalog[r['id']];s=sports[r['sport']]
  items.append(dict(来源类型='公共步道',来源编号=r['key'],赛事或发布机构=a['agency'],组别或线路=r['title'],国家或地区='法国',运动类型=a['sports'][str(r['sport'])],运动依据='发布机构 Geotrek practice='+str(r['sport'])+' / '+s['name']['fr'],年份=None,年份依据='公共步道无赛事届次',来源页=a['doc']['index.json']['url'],下载地址=r['link'],文件=r['link'].split('/')[-1],SHA256=r['hash'],已核对=True,证据=[ev('index',v),ev('practice',s)],补充证据='Geotrek '+r['key']+' 目录长度 '+str(r['length'])+' 米。'+('经校验未采用的 IGN 格网为 '+', '.join(sorted(blocked))+'，整线测绘未齐。'if blocked else''),独立测绘=refs))
 assert {v['key']for v in cover if v['gaps']}==({ '51329','52078'}if n==185 else {'50248'})
 save(f'逐点覆盖{n}.csv',cover)
 f=g/'job.json'
 if not f.exists():
  with f.open('x',encoding='utf8') as stream:json.dump(dict(items=items),stream,ensure_ascii=False,indent=1)
 assert load(f)==dict(items=items)
 print('verified',sha(f),len(items),sum(len(z['独立测绘']) for z in items))
if __name__=='__main__':build(int(sys.argv[1]))
~~~~~

## 后期/paths60.py

原文 SHA-256 0f86e9d6b829ea6fe077f1769d41b567c7f1fdd10dd55b62d65a2e4914cc5534

~~~~~python
from west54 import *
def candidates():
 d={'midat2':'https://midatlantichikes.com/','hikingup2':'https://hikingupward.com/','hikingguy':'https://hikingguy.com/','tahoetrail':'https://www.tahoerimtrail.org/','fktroute':'https://fastestknowntime.com/routes','adknct':'https://www.cnyhiking.com/NorthCountryTrail.htm','adklink':'https://www.cnyhiking.com/LinkTrail.htm','arizonatrail':'https://aztrail.org/explore/passages/','northcountry':'https://northcountrytrail.org/the-trail/trail-map-and-downloads/','wisconsin':'https://www.iceagetrail.org/','newengland':'https://newenglandtrail.org/','michigan':'https://www.michigantrailmaps.com/','eastcoast':'https://www.greenway.org/','pdtrails':'https://www.parcsdesalut.cat/','senderosfam':'https://www.senderosfam.es/','femecv':'https://senders.femecv.com/','cat':'https://entrepobles.cat/','diputacio':'https://parcs.diba.cat/web/itineraris','federacion':'https://www.feec.cat/activitats/creuament-de-catalunya-senders/','andalucia':'https://www.juntadeandalucia.es/medioambiente/portal/web/ventanadelvisitante/'}
 return d
if __name__=='__main__':
 d=candidates()
 if 'get' in sys.argv:
  with ThreadPoolExecutor(3) as p:list(p.map(page40,d.items()))
 find(d)
~~~~~

## 后期/pbj159.py

原文 SHA-256 5c2762ab8a0bf5983ac30c486cc49d149b365aad97534b40becbddc322cea3db

~~~~~python
"""VHTRC one-loop race, unknown edition. Keep historical 2015 out of the recent sample count."""
from public125 import *
from lxml import etree
import usgs40 as us
def audit159(get=False):
 g=input125(128);us.g=g
 index=load(H/'美国赛事128.json')['items'];archive=load(H/'美国届次132.json')
 known=lib.lib.known();seen={k['来源编号']for k in lib.lib.lastindex('路线来源')}
 used={k['SHA256']for k in lib.lib.lastindex('路线分类')}
 if (g/'job.json').exists():
  assert load(H/'采集核对128.json')['hash']==sha(g/'job.json');return
 assert 'VHTRC-PBJ-25K'not in seen
 need=[];fids=[];checked=[]
 for r in index:
  fp=file(g,r['name']);s=file(g,r['source']);assert sha(fp)==r['raw']and sha(s)==r['sha']
  root=etree.parse(str(fp),etree.XMLParser(no_network=True,resolve_entities=False));title=root.findtext('.//{*}trk/{*}name')
  assert title==r['title']and r['raw']not in used
  ng=lib.lib.gridset(fp,lib.lib.U);assert sorted(ng[0])==r['tiles']
  pg=html.fromstring(s.read_bytes().decode('utf8'));doc=' '.join(pg.xpath('//main')[0].text_content().split())
  assert r['url']in pg.xpath('//main//a/@href') and 'GPX file'in doc
  a=[k for k in archive if k['url'].startswith(r['page']+'/')]
  assert a and all(sha(file(input125(132),x['file']))==x['sha']for x in a)
  checked.append((r,fp,doc,ng,a))
  for k in r['tiles']:
   if (us.prod,k)not in known:need.append(k)
 print('3DEP need',sorted(set(need)),flush=True)
 if get and any(not us.tile(x).exists()for x in need):
  sess=requests.Session();sess.auth=lambda x:x
  ans=sess.get('https://elevation.nationalmap.gov/robots.txt',allow_redirects=False,timeout=(15,30))
  assert ans.status_code in (200,404),ans.status_code
  bot=rp.RobotFileParser();bot.parse(ans.text.splitlines()if ans.status_code==200 and '<html'not in ans.text.lower()else [])
  assert all(bot.can_fetch('*',us.addr(x))for x in need)
  for k in sorted(set(need)):
   if us.tile(k).exists():continue
   time.sleep(max(3.2,bot.crawl_delay('*')or 0))
   with sess.get(us.addr(k),timeout=(12,45),stream=True,allow_redirects=False)as z:
    if z.status_code in (401,403,429):print('stopped',z.status_code);break
    if z.status_code!=200:print(k,z.status_code);continue
    b=z.raw.read(3000001,decode_content=True);assert len(b)<3000001
   us.grid.parse(us.prod,k,b)
   with us.tile(k).open('xb')as w:w.write(b)
 items=[];audit=[];missing=[];refstatus=[]
 for r,fp,doc,ng,a in checked:
  refs=[];masks,t,km,xy=ng
  for k,parts in masks.items():
   why=f'USGS 3DEP {k}，EPSG:4326，512×512，原路线约10米采样四邻覆盖。'
   if (us.prod,k)in known:
    old=known[us.prod,k];src=us.grid.locate(old['路径']);assert sha(src)==old['SHA256']
    refs.append(dict(资源路径=old['路径'],关联依据=why))
   else:
    src=us.tile(k)
    if not src.is_file():missing.append(k);continue
    refs.append(dict(文件=src.name,SHA256=sha(src),来源=us.addr(k),发布机构='USGS',产品=us.prod,地区='美国',批次='20261226-128',关联依据=why))
   z=us.grid.parse(us.prod,k,src.read_bytes());assert all(np.isfinite(z[y,x]).all() for _,y,x in parts)
  refstatus.append(dict(route=r['title'],grids=len(masks),covered=len(refs),timing=r['dates']))
  if r['title']=='VHTRC Boyers Furnace':
   assert r['dates']==['2015-12-26']and len(a)==1;continue
  assert r['title']=='VHTRC PB&J 25 km' and len(a)==2 and r['dates']==['2024-10-19']
  yr=[html.fromstring(file(input125(132),k['file']).read_bytes().decode('utf8')).xpath('//main')[0].text_content()for k in a]
  assert 'October 26, 2024'in yr[0]and 'October 24, 2026'in yr[1]
  phrase='There is a 25 km distance (one loop) option in addition to the traditional 50 km (two loop) option.'
  assert phrase in doc and 'Total ascent/descent 2,500 feet'in doc and 25<km<26
  key='VHTRC-PBJ-25K'
  evidence=[dict(来源=r['page'],页面摘要=r['sha'],摘录=phrase)]+[dict(来源=s['url'],页面摘要=s['sha'],摘录=x)for s,x in zip(a,['October 26, 2024','October 24, 2026'])]
  items.append(dict(来源类型='赛事原版',来源编号=key,赛事或发布机构='Virginia Happy Trails Running Club',组别或线路='PB&J 25 km',国家或地区='美国',运动类型='越野跑',运动依据='主办方 PB&J 50K + 25K。Prince William Forest Park 林地小径，25 km 为单圈。原件 trk 名为 VHTRC PB&J 25 km。',年份=None,年份依据='官网常设下载。原件记录时间 2024-10-19，与 2024-10-26 和 2026-10-24 两届比赛日均不一致，故不推定年份。',来源页=r['page'],下载地址=r['url'],文件=fp.name,SHA256=r['raw'],已核对=True,证据=evidence,补充证据='文件名含 20k，文件内署名和主办方项目均为 25 km，按内部标识。合并页面 Total ascent/descent 2,500 feet 未指明组别，不归给 25 km，也不拆分或除二。',独立测绘=refs))
  audit.append(dict(key=key,link=r['url'],title=r['title'],hash=r['raw'],km=km,samples=len(t),grids=sorted(masks)))
 write('美国图幅128.json',dict(missing=missing,inventory=refstatus))
 print('coverage',refstatus,missing,flush=True)
 if not get and '--record-stock'not in sys.argv:return
 gaps=sorted(set(audit[0]['grids'])&set(missing))
 if gaps:
  assert '--record-stock'in sys.argv and gaps==['-1634_813','-1634_814']and len(items[0]['独立测绘'])==3
  items[0]['补充证据']+=' 独立测绘库存覆盖 3/5 网格，公开服务访问规则页返回 403，以下格网待补，不计完整监督。'+', '.join(gaps)
 assert len(items)==1
 task=file(g,'job.json')
 with task.open('x',encoding='utf8')as w:json.dump(dict(items=items),w,ensure_ascii=False,indent=1)
 assert load(task)==dict(items=items)
 write('采集核对128.json',dict(hash=sha(task),pending=gaps,inputs=audit,source='美国',excluded=['2015 BF outside'],folder=g.name))
 print('verified',sha(task))
if __name__=='__main__':audit159('--get'in sys.argv)
~~~~~

## 后期/portals40.py

原文 SHA-256 2653dab5b4e6935c60c0f558ba98cad0fc1e8ce38629a838dfeabfbf238bd278

~~~~~python
from fetch40 import *
from concurrent.futures import ThreadPoolExecutor
sites={'LFR':('rando.parc-livradois-forez.org','geotrek-agg.parc-livradois-forez.org','Livradois-Forez RANDO','利夫拉杜瓦'), 'VAN':('rando.vanoise.com','adminrando.vanoise.com','Explore la Vanoise','瓦努瓦斯')}
def urls(tag):
 home,host,_,_=sites[tag]
 base='https://'+host+'/api/v2'
 p=file(H/'sources',home.replace('.','-')+'.html')
 assert base in p.read_text('utf8')
 return {base+'/trek_practice/?format=json':'practice.json',base+'/trek/?format=json&page_size=2000&fields=id,name,practice,departure_geom,length_2d,gpx,updated_at':'index.json'}
def portal(tag):
 g=folder({'LFR':29,'VAN':30}[tag])
 entries=urls(tag);download(g,entries)
 for n in entries.values():
  f=file(g,n)
  if f.is_file():
   a=load(f);print(tag,n,len(a['results']),a.get('count'),a['results'][:1],flush=True)
   if n=='practice.json':print([(x['id'],x['name']['fr']) for x in a['results']])
if __name__=='__main__':
 with ThreadPoolExecutor(2) as t:list(t.map(portal,sys.argv[1:]))
~~~~~

## 后期/portals129.py

原文 SHA-256 1e70ffe907ac67a4e65a43c35a617e3f0dad53cdda0652f46cdd1014d1a86225

~~~~~python
"""Find lowland public walking trails using the provider's public Geotrek directory."""
from public125 import *
from urllib.parse import urlsplit
import hashlib,shutil
SOURCE85='https://utilisateurs.geotrek.fr/clients_map.geojson'
def lookup129():
 folder98=input125(129)
 folder98.mkdir(exist_ok=True)
 src=C/'portals.json';target=file(folder98,'portals.json')
 if not src.is_file():src=target
 assert sha(src)=='f34e81d02cd255566a3ff57a668886d14e526e361d45588f5a03eb8145faf42f'
 if not target.exists():
  with target.open('xb')as s:s.write(src.read_bytes())
 assert sha(target)==sha(src)
 records=load(target)['features']
 chosen=[37,42,48,49,53,54,67,70,71,15]
 def read_site(i):
  info=records[i]['properties'];url=info['website'].split()[0].rstrip('/')+'/'
  assert re.fullmatch(r'https://[a-z0-9.-]+[.](fr|com|org)/',url)
  host=urlsplit(url).hostname
  allowed={host,host.removeprefix('www.'),'www.'+host.removeprefix('www.')}
  sess=requests.Session();sess.auth=lambda x:x
  robots={};trail=[]
  try:
   for attempt in range(4):
    p=urlsplit(url);h=p.hostname
    assert p.scheme=='https'and h in allowed and not p.username and not p.port and not p.query
    if h not in robots:
     u=f'https://{h}/robots.txt'
     resp=sess.get(u,allow_redirects=False,timeout=(8,15))
     if resp.is_redirect:
      new=urlsplit(urljoin(u,resp.headers['Location']))
      if new.scheme=='https'and new.path=='/robots.txt'and new.hostname in allowed and new.hostname!=h:
       url='https://'+new.hostname+p.path;continue
     if resp.status_code not in [200,404]:print('robots unavailable',i,resp.status_code,flush=True);return
     bot=rp.RobotFileParser();bot.parse(resp.text.splitlines()if resp.ok and '<html'not in resp.text.lower()else [])
     robots[h]=bot
    if not robots[h].can_fetch('*',url):print('not allowed',i,flush=True);return
    time.sleep(max(2.,robots[h].crawl_delay('*')or 0.))
    with sess.get(url,allow_redirects=False,timeout=(8,25),stream=True)as resp:
     trail.append([url,resp.status_code])
     if resp.is_redirect:
      url=urljoin(url,resp.headers['Location']);continue
     if resp.status_code!=200:print(i,'page status',resp.status_code,flush=True);return
     b=resp.raw.read(5000001,decode_content=True)
     assert b'<html'in b.lower()and len(b)<=5000000
    f=file(folder98,'geo'+str(i)+'.html')
    if not f.exists():
     with f.open('xb')as w:w.write(b)
    s=f.read_text('utf8',errors='replace').replace(chr(92)+'/','/')
    hosts=sorted(set(re.findall(r'https://[a-z0-9.-]+/api/v2',s)))
    print(i,h,len(s),hosts,flush=True)
    return dict(source=i,name=info['name'],original=info['website'],actual=url,trail=trail,sha=sha(f),api=hosts)
   print('unresolved',i)
  except Exception as e:print('site',i,type(e).__name__,flush=True)
 with ThreadPoolExecutor(2)as pool:out=[v for v in pool.map(read_site,chosen)if v]
 write('公开步道入口129.json',dict(source=SOURCE85,sha=sha(target),checked=chosen,found=out))
if __name__=='__main__':lookup129()
~~~~~

## 后期/probe138.py

原文 SHA-256 329f7000705f9550ce7cf44dc225880b7c34df382b798cd3e7c25580bbc70cbd

~~~~~python
"""Select verified first-party links. Do not execute external scripts or follow unknown redirects."""
from public125 import *
def lookup138(n,source,k,filters):
 meta=load(H/f'供给查询{source}.json')[k]
 orig=meta['url'];a=file(input125(source),meta['file']);assert meta['sha']==sha(a)
 host=urlsplit(orig).hostname
 doc=html.fromstring(a.read_bytes().decode('utf8',errors='ignore'))
 links=list(dict.fromkeys(urljoin(orig,x).split('#')[0]for x in doc.xpath('//a/@href')))
 chosen=[u for u in links if urlsplit(u).hostname==host and not urlsplit(u).query and re.fullmatch(filters,urlsplit(u).path)and u.startswith('https://')]
 assert chosen
 pairs={u:'page'+str(i)+'.html'for i,u in enumerate(chosen[:12])}
 g=input125(n);download(g,pairs,delay=3.2)
 records=[]
 for u,f in pairs.items():
  a=file(g,f)
  if not a.exists():continue
  body=a.read_bytes().decode('utf8',errors='ignore');page=html.fromstring(body)
  raw=list(dict.fromkeys(urljoin(u,x).split('#')[0]for x in page.xpath('//a/@href') if x and not x.startswith(('#','javascript:'))))
  only=[v for v in raw if v.startswith('https://') and not urlsplit(v).query and re.search('[.](gpx|kml|kmz|zip)$',v,re.I)]
  more=[v for v in raw if v.startswith('https://')and urlsplit(v).hostname==host and not urlsplit(v).query and re.search('course|route|map|race|download|trail/info',urlsplit(v).path)]
  providers=Counter(urlsplit(v).hostname for v in raw if v.startswith('https://')and re.search('gpx|plotaroute|strava|calto|gaia|alltrails|ridewithgps|track|\\.fit',v,re.I))
  print(n,k,f,len(only),len(more),body.lower().count('gpx'),list(providers)[:2],flush=True)
  records.append(dict(file=f,url=u,sha=sha(a),direct=only,candidates=more,linked=providers,mentions=body.lower().count('gpx')))
 write(f'原线公开页{n}.json',dict(publisher=k,home=meta,entries=records))
if __name__=='__main__':
 picks=[(138,135,'hk',r'/trail(?:/info/id/[a-zA-Z0-9_-]{10,126})?'),(139,134,'co',r'/[a-z0-9-]+-info/'),(140,134,'evergreen',r'/(?:lord-hill|dash-point|squak-mountain|soaring-eagle|echo-valley|devils-gulch|larrabee-lakes|fidalgo-trail-run)/'),(141,134,'wser',r'/(?:maps|course-description)/'),(142,134,'tejas',r'/(?:bandera|rocky100|austin|mellow|hippo|edge)')]
 with ThreadPoolExecutor(3)as pool:list(pool.map(lambda t:lookup138(*t),picks))
~~~~~

## 后期/providers165.py

原文 SHA-256 28d6350fb4a6a3ef3e8ab98f70baafebce733ef504182f037645bc77186a3f92

~~~~~python
"""Official open licence source catalogs. Use stable departmental dataset IDs only."""
from csdi146 import *
from lxml import etree
CODES={165:'674662127b431165ae7733dd',166:'6397c0f71ab5b84650a18343',167:'5cb490e69ce2e718e0bc8896',168:'64ddf329b5e6e8f7ea9f7202',169:'681018366ef14106359e6bf5'}
def catalog165():
 rows={}
 for n,v in load(H/'法国扩展目录159.json').items():
  a=file(input146(159),n);assert sha(a)==v['sha']
  for r in load(a)['data']:rows[r['id']]=(r,v)
 return rows
def check165(n):
 data,doc=catalog165()[CODES[n]];assert data['license']==('fr-lo'if n==168 else 'lov2')
 g=input146(n)
 if n>=168:
  u=next(v['url']for v in data['resources']if v['format']=='ogc:wfs')
  if n==168:
   assert u.startswith('https://webcarto.infogeo54.fr/')and u.endswith('GetCapabilities');cap=u
  else:
   assert u.startswith('<source-url>
   cap=u.split('?')[0]+'?service=WFS&request=GetCapabilities'
  pairs={cap:'caps.xml'}
 else:
  u=next(v['url']for v in data['resources']if '/api/explore/'in v['url'] and '/exports/csv'in v['url'])
  assert urlsplit(u).hostname in ('opendata.cc-coeurdefrance.fr','opendata.clermontmetropole.eu','data.capatlantique.fr') and '/api/explore/v2.1/catalog/datasets/'in u
  base=u.split('/exports/')[0]
  pairs={base:'info.json',base+'/records?limit=2':'records.json'}
 download(g,pairs,delay=4.)
 out={}
 for url,name in pairs.items():
  a=file(g,name)
  if not a.exists():continue
  out[name]=dict(url=url,sha=sha(a))
  if name=='caps.xml':
   if b'<!DOCTYPE'in a.read_bytes().upper():continue
   top=etree.fromstring(a.read_bytes(),etree.XMLParser(no_network=True,resolve_entities=False))
   print(n,top.tag,top.get('version'),[f.findtext('{*}Name') for f in top.findall('.//{*}FeatureType') if re.search('rando|pdipr|itineraire',f.findtext('{*}Name')or'',re.I)][:4],flush=True)
  else:
   d=load(a);print(n,name,d.get('total_count'),[x['name']for x in d.get('fields',[])][:12],flush=True)
 write(f'地方开放目录{n}.json',dict(source=doc,id=data['id'],name=data['title'],agency=data['organization']['name'],license=data['license'],url=u,assets=out))
if __name__=='__main__':
 with ThreadPoolExecutor(3)as pool:list(pool.map(check165,list(map(int,sys.argv[1:]))or CODES))
~~~~~

## 后期/public171.py

原文 SHA-256 e947c4c4a46534b889fdeb71a0756936efa5b3940e4c9abfa1233eacdc308350

~~~~~python
"""Technical and licensing preflight for independent terrain and provider GPX, no user locations."""
from index170 import group170
import search134 as web
import sys
PORTALS={
 171:{'dmap':'https://datamap.gov.wales/lidar/','environment':'https://environment.data.gov.uk/','eryri':'https://snowdonia.gov.wales/','ew':'https://www.eryri.llyw.cymru/','nt':'https://www.nationaltrail.co.uk/','nrw':'https://naturalresources.wales/','bannau':'https://bannau.wales/','pemb':'https://www.pembrokeshirecoast.wales/','national':'https://www.nationalparks.uk/','ram':'https://www.ramblers.org.uk/','trail':'https://www.walescoastpath.gov.uk/','peat':'https://www.nationaltrust.org.uk/'},
 172:{'shin':'https://www.s-trail.net/','michi':'https://www.mct-natori-tc.jp/','kyu':'https://kyushuolle.welcomekyushu.jp/','nagano':'https://www.go-nagano.net/','nagano2':'https://www.shinetsu-trail.jp/','kanto':'https://www.ktr.mlit.go.jp/','fuji':'https://www.fujisan-climb.jp/','tokyo':'https://www.env.go.jp/nature/','tohoku':'https://www.tohokukanko.jp/','hok':'https://hokkaido-trail.com/','kodo':'https://www.tb-kumano.jp/en/','izu':'https://izutrailjourney.com/','japan':'https://www.japan.travel/en/national-parks/','lake':'https://www.lakebiwa100.com/'},
 173:{'tnm':'https://apps.nationalmap.gov/','usgs':'https://www.usgs.gov/3d-elevation-program','nps':'https://www.nps.gov/subjects/trails/','nr':'https://www.fs.usda.gov/','npsop':'https://irma.nps.gov/DataStore/','pa':'https://www.dcnr.pa.gov/','gov':'https://catalog.data.gov/'}
}
if __name__=='__main__':
 web.input125=group170
 for n in map(int,sys.argv[1:]):web.browse134(n,PORTALS[n])
~~~~~

## 后期/public194.py

原文 SHA-256 063ade33929c3ebd3a5c11a21e08e00d01f3e3f67ae653460164b42575c360a4

~~~~~python
"""Read-only official GPX packages for local public walks. CC0 catalogue, no invented routes."""
from index170 import group170
from fetch40 import requests,rp,H,sha,write,load,time
from urllib.parse import urlsplit,urljoin
import io,zipfile,hashlib,sys
def list194(n):
 keys={0:'84e77176b9eb9810e6dbd2a8fc5096434216bdac3e1aa653bd000e0fbf141956',2:'b51d6b9c1c02fcf147b9b6215c591b12630fcc476c10b36df4518326aca4a559'}
 f=group170(193)/f'liste{n}.json'
 assert f.resolve()==f and sha(f)==keys[n]
 return load(f)['data']
def authority194(n):
 assert n in [18,19]
 r,=[r for r in list194(2)if r['slug']=='sentiers-de-randonnee-sentiers-locaux']
 assert r['license']=='cc-zero' and r['organization']['name']=="Ministère de l'Economie - Direction générale du tourisme"
 url=f'<source-url>
 v,=[v for v in r['resources'] if v['url']==url]
 assert 'gpx'in v['title'].lower() and v['format']=='zip'
 return dict(item=r['id'],page=r['page'],publisher=r['organization']['name'],license=r['license'],resource=v['id'],title=v['title'],url=url,modified=v['last_modified'])
def allowed194(s,url):
 host=urlsplit(url).netloc
 assert host in ['data.geoportail.lu','download.data.public.lu'] and url.startswith('https://')
 with s.get('https://'+host+'/robots.txt',allow_redirects=False,timeout=(14,30))as z:
  if z.status_code not in [200,404]:return None,str(z.status_code)
  bot=rp.RobotFileParser();bot.parse(z.text.splitlines()if z.status_code==200 else [])
  if not bot.can_fetch('*',url):return None,'robots'
 return max(4.,bot.crawl_delay('*')or 0.),'ok'
def fetch194(n):
 r=authority194(n);u=r['url']
 s=requests.Session();s.auth=lambda v:v
 wait,status=allowed194(s,u);r['rules']=status
 if not wait:return r
 g=group170(194);g.mkdir(exist_ok=True);f=g/f'public-{n}.zip';assert f.resolve()==f and not f.exists()
 time.sleep(wait)
 with s.get(u,timeout=(15,85),allow_redirects=False,stream=True)as resp:
  r['status']=resp.status_code;r['mime']=resp.headers.get('Content-Type','')
  if resp.status_code in [301,302,303,307,308]:
   dst=urlsplit(urljoin(u,resp.headers['location']))
   r['next']=dst.hostname;r['path']=dst.path[:72]
  if resp.status_code!=200:return r
  content=resp.raw.read(50000001,decode_content=True)
 if not 0<len(content)<=50000000 or content[:4]!=b'PK\x03\x04':r['error']='format or size';return r
 with zipfile.ZipFile(io.BytesIO(content))as z:
  mem=z.infolist()
  assert len(mem)<5000 and sum(v.file_size for v in mem)<550000000
  assert all(not (v.flag_bits&1)and v.file_size<30000000 and (v.file_size==0 or v.file_size<=v.compress_size*120) for v in mem)
  assert z.testzip()is None
  names=[v.filename for v in mem if v.filename.lower().endswith('.gpx')]
  r['members']=len(mem);r['gpx']=len(names);r['first']=names[:2]
 with f.open('xb')as w:w.write(content)
 r['file']=f.name;r['bytes']=len(content);r['sha']=sha(f);assert r['sha']==hashlib.sha256(content).hexdigest()
 return r
if __name__=='__main__':
 for k in sys.argv[1:]:
  n=int(k);out=H/f'公开步道核查194_{n}.json';assert not out.exists()
  try:r=fetch194(n)
  except requests.RequestException as ex:r=dict(authority194(n),error=type(ex).__name__)
  write(out.name,r)
  print(n,{q:r[q]for q in ['status','mime','next','path','rules','error','bytes','gpx','first']if q in r},flush=True)
  if r.get('status')!=200 or not r.get('gpx'):break
~~~~~

## 后期/published327.py

原文 SHA-256 d639d7a8e39c6cc5c1909b11e2ff6213e473e2c1207bad8ecddd52f3065fc181

~~~~~python
"""Select only links in acquired public source pages. Save per-source audit and follow robots."""
from west325 import *
from lxml import html
from urllib.parse import urljoin
import re
SEL={327:{'vh':(325,'vf','https://new.vhtrc.org/'),'cc':(325,'cc','https://insidetrail.com/inside-trail-races/'),'or':(325,'or','https://www.daybreakracing.com/wyeast-trailfest'),'w':(325,'w','https://www.cascadecrest100.com/course-alt'),'vt':(326,'vt','https://greenmountainclub.org/hike/find-a-hike/'),'ky':(326,'k','https://www.kentuckyhiker.com/latest/2020/12/18/lizs-arch-and-sunny-side-arch-out-and-back'),'tx':(326,'tx','https://tpwd.texas.gov/gis/'),'sr':(325,'sr','https://www.scenaperformance.com/events/skyline-50k/')}}
def page(n,k):
 r=load(H/f'供给查询{n}.json')[k];f=root318(n)/r['file']
 assert f.resolve()==f and f.parent==root318(n)and web.sha(f)==r['sha']
 h=html.fromstring(f.read_bytes())
 for b in h.xpath('//script|//style|//noscript'):b.drop_tree()
 return r,h
def collect(n,items):
 chosen={}
 for k,(old,src,u)in items.items():
  r,h=page(old,src)
  assert u.rstrip('/')in [urljoin(r['url'],s).rstrip('/')for s in h.xpath('//a/@href')],u
  assert n>old and u.startswith('https://')
  chosen[k]=u
 assert len({urlsplit(u).hostname for u in chosen.values()})==len(chosen)
 print(n,len(chosen),flush=True)
 if '--get'in sys.argv:visit(n,chosen)
if __name__=='__main__':collect(327,SEL[327])
~~~~~

## 后期/published328.py

原文 SHA-256 5730415fdf88630b0da0285927b0d80ac722110f12da767adafd5dbe6bf7d918

~~~~~python
from published327 import *
SEL[328]={
 'vh':(327,'vh','https://new.vhtrc.org/runs'),
 'or':(327,'or','https://www.daybreakracing.com/wyeast-trailfest-8k'),
 'vt':(327,'vt','https://greenmountainclub.org/hikes/bald-mountain-trail-bennington/'),
 'cc':(325,'cc','https://insidetrail.com/calendar/'),
 'w':(327,'w','https://www.cascadecrest100.com/course')}
if __name__=='__main__':collect(328,SEL[328])
~~~~~

## 后期/quality334.py

原文 SHA-256 d68ea22f7109b9832aebc70ee5eba99da3bcd54226655c2bd6c15cbe78d52509

~~~~~python
"""Published dataset-level documentation only. No route or cell coordinates."""
from guide318 import root318,web318,H,write,sha,sys,json,time,urlsplit,rp
import requests
from lxml import html
pages={
 'stac':'https://planetarycomputer.microsoft.com/api/stac/v1/collections/alos-dem',
 'aw3d':'https://www.eorc.jaxa.jp/ALOS/en/aw3d30/index.htm',
 'ot':'<source-url>
def run():
 out={};folder=root318(334);assert not folder.exists();folder.mkdir()
 for k,u in pages.items():
  r=dict(url=u);out[k]=r;s=web318()
  try:
   with s.get('https://'+urlsplit(u).hostname+'/robots.txt',timeout=(7,20),allow_redirects=False)as x:
    r['rules']=x.status_code
    if x.status_code not in (200,404):print(k,'rules',x.status_code);continue
    bot=rp.RobotFileParser();bot.parse(x.text.splitlines()if x.status_code==200 and '<html'not in x.text.lower()else [])
    if not bot.can_fetch('*',u):r['stop']='robots';continue
   time.sleep(max(4.,bot.crawl_delay('*')or 0))
   with s.get(u,timeout=(9,22),stream=True,allow_redirects=False)as z:
    r['status']=z.status_code
    if z.status_code!=200:print(k,z.status_code);continue
    b=z.raw.read(2000001,decode_content=True)
    if not 100<len(b)<=2000000 or b'captcha' in b.lower():r['stop']='unavailable';continue
    f=folder/(k+('.json'if k=='stac'else '.html'))
    if k=='stac':
     obj=json.loads(b);assert obj['id']=='alos-dem'
     r['bands']=list(obj.get('item_assets',{}));print('stac',r['bands'])
    else:
     doc=html.fromstring(b);r['title']=' '.join(doc.xpath('//title/text()'))[:100];print(k,r['title'])
    with f.open('xb')as dst:dst.write(b)
    r['file']=f.name;r['sha']=sha(f)
  except requests.RequestException as exc:r['stop']=type(exc).__name__;print(k,r['stop'])
 write('地表产品说明334.json',out)
if __name__=='__main__':run()
~~~~~

## 后期/quality336.py

原文 SHA-256 a97cc4a34d991a771c26504efd346a3abf6b008051b9812793e5b260b2f902e2

~~~~~python
"""Published dataset-level documentation only. No route or cell coordinates."""
from guide318 import root318,web318,H,write,sha,sys,json,time,urlsplit,rp
import requests
from lxml import html
pages={'gee':'https://developers.google.com/earth-engine/datasets/catalog/JAXA_ALOS_AW3D30_V3_2','pc':'https://planetarycomputer.microsoft.com/dataset/alos-dem'}
def run():
 out={};folder=root318(336);assert not folder.exists();folder.mkdir()
 for k,u in pages.items():
  r=dict(url=u);out[k]=r;s=web318()
  try:
   with s.get('https://'+urlsplit(u).hostname+'/robots.txt',timeout=(7,20),allow_redirects=False)as x:
    r['rules']=x.status_code
    if x.status_code not in (200,404):print(k,'rules',x.status_code);continue
    bot=rp.RobotFileParser();bot.parse(x.text.splitlines()if x.status_code==200 and '<html'not in x.text.lower()else [])
    if not bot.can_fetch('*',u):r['stop']='robots';continue
   time.sleep(max(4.,bot.crawl_delay('*')or 0))
   with s.get(u,timeout=(9,22),stream=True,allow_redirects=False)as z:
    r['status']=z.status_code
    if z.status_code!=200:print(k,z.status_code);continue
    b=z.raw.read(2000001,decode_content=True)
    if not 100<len(b)<=2000000 or b'verify you are human' in b.lower():r['stop']='unavailable';continue
    f=folder/(k+('.json'if k=='stac'else '.html'))
    if k=='stac':
     obj=json.loads(b);assert obj['id']=='alos-dem'
     r['bands']=list(obj.get('item_assets',{}));print('stac',r['bands'])
    else:
     doc=html.fromstring(b);r['title']=' '.join(doc.xpath('//title/text()'))[:100];print(k,r['title'])
    with f.open('xb')as dst:dst.write(b)
    r['file']=f.name;r['sha']=sha(f)
  except requests.RequestException as exc:r['stop']=type(exc).__name__;print(k,r['stop'])
 write('地表产品说明336.json',out)
if __name__=='__main__':run()
~~~~~

## 后期/quality337.py

原文 SHA-256 b43cf2497121d0541660295aa964411e0150793175456a0fc8f7ea90b04fceb3

~~~~~python
"""Published dataset-level documentation only. No route or cell coordinates."""
from guide318 import root318,web318,H,write,sha,sys,json,time,urlsplit,rp
import requests
from lxml import html
pages={'gee':'https://developers.google.com/earth-engine/datasets/catalog/JAXA_ALOS_AW3D30_V3_2','pc':'https://planetarycomputer.microsoft.com/dataset/alos-dem'}
def run():
 out={};folder=root318(337);assert not folder.exists();folder.mkdir()
 for k,u in [('gee',pages['gee'])]:
  r=dict(url=u);out[k]=r;s=web318()
  try:
   with s.get('https://'+urlsplit(u).hostname+'/robots.txt',timeout=(7,20),allow_redirects=False)as x:
    r['rules']=x.status_code
    if x.status_code not in (200,404):print(k,'rules',x.status_code);continue
    bot=rp.RobotFileParser();bot.parse(x.text.splitlines()if x.status_code==200 and '<html'not in x.text.lower()else [])
    if not bot.can_fetch('*',u):r['stop']='robots';continue
   time.sleep(max(4.,bot.crawl_delay('*')or 0))
   with s.get(u,timeout=(9,22),stream=True,allow_redirects=False)as z:
    r['status']=z.status_code
    if z.status_code!=200:print(k,z.status_code);continue
    b=z.raw.read(2000001,decode_content=True)
    if not 100<len(b)<=2000000 or b'verify you are human' in b.lower():r['stop']='unavailable';continue
    f=folder/(k+('.json'if k=='stac'else '.html'))
    if k=='stac':
     obj=json.loads(b);assert obj['id']=='alos-dem'
     r['bands']=list(obj.get('item_assets',{}));print('stac',r['bands'])
    else:
     doc=html.fromstring(b);r['title']=' '.join(doc.xpath('//title/text()'))[:100];print(k,r['title'])
    with f.open('xb')as dst:dst.write(b)
    r['file']=f.name;r['sha']=sha(f)
  except requests.RequestException as exc:r['stop']=type(exc).__name__;print(k,r['stop'])
 write('地表产品说明337.json',out)
if __name__=='__main__':run()
~~~~~

## 后期/rasters174.py

原文 SHA-256 6a89b01aa0f485878df66602eb49427b0b1ab84bff803a2040527b7b88d1b853

~~~~~python
"""Materialize only remaining Geoplateforme tiles, reusing the verified online intake."""
from index170 import group170
import rasters108 as fetch
import sys,re
old=fetch.batch
def folder174(n):return group170(n)if n in (174,175)else old(n)
if __name__=='__main__':
 tasks=[int(x)for x in sys.argv[2:]if x.isnumeric()]
 assert set(tasks)<=set([174,175])and re.fullmatch('17[45][a-z]?',sys.argv[1])
 fetch.batch=folder174
 fetch.run108(tasks,sys.argv[1])
~~~~~

## 后期/rasters175.py

原文 SHA-256 2269d30f07727554800d7050ab77be3eda0f91352088f823f163a28838c71b8d

~~~~~python
"""Respect pending PNRGCA provenance. Skip already supplied or quarantined raw grids."""
import rasters108 as r
from rasters174 import folder174
from pathlib import Path
import sys
saved=r.plan108
def pending175(nums):
 assert nums==[175]
 candidates=saved(nums);prev=r.load(r.H/'采集核对174.json')
 out=[]
 for t,n,u,p in candidates:
  if t not in prev['tiles']:out.append((t,n,u,p));continue
  assert t in ('55_925','56_941')
  r.validate108((folder174(174)/p.name).read_bytes())
 print('reused previous',len(candidates)-len(out),flush=True)
 return out
if __name__=='__main__':
 r.batch=folder174;r.plan108=pending175
 r.run108([175],'175')
~~~~~

## 后期/rasters179.py

原文 SHA-256 537f466c8f06accedb5194e0a914599f8a49494109a4412b2d6f181efaf55400

~~~~~python
"""Across the riding and walking lots, use registered first, then previous provider responses. No duplicate downloads."""
import rasters108 as api
from rasters174 import folder174
from bike179 import PROVIDERS,group170
import sys,re
orig=api.plan108
def folder179(n):return group170(n)if n in PROVIDERS else folder174(n)
def dedupe179(nums):
 runs=[n for n in [174,175]+sorted(PROVIDERS)if n<=max(nums)]
 assert all((api.H/f'采集核对{n}.json').exists()for n in runs)
 allpending=orig(runs)
 result=[]
 for t,n,u,dest in allpending:
  if n in nums and t!='56_944':
   result.append((t,n,u,dest))
  else:print('pending earlier',t,n,flush=True)
 return result
if __name__=='__main__':
 tasks=[int(x)for x in sys.argv[2:]if x.isnumeric()]
 assert tasks and set(tasks)<=set(PROVIDERS)and re.fullmatch('1(79|8[0-6])[a-z]?',sys.argv[1])
 api.batch=folder179;api.plan108=dedupe179
 api.run108(tasks,sys.argv[1])
~~~~~

## 后期/recover174.py

原文 SHA-256 2b989aae7364b2bbeeb31e07adddd828275797caa0c1fd48cb3393c298edfb38

~~~~~python
"""Only re-check the unresolved IGN response, preserve status and raster diagnostics without treating invalid pixels as measurements."""
from rasters174 import *
from rasters108 import *
def diagnostic():
 import rasters108 as x
 x.batch=folder174;pending=x.plan108([174])
 (tag,n,u,g),=pending
 assert tag=='56_944'and n==174 and u==url108(tag)and not g.exists()
 verify=[json.loads(r)for r in (H/'格网取回174.jsonl').read_text('utf8').splitlines() if json.loads(r)['tile']==tag]
 assert len(verify)==2 and all(r['origin']==u and r['error']=='AssertionError'for r in verify)
 s=requests.Session();s.auth=lambda r:r
 r=s.get('https://data.geopf.fr/robots.txt',timeout=(12,30),allow_redirects=False)
 assert r.status_code in (200,404)
 robot=rp.RobotFileParser();robot.parse(r.text.splitlines()if r.status_code==200 else [])
 assert robot.can_fetch('*',u)
 time.sleep(max(5,robot.crawl_delay('*')or 0))
 out=dict(tile=tag,origin=u,script=sha(H/'recover174.py'))
 with s.get(u,timeout=(20,130),stream=True,allow_redirects=False)as resp:
  body=resp.raw.read(1048577,decode_content=True)
  out.update(status=resp.status_code,mime=resp.headers.get('Content-Type'),count=len(body),sha=hashlib.sha256(body).hexdigest())
  if resp.status_code==200 and len(body)==1048576:
   z=np.frombuffer(body,'<f4')
   mn=(z>-500)&(z<5000)
   out.update(valid=int(mn.sum()),peak=float(z[mn].max())if mn.any()else None,other=repr(np.unique(z[~mn])[:8]))
   try:validate108(body)
   except AssertionError:out['invalid']=True
   else:
    with g.open('xb')as stream:stream.write(body)
    assert sha(g)==out['sha'];out['verified']=True
  elif resp.status_code==200 and len(body)<4000 and b'Exception'in body:
   out.update(serviceException=True)
 write('单格核对174.json',out)
 print({k:v for k,v in out.items()if k not in ['origin','script','sha']})
if __name__=='__main__':diagnostic()
~~~~~

## 后期/regions199.py

原文 SHA-256 c2cc8b8bfd8ed1e20f1a90c1b8fbf5b3d6dd84a82ce1add4bbc05efe2801626a

~~~~~python
"""Public Geotrek client map. Only explore the exact URLs the providers have already published."""
from low189 import web,group170
from fetch40 import T,sha,load
from urllib.parse import urlsplit
import re
def portals199():
 f=T/'terrain-20261226-129/portals.json';assert f.resolve()==f and sha(f)=='f34e81d02cd255566a3ff57a668886d14e526e361d45588f5a03eb8145faf42f'
 rows=load(f)['features'];sites={}
 for i in [4,10,12,14,16,26,31,35,38,47,58,60,61,63,64,66,68,69,75,77]:
  u=rows[i]['properties']['website'].rstrip('/')+'/'
  assert re.fullmatch(r'https://[a-z0-9.-]+[.](fr|com|org|gp|eu)/',u)
  sites[f'g{i}']=u
 web.input125=group170
 web.browse134(199,sites)
if __name__=='__main__':portals199()
~~~~~

## 后期/restore329.py

原文 SHA-256 5d3477904c784756b5d60a76f79f948bec253b75a221558c93d5aa056147e03d

~~~~~python
"""Keep only the publisher's unchanged official public 2026 out-and-back GPX."""
from published327 import *
import time,requests,urllib.robotparser as rp
from urllib.parse import unquote
from lxml import etree
from common87 import index87,write
def run():
 r,h=page(327,'w')
 assert r['sha']=='2b14ee277e9ab121c1f9eaca39eb91fece0fe99a8c343dd7236aac75a0b6ed0a'
 line=' '.join(h.text_content().split());assert 'ELEVATION GAIN 23,000+ ft'in line and 'double passage through the 2.5-mile Snoqualmie Pass Tunnel'in line
 url,=[urljoin(r['url'],s)for s in h.xpath('//a/@href')if s.endswith('.gpx')]
 name='2026_Cascade_Crest_100.gpx';assert url=='https://www.cascadecrest100.com/s/'+name
 assert not any('cascadecrest'in str(v).lower()for v in index87('路线来源',125))
 folder=root318(329);assert folder.is_dir();trace=[]
 s=requests.Session();s.auth=lambda x:x
 for _ in range(3):
  o=urlsplit(url);host=o.netloc
  if o.scheme!='https'or o.query or o.fragment or host not in ['www.cascadecrest100.com','static1.squarespace.com','static.squarespace.com','images.squarespace-cdn.com'] or not unquote(o.path).endswith('/'+name):
   print('unverified redirect',host,unquote(o.path).split('/')[-1][:70]);break
  with s.get('https://'+host+'/robots.txt',timeout=(9,20),allow_redirects=False)as x:
   if x.status_code not in (200,404):print('rules',x.status_code);break
   bot=rp.RobotFileParser();bot.parse(x.text.splitlines()if x.status_code==200 and '<html'not in x.text.lower()else [])
   if not bot.can_fetch('*',url):print('robots');break
  time.sleep(max(4,bot.crawl_delay('*')or 0))
  with s.head(url,stream=True,timeout=(10,35),allow_redirects=False)as z:
   trace.append([url,z.status_code]);print(host,z.status_code,flush=True)
   if z.status_code in (301,302,303,307,308):url=urljoin(url,z.headers['Location']);continue
   if z.status_code!=200:break
   target=folder/name;assert target.resolve()==target and target.stat().st_size==130756
   b=target.read_bytes();assert int(z.headers.get('Content-Length',len(b)))==len(b)
   assert len(b)<=12000000 and b'<gpx'in b[:2000]and b'<!DOCTYPE'not in b.upper()and b'<!ENTITY'not in b.upper()
   root=etree.fromstring(b,parser=etree.XMLParser(no_network=True,resolve_entities=False))
   pts=root.findall('.//{*}trkpt');assert len(pts)>100

   print(len(b),len(pts),len(root.findall('.//{*}trkseg')),[a.text[:80]for a in root.findall('.//{*}trk/{*}name')if a.text][:3])
   write('华盛顿原件329.json',dict(recovery='GET 日志记录前缺少 write 导入，保留已存原件。采用 HEAD 核对重定向链和原文件，未重新下载。',src=r['url'],hash=r['sha'],file=name,sha=web.sha(target),steps=trace))
   return
if __name__=='__main__':run()
~~~~~

## 后期/resume188.py

原文 SHA-256 50cdf5da07a79d962065081e7c919d3209d93c30b3365336c59d96ce32d47f08

~~~~~python
"""Resubmit existing route ID 30915 with its existing library folder key. No route edits."""
from common87 import *
import re
def check188a():
 src=S.ST.parent.parent/'采集任务'/'terrain-20261226-188'
 assert src.resolve()==src
 f=src/'job.json';assert f.resolve()==f and sha(f)=='c5412874839f22fcb33142c564b404ee305e3f3d1ff003dff8f43dc3051c69b9'
 old=load(f);doc=load(f)
 assert len(doc['items'])==20
 rows={r['路线ID']:r for r in index87('路线分类',102)if r['来源类型']=='公共步道'}
 for j,r in enumerate(doc['items']):
  prev=rows[r['路线ID']]
  assert prev['SHA256']==r['SHA256'] and r['组别或线路']==prev['组别或线路']
  if j==8:
   assert r['来源编号']=='30915' and ':'in r['组别或线路'] and prev['目标路径'].endswith('/30915/r01/30915.gpx')
   r['组别或线路']='30915'
   r['补充证据']='档案沿用已有线路目录 30915，原发布标题 '+prev['组别或线路']+'。仅补独立测绘，原版本及标题不变。'
  for k in ['赛事或发布机构','组别或线路','运动类型','国家或地区','文件']:
   assert not re.search(r'[<>:"/\\|?*\x00-\x1f]',r[k])and r[k]==r[k].rstrip('. ')
  for obj in [r]+r['独立测绘']:
   path=src/obj['文件'];assert path.resolve()==path and path.parent==src and sha(path)==obj['SHA256']
 assert [i for i,x in enumerate(doc['items'])if old['items'][i]!=x]==[8]
 out=src/'job_safe.json';assert out.resolve()==out
 if not out.exists() and '--apply'in sys.argv:
  with out.open('x',encoding='utf8')as io:json.dump(doc,io,ensure_ascii=False,indent=1)
 if out.exists():assert load(out)==doc;print(sha(out))
 else:print('ready',len(doc['items']))
if __name__=='__main__':check188a()
~~~~~

## 后期/sanity402.py

原文 SHA-256 b72c06893539f26cc3922146caf10cbb21a8f3c46ec989b3a4de6606a2e0022e

~~~~~python
import grade403 as a, audit403
print(a.tags402(),a.REF142)
print(a.load(a.H/'训练登记401.json')['space']==a.SPACE140)
print(len(a.load(a.H/'空间冻结140.json')['splits']))
print(a.load(a.H/'原位取样224.json').keys())
for i in range(10):
 f=a.H/f'深度401Ls4231_{i}.json'
 if f.exists():print(i,a.load(f)['j'],len(a.load(f)['loss']))
~~~~~

## 后期/sites40.py

原文 SHA-256 1767dc02006e5861181d851af929160812a95591f6dae12408233ef844120815

~~~~~python
from fetch40 import *
from concurrent.futures import ThreadPoolExecutor
domains=['rando.mercantour-parcnational.fr','rando.vanoise.com','rando.valleesdegavarnie.com','www.rando-vosges.com','rando.parc-pyrenees-naturel.fr','rando.grandcarcassonne-tourisme.fr','www.destination-haut-jura.fr','rando.parcdesbaronnies.fr','rando.parcdesbauges.com','rando.paysdessorgues.com','rando.guillestroisqueyras.com','rando.parcdesalpes.fr','rando.parc-naturel-normandie-maine.fr','rando.parc-livradois-forez.org','rando.parc-du-haut-jura.fr','rando.tourisme-pyrenees-mediterranee.fr','rando.lozere.fr','www.cotswolds-nl.org.uk','new.vhtrc.org','www.wta.org','www.nps.gov','www.trailrunproject.com']
C=H/'sources'
assert C.resolve().parent==H
def site(h):
 f=h.replace('.','-')+'.html'
 u='https://'+h+'/'
 download(C,{u:f})
 p=file(C,f)
 if p.is_file():
  s=p.read_text('utf8',errors='replace')
  print(h,'=>',list(set(v for v in re.findall(r'https://[a-z0-9.-]+/api/v2',s))),re.findall('<title>(.*?)</title>',s)[:1],flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(4) as t:list(t.map(site,domains))
~~~~~

## 后期/source319.py

原文 SHA-256 9f4621669fa6cea871adf2355c58d9e24c374467f2e9617ce62819476d31c07a

~~~~~python
"""Check the two unprocessed official entries linked on public partner pages. Use permission metadata from 305."""
from guide318 import *
import search134
from concurrent.futures import ThreadPoolExecutor
def task():
 credit,_,s=evidence305(298,'credit')
 assert credit['url']==HOME305+'hokkaido-wilds-attribution-guide' and 'Creative Commons Attribution-ShareAlike 4.0'in s
 found=set();old=set()
 for n in (301,303,304):
  for k in load(H/f'供给查询{n}.json'):
   r,h,_=evidence305(n,k);old.add(r['url'])
   for a in h.xpath('//a/@href'):
    u=urljoin(r['url'],a)
    if re.fullmatch(r'https://hokkaidowilds[.]org/hiking/[a-z0-9-]+',u):found.add(u)
 u=sorted(found-old-set(hk301(298,'hike')))
 print([z.split('/')[-1]for z in u]);assert len(u)==2
 if '--get'in sys.argv:
  search134.input125=root318;search134.ThreadPoolExecutor=lambda n:ThreadPoolExecutor(1)
  assert not (H/'供给查询319.json').exists()
  search134.browse134(319,{'walk'+str(i):v for i,v in enumerate(u)})
if __name__=='__main__':task()
~~~~~

## 后期/sources66.py

原文 SHA-256 e11ddfcedaa519a0264065b8852b7e31a3e981bcd18b62b20b1d73ef09fa447b

~~~~~python
from catalog40 import *
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin
sources66={'trainiccourse':'https://trainic-world.org/sainokuni/course','mountainloops':'https://www.hikingproject.com/directory/8007168/california','walkfl':'https://floridahikes.com/maps/','cnyloop':'https://www.cnyhiking.com/MountRoderickLoop.htm','cyanaz':'https://aztrail.org/explore/maps/','walkhollywood':'https://hikingguy.com/hikes/hollywood-sign-griffith-park/','walkswiss':'https://schweizmobil.ch/en/hiking-in-switzerland','swissparks':'https://www.parks.swiss/en/','walkswitzerland':'https://www.myswitzerland.com/en/experiences/summer-autumn/hiking/hiking-search/','netv':'https://www.hikingproject.com/','easky':'https://www.wta.org/go-outside/hikes','wads':'https://www.whiteblaze.net/','hikeva':'https://www.hikingupward.com/','walkjapan':'https://www.trailblazehokkaido.com/','walkuk':'https://www.nationaltrail.co.uk/en_GB/trails/cleveland-way/route/','pctwalk':'https://www.pcta.org/discover-the-trail/maps/pct-data/','nmparks':'https://www.nps.gov/subjects/trails/trails.htm','acadia':'https://www.nps.gov/acad/planyourvisit/hiking.htm','forestva':'https://www.dcr.virginia.gov/state-parks/trail-guide','cartoicv':'https://carto.icv.gva.es/', 'nlwalk':'https://www.wandelnet.nl/','pnw':'https://www.pnt.org/pnta/maps/','northeast':'https://www.mass.gov/guides/hiking-in-massachusetts-state-parks','parksco':'https://trails.colorado.gov/','jpwalk':'https://www.shinetsu-trail.com/','jpwalk2':'https://www.kumano-travel.com/en','frhikes':'https://www.visorando.com/','eeago':'https://www.campings.com/'}
# Only public agency, association and guide pages. No personal trip uploads.
def check66(s):
 for k,u in s.items():
  f=file(C,k+'.html')
  if not f.is_file():continue
  raw=f.read_bytes().decode('utf8',errors='replace')
  d=html.fromstring(raw)
  links=[urljoin(u,v) for v in d.xpath('//a/@href')]
  tracks=[urlsplit(v).path[-48:]for v in links if re.search(r'\.gpx|\.zip|\.kml',v,re.I)]
  found=[v[0][:64] for v in re.finditer(r'.{0,20}gpx.{0,40}',raw,re.I)]
  print(k,len(links),len(tracks),len(found),tracks[:1] or found[:1],flush=True)
if __name__=='__main__':
 s={k:v for k,v in sources66.items() if k in sys.argv}
 if 'get' in sys.argv:
  with ThreadPoolExecutor(3) as t:list(t.map(page40,s.items()))
 check66(s or sources66)
~~~~~

## 后期/spain137.py

原文 SHA-256 933922935a57664e562eeb8abba10d9d991bbce02afa8b4cb55549359e1b3cb8

~~~~~python
"""New attempt on the next working session, existing verified official inventory only."""
from mdtretry103 import *
from public125 import input125
def trial137():
 doc=inventory()
 assert doc==load(H/'西班牙库存103.json') and len(doc['missing'])==87
 f=H/'西班牙复核137.json';g=input125(137);g.mkdir(exist_ok=True)
 tag=doc['missing'][0];k=g/(tag+'.tif');assert k.resolve()==k and not k.exists()and not f.exists()
 detail=dict(script=sha(H/'mdt61.py'),stock=sha(H/'西班牙库存103.json'),url=url(tag),key=tag,verified=False)
 try:
  fill61(137,g,[tag])
  if k.exists():
   raster(tag,k.read_bytes())
   detail.update(verified=True,sha=sha(k))
  else:detail.update(stop='no raster')
 except (Exception,SystemExit)as e:detail.update(stop=type(e).__name__)
 write(f.name,detail);print(detail.get('stop',detail.get('sha','')),flush=True)
if __name__=='__main__':trial137()
~~~~~

## 后期/spainsites61.py

原文 SHA-256 98c6c036aff55bf77ecc2134f6080bf2c9b0d901cdc65c1bb7561f661000dd2a

~~~~~python
from catalog40 import *
sites61={'cnig':'https://centrodedescargas.cnig.es/CentroDescargas/modelos-digitales-elevaciones','ignweb':'https://www.ign.es/web/ign/portal/ide-area-nodo-ide-ign','ideeweb':'https://www.idee.es/web/idee/segun-tipo-de-servicio','valicv':'https://icv.gva.es/es/','gvaweb':'https://descargas.icv.gva.es/','gvacat':'https://geocataleg.gva.es/','pnoa':'https://pnoa.ign.es/web/portal/pnoa-lidar','opendataval':'https://dadesobertes.gva.es/es/','cnigmain':'https://www.cnig.es/','carto':'https://carto.gva.es/','gvasvc':'https://geoserveis.icv.gva.es/'}
def survey():
 for k,u in sites61.items():
  p=file(C,k+'.html')
  if not p.is_file():continue
  d=html.fromstring(p.read_bytes().decode('utf8',errors='replace'));a=[]
  for item in d.xpath('//a[@href]'):
   v=item.get('href')
   if re.search('mdt|lidar|elevaci|terreno|wcs|descargas|servicio|cobertura|nubes de puntos',v+' '+item.text_content(),re.I):
    a.append(urljoin(u,v).split('?')[0][:108])
  print(k,list(dict.fromkeys(a))[:7],flush=True)
if __name__=='__main__':
 if 'get' in sys.argv:
  with ThreadPoolExecutor(3) as t:list(t.map(page40,sites61.items()))
 survey()
~~~~~

## 后期/stage174.py

原文 SHA-256 1942978ba19ab247626cf1c1e35068e808947bc03e6bf37ee843d044061179b5

~~~~~python
"""Reuse existing survey40 validation and switch the catalog source only at its published continuation."""
from fetch40 import *
from extra174 import group170,available174
from windows68 import exclusion68
def folder(n):
 assert n==174
 return group170(n)
from lxml import etree as xml
import cev37 as geo
def build(n):
 g=folder(n);a=load(H/f'候选{n}.json')
 docs=T/a['folder'];assert docs.resolve().parent==T
 assert sha(H/f'候选{n}.json')=={174:'ee75225f474180a383112eff4defd98c80096265d31bba3349a950c3e9f8515e',175:'c010f6be8c2ca9a1b2decacd117f1618a57d48405fb7b082125c6a586e6fe569'}[n]
 assert available174()[1][n][1]==a['doc']
 def table(k):
  f=file(group170(170)if k=='index'and n==175 else docs,k+'.json');assert sha(f)==a['doc'][k+'.json']['sha']
  return {x['id']:x for x in load(f)['results']}
 catalog=table('index');sports=table('practice')
 seen={v['SHA256'] for v in lib.lib.lastindex('路线分类')};existing={v['来源编号'] for v in lib.lib.lastindex('路线来源')}
 rows=[];bad=[]
 for r in a['routes']:
  k=r['key'];f=file(g,r['link'].split('/')[-1]);z=catalog[r['id']]
  assert z['gpx']==r['link'] and z['practice']==r['sport'] and z['name']['fr'].strip()==r['title']
  if not f.is_file() or k in existing or sha(f) in seen:bad.append([k,'missing/duplicate']);continue
  assert b'<!DOCTYPE'not in f.read_bytes().upper()
  tree=xml.parse(str(f),xml.XMLParser(no_network=True,resolve_entities=False))
  title=tree.findtext('.//{*}trk/{*}name','').removeprefix('[Trek] ').removeprefix('[Itinéraire] ').strip()
  if not title or title not in {s.strip() for s in z['name'].values() if s} or {t.tag.split('}')[-1] for t in tree.iter() if isinstance(t.tag,str)}-{'gpx','name','trk','trkpt','wpt','trkseg','desc','ele'}:bad.append([k,'title/tags']);continue
  try:
   tags,pts,km,xy=lib.lib.gridset(f,lib.lib.U);p,m=lib.points(f)
   assert not exclusion68(p).any()and km>=2 and abs(km*1000/r['length']-1)<=.03 and abs(m-km)<1e-6 and len(pts)==len(p)
  except (AssertionError,ValueError):bad.append([k,'geometry']);continue
  seen.add(sha(f));rows.append(dict(r,hash=sha(f),km=km,samples=len(p),grids=sorted(tags)))
 def address(k):
  i,j=map(int,k.split('_'));b=[q*512/10800 for q in (i,j,i+1,j+1)]
  assert -5<b[0]<9 and 42<b[1]<51.3
  return '<source-url> for s in b),WIDTH=512,HEIGHT=512,FORMAT='image/x-bil;bits=32'))
 def validate(b):
  assert len(b)==512*512*4
  z=np.frombuffer(b,'<f4')
  ok=np.isfinite(z)&(z>-500)&(z<5000)
  if not ok.all():
   print('invalid off-route cells',int((~ok).sum()),np.unique(z[~ok])[:4],flush=True)
   assert np.all(~np.isfinite(z[~ok])|(z[~ok]<=-9999))
  assert ok.any() and z[ok].min()<z[ok].max()
 geo.validate=validate
 geo.url=address;geo.folder=g
 tags=sorted({t for r in rows for t in r['grids']})
 assert load(H/'细格核对174.json')['verified']==False
 geo.missing=[k for k in tags if address(k) not in geo.existing and not geo.grid(k).is_file()]
 print('routes',len(rows),bad,'tiles',len(tags),'need',len(geo.missing),flush=True)
 assert 0<len(rows)<=20
 locked=dict(inputs=rows,excluded=bad,source=a['source'],folder=g.name,tiles=tags)
 if not (H/f'采集核对{n}.json').exists():write(f'采集核对{n}.json',locked)
 assert load(H/f'采集核对{n}.json')==locked
 if '--get' in sys.argv:geo.download()
 if '--job' not in sys.argv:return
 def ev(k,s):
  meta=a['doc'][k+'.json'];return dict(来源=meta['url'],页面摘要=meta['sha'],摘录=json.dumps(s,ensure_ascii=False,separators=(',',':')))
 items=[]
 cover=[]
 for r in rows:
  refs=[]
  masks,points,km,xy=lib.lib.gridset(file(g,r['link'].split('/')[-1]),lib.lib.U)
  valid=np.ones(len(points),bool)
  pending=r['key']=='50819'
  if pending:
   assert r['grids']==['56_944'];valid[:]=False
  for t in ([] if pending else r['grids']):
   u=address(t);why='法国 IGN Géoplateforme 高程 WMS，RGE ALTI 区域，格网 '+t+'。CRS:84，512×512，步长 1/10800 度，像元中心，Float32 小端 BIL 原响应，首行北。按约 10 米原线核对四邻，批次为采集标识。'
   if u in geo.existing:
    v=geo.existing[u];f=lib.lib.locate(v['路径']);assert sha(f)==v['SHA256'];refs.append(dict(资源路径=v['路径'],关联依据=why))
   else:
    f=geo.grid(t);assert f.resolve().parent==g and f.is_file(),t
    refs.append(dict(文件=f.name,SHA256=sha(f),来源=u,发布机构='IGN',产品='RGE-ALTI',地区='法国',批次='20261226-'+str(n),关联依据=why))
   geo.validate(f.read_bytes())
   arr=np.frombuffer(f.read_bytes(),'<f4').reshape(512,512)
   for idx,iy,ix in masks[t]:
    b=arr[iy,ix]
    valid[idx]&=np.isfinite(b)&(b>-500)&(b<5000)
  cover.append(dict(key=r['key'],samples=len(valid),valid=int(valid.sum()),gaps=int((~valid).sum())))
  if not valid.all():print('reference gaps',r['key'],int((~valid).sum()),flush=True)
  v=catalog[r['id']];s=sports[r['sport']]
  items.append(dict(来源类型='公共步道',来源编号=r['key'],赛事或发布机构=a['agency'],组别或线路=r['title'],国家或地区='法国',运动类型=a['sports'][str(r['sport'])],运动依据='发布机构 Geotrek practice='+str(r['sport'])+' / '+s['name']['fr'],年份=None,年份依据='公共步道无赛事届次',来源页=a['doc']['index.json']['url'],下载地址=r['link'],文件=r['link'].split('/')[-1],SHA256=r['hash'],已核对=True,证据=[ev('index',v),ev('practice',s)],补充证据='Geotrek '+r['key']+' 目录长度 '+str(r['length'])+' 米。'+('独立测绘待补。原 512 格和同分辨率小格均有异常像元，未关联。'if pending else''),独立测绘=refs))
 assert len(cover)==20 and [r['key']for r in cover if r['gaps']]==['50819']
 save(f'逐点覆盖{n}.csv',cover)
 f=g/'job.json'
 if not f.exists():
  with f.open('x',encoding='utf8') as stream:json.dump(dict(items=items),stream,ensure_ascii=False,indent=1)
 assert load(f)==dict(items=items)
 print('verified',sha(f),len(items),sum(len(z['独立测绘']) for z in items))
if __name__=='__main__':build(int(sys.argv[1]))
~~~~~

## 后期/story78.py

原文 SHA-256 7ff51a625c12d5b056b9f30dec2beff981f62cbcc087c4e5bdd6944a8c8c3631

~~~~~python
from public78 import *
def more():
 links={
 'jp_fuji':'https://mtfuji100.com/racers/course/',
 'jp_fujidown':'https://mtfuji100.com/about/downloads/',
 'jp_kiri':'https://www.kirigamine-vc.jp/walking_course/course',
 'jp_mtclimb':'https://www.fujisan-climb.jp/en/comparison-of-routes',
 'race_ca':'https://insidetrail.com/inside-trail-races/',
 'race_camap':'https://insidetrail.com/inside-trail-race-map/',
 'race_or':'https://gobeyondracing.com/races/portland-trail-series/',
 'race_bend':'https://gobeyondracing.com/races/bend-trail-series/',
 'race_forest':'https://gobeyondracing.com/races/stumptown-trail-runs/',
 'race_woods':'https://gobeyondracing.com/races/wood-you-rather/',
 'race_elk':'https://gobeyondracing.com/races/elk-kings-25k/',
 'race_hood':'https://gobeyondracing.com/races/mt-hood-50/',
 'race_lakes':'https://gobeyondracing.com/races/mountain-lakes-100/',
 'race_bach':'https://www.daybreakracing.com/bachelor-ascent',
 'race_wy':'https://www.daybreakracing.com/wyeast-trailfest',
 'race_cape':'https://www.daybreakracing.com/cape-mountain',
 'race_perp':'https://www.daybreakracing.com/perpetua-coast',
 'race_thunder':'https://www.daybreakracing.com/thunder-river',
 'race_back':'https://www.daybreakracing.com/backcountry-rise',
 'race_policies':'https://www.daybreakracing.com/policies'}
 cache=set()
 for k,u in {**M78,**M79}.items():
  f=C/(k+'.html')
  if not f.exists():continue
  doc=html.fromstring(f.read_bytes(),parser=html.HTMLParser(encoding='utf-8'))
  cache|={urljoin(u,x.get('href'))for x in doc.xpath('//a[@href]')}
 for k,v in links.items():
  if v not in cache:print('skip',k,flush=True)
 explore({k:v for k,v in links.items()if v in cache},'78b')
if __name__=='__main__':more()
~~~~~

## 后期/summarize85.py

原文 SHA-256 92c1c3ccf4a3bc11c483a2ab260b8b859aba402254e9c7aaf6b9e30707de2d0f

~~~~~python
from trace85 import *
def pool(rows):
 out=defaultdict(list)
 for v in rows:
  masks=['全部',v['level']];km=v['km'];topic=v['topic'];region=v['region']
  if topic=='main'and region=='full'and v['level']=='常规':masks+=['常规短'if km<10 else '常规中'if km<30 else'常规长']
  if region=='hard':
   masks=['困难87']
   if km<10:masks.append('困难59')
   if int(v['persist']):
    masks.append('持续37')
    if km<10:masks.append('持续32')
  for m in masks:
   out[topic,region,v['cohort'],m,v['dem'],v['seed'],v['compare']].append(v)
 return out
def summarize(vs,primary):
 keys=['old_error','new_error','delta','delta_t','curve']
 for n in ['20','10']:
  for c in ('yes','no'):
   for tail in ['','_T','_harm','_help','_raise','_reduce']:keys.append(c+n+tail)
 groups=sorted(set(r['group']for r in vs))
 index={k:i for i,k in enumerate(groups)}
 counts=np.zeros(len(groups),np.int32);totals=np.zeros((len(groups),len(keys)))
 for v in vs:
  i=index[v['group']];counts[i]+=1
  totals[i]+=np.array([v[k]for k in keys])
 vals=totals/counts[:,None];g=len(groups)
 means=dict(zip(keys,vals.mean(0)))
 record=dict(n=len(vs),families=g,primary=int(primary),better=sum(r['delta']<-1.e-6 for r in vs),worse=sum(r['delta']>1.e-6 for r in vs),cross=sum(int(r['cross'])for r in vs),**means)
 for n in ['20','10']:
  check(record['yes'+n]+record['no'+n],record['delta'])
  for name in ('cancel','opposite'):record[name+n]=sum(int(v[name+n])for v in vs)
  record['decision'+n]=''
 fields=['delta','yes20','no20','yes10','no10']
 for k in fields:
  for side in ('lo','hi'):record[k+'_'+side]=''
 if primary:
  assert len(vs)==787 and g==290
  rng=np.random.default_rng(20261226)
  y=vals[:,[keys.index(r)for r in fields]]
  u=np.concatenate([y[rng.integers(g,size=(250,g))].mean(1)for _ in range(40)])
  lo,hi=np.percentile(u,[2.5,97.5],axis=0)
  for i,k in enumerate(fields):
   record[k+'_lo']=lo[i];record[k+'_hi']=hi[i]
  for n in ['20','10']:
   record['decision'+n]=int(record['yes'+n]<0 and record['yes'+n+'_hi']<0 and record['no'+n]>0 and record['no'+n+'_lo']>0)
 return record
def run85(lock):
 proof=H/'转折明细冻结85.json';assert sha(proof)==lock
 meta=doc(proof);plan=H/'转折设计85.json';assert meta['design']==sha(plan)and doc(plan)==prepared()
 for name,h in meta['files'].items():assert sha(H/name)==h
 with (H/'转折逐线85.csv').open(encoding='utf-8-sig')as f:
  vs=[{k:val if k in ('key','dem','compare','topic','region','cohort','group','level','seed')else float(val)for k,val in r.items()}for r in csv.DictReader(f)]
 assert len(vs)==24252
 out=[];judges=[]
 for (topic,region,cohort,m,lab,seed,ref),items in pool(vs).items():
  primary=topic=='main'and region=='full'and lab=='JAXA'and m=='常规'and ref=='L'
  r=dict(topic=topic,region=region,cohort=cohort,mask=m,dem=lab,seed=seed,compare=ref,**summarize(items,primary))
  out.append(r)
  if primary:
   judges.append(r)
   print(seed,*[round(r[k],6)for k in 'yes20 yes20_lo yes20_hi no20 no20_lo no20_hi delta cancel20 opposite20 yes10 no10 decision20 decision10'.split()],flush=True)
 assert len(judges)==3 and sorted(r['seed']for r in judges)==SEEDS
 f=H/'转折汇总85.csv'
 with f.open('x',encoding='utf-8-sig',newline='')as g:
  z=csv.DictWriter(g,list(out[0]));z.writeheader();z.writerows(out)
 sign(H/'转折判定85.json',dict(lock=lock,files={f.name:sha(f)},decisions={str(j):all(r['decision'+str(j)]for r in judges)for j in (20,10)},n=len(out)))
if __name__=='__main__':run85(sys.argv[1])
~~~~~

## 后期/supplement188.py

原文 SHA-256 b9794d1dd311d1f508597fe16e5d14d135247ee60828c1d4510d971e67ba2bc8

~~~~~python
"""Attach edition-matched fine IGN grids only to their existing public GPX route version."""
from fine188 import *
from rasters108 import validate108
import re
def local98(p,tag,a):
 side=a.shape[0];assert side in (512,1536)and a.shape==(side,side)
 i,j=map(int,tag.split('_'));stride=10800*(side//512)
 x,y=(p*stride-np.asarray([i,j])*side-.5).T
 c,r=np.floor(x).astype(int),np.floor(y).astype(int);dx=x-c;dy=y-r
 assert min(c.min(),r.min())>=0 and max(c.max(),r.max())+1<side
 w=np.zeros(len(x))
 for sy in (0,1):
  for sx in (0,1):
   h=a[side-1-r-sy,c+sx].astype(float)
   w+=h*(dy if sy else 1.-dy)*(dx if sx else 1.-dx)
 return w
def responses188():
 status={}
 for f in sorted(H.glob('细图下载188?.jsonl')):
  for row in map(json.loads,f.read_text('utf8').splitlines()):
   assert row['lock']==LOCK98
   if row.get('sha'):
    assert row['status']==200 and row['tag']not in status
    status[row['tag']]=row
 return status
def prepare188(writejob=False):
 source={v['版本ID']:v for v in index87('路线来源',61)};vs={v['版本ID']:v for v in index87('路线分类',61)}
 samples=checked98();results=responses188();g=group170(188)
 assert len(samples)==20 and set(results)<={r['tag']for r in samples}
 if writejob:assert len(results)==len(samples)
 items=[];rows=[]
 for r in samples:
  k=r['key'];tag=r['tag'];v=vs[r['version']];origin=source[r['version']]
  raw=S.locate(v['目标路径']);orig=origin['来源编号']
  assert sha(raw)==origin['路线摘要']==v['SHA256']==r['gpx']
  assert origin['路线ID']==v['路线ID']and orig==r['source']and re.fullmatch('[a-zA-Z0-9_-]+',orig)
  assert v['来源类型']=='公共步道'and v['年份']is None and v['国家或地区']=='法国'
  name=orig+'.gpx';assert v['运动依据']and v['组别或线路']and origin['下载地址'].startswith('https://')
  f=file(g,name)
  coarse=S.locate(r['coarse']);assert sha(coarse)==r['coarse_hash']
  b=coarse.read_bytes();validate108(b)
  a=np.frombuffer(b,'<f4').reshape(512,512)
  p,km=lib.points(raw)
  z=local98(p,tag,a);assert -30<z.min()<=z.max()<5000 and np.isfinite(z).all()
  if tag not in results:continue
  q=results[tag];fine=dest98(tag)
  assert q['key']==k and q['url']==r['url'] and q['sha']==sha(fine)==q['body']
  b=verify98(fine.read_bytes());v2=local98(p,tag,b)
  assert -30<v2.min()<=v2.max()<5000 and np.isfinite(v2).all()
  rows.append(dict(key=k,tag=tag,version=r['version'],route=r['gpx'],input=orig,stations=len(p),km=km,hash=q['sha'],other_invalid=q['bad']))
  if not writejob:continue
  if not f.exists():
   with f.open('xb')as out:out.write(raw.read_bytes())
  assert sha(f)==v['SHA256']
  why='仅追加同一原件的法国 IGN RGE ALTI 地面 WMS 整幅原始 BIL，标准分区 '+tag+'，CRS:84，1536×1536，步长 1/32400 度，北行在前，小端 Float32。与 512 网格同范围。全线约 10 米站位的四邻均有效。用于分辨率对照，不更改历史参考。'
  ref=dict(文件=fine.name,SHA256=q['sha'],来源=q['url'],发布机构='IGN',产品='RGE-ALTI',地区='法国',批次='20261226-188',关联依据=why)
  items.append(dict(来源类型=v['来源类型'],路线ID=v['路线ID'],来源编号=orig,年份=None,年份依据='公共步道无赛事届次',赛事或发布机构=v['赛事或发布机构'],组别或线路=v['组别或线路'],运动类型=v['运动类型'],运动依据=v['运动依据'],国家或地区='法国',已核对=True,文件=name,SHA256=v['SHA256'],来源页=origin.get('来源页')or origin['下载地址'],下载地址=origin['下载地址'],独立测绘=[ref]))
 print('verified stations',len(rows),sum(t['stations']for t in rows))
 if writejob:
  j=g/'job.json'
  if not j.exists():
   with j.open('x',encoding='utf8')as w:json.dump(dict(items=items),w,ensure_ascii=False,indent=1)
  assert load(j)==dict(items=items)
  save('细图对照交接98.csv',rows)
  print(len(items),sha(j),sha(H/'细图对照交接98.csv'))
if __name__=='__main__':prepare188('--job'in sys.argv)
~~~~~

## 后期/supply55.py

原文 SHA-256 e8084ba6001275b87ec14a535f1809bbbaef7853678d4bcaba3a4121142f6048

~~~~~python
from issuer55 import *
from urllib.parse import urlparse
S=lib.lib
def choose(n):
 d=load(H/'赛事待核55.json')
 return {59:[r for r in d['美国'] if not r['failed']],60:d['日本'][:12],61:d['日本'][12:]}[n]
def proof55(n):
 g=folder(n);stock=S.known()
 classif={r['版本ID']:r for r in S.lastindex('路线分类')}
 src={r['版本ID']:r for r in S.lastindex('路线来源')}
 items=[];out=[];paths=[];bad=[]
 for r in choose(n):
  prod={'日本':S.J,'美国':S.U}[r['country']]
  k=r['version'];id=r['key'];v=classif[k];page=r['page'];link=r['link']
  assert src[k]['来源编号']==id and src[k]['下载地址']==link and v['SHA256']==src[k]['路线摘要']==r['hash'] and v['来源类型']=='赛事原版' and v['运动类型']=='越野跑'
  assert v['年份依据']==r['yearBasis'] and str(v['年份'])==r['year']
  f=S.locate(v['目标路径']);assert sha(f)==r['hash'] and f.name.endswith('.gpx')
  evidence=[];local=f.name
  if r['name']=='Hardrock 100':
   page=pages54['hardrock'];local='HR100-Course-Clockwise.gpx'
   assert sha(file(g,local))==sha(f)
   evidence=[dict(来源=page,页面摘要=sha(file(g,'hardrock.html')),摘录='GPX File - Clockwise 2026 - Updated 7/5/26')]
  if r['name']=='High Lonesome 100':
   page='https://www.highlonesome100.com/course'
   assert urlparse(link).path in [x.get('href') for x in html.fromstring(file(g,'hi-course.html').read_bytes()).xpath('//a[@href]')]
   evidence=[dict(来源=page,页面摘要=sha(file(g,'hi-course.html')),摘录=urlparse(link).path)]
  assert all(u.startswith('https://') and not any(c in u for c in ['@','?','#']) for u in (page,link)),id
  tags,t,km,xy=S.gridset(f,prod)
  assert len(t)==r['samples'] and sorted(tags)==r['grids'] and abs(km-r['km'])<1e-7
  refs=[];valid=np.ones(len(t),bool)
  for tag,indices in tags.items():
   v0=stock[prod,tag];p=S.locate(v0['路径']);assert sha(p)==v0['SHA256']
   a=S.parse(prod,tag,p.read_bytes())
   for i,y,x in indices:valid[i]&=np.isfinite(a[y,x])
   refs.append(dict(资源路径=v0['路径'],关联依据='复核同摘要赛事原件约 10 米等距采样所需四邻，'+prod+' 格网 '+tag+'。仅补既有测绘关联，不变更原件版本和历史年份依据。'))
  if not valid.all():bad.append([id,int((~valid).sum())]);continue
  d={k:v[k] for k in ['来源类型','路线ID','赛事或发布机构','组别或线路','国家或地区','运动类型','运动依据','年份','年份依据','SHA256']}
  d.update(来源编号=id,来源页=page,下载地址=link,已核对=True,文件=local,独立测绘=refs,补充证据='既有原件仅补资源关联。原有年份依据不用于认定同届官方数据。')
  if evidence:d.update(证据=evidence)
  assert d['运动依据']
  items.append(d);paths.append((local,f));out.append(dict(key=id,version=k,hash=sha(f),samples=len(t),km=km,grids=sorted(tags),title=r['name'],event=r['event'],link=link))
 print(n,len(items),sum(r['samples'] for r in out),sum(len(r['grids']) for r in out),bad,flush=True)
 if '--job' not in sys.argv:return
 assert 0<len(items)<=20 and len(set(v['文件'] for v in items))==len(items)
 g.mkdir(exist_ok=True)
 for name,f in paths:
  assert Path(name).name==name and name.endswith('.gpx')
  dest=g/name;assert dest.resolve()==dest and dest.parent==g
  if not dest.exists():
   with dest.open('xb') as fp:fp.write(f.read_bytes())
  assert sha(dest)==sha(f)
 f=g/'job.json';doc=dict(items=items)
 if not f.exists():
  with f.open('x',encoding='utf8') as a:json.dump(doc,a,ensure_ascii=False,indent=1)
 assert load(f)==doc
 write(f'采集核对{n}.json',dict(inputs=out,excluded=bad,source=items[0]['国家或地区'],folder=g.name,hash=sha(f)))
 print(n,'verified',sha(f),flush=True)
if __name__=='__main__':
 for n in map(int,[i for i in sys.argv[1:] if i.isnumeric()]):proof55(n)
~~~~~

## 后期/survey174.py

原文 SHA-256 66f8a61ab6df3894ddd0429b79ba8ffa3f08e4d9299597e39785a490e08c6d61

~~~~~python
"""Reuse existing survey40 validation and switch the catalog source only at its published continuation."""
from fetch40 import *
from extra174 import group170,available174
from windows68 import exclusion68
def folder(n):
 assert n in [174,175]
 return group170(n)
from lxml import etree as xml
import cev37 as geo
def build(n):
 g=folder(n);a=load(H/f'候选{n}.json')
 docs=T/a['folder'];assert docs.resolve().parent==T
 assert sha(H/f'候选{n}.json')=={174:'ee75225f474180a383112eff4defd98c80096265d31bba3349a950c3e9f8515e',175:'c010f6be8c2ca9a1b2decacd117f1618a57d48405fb7b082125c6a586e6fe569'}[n]
 assert available174()[1][n][1]==a['doc']
 def table(k):
  f=file(group170(170)if k=='index'and n==175 else docs,k+'.json');assert sha(f)==a['doc'][k+'.json']['sha']
  return {x['id']:x for x in load(f)['results']}
 catalog=table('index');sports=table('practice')
 seen={v['SHA256'] for v in lib.lib.lastindex('路线分类')};existing={v['来源编号'] for v in lib.lib.lastindex('路线来源')}
 rows=[];bad=[]
 for r in a['routes']:
  k=r['key'];f=file(g,r['link'].split('/')[-1]);z=catalog[r['id']]
  assert z['gpx']==r['link'] and z['practice']==r['sport'] and z['name']['fr'].strip()==r['title']
  if not f.is_file() or k in existing or sha(f) in seen:bad.append([k,'missing/duplicate']);continue
  assert b'<!DOCTYPE'not in f.read_bytes().upper()
  tree=xml.parse(str(f),xml.XMLParser(no_network=True,resolve_entities=False))
  title=tree.findtext('.//{*}trk/{*}name','').removeprefix('[Trek] ').removeprefix('[Itinéraire] ').strip()
  if not title or title not in {s.strip() for s in z['name'].values() if s} or {t.tag.split('}')[-1] for t in tree.iter() if isinstance(t.tag,str)}-{'gpx','name','trk','trkpt','wpt','trkseg','desc','ele'}:bad.append([k,'title/tags']);continue
  try:
   tags,pts,km,xy=lib.lib.gridset(f,lib.lib.U);p,m=lib.points(f)
   assert not exclusion68(p).any()and km>=2 and abs(km*1000/r['length']-1)<=.03 and abs(m-km)<1e-6 and len(pts)==len(p)
  except (AssertionError,ValueError):bad.append([k,'geometry']);continue
  seen.add(sha(f));rows.append(dict(r,hash=sha(f),km=km,samples=len(p),grids=sorted(tags)))
 def address(k):
  i,j=map(int,k.split('_'));b=[q*512/10800 for q in (i,j,i+1,j+1)]
  assert -5<b[0]<9 and 42<b[1]<51.3
  return '<source-url> for s in b),WIDTH=512,HEIGHT=512,FORMAT='image/x-bil;bits=32'))
 def validate(b):
  assert len(b)==512*512*4
  z=np.frombuffer(b,'<f4')
  ok=np.isfinite(z)&(z>-500)&(z<5000)
  if not ok.all():
   print('invalid off-route cells',int((~ok).sum()),np.unique(z[~ok])[:4],flush=True)
   assert np.all(~np.isfinite(z[~ok])|(z[~ok]<=-9999))
  assert ok.any() and z[ok].min()<z[ok].max()
 geo.validate=validate
 geo.url=address;geo.folder=g
 tags=sorted({t for r in rows for t in r['grids']})
 geo.missing=[k for k in tags if address(k) not in geo.existing and not geo.grid(k).is_file()]
 print('routes',len(rows),bad,'tiles',len(tags),'need',len(geo.missing),flush=True)
 assert 0<len(rows)<=20
 locked=dict(inputs=rows,excluded=bad,source=a['source'],folder=g.name,tiles=tags)
 if not (H/f'采集核对{n}.json').exists():write(f'采集核对{n}.json',locked)
 assert load(H/f'采集核对{n}.json')==locked
 if '--get' in sys.argv:geo.download()
 if '--job' not in sys.argv:return
 def ev(k,s):
  meta=a['doc'][k+'.json'];return dict(来源=meta['url'],页面摘要=meta['sha'],摘录=json.dumps(s,ensure_ascii=False,separators=(',',':')))
 items=[]
 cover=[]
 for r in rows:
  refs=[]
  masks,points,km,xy=lib.lib.gridset(file(g,r['link'].split('/')[-1]),lib.lib.U)
  valid=np.ones(len(points),bool)
  for t in r['grids']:
   u=address(t);why='法国 IGN Géoplateforme 高程 WMS，RGE ALTI 区域，格网 '+t+'。CRS:84，512×512，步长 1/10800 度，像元中心，Float32 小端 BIL 原响应，首行北。按约 10 米原线核对四邻，批次为采集标识。'
   if u in geo.existing:
    v=geo.existing[u];f=lib.lib.locate(v['路径']);assert sha(f)==v['SHA256'];refs.append(dict(资源路径=v['路径'],关联依据=why))
   else:
    f=geo.grid(t);assert f.resolve().parent==g and f.is_file(),t
    refs.append(dict(文件=f.name,SHA256=sha(f),来源=u,发布机构='IGN',产品='RGE-ALTI',地区='法国',批次='20261226-'+str(n),关联依据=why))
   geo.validate(f.read_bytes())
   arr=np.frombuffer(f.read_bytes(),'<f4').reshape(512,512)
   for idx,iy,ix in masks[t]:
    b=arr[iy,ix]
    valid[idx]&=np.isfinite(b)&(b>-500)&(b<5000)
  cover.append(dict(key=r['key'],samples=len(valid),valid=int(valid.sum()),gaps=int((~valid).sum())))
  if not valid.all():print('reference gaps',r['key'],int((~valid).sum()),flush=True)
  v=catalog[r['id']];s=sports[r['sport']]
  items.append(dict(来源类型='公共步道',来源编号=r['key'],赛事或发布机构=a['agency'],组别或线路=r['title'],国家或地区='法国',运动类型=a['sports'][str(r['sport'])],运动依据='发布机构 Geotrek practice='+str(r['sport'])+' / '+s['name']['fr'],年份=None,年份依据='公共步道无赛事届次',来源页=a['doc']['index.json']['url'],下载地址=r['link'],文件=r['link'].split('/')[-1],SHA256=r['hash'],已核对=True,证据=[ev('index',v),ev('practice',s)],补充证据='Geotrek '+r['key']+' 目录长度 '+str(r['length'])+' 米。',独立测绘=refs))
 save(f'逐点覆盖{n}.csv',cover)
 f=g/'job.json'
 if not f.exists():
  with f.open('x',encoding='utf8') as stream:json.dump(dict(items=items),stream,ensure_ascii=False,indent=1)
 assert load(f)==dict(items=items)
 print('verified',sha(f),len(items),sum(len(z['独立测绘']) for z in items))
if __name__=='__main__':build(int(sys.argv[1]))
~~~~~

## 后期/survey179.py

原文 SHA-256 1b8087f037ce22887aa7f07b34d9774a6915980b83a1e77a17cd6c371f264043

~~~~~python
"""Reuse existing survey40 validation and switch the catalog source only at its published continuation."""
from fetch40 import *
from bike179 import group170,docs179,PROVIDERS
from windows68 import exclusion68
def folder(n):
 assert n in PROVIDERS
 return group170(n)
from lxml import etree as xml
import cev37 as geo
def build(n):
 g=folder(n);a=load(H/f'候选{n}.json')
 docs=T/a['folder'];assert docs.resolve().parent==T
 assert a['script']==sha(H/'bike179.py')
 proper,_,_,sp=docs179(n)
 assert proper['doc']==a['doc']and proper['sports']==a['sports']and a['practice']==sp
 def table(k):
  f=file(group170(170)if k=='index'and n==186 else docs,k+'.json');assert sha(f)==a['doc'][k+'.json']['sha']
  return {x['id']:x for x in load(f)['results']}
 catalog=table('index');sports=table('practice')
 seen={v['SHA256'] for v in lib.lib.lastindex('路线分类')};existing={v['来源编号'] for v in lib.lib.lastindex('路线来源')}
 rows=[];bad=[]
 for r in a['routes']:
  k=r['key'];f=file(g,r['link'].split('/')[-1]);z=catalog[r['id']]
  assert z['gpx']==r['link'] and z['practice']==r['sport'] and z['name']['fr'].strip()==r['title']
  if not f.is_file() or k in existing or sha(f) in seen:bad.append([k,'missing/duplicate']);continue
  assert b'<!DOCTYPE'not in f.read_bytes().upper()
  tree=xml.parse(str(f),xml.XMLParser(no_network=True,resolve_entities=False))
  title=tree.findtext('.//{*}trk/{*}name','').removeprefix('[Trek] ').removeprefix('[Itinéraire] ').strip()
  if not title or title not in {s.strip() for s in z['name'].values() if s} or {t.tag.split('}')[-1] for t in tree.iter() if isinstance(t.tag,str)}-{'gpx','name','trk','trkpt','wpt','trkseg','desc','ele'}:bad.append([k,'title/tags']);continue
  try:
   tags,pts,km,xy=lib.lib.gridset(f,lib.lib.U);p,m=lib.points(f)
   assert not exclusion68(p).any()and km>=2 and abs(km*1000/r['length']-1)<=.03 and abs(m-km)<1e-6 and len(pts)==len(p)
  except (AssertionError,ValueError):bad.append([k,'geometry']);continue
  seen.add(sha(f));rows.append(dict(r,hash=sha(f),km=km,samples=len(p),grids=sorted(tags)))
 def address(k):
  i,j=map(int,k.split('_'));b=[q*512/10800 for q in (i,j,i+1,j+1)]
  assert -5<b[0]<9 and 42<b[1]<51.3
  return '<source-url> for s in b),WIDTH=512,HEIGHT=512,FORMAT='image/x-bil;bits=32'))
 def validate(b):
  assert len(b)==512*512*4
  z=np.frombuffer(b,'<f4')
  ok=np.isfinite(z)&(z>-500)&(z<5000)
  if not ok.all():
   print('invalid off-route cells',int((~ok).sum()),np.unique(z[~ok])[:4],flush=True)
   assert np.all(~np.isfinite(z[~ok])|(z[~ok]<=-9999))
  assert ok.any() and z[ok].min()<z[ok].max()
 geo.validate=validate
 geo.url=address;geo.folder=g
 tags=sorted({t for r in rows for t in r['grids']})
 geo.missing=[k for k in tags if address(k) not in geo.existing and not geo.grid(k).is_file()]
 print('routes',len(rows),bad,'tiles',len(tags),'need',len(geo.missing),flush=True)
 assert 0<len(rows)<=20
 locked=dict(inputs=rows,excluded=bad,source=a['source'],folder=g.name,tiles=tags)
 if not (H/f'采集核对{n}.json').exists():write(f'采集核对{n}.json',locked)
 assert load(H/f'采集核对{n}.json')==locked
 if '--get' in sys.argv:geo.download()
 if '--job' not in sys.argv:return
 def ev(k,s):
  meta=a['doc'][k+'.json'];return dict(来源=meta['url'],页面摘要=meta['sha'],摘录=json.dumps(s,ensure_ascii=False,separators=(',',':')))
 items=[]
 cover=[]
 for r in rows:
  refs=[]
  masks,points,km,xy=lib.lib.gridset(file(g,r['link'].split('/')[-1]),lib.lib.U)
  valid=np.ones(len(points),bool)
  for t in r['grids']:
   u=address(t);why='法国 IGN Géoplateforme 高程 WMS，RGE ALTI 区域，格网 '+t+'。CRS:84，512×512，步长 1/10800 度，像元中心，Float32 小端 BIL 原响应，首行北。按约 10 米原线核对四邻，批次为采集标识。'
   if u in geo.existing:
    v=geo.existing[u];f=lib.lib.locate(v['路径']);assert sha(f)==v['SHA256'];refs.append(dict(资源路径=v['路径'],关联依据=why))
   else:
    f=geo.grid(t);assert f.resolve().parent==g and f.is_file(),t
    refs.append(dict(文件=f.name,SHA256=sha(f),来源=u,发布机构='IGN',产品='RGE-ALTI',地区='法国',批次='20261226-'+str(n),关联依据=why))
   geo.validate(f.read_bytes())
   arr=np.frombuffer(f.read_bytes(),'<f4').reshape(512,512)
   for idx,iy,ix in masks[t]:
    b=arr[iy,ix]
    valid[idx]&=np.isfinite(b)&(b>-500)&(b<5000)
  cover.append(dict(key=r['key'],samples=len(valid),valid=int(valid.sum()),gaps=int((~valid).sum())))
  if not valid.all():print('reference gaps',r['key'],int((~valid).sum()),flush=True)
  v=catalog[r['id']];s=sports[r['sport']]
  items.append(dict(来源类型='公共步道',来源编号=r['key'],赛事或发布机构=a['agency'],组别或线路=r['title'],国家或地区='法国',运动类型=a['sports'][str(r['sport'])],运动依据='发布机构 Geotrek practice='+str(r['sport'])+' / '+s['name']['fr'],年份=None,年份依据='公共步道无赛事届次',来源页=a['doc']['index.json']['url'],下载地址=r['link'],文件=r['link'].split('/')[-1],SHA256=r['hash'],已核对=True,证据=[ev('index',v),ev('practice',s)],补充证据='Geotrek '+r['key']+' 目录长度 '+str(r['length'])+' 米。',独立测绘=refs))
 save(f'逐点覆盖{n}.csv',cover)
 f=g/'job.json'
 if not f.exists():
  with f.open('x',encoding='utf8') as stream:json.dump(dict(items=items),stream,ensure_ascii=False,indent=1)
 assert load(f)==dict(items=items)
 print('verified',sha(f),len(items),sum(len(z['独立测绘']) for z in items))
if __name__=='__main__':build(int(sys.argv[1]))
~~~~~

## 后期/terms191.py

原文 SHA-256 52d530acbfa14761965dd1a21434c15dfae62d3e3d393c26f1d4bada90e2aeb6

~~~~~python
"""Lists and copyright notices linked from the checked home pages. No personal or route information."""
from low189 import *
from fetch40 import load,sha,H
from urllib.parse import urljoin,urlsplit
from lxml import html
def proposals191():
 sources={189:dict(staat=['/disclaimer','/uit-in-de-natuur/routes'],natuur=['/disclaimer','/routes'],fr=['https://www.friesland.nl/nl/colofon','/nl/routes/1131677394/stiens-feinsum-koarnjum-rondjes-om-de-kerken'],utr=['/route-informatie','/de-mooiste-wandelroutes'],brabant=['/nl/colofon/algemene-voorwaarden','/nl/routes-in-brabant/wandelen-in-brabant'],pdok=['/open-data'],wandel=['/disclaimer/','/wandelroutes/']),190:dict(opendata=['/fr/docapi/','/fr/pages/api-tutorial'],walk=['/explore-nature/hiking-through-eislek'],south=['/hiking'],cl=['/get-to-know-luxembourg/cfl-hiking-trail-manternacher-fiels'])}
 data=[{},{}]
 for n,entries in sources.items():
  m=load(H/f'供给查询{n}.json')
  for name,links in entries.items():
   r=m[name];page=group170(n)/r['file'];assert sha(page)==r['sha']
   actual=html.fromstring(page.read_bytes()).xpath('//a/@href')
   for i,link in enumerate(links):
    url=urljoin(r['url'],link);assert link in actual and urlsplit(url).hostname==urlsplit(r['url']).hostname
    data[i][name+str(i)]=url
 return data
if __name__=='__main__':
 web.input125=group170
 for i,entries in enumerate(proposals191()):web.browse134(191+i,entries)
~~~~~

## 后期/test85.py

原文 SHA-256 65bc89fb3ff8ae48c39487efc965283a315e6e7facb42ebfe2d941b87aa6093f

~~~~~python
"""Independent scalar piecewise integration and plateau tests for the two resolution attribution."""
from turn85 import *
def brute(a,b):
 out=np.zeros((len(a),2))
 for i in range(1,len(a)-1):
  points={0.,1.}
  for j in [i,i+1]:
   u=a[j]-a[j-1];v=b[j]-b[j-1]
   if u!=v and 0<u/(u-v)<1:points.add(u/(u-v))
  points=sorted(points)
  for x,y in zip(points,points[1:]):
   t=(x+y)*.5;v=t*b+(1-t)*a
   s=(int(np.sign(v[i]-v[i-1]))-int(np.sign(v[i+1]-v[i])))/2
   if s:out[i,int(s<0)]+=(b[i]-a[i])*s*(y-x)
 return out
def trial(a,b):
 i,s,d=fractions(a,b);m=np.zeros((len(a),2));np.add.at(m,(i,s),d)
 check(m,brute(a,b))
 j,r,t=fractions(a[::-1],b[::-1]);v=np.zeros_like(m);np.add.at(v,(j,r),t);check(m,v[::-1])
 j,r,t=fractions(b,a);v=np.zeros_like(m);np.add.at(v,(j,r),t);check(m,-v)
 j,r,t=fractions(-a,-b);v=np.zeros_like(m);np.add.at(v,(j,r),t);check(m,v[:,::-1])
def demo85():
 for t in [7,8,20]:
  a=np.arange(t,dtype='f8');trial(a,a);trial(a,a*0+np.linspace(0,t-1,t));trial(a*0,a*0)
 a=np.array([0.,0.,0.,2.,0.,0.,0.]);b=-a
 trial(a,b)
 j,s,r=fractions(a,b);check(r,[-2.,2.])
 z=np.interp(np.arange(13)/2,np.arange(7),a)
 for f in [1,2]:
  near,n=mask(z,f);assert n==[1,0]and np.where(near[0])[0].tolist()==list(range(1,6))
 for x,y in [(a,2*a),(a,b),(b,a),(a,a),(a,a*0)]:
  q,_=examine(x,y,z,{})
  check(q['delta'],abs(abs(y[3])-2)-abs(abs(x[3])-2))
 rng=np.random.default_rng(20261226)
 for k in range(512):
  a,b=rng.integers(-5,6,size=(2,int(rng.integers(7,21)))).astype('f8');b[[0,-1]]=a[[0,-1]]
  trial(a,b);z=rng.integers(-2,3,size=len(a)*2-1).astype('f8')
  p,_=examine(a,b,z,{});q,_=examine(a[::-1],b[::-1],z[::-1],{})
  for kk in p:check(p[kk],q[kk])
  for n in [1,2]:
   h,ct=mask(z,n);v,rt=mask(z[::-1],n);assert np.array_equal(h,v[:,::-1])and ct==rt
 print('passed',512,'ties, flat, reflection, reversal, exchange, subintervals')
if __name__=='__main__':demo85()
~~~~~

## 后期/tile174.py

原文 SHA-256 a4d4d8bd46c66d14b3e619aa397c5afd19b8ca85665c9782b88637c15ca1e68f

~~~~~python
"""One 256 x 256 published WMS response. Same native spacing and registered centres, explicit provenance."""
from rasters174 import folder174
from rasters108 import *
from urllib.parse import urlencode
KEY174='50819'
NAME174='rgealti_256_28800_483584.bin'
X174,Y174=56*512+128,944*512+256
assert (X174,Y174)==(28800,483584)
def url174():
 return '<source-url> v in [X174,Y174,X174+256,Y174+256]),WIDTH=256,HEIGHT=256,FORMAT='image/x-bil;bits=32'))
def tile174():
 f=H/'单格核对174.json';d=load(f)
 assert d['tile']=='56_944'and d['invalid']and d['origin']==url108('56_944')
 g=folder174(174);dest=file(g,NAME174)
 r,=[v for v in load(H/'采集核对174.json')['inputs']if '56_944'in v['grids']]
 src=file(g,r['link'].split('/')[-1]);assert sha(src)==r['hash']and r['key']==KEY174
 masks,points,km,_=lib.lib.gridset(src,lib.lib.U)
 assert set(masks)=={'56_944'}
 y=np.hstack([a[1]for a in masks['56_944']]);x=np.hstack([a[2]for a in masks['56_944']])
 assert y.min()>=0 and y.max()<256 and x.min()>=128 and x.max()<384
 s=requests.Session();s.auth=lambda r:r
 rr=s.get('https://data.geopf.fr/robots.txt',allow_redirects=False,timeout=(12,30))
 assert rr.status_code in (200,404)
 bot=rp.RobotFileParser();bot.parse(rr.text.splitlines()if rr.status_code==200 else [])
 urls=[url174(),d['origin']];assert all(bot.can_fetch('*',u)for u in urls)
 def get(u,n):
  time.sleep(max(4.,bot.crawl_delay('*')or 0.))
  with s.get(u,allow_redirects=False,timeout=(20,135),stream=True)as res:
   assert res.status_code==200 and 'image/x-bil'in res.headers.get('Content-Type','')
   raw=res.raw.read(n*n*4+1,decode_content=True);assert len(raw)==n*n*4
   return raw,np.frombuffer(raw,'<f4').reshape(n,n)
 body,a=get(urls[0],256)
 ok=lambda z:np.isfinite(z)&(z>-500)&(z<5000)
 valid=ok(a);clean=bool(valid.all()and a.max()>a.min())
 info=dict(key=KEY174,origin=urls[0],route=r['hash'],before=sha(f),plan=sha(H/'细格登记174.md'),script=sha(H/'tile174.py'),count=len(body),valid=int(valid.sum()),sha=hashlib.sha256(body).hexdigest(),verified=False)
 if clean:
  blob,b=get(urls[1],512);same=hashlib.sha256(blob).hexdigest()==d['sha']
  z=b[y,x];a0=a[y,x-128];valid=bool(ok(z).all()and ok(a0).all())
  diff=float(abs(z-a0).max())if valid else None
  info.update(parent_match=same,center=valid,error_m=diff,verified=bool(same and valid and diff<=.001))
  if info['verified']:
   with dest.open('xb')as w:w.write(body)
   assert sha(dest)==info['sha']
 write('细格核对174.json',info)
 print('valid',info['valid'],info.get('parent_match'),info.get('error_m'),info['verified'],sha(H/'细格核对174.json'))
if __name__=='__main__':tile174()
~~~~~

## 后期/trace85.py

原文 SHA-256 97a4e09dddd30049a6ae073a5c2e9a260ac25a322db4f4145cf46b3dbc9bbb7e

~~~~~python
"""Post-decision analysis, reading frozen curves from four adjacent archives. No training, no raw input."""
from turn85 import *
from test85 import demo85
from time import perf_counter
from functools import lru_cache
LOCK='e855cedd7827703854b6d8afd6b3eaff3aefb5667bd46249f180e4d7e3c4a340'
PACKS={15:(69,'7d0bd33b25bfe08671d03ed9f9101fd00bc9374cc58815f632fa77de6be72e61'),16:(72,'45a032468827001e7a6679cb548c2cb520d5dcf4af614ed39ec05eb9675e9e39'),17:(77,'35fcd89f2b6a4be1fc78f6415d14a96d6de82832e081c06fef366f3f1d1f9413'),18:(80,'d66eb9319ee2feac153be79c56e9c69ef25f74f5e4600e13904c435aab357a4b')}
SEEDS=['4231','4321','4379']
def source(k):return D/('1.5.0研究-'+str(k))
@lru_cache(None)
def files(k):
 n,code=PACKS[k];p=source(k)/f'研究清单{n}.json'
 assert sha(p)==code
 return doc(p)
@lru_cache(None)
def path(k,name):
 p=source(k)/name
 assert p.resolve().parent==source(k)and sha(p)==files(k)[name],name
 return p
def read(k,name):
 with path(k,name+'.csv').open(encoding='utf-8-sig')as f:return list(csv.DictReader(f))
def labels(k,name):return doc(path(k,name+'.json'))['tags']
def data(k,name):
 with np.load(path(k,name+'.npz'),allow_pickle=False)as f:return {key:f[key]for key in f}
def prepared():
 assert sha(H/'转折分解85.md')==LOCK
 for k in PACKS:files(k)
 docs=['转折分解85.md','turn85.py','test85.py','trace85.py','summarize85.py']
 return dict(design=LOCK,inputs={str(k):h for k,(_,h)in PACKS.items()},files={name:sha(H/name)for name in docs},seeds=SEEDS)
def sign(f,a):
 with f.open('x',encoding='utf8',newline='\n')as s:json.dump(a,s,ensure_ascii=False,indent=1,allow_nan=False)
 print(f.name,sha(f),flush=True)
def lock():
 demo85();sign(H/'转折设计85.json',prepared())
def main85():
 index=doc(path(15,'扩样折52.json'))['rows']
 cfg=doc(path(15,'空间冻结65.json'))
 truth=[]
 for name,h in cfg['geometry'].items():
  fp=path(15,name);assert files(15)[name]==h
  with np.load(fp,allow_pickle=False)as bank:
   truth.extend(bank['z'+str(i)]for i in range(sum(k.startswith('p')for k in bank)))
 assert len(truth)==len(index)==1297
 tags=labels(18,'回放方案76');prev=labels(16,'回放设计72')
 persist={r['key'] for r in read(18,'可达逐线80')if r['area']=='hard'and r['persist']=='1'}
 assert len(persist)==37
 comp={(r['dem'],int(r['split']),int(r['i']),r['method']):r for r in read(18,'新旧逐线76')}
 assert len(comp)==34956
 old={s:data(15,'剖面65s'+s)for s in SEEDS}
 for j,r in enumerate(cfg['splits']):
  for lab in ('JAXA','NASA'):
   inputs=data(18,lab+'整线76_'+str(j))
   if lab=='NASA':oldn=data(16,'单源预测72_'+str(j))
   for i in r['test']:
    v=index[i];k=v['key'];record=dict(topic='main',region=r['area'],cohort='main',fold=j,dem=lab,key=k,group=v['group'],km=v['km'],level=v['level'],persist=int(k in persist))
    y=dict(zip(tags,inputs[str(i)],strict=True))
    for seed in SEEDS:
     method='65s'+seed
     y[method]=old[seed][str(j)+'_'+str(i)]if lab=='JAXA'else oldn[str(i)][prev.index(method)]
    a={t:comp[lab,j,i,t]for t in y}
    assert all(q['key']==k and q['region']==r['area']and q['group']==v['group']and q['level']==v['level'] for q in a.values())
    yield record,y,truth[i],a
def extra85():
 for code,count in [('79',26),('81',36),('96',2),('102',15)]:
  rec=read(18,'新增网络逐线79'if code=='79'else'短线明细'+code)
  assert len(rec)==20*count
  for lab in ('JAXA','NASA'):
   if code=='79':
    y=data(18,lab+'外部79');tags=labels(18,'外部输入79')
    pri={};ground={}
    for region,run in [('美国','74'),('日本','77')]:
     ground.update(data(17,region+'地面'+run))
     tt=labels(17,lab+region+run)
     for key,heights in data(17,lab+region+run).items():
      pri[key]={t:q for t,q in zip(tt,heights,strict=True)if t.startswith('65s')}
   else:
    y=data(18,lab+'短线'+code);tags=labels(18,'短线方案'+code)
    ground=data(16,'增量地面71')if code=='81'else data(18,'短线参考'+code)
   assert len(y)==count
   for key,v in y.items():
    a={r['method']:r for r in rec if r['key']==key and r['dem']==lab}
    p=a['base'];assert len(a)==10
    z=ground[key];z=z[1]if code=='96'else z
    region=p['region']if code in ('79','96')else '71'if code=='81'else'SBU'
    cohort=p.get('cohort','one'if code=='96'else p['region'])
    record=dict(topic=code,region=region,cohort=cohort,fold=int(p['fold']),dem=lab,key=key,group=p['group'],km=float(p['km']),level=p['level'],persist=0)
    pred=dict(zip(tags,v,strict=True))
    if code=='79':pred.update(pri[key])
    yield record,pred,z,a
def go(lock):
 f=H/'转折设计85.json'
 assert sha(f)==lock and doc(f)==prepared()
 t=perf_counter();cnt=0;lines=0;atoms=0
 full=H/'转折逐线85.csv';hard=H/'困难转折85.csv'
 with full.open('x',encoding='utf-8-sig',newline='')as ff,hard.open('x',encoding='utf-8-sig',newline='')as fp:
  dw=None;e=csv.writer(fp);e.writerow('row key dem seed compare i km type matched20 matched10 delta_t delta_e'.split())
  for stream in (main85,extra85):
   for info,y,z,idx in stream():
    sizes={str(n*10):mask(z,n)for n in [1,2]}
    for seed in SEEDS:
     candidate='76Ss'+seed
     for ref,g in [('65s','L'),('76Cs','C')]:
      old=ref+seed
      rr=dict(row=lines,**info,seed=seed,compare=g)
      rec,parts=examine(y[old],y[candidate],z,rr,sizes)
      for tag,which in [(candidate,'new'),(old,'old')]:
       a=idx[tag];check(rec[which+'_error'],float(a['meter']));check(rec[which+'_curve'],float(a['curvature']))
       check(rec[which+'_t'],.5*(float(a['up'])+float(a['down'])));check(rec['gold'],.5*(float(a['gold_up'])+float(a['gold_down'])))
      if dw is None:dw=csv.DictWriter(ff,list(rec));dw.writeheader()
      dw.writerow(rec)
      if info['region']=='hard':
       i,side,d,v,h=parts
       for ix,s,dt,de,a,b in zip(i,side,d,v,h['20'],h['10'],strict=True):
        e.writerow([lines,info['key'],info['dem'],seed,g,ix,ix*info['km']/(rec['n']-1),'peak'if s==0 else'valley',int(a),int(b),dt,de]);atoms+=1
      lines+=1
    cnt+=1
    if cnt%500==0:print(cnt,lines,atoms,round(perf_counter()-t,2),flush=True)
 assert cnt==4042 and lines==24252
 sign(H/'转折明细冻结85.json',dict(design=lock,records=cnt,lines=lines,atoms=atoms,files={q.name:sha(q)for q in [full,hard]}))
if __name__=='__main__':
 if not __debug__:raise RuntimeError('assertions required')
 if '--lock'in sys.argv:lock()
 else:go(sys.argv[1])
~~~~~

## 后期/turn85.py

原文 SHA-256 56196cb8f7f48e7ba56fc958293bd4fa45513f6978de5a21eee6d18f6fa97a2c

~~~~~python
"""Allocate change in variation exactly to extrema of the linear interpolation between two fixed profiles."""
from pathlib import Path
import hashlib,json,csv,sys
from collections import defaultdict,Counter
import numpy as np
from scipy.signal import find_peaks
H=Path(__file__).resolve().parent
D=Path('<local-path>')if '--local'in sys.argv else H.parent
P=D/'1.5.0研究-18'
def sha(f):
 with f.open('rb')as s:return hashlib.file_digest(s,'sha256').hexdigest()
def doc(f):return json.loads(f.read_bytes())
def first(a,b):return np.abs(a-b).max(initial=0.)
def check(a,b,eps=1.e-7):
 assert np.isfinite(a).all()and np.isfinite(b).all()and np.all(abs(np.asarray(a)-np.asarray(b))<eps),(a,b)
def mask(z,n):
 # Peak positions expressed in half-station units, including even plateaux.
 y=z if n==1 else z[::2]
 k=3 if n==2 else 6
 ncol=(len(z)+1)//2
 near=[];counts=[]
 for sign in (1.,-1.):
  x=sign*y;_,attr=find_peaks(x,plateau_size=1)
  a=attr['left_edges'];b=attr['right_edges'];m=a+b
  mid=m[(m>=2*k)&(m<=2*(len(x)-k-1))]
  j=mid//2;pos=np.arange(k)[None,:]
  u=x[(j-k+mid%2)[:,None]+pos]
  v=x[(j+k)[:,None]-pos]
  h=x[j]
  ix=mid[(np.maximum(u.max(axis=1),v.max(axis=1))<=h)&(h-np.maximum(u.min(axis=1),v.min(axis=1))>=1.)]
  # Distances in half survey-grid units. A predicted step spans two 10 m grid points.
  xx=np.zeros(ncol+1,np.int32)
  low=np.maximum((n*ix-8+3)//4,0);high=np.minimum((n*ix+8)//4+1,ncol)
  np.add.at(xx,low,1);np.add.at(xx,high,-1)
  near.append(np.cumsum(xx)[:ncol]>0)
  counts.append(len(ix))
 return np.stack(near),counts
def secant(a,b):
 if a>=0 and b>=0:return 1. if a+b>0 else 0.
 if a<=0 and b<=0:return -1.
 return (abs(b)-abs(a))/(b-a)
def fractions(a,b):
 assert len(a)==len(b)and a.ndim==b.ndim==1 and len(a)>=3
 assert a[0]==b[0]and a[-1]==b[-1]
 u=np.diff(a);v=np.diff(b);dx=b[1:-1]-a[1:-1]
 rev=((u<0)&(v>0))|((u>0)&(v<0))
 change=np.divide(abs(u),abs(u)+abs(v),out=np.zeros_like(u),where=rev)
 r,s=change[:-1],change[1:]
 l=np.minimum(r,s);h=np.maximum(r,s)
 peak=np.zeros_like(dx);trough=np.zeros_like(dx)
 for midpoint,width in [(l/2,l),((l+h)/2,h-l),((h+1)/2,1-h)]:
  sg0=np.sign((1-midpoint)*u[:-1]+midpoint*v[:-1])
  sg1=np.sign((1-midpoint)*u[1:]+midpoint*v[1:])
  factor=(sg0-sg1)*(.5*width)
  peak+=np.maximum(factor,0);trough+=np.maximum(-factor,0)
 assert np.max(peak+trough)<1.+1.e-12
 # Independent sign integral of each edge.
 edge=np.sign(u+v)
 edge[rev]=(abs(v[rev])-abs(u[rev]))/(v[rev]-u[rev])
 check(peak-trough,.5*(edge[:-1]-edge[1:]),1.e-10)
 ix,side=np.where(np.column_stack([peak,trough])>0)
 dt=dx[ix]*np.where(side==0,peak[ix],-trough[ix])
 keep=dt!=0.;ix=ix[keep];side=side[keep];dt=dt[keep]
 q=dt.sum()
 check(q,0.5*(abs(v).sum()-abs(u).sum()))
 check(q,v.clip(min=0).sum()-u.clip(min=0).sum())
 check(q,(-v).clip(min=0).sum()-(-u).clip(min=0).sum())
 return ix+1,side,dt
def examine(a,b,z,info,labels=None):
 assert len(z)==2*len(a)-1
 if labels is None:labels={str(n*10):mask(z,n)for n in (1,2)}
 i,pol,d=fractions(a,b)
 aa=np.diff(a);bb=np.diff(b);ref=np.diff(z)
 raw0=abs(aa).sum()/2;raw1=abs(bb).sum()/2;gold=abs(ref).sum()/2
 x,y=raw0-gold,raw1-gold
 sec=secant(x,y);contrib=sec*d
 def error(p):return max(abs(p.clip(min=0).sum()-ref.clip(min=0).sum()),abs((-p).clip(min=0).sum()-(-ref).clip(min=0).sum()))
 e0=error(aa);e1=error(bb);de=e1-e0
 check(de,contrib.sum());check(de,abs(y)-abs(x))
 c0=a-z[::2];c1=b-z[::2]
 def curve(t):return np.mean(abs(t[:-6]+t[6:]-2*t[3:-3]))
 ret=dict(**info,n=len(a),changes=len(i),gold=gold,old_t=raw0,new_t=raw1,old_error=e0,new_error=e1,sec=sec,cross=int(x*y<0),delta_t=y-x,delta=de,old_curve=curve(c0),new_curve=curve(c1),curve=curve(c1)-curve(c0))
 hits={}
 for size,(m,counts)in labels.items():
  found=m[pol,i];hits[size]=found
  ret['peaks'+size],ret['troughs'+size]=counts
  for key,test in [('yes',found),('no',~found)]:
   name=key+size
   dd=d[test];vv=contrib[test]
   ret.update({name+'_n':len(dd),name+'_T':dd.sum(),name+'_raise':dd[dd>0].sum(),name+'_reduce':dd[dd<0].sum(),name:vv.sum(),name+'_harm':vv[vv>0].sum(),name+'_help':vv[vv<0].sum()})
  check(ret['yes'+size]+ret['no'+size],de)
  check(ret['yes'+size+'_T']+ret['no'+size+'_T'],y-x)
  ret['cancel'+size]=int(ret['yes'+size]<-1.e-6 and ret['no'+size]>1.e-6)
  ret['opposite'+size]=int(ret['yes'+size]>1.e-6 and ret['no'+size]<-1.e-6)
 return ret,(i,pol,d,contrib,hits)
~~~~~

## 后期/us128.py

原文 SHA-256 74ff500aaaa8847e331d771d2beb404a84b27b39295d1e940da579eb4913d556

~~~~~python
"""VHTRC selected dated 2026 event pages already found by the previous survey."""
from public125 import *
from lxml import etree
def go128():
 g=input125(128);g.mkdir(exist_ok=True)
 known={v.get('下载地址')for v in lib.lib.lastindex('路线来源')}
 records=[]
 for key in ['bf','pbj']:
  u='https://new.vhtrc.org/events/'+key
  src=file(C,'us75_'+key+'.html');pg=html.fromstring(src.read_bytes().decode('utf8'))
  canonical=pg.xpath('//link[@rel="canonical"]/@href')or pg.xpath('//meta[@property="og:url"]/@content')
  from uswalk75 import map75
  assert (u in canonical or not canonical) and map75()['new.vhtrc.org'][u]==src.name
  body=pg.xpath('//main')[0]
  word=' '.join(body.text_content().split())
  stamp='Date Sat Dec 26, 2026'if key=='bf'else'Date TBD (last held Oct 24, 2026)'
  assert stamp in word and 'GPX file Download' in word
  url,=set(v for v in body.xpath('//a/@href') if v.endswith('.gpx'))
  assert re.fullmatch(re.escape('https://new.vhtrc.org/media/pages/events/'+key+'/')+'[0-9a-z-]+/[a-z0-9-]+[.]gpx',url)
  if url in known:continue
  dest=file(g,key+'.html')
  if not dest.exists():
   with dest.open('xb')as fp:fp.write(src.read_bytes())
  assert sha(dest)==sha(src)
  records.append(dict(key='VHTRC-'+key.upper()+'-2026',url=url,page=u,name=url.split('/')[-1],source=dest.name,sha=sha(dest),evidence=word[word.index(stamp):word.index(stamp)+195]))
 if records:download(g,{v['url']:v['name']for v in records},delay=3.)
 for r in records:
  path=file(g,r['name'])
  if not path.exists():continue
  q=etree.parse(str(path),etree.XMLParser(no_network=True,resolve_entities=False))
  r['raw']=sha(path);r['title']=q.findtext('.//{*}trk/{*}name','')
  r['segments']=len(q.findall('.//{*}trkseg'));r['dates']=sorted(set((v.text or '')[:10] for v in q.findall('.//{*}time')))[:3]
  try:
   masks,pts,km,xy=lib.lib.gridset(path,lib.lib.U)
   r['tiles']=sorted(masks);r['km']=km
  except (AssertionError,ValueError):r['km']=None
  print({k:r[k]for k in ('key','title','segments','dates','km','evidence')},flush=True)
 write('美国赛事128.json',dict(items=records))
if __name__=='__main__':go128()
~~~~~

## 后期/valencia60.py

原文 SHA-256 8958631a036d0cbf30e90de8d782169db0277cf0d5c17f56c0312480b4465656

~~~~~python
from walk60 import *
from urllib.parse import urlsplit
import shutil
office='https://senders.femecv.com'
def gpx(doc):
 tracks=[k.get('href') for k in doc.xpath('//a[@href]') if k.get('href').lower().endswith('.gpx')]
 return [u for u in dict.fromkeys(tracks) if re.fullmatch('https://femecv[.]blob[.]core[.]windows[.]net/publico/gpx/[a-zA-Z0-9_-]{2,69}[.][gG][pP][xX]',u)]
def initial():
 f=folder(65);f.mkdir(exist_ok=True)
 m=load(H/'可查站点60.json')
 u=office+'/es/senderos/index'
 assert u.removeprefix(office) in file(C,'femecv.html').read_text('utf8')
 x={u:'index.html'}
 for n in range(2):
  k='femecv'+str(n);s=file(C,k+'.html');dest=file(f,k+'.html')
  if not dest.exists():
   with dest.open('xb') as fp:fp.write(s.read_bytes())
  assert sha(s)==sha(dest) and m[k].startswith(office+'/es/sendero/ver/')
  tracks=gpx(html.fromstring(dest.read_text('utf8')));print(tracks,flush=True)
  for t0 in tracks:x[t0]=t0.split('/')[-1]
 download(f,x)
 p=file(f,'index.html')
 if p.exists():
  doc=html.fromstring(p.read_text('utf8'))
  urls=[a.get('href') for a in doc.xpath('//a[@href]')]
  print('pages',len(set(a for a in urls if '/sendero/ver/' in a)),[a for a in urls if 'page' in a][:5])
  write('西班牙目录60.json',dict(url=u,sha=sha(p),raw=x,pages={k:m[k] for k in ('femecv0','femecv1')}))
if __name__=='__main__':initial()
~~~~~

## 后期/verifiedcopy114.ps1

原文 SHA-256 7f6eed5cd77a7634e55424874946a93bbc0b60026df69ca2e472fc4bf1f017ce

~~~~~powershell
param([switch]$ClearVerified)
$ErrorActionPreference='Stop'
$root='<local-path> Device Tools\temp'
$archive='<local-path>'
function Assert-PlainResearchItem([string]$target,[bool]$directory) {
 $obj=Get-Item -LiteralPath $target -Force
 if ($obj.FullName -cne $target -or $obj.PSIsContainer -ne $directory -or $obj.LinkType -or ($obj.Attributes -band [IO.FileAttributes]::ReparsePoint)) {throw "Check $target"}
}
Assert-PlainResearchItem $root $true
Assert-PlainResearchItem $archive $true
if ($PSScriptRoot -cne "$root\terrain40" -or (Get-Location).Path -cne (Split-Path $root -Parent)){throw 'Checkout changed'}
$folders=[ordered]@{
 'replayTerrain90_01'=2482
 'replayTerrain90_archive'=2484
 'replayTerrain92_01'=2942
 'replayTerrain92_archive'=2944
 'replayTerrain97_01'=2975
 'replayTerrain97_archive'=2977
 'replayTerrain100_01'=3036
 'replayTerrain100_archive'=3038
 'replayTerrain104_01'=3157
 'terrain104archive_audit'=3159
 'replayTerrain111_01'=3203
 'replayTerrain111_archive'=3205
}
$allow=@{}
$indices=@(
 @{folder='1.5.0研究-15';name='研究清单69.json';sha='7d0bd33b25bfe08671d03ed9f9101fd00bc9374cc58815f632fa77de6be72e61'},
 @{folder='1.5.0研究-16';name='研究清单72.json';sha='45a032468827001e7a6679cb548c2cb520d5dcf4af614ed39ec05eb9675e9e39'},
 @{folder='1.5.0研究-17';name='研究清单77.json';sha='35fcd89f2b6a4be1fc78f6415d14a96d6de82832e081c06fef366f3f1d1f9413'},
 @{folder='1.5.0研究-18';name='研究清单80.json';sha='d66eb9319ee2feac153be79c56e9c69ef25f74f5e4600e13904c435aab357a4b'},
 @{folder='1.5.0研究-19';name='研究清单86.json';sha='b4b1aa044cd9f6d7998f7edfeb8c0cc9a37435045a14cec2e07f7a768d16e805'},
 @{folder='1.5.0研究-20';name='研究清单90.json';sha='31fea56c27c2ab6a3fcded08d198ae479ba139db32b622b17f6e16292ad674fa'},
 @{folder='1.5.0研究-21';name='研究清单92.json';sha='a26691a615365ac8d084b92dda34459b147649891890e8b700ea2f3ad2122caa'},
 @{folder='1.5.0研究-23';name='研究清单97.json';sha='1ac5d695ee71a42df22a0a8fbdc7b3d169998f4db558274c5b791de69a5648f3'},
 @{folder='1.5.0研究-25';name='研究清单100.json';sha='6982ad938e3cc0a481f323259f08eaf921b786b0437a134c607c5a4aeec08379'},
 @{folder='1.5.0研究-26';name='研究清单104.json';sha='c7af64dfc2749d30bbeef54bb1b2bfa5c35baf49492c7895b3c757e8e628a298'},
 @{folder='1.5.0研究-27';name='研究清单111.json';sha='6f65e68732bb4f606dfe3d4218409c65a8d0fd043d8a387a726f13346815bb1f'}
)
foreach($entry in $indices){
 $dir=Join-Path $archive $entry.folder
 Assert-PlainResearchItem $dir $true
 $doc=Join-Path $dir $entry.name
 Assert-PlainResearchItem $doc $false
 if ((Get-FileHash -LiteralPath $doc -Algorithm SHA256).Hash -ne $entry.sha){throw "Index changed $doc"}
 $records=Get-Content -LiteralPath $doc -Raw -Encoding UTF8|ConvertFrom-Json -AsHashtable
 foreach($name in $records.Keys){
  if($name -cne [IO.Path]::GetFileName($name)){throw 'Invalid filename'}
  if($allow.ContainsKey($name) -and $records[$name] -ne $allow[$name]){throw 'Conflicting hashes'}
  $file=Join-Path $dir $name
  Assert-PlainResearchItem $file $false
  if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $records[$name]){throw "Archive input $file changed"}
  $allow[$name]=$records[$name]
 }
}
$sum=0L
$count=0
foreach ($name in $folders.Keys) {
 $dir=Join-Path $root $name
 if ([IO.Path]::GetDirectoryName($dir) -cne $root){throw 'Folder escaped'}
 Assert-PlainResearchItem $dir $true
 $files=@(Get-ChildItem -LiteralPath $dir -Force)
 if ($files.Count -ne $folders[$name]){throw "Check listing $dir"}
 $size=0L
 foreach($obj in $files){
  $file=$obj.FullName
  if($obj.DirectoryName -cne $dir -or $obj.PSIsContainer -or $obj.LinkType -or ($obj.Attributes -band [IO.FileAttributes]::ReparsePoint) -or !$allow.ContainsKey($obj.Name)){throw "Unexpected $file"}
  if((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $allow[$obj.Name]){throw "Not a verified copy $file"}
  $size+=$obj.Length
 }
 if($ClearVerified) {
  foreach($obj in $files){
   $file=$obj.FullName
   Assert-PlainResearchItem $file $false
   if((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne $allow[$obj.Name]){throw 'Changed after review'}
   Remove-Item -LiteralPath $file -ErrorAction Stop
  }
  Assert-PlainResearchItem $dir $true
  if(@(Get-ChildItem -LiteralPath $dir -Force).Count -ne 0){throw 'Directory no longer empty'}
  [IO.Directory]::Delete($dir,$false)
 }
 $sum+=$size
 $count+=$files.Count
 Write-Output "$name $($files.Count) $size"
}
Write-Output "verified $count bytes $sum cleared $ClearVerified"
~~~~~

## 后期/verify38.py

原文 SHA-256 2cf6cdd20b61b28ce82c4246e85946313ae227617d710718083dad9228c1db31

~~~~~python
from fetch40 import *
from lxml import etree as xml
f=folder(38)/'job.json'
assert sha(f)=='a4bece0ba3ac0a59bbb4067466f3be775c890b69db4c0e3a1b90a5de1e764842'
assert sum(int(a['gaps']) for a in read(H/'逐点覆盖38.csv'))==0
a=load(f)
for v in a['items']:
 p=file(f.parent,v['文件']);assert sha(p)==v['SHA256']
 title=xml.parse(str(p),xml.XMLParser(resolve_entities=False,no_network=True)).findtext('.//{*}trk/{*}name','').removeprefix('[Trek] ').strip()
 if re.search('20[0-9]{2}',title):
  v['年份说明']='原件标题为 '+title+'。按当地 Geotrek 公共步道来源保留，未核实为当届主办方赛事原版。'
  v['组别或线路']=title
  v['补充证据']+=v['年份说明']
out=folder(38)/'job_checked.json'
if not out.exists():
 with out.open('x',encoding='utf8') as h:json.dump(a,h,ensure_ascii=False,indent=1)
assert load(out)==a
print(sha(out))
~~~~~

## 后期/walk60.py

原文 SHA-256 272db99afe64efe9916e582e7ae79d13d71699273be2bcf8c9b6ecec00033f84

~~~~~python
from paths60 import *
def urls():
 groups={'arizonatrail':('/passages/passage-1-', '/explore/maps/'),'newengland':('/find-a-hike/', '/map-and-guide/'),'femecv':('/es/sendero/ver/pr-cv-','/es/sendero/ver/sl-cv-'),'senderosfam':('/gr-10-',),'hikingguy':('/best-hikes-los-angeles/',)}
 out={}
 for k,pats in groups.items():
  u=candidates()[k];root=html.fromstring(file(C,k+'.html').read_bytes())
  q=[urljoin(u,x.get('href')) for x in root.xpath('//a[@href]')]
  for i,p in enumerate(pats):
   a=next(v for v in q if p in v and urlsplit(v).netloc==urlsplit(u).netloc)
   out[k+str(i)]=a
 return out
def scan(m):
 for k,u in m.items():
  p=file(C,k+'.html')
  if not p.is_file():continue
  doc=html.fromstring(p.read_bytes().decode('utf8',errors='ignore'))
  links=[(a.get('href').split('?')[0][:95],' '.join(a.text_content().split())[:30]) for a in doc.xpath('//a[@href]')]
  print(k,[v for v in links if re.search('gpx|gps track|[.]zip|download|descarga|track/',str(v),re.I)][:4],len(re.findall('[.]gpx',p.read_text('utf8',errors='replace'),re.I)))
if __name__=='__main__':
 m=urls();write('可查站点60.json',m)
 if 'get' in sys.argv:
  by=defaultdict(dict)
  for k,u in m.items():by[urlsplit(u).netloc][u]=k+'.html'
  with ThreadPoolExecutor(3) as p:list(p.map(lambda d:download(C,d),by.values()))
 scan(m)
~~~~~

## 后期/west325.py

原文 SHA-256 d71ec9d5d877df3b9c73964697745f82086e2436b14ba85562c77921c59d9891

~~~~~python
"""Public trail race organizer and walking guide landing pages. Verify sources before following links."""
from guide318 import root318,H,sys,load,urlsplit
import search134 as web
DOCS325={325:{
 'rain':'https://www.rainshadowrunning.com/','or':'https://www.daybreakracing.com/','ultra':'https://ultrapedestrian.com/','nw':'https://www.whiteriver50.com/','summit':'https://summitultra.com/','dirty':'https://www.dirtyfeet.ca/','cc':'https://www.insidetrail.com/','lt':'https://www.lakewoodtrailrunning.com/','vf':'https://www.vhtrc.org/','rr':'https://www.ultrasignup.com/','rock':'https://www.rockymountainraces.com/','mad':'https://www.madrunningjunkie.com/','goat':'https://www.goattrailrunning.com/','w':'https://www.cascadecrest100.com/','pnw':'https://www.pnwtrailrunners.com/','sr':'https://www.scenaperformance.com/','be':'https://www.bellinghamtrail.com/'},
 326:{'lad':'https://www.ladyoftheparks.com/','at':'https://www.atlantatrails.com/','sd':'https://hikingguy.com/','pnw':'https://www.wta.org/go-hiking/hikes','vt':'https://www.greenmountainclub.org/','b':'https://www.bouldercounty.gov/','mo':'https://www.mostateparks.com/','k':'https://www.kentuckyhiker.com/','la':'https://www.laparks.org/','atc':'https://www.atlantatrackclub.org/','virginia':'https://www.hikingupward.com/','nj':'https://www.njhiking.com/','wy':'https://www.jhtrails.org/','tx':'https://tpwd.texas.gov/state-parks/','sf':'https://bahiker.com/','mt':'https://www.hikinginglacier.com/'}}
def visit(n,urls):
 assert not (H/f'供给查询{n}.json').exists() and not root318(n).exists()
 web.input125=root318
 web.browse134(n,urls)
if __name__=='__main__':
 for n in map(int,sys.argv[1:]):
  prior={t.get('source')for a in H.glob('供给查询*.json') for t in load(a).values()if isinstance(t,dict)}
  visit(n,{k:u for k,u in DOCS325[n].items()if u not in prior})
~~~~~

## 后期/west381.py

原文 SHA-256 219f9f7915bb5790ad03810c207f84a712a7745e9032466a12c4791e0a145032

~~~~~python
"""Inspect unlinked public FR and ES GPX terrain support. Only access existing inventory."""
from jpn376 import *
def scan():
 sources={r['版本ID']:r for r in index87('路线来源',139)}
 assets={v['路径']:v for v in index87('资源',139)}
 labels=defaultdict(set)
 for r in index87('路线资源',139):labels[r['版本ID']].add(assets[r['资源路径']]['类别'])
 tiles=registry87(139);lookup={k:{n:q for (s,n),q in tiles.items()if s==k}for k in ['FR','ES']}
 group,geom=geom140();tree=cKDTree(cart(np.vstack(geom)))
 for r in index87('路线分类',139):
  sid=r['版本ID'];typ=r['来源类型'];t=labels[sid]
  if typ not in ['赛事原版','公共步道']or not r['文件名'].lower().endswith('.gpx')or '独立测绘'in t or not {'NASA','JAXA'}<=t:continue
  area={'法国':'FR','西班牙':'ES'}.get(r['国家或地区'])
  if not area:continue
  src=sources[sid];f=S.locate(r['目标路径']);assert f.resolve()==f and sha(f)==r['SHA256']==src['路线摘要']
  try:
   seg,=lib.single.segments(f)
   dp=lib.single.dist(seg);km=dp[-1]/1000.
   if not 2<=km<=30 or max(np.diff(dp))>500 or exclusion68(seg).any():continue
   pts,km=lib.points(f)
   if exclusion68(pts).any():continue
  except (AssertionError,ValueError):continue
  u=np.vstack([seg,pts])
  if area=='FR'and (np.min(u[:,1])<41 or np.max(u[:,1])>52 or np.min(u[:,0])< -6 or np.max(u[:,0])>10):continue
  if area=='ES'and (np.min(u[:,1])<35 or np.max(u[:,1])>44 or np.min(u[:,0])< -10 or np.max(u[:,0])>5):continue
  a,used=ground68(u,area,lookup[area]);dist=float(tree.query(cart(pts))[0].min())
  yield dict(key=src['来源编号'],sid=sid,km=km,org=r['赛事或发布机构'],area=area,prior=dist,sha=sha(f),kind=typ,covered=int(np.isfinite(a).sum()),n=len(a),tiles=sorted(used),usable=bool(np.isfinite(a).all())),r,src,f
if __name__=='__main__':
 q=[r for r,*_ in scan()]
 print(Counter((r['area'],r['kind'],r['usable'])for r in q))
 print(Counter((r['org'],r['usable'])for r in q).most_common(15))
 for r in [v for v in q if v['prior']>5100][:10]:print(r['key'],round(r['km'],2),int(r['prior']),r['covered'],r['n'])
 f='西欧盘点381.json';obj=dict(stage=139,code=sha(H/'west381.py'),rows=q)
 if not(H/f).exists():write(f,obj)
 assert load(H/f)==obj;print(sha(H/f))
~~~~~
