# 采集与专项诊断 · 1

[档案索引](README.md) · [当前研究入口](../README.md)

历史记录已脱敏。请按当前研究入口运行实验。

## 后期/new_ground_agent/IGN595_单幅交接.md

原文 SHA-256 47e8b2e2f9031481392c2217aca73a11167590840ba92e4a05e5b7efd7e880c0

~~~~~text
# 595 首幅试收结果

2026 年 12 月 27 日，561 先释放一个连接，595 随后使用一个连接接收 Martigues Carro Trail 15.167 公里组首幅地面。进程已退出，连接已释放。结果为 0 幅合格原件、0 条路线完整覆盖，未入暂存。

## 首个失败与可复核证据

- 已通过 594 原始目录核查、561 已有正例、11 项拒绝条件及原位四组检查的离线预演。发布者为 IGN，采用 Licence Ouverte。测区为 21LHD7OQ，图号 0863-6252，版期为 2025-03-12。许可和目录见 [594 说明](IGN594_核验说明.md)。
- 只请求一次发布者 WFS 给出的完整 url_mnt。HTTP 200，image/geotiff，声明长度 16,000,513 字节。经过 1,170.9 秒，已读 6,750,208 字节时出现 ChunkedEncodingError，退出码 1。未接收 9,250,305 字节。仅凭接收端异常无法判定中断发生在源端或传输链路。
- [启动登记](IGN595_接收登记.json) 和 [接收回执](IGN595_回执.json) 保留在本目录。回执 SHA-256 为 911d9688852bf2852e7eb51c6a1599707ad6c0af8e917a2af00c916892b6448d。接收不完整，未创建原料目录、未保存片段，未执行像元或站位实测。严禁把 428 个预期角点写成实测通过。
- 从原工作树根运行下方命令，已验证返回 595 stopped-ChunkedEncodingError，不发下载请求。完整入口说明见 [采集交接](采集交接595.md)。

```powershell
python -B tools/run_windows_qt_test.py -- (Get-Command python).Source -B temp/terrain40/new_ground_agent/resume595.py --status
```

## 后续范围

原入口有一次性保护，不能复发，也不支持断点续收。后续如主线安排恢复，应另行登记一次相同 URL 的整幅请求并留存首失败。先核对 561 连接、来源限制、规范和库存，确认新增记录互斥。首响应无 ETag，不能请求剩余区间、不能与任何片段拼接。只有一次完整原件通过格网、版本和四邻验证后，才能将单幅计入本线图幅。短组仍缺 12 幅，长组仍缺 19 幅，共用 10 幅，合计缺 21 幅。当前无额外派发。
~~~~~

## 后期/new_ground_agent/IGN595_设计.md

原文 SHA-256 000d3ab5d1ba9f9afb56b4c053c1240086e1288c62b7f47180006b5d5bbac459

~~~~~text
# 595 首幅原生地面试收

采用 594 已核验的 WFS 原始响应和 561 既有 IGN Licence Ouverte、网格与 TIFF 验证。仅准备 15.167 公里组按图号顺序第一幅 0863-6252，使用发布者返回的完整 url_mnt。它与 561 的 134 幅及同赛事 27.998 公里组 19 幅均不重合。来源、许可、图名、投影、版期及测区必须一致。候选面积按 1 公里整幅，0.5 米网格，2000×2000 像元，IGN69 高程基准。

先在现有完整 561 原件上执行离线验收。直接读原件验证摘要、官方格网和版式，不生成瓦片副本。检查HTTP 206、限流、非预期 MIME、错误长度、网格错位、异测区的拒绝。离线入口不请求网络，不创建原料目录，研究输出仅存本任务子目录。两条原线不分割，不读取 GPX 自带高程。

在线入口仅限主任务明确释放同源接收空位后执行一次。固定计划和自验摘要，先按公开政策和访问规则限速，再单连接 GET 完整一幅。不试探分片、不发送范围请求、不拼接、不绕过拒绝、不自动重试。核对 561 既有客户端没有收到限制，检查版本索引、目标目录和原件未占用。原始响应需一次完整通过 HTTP 200、类型、长度、GeoTIFF、分辨率、可解码性、投影、有效值与摘要核验后原样写入 595 的采集目录。下载不完整则无原料文件，留下独立回执。试收一幅不能宣称路线覆盖，不执行正式入暂存。
~~~~~

## 后期/new_ground_agent/暂停交接595.md

原文 SHA-256 1fb19ac1eb865476c1e18adf3ea96f0cad7afba06077dc345b0a662e1243c3f4

~~~~~text
# 595 暂停交接

用户要求本批结束后暂停。已停在离线预检，未启动 595 的网络请求，没有活跃接收、原料目录、启动登记、正式回执或站位回执。即使 561 已释放连接，也不自动开始。除这份交接说明外，不再启动其他任务。

- 590–592 的冻结记录见 [公开原料留档590-592.json](公开原料留档590-592.json)，SHA-256 为 1f2ccf831f6157e5d22549c5c469c9c32d8e8db0b70bbe108433acdfb50e8df0。第 160 层的香港两条原版新增 16 关联已由主任务核对。547 条法国旧格网短线未发现完全独立家族。未修改 159 层历史证据。
- 594 见 [IGN594_核验说明.md](IGN594_核验说明.md)。两条 Martigues Carro 线路仅一个家族。WFS 查到全部 21 个 0.5 米图幅，未下影像。首次网络响应完整落地后因缺少 hashlib 导入未即时生成回执。保留现场，已用 ign594_check.py 两次离线核验，勿重发 WFS。SHA-256 为 3026f5a4a4a7414c5b0d270754aadd6c0d338f0fbfeddc0419f7018ddc19917f 的离线回执已写明证据边界。
- 595 首幅固定为 0863-6252，属 15.167 公里组，与 561 已登记的全部 134 幅无交叉。已存 561 原件通过原位正例，11 个异常按预期拒绝。首幅预计有 428 次四邻角点访问，一般 10 米站中 31 站完整落在本图，另 1 站跨界。不能把目录或离线预期记成已测覆盖。

## 以后获得恢复指令时

先核实当前工作树、版本、库状态与 561 同源队列，遵守当时生效的采集规范。以工作树根为当前目录，输入前缀为 temp/terrain40/new_ground_agent/。按 tools/run_windows_qt_test.py 保护入口执行 Python，带 -B，禁用 GPU 和在线投影。先检查 595 目录、启动登记与回执是否存在。若已存在，不得重复启动、删除或覆盖原件，先核对接收现场。

1. 本地运行 ign594_check.py、probe595.py --offline、station595.py --offline。固定首幅、自验和站位预检摘要应分别为 1127f71f5d2f163299f4761061be361e1c5746a9d986fdc683ee623670bfae59、d7f9b23e4819d3f32642a26d31a7bda51de0034d61e0a0dc77ba3377775b0489、1daef568f25d2c28d593efe367b7e80ff227ffdf486b71ca7fdae2fe3d4f69e9。
2. 仅在用户已要求恢复、主任务确认同源空位且允许单幅试收后，执行 probe595.py --released d7f9b23e4819d3f32642a26d31a7bda51de0034d61e0a0dc77ba3377775b0489。此入口只收一个整幅原件。禁止切片拼接、自动重试、覆盖既有记录和扩大任务。
3. 成功后运行 station595.py --receipt 核对实际地面有效性。其余 11 幅、长组额外 9 幅及最终入暂存另由主任务安排。
~~~~~

## 后期/new_ground_agent/采集交接595.md

原文 SHA-256 cc4cc512c66420bdf173121bcb49e0c2b44f2df1fb5864500f50f4227bd00377

~~~~~text
# 595 采集交接

2026 年 12 月 27 日，用户在暂停后明确恢复采集。此前的暂停交接仅记录当时状态。本批允许等待 IGN 同源空位后收一幅图并核实站位有效性。研究、模型训练及扩大下载范围均未恢复。当前状态以本地登记和离线入口为准。

## 独立入口

从当前工作树根启动，保留 temp/terrain40 研究区、已装 Python 和原料库的原路径。工作树外存档不作为运行副本。保留 561 的脚本、许可、固定目录及既有完整图幅，不复制、修改或删除。入口 resume595.py 的 SHA-256 为 caf4ce15808ab9442ea7e856c290218505fb1515cff091cce4c922af93cd2f15。

```powershell
python -B tools/run_windows_qt_test.py -- (Get-Command python).Source -B temp/terrain40/new_ground_agent/resume595.py --status
```

只替换最后一项即可切换执行方式。无参数等同 --status。状态只读，既不联网也不自动重开请求。

| 参数 | 生效条件和用途 |
|---|---|
| --status | 查看当前状态，校验已保存响应及回执摘要 |
| --offline | 仅在未启动时核对 594 原始目录、561 同源产品和访问范围、单幅文件正例、11 项异常及四组站位预期 |
| --released-one | 由主任务确认可执行且 561 明确空出一个连接后运行。自动先做同一组离线核验，再发一次固定原件请求，完整落地后检查四邻，结束时回报状态 |
| --receipt | 已接收全幅且回执完整时单独离线复核站位。不会复发下载 |

## 中断与完成判定

- not-started 仅表示未开始，不代表同源下载已有空位。先核对负责 561 的实际接收任务。两个现有同源队列都运行时继续等待。
- in-progress-or-interrupted 表示已写独占启动记录。确认原进程及现场后再处理，不执行第二次接收。如有 .receiving 文件或没有结果回执，不得删除、覆盖或当作合格原件。
- stopped 表示已停止。核对 IGN595_回执.json 的首个失败、HTTP 状态和已读字节。该入口不自动重试。
- station-check-pending 表明整幅已核收。使用 --receipt 补做站位检查。
- single-tile-valid 或 single-tile-with-gaps 分别表示本图参与的四邻检查全部有效或存在缺口。严禁将一幅的结果视为路线完整覆盖。原件在路线原料库 待导入/采集任务/terrain-20261227-595。回执、计划、站位核验均在本目录。所有依据以原始文件和 SHA-256 再核对。

## 当前范围

图号 0863-6252 由 594 原始 WFS 返回。只请求原生 1 公里整幅，以 0.5 米格网、Lambert 93、IGN69 和单条 GeoTIFF 全量核验。单连接，不先探测局部 HTTP Range，不拼接，不更改公开下载链接。首幅命中 15.167 公里组 428 个四邻角点。其余 11 幅以及同赛事长组再需的 9 幅不由该入口派发，不调用 collect、不入暂存。资料和核验范围见 [594 证据](IGN594_核验说明.md) 和 [595 预案](IGN595_设计.md)。
~~~~~

## 后期/terrain_net_agent/collection561/交接说明561.md

原文 SHA-256 c742d2608f6e1b7cc5d0e72e509387dca5f7584cb0be2712fc3101d3754620d7

~~~~~text
# 561 法国 IGN 整图采集交接

2026-12-27 21:40 在收件过程中记录。后续以 state561.py --hash 的实时输出和逐条收据为准。此项与算法训练分离，算法 380、385 已结束，不得据此恢复训练。

## 文件与范围

原件只在 <local-path> temp/terrain40/terrain_net_agent/collection561。来源契约与空间核查见同目录 说明561.md、地面契约561.jsonl、整数图幅561.jsonl 和 空间核验561.json。许可为 Licence Ouverte，署名 IGN，记录地面图幅任务和日期。只收既定 134 个互不重复的整公里图号，预计 2,144,068,742 字节，上限 2.2 GB。仅使用官方目录返回的原始 URL，不提交用户坐标、不拼接片段、不改变图幅。VCO 六线已用作外区诊断，新的测绘资料只对原线提供另一份地面参考，不增加独立路线数量。

本次只采集原件和输出核验草案。不写库索引、不给线路新增版本、不提交 collect 或发布。正式入库与验收由主线独立执行。没有已核验完整原线前，图幅数量不能计入训练可用线数。

## 收件与故障

21:40 实际核对 28 幅，448,014,364 字节，50 次有结果的完整请求记录，所有本地 TIFF 的 SHA-256 和字节数匹配收据，没有额外未登记文件。累计剩余 106 幅，VCO12595 16/19、VCO12552 10/20、VCO20421 0/21、VCO20305 2/23、VCO17516 0/24、VCO12574 0/27。还在接收的响应存于内存，不记成功。

初期能力核查时 HEAD 返回 400，Range 实际返回 200 全量，未见强 ETag。首个批量文件 0379-6853 在 483.1 秒遇到初始总时限，保留首错并已补齐。后续按连续 100 秒无响应中断，不限总传输时长。服务端多次在 200 的传输中途断流，短线先后出现 0386-6853、0335-6854 图号双次断流。普通压缩协商的首个 0335-6855 响应仍为 identity。只有完整 GeoTIFF 验证通过才记有效，不合格件保留现场另核，拒绝覆盖。每幅耗时从数十秒到约三十分钟不等。

收据依次为 接收561.jsonl、流式561.jsonl、正式接收561.jsonl、补收561.jsonl、续收561_VCO*.jsonl。若见 403、429、503、异常内容、异常本地文件或摘要错误，停止请求并查明。每次最多保留一个活跃连接处理一个路线组，所有同一服务的采集代理共用两个连接名额。

## 当前进程与恢复

21:40 仍在运行的第一通道为执行器 34634，resume561.py --closed VCO12595。第二通道为 79482，compressed561.py --closed-serial VCO12552。两个通道任一结束，先告知主线与 new_ground 并为独立任务 595 留单流位置，不自动追加新组。79490、36287、93921、14787 已退出。没有创建计划任务、系统服务或额外守护进程。终端和原任务继续存活时，当前脚本可以逐图收取。不能依赖结束会话后保有进程。

普通沙箱内可能看不到授权环境的 Python 进程。在运行同一任务的授权环境里只读核对命令行包含 terrain_net_agent/collection561 的 Python 进程、PID、创建时间及传输计数，勿输出无关进程命令行。先核实旧任务已退出再安排相同组。入口从交接工作树执行，依赖同工作树的 pyproj 和既有档案。先重新核对原料库规范 1.0.1、授权范围、真实路径与收件现况。

~~~powershell
$folder = (Resolve-Path -LiteralPath 'temp/terrain40/terrain_net_agent/collection561').Path
$env:TEMP = $folder
$env:TMP = $folder
$env:PROJ_NETWORK = 'OFF'
$env:OPENBLAS_NUM_THREADS = '1'
python -B tools/run_windows_qt_test.py -- (Get-Command python).Source -B "$folder/state561.py" --hash
python -B tools/run_windows_qt_test.py -- (Get-Command python).Source -B "$folder/handoff561.py"
~~~

上述两步都是本地检查。后者逐幅核对固定投影和格心、原始单条带与 Pillow 解码，以及原线顶点、内部加密点、约 10 米站的全四邻。仅整条齐备后才产生 核验561_VCO*.json，且各站有效才产生 交接561_VCO*.json。收件草案里的路径以原料库根目录为基准。不得仅凭进程返回 0 判断完工。

联网恢复须由主线统一安排。不要重跑 collect561.py 或最早的探针。compressed561.py --status 加单个 VCO 组号可先查看可续收范围。原进程确认退出、无同组在途请求、同源并发已协调且完成最新库存检索后，才可用 --closed-serial 代替 --status 收取尚未取得、失败不足两次的图号。对重复断流，cooldown561.py 在本地冻结两次失败的证据。仅当全组剩最后一幅、旧组进程结束、距登记超过一小时且已获补收安排时，可根据现有 断流记录561_20261227T2101.json 使用 --one-closed-missing 20261227T2101 加单个组号和对应缺图号。该恢复只发一次相同官方 URL，允许正常 HTTP 内容编码协商，若服务返回 gzip 则校验完整传输后仅恢复原始 TIFF 字节。此操作不绕过官方限制，不改变配准。脚本对已收件及不匹配记录会主动拒绝。
~~~~~

## 后期/terrain_net_agent/collection561/收尾状态561.md

原文 SHA-256 cb133b50895337d12b5f5b55c1a3520809b1ba6e3bbc3fe079ac83d49811606d

~~~~~text
# 561　2026-12-27 22:44:51 中国标准时间的收件状态

本记录续接 21:40 的 交接说明561.md。主线文档中的 29 幅和两个在途进程对应早先检查时刻。当前两进程均已结束。34634 第一组于 22:11 前退出，最后一幅 0390-6853 接收 1058 秒后断流，前一次亦中断。79482 第二组于 22:44 退出，最后一幅 0336-6856 读 443.8 秒后超时。该通道因连续三次断流按约定停止。第一空位已交给 595 的单幅试收，后者也已退出。未中断任何在途响应，不自动启动新组，未删除原件。

## 已收件与缺项

原料目录为 <local-path> 58 条响应及失败记录，涉及 44 个不同图号，30 幅完整验证，合计 480,015,390 字节。还有 104 幅缺失，其中 90 幅未请求，14 幅传输未成功。首个批量超时 0379-6853 发生在 483.1 秒，后已补齐。初期 HEAD 400，Range 只获 HTTP 200 全幅，不支持安全区间续收，正常协商 gzip 后仍为 identity，未拼接残片。

| 公开原线 | 完整图幅 | 原始顶点有四邻 | 约 10 米站有四邻 |
|---|---:|---:|---:|
| VCO12595 |17/19|801/863|1644/1783|
| VCO12552 |11/20|521/1029|941/1719|
| VCO20305 |2/23|78/680|181/1643|
| VCO20421 |0/21|0/769|0/1751|
| VCO17516 |0/24|0/945|0/2049|
| VCO12574 |0/27|0/998|0/2355|

收到的原件逐一通过 SHA-256、单条带及 Pillow 独立解码、格心和坐标参考校验。已齐备的四邻中没有无效地面值。六线均不完整，暂不可入库为完整地面参考，未生成任何路线收件草案，未调用 collect，未写索引。原线及家族均为既有公开组，不产生新增独立线路。

## 交接后应核对

实时核验仍按 交接说明561.md 的 state561.py --hash 和 handoff561.py 执行。收件快照561_20261227T2244.json 的 SHA-256 为 18a0bb25ece2a34224a88b85f4a561b0f8df2f009a1dd19b3db00145370b3580。该快照由 snapshot561.py 生成，锁定此时的日志、代码和每幅原件摘要。日后有新增件时只运行实时入口，保留旧快照。

首组只差 0386-6853 和 0390-6853，均已在 HTTP 200 后两次断流。第二组 0335-6854、0335-6855 和 0336-6855 已两次中断。VCO20305 的 0509-6911 也中断两次。见 断流记录561_20261227T2237.json。当前 cooldown561.py 的单次恢复分支要求同组只剩一幅。对于仍差两幅或更多的组，不要直接套用这个入口，也不要覆盖原始收据或重复下载已有件。后续由主线核实最新许可、同源可用名额、当前库存及服务恢复情况，再按缺失图号明确安排。此前仅有 1 次断流或从未请求的图号可先用 compressed561.py --status 加指定 VCO 组号确认数量。
~~~~~

## 后期/terrain_net_agent/collection561/说明561.md

原文 SHA-256 f24e04cb1aa5fdd513c5387991fe13106d9d69a9baa6d78b27ae8fdebb94d386

~~~~~text
# 561 法国西北整公里测绘资料

## 范围与限制

只用 533 冻结的 6 份公开原线。研究目录保存元数据摘录、摘要、规则和复核代码，原件仅放在路线原料库待导入的 terrain-20261227-561。未调用 collect，未写库索引，未改生产、模型或原线。每条完整核验后分别给出相对原料库根路径的交接草案，收件时以实际接收清单与本地重算为准。

原先 RGE-ALTI 的 36 份 WMS 图像步长为 1/10800 度。把这些响应直接解释为 1 米会引入尺度错误。IGN 的 RGE ALTI 产品说明给出原产品有 1 米和 5 米两个尺度，BRGM 发布的 WCS 在法国本土只见 5 米。此处另取法国 IGN 官方 [MNT LiDAR HD](https://cartes.gouv.fr/telechargement/IGNF_MNT-LIDAR-HD)，数据许可为 [Licence Ouverte](https://www.etalab.gouv.fr/wp-content/uploads/2018/11/open-licence.pdf)。署名 IGN，保留每片任务号、采集期和发布日。分类来源含地面、水面及虚拟点，岸线、栈桥、隧道和高架的通行面有待另核。

[产品契约](地面契约561.jsonl)和[公开图幅索引](整数图幅561.jsonl)按法国 IGN WFS 的 IGNF_LIDAR-HD_METADONNEE:metadata 查询，仅传公开整公里产品编号，未提交路线或用户坐标。每幅固定使用返回的 url_mnt 原链接，校验图名、Lambert 93 网格、IGN69、0.50 米、北西参考点和原始范围。覆盖涉及 134 个不重复的 1 公里图幅。每幅 2000×2000 像元，0.25 米边界偏移对应整数与半米坐标的像元中心。一个区域的多个版本保留各自出典。

## 资格核查

[几何核验](空间核验561.json)核实 533 原始登记和 535 既往计量。与 140 开发批次的 1659 条许可几何最小距离约 74.36 公里，与 340 的 135 条扩展几何最小距离约 776.02 公里。未读取 13 条未开放数据。VCO 与这 1794 条几何之间无 5.1 公里、地心格或经纬格冲突。既有地理排除函数针对原线与全部 134 片均通过。10 折训练集和测试集按实际保留编号检查，逐折距离表中的 100 公里为截断下界。初版把训练与测试并集误认为所有开发样本，实际每折另有剔除项。已按冻结列表重核，保留旧分母。未触及正式预留，也未获得正式预留准入。

6 条共同作为一个 VCO 家族。GPX 已用于先前的外区诊断，按路线和家族计的新增独立样本均为零。官方 LiDAR HD 来源独立于 JAXA，和旧 RGE ALTI 没有证据表明测量工程相互独立。地面版本只能按同线配对，切勿把不同测绘版本当成新的独立证据。要转为训练材料，先将此家族整体移出独立验收并复核之后加入的家族和分区。

## 收件与复核

首批目录按图层名试查返回空记录，改为原始 WMS 服务能力文件中给出的 IGNF_MNT-LIDAR-HD 产品编号，核实公开许可和来源。服务端对一项 HEAD 请求返回 400，普通 GET 和带 Range 的 GET 均实际返回 200 全幅，没有强 ETag。原件以完整未压缩的单条带 Float32 GeoTIFF 接收。每个完整文件有 SHA-256，拒绝拼接不稳定区间。全批上限 2,200,000,000 字节。首批一幅耗时超过 480 秒，未落盘，已改为按空闲超时串行补取原址。仅失败图号和中断后尚未取得的公开图号可以进入补取清单。

* review561.py 仅读收货结果摘要。handoff561.py 逐线重新校验原件和所有四邻，独立对照 Pillow 与原始条带，不插补无效值，原线顶点、约十米站和内部加密点全部通过才输出草案。缺测不改变原始路线或验收分母。
* 轨迹核验用已归档的 529 原件和 533 的路线版本，避免复制。当前工作树的脚本入口沿用 tools/run_windows_qt_test.py，Python 进程参数 -B，关闭 PROJ 联网，临时目录固定在本目录。
* 多流程在运行时勿重复启动下载脚本。收件记录包括 接收561.jsonl、流式561.jsonl、正式接收561.jsonl、补收561.jsonl、续收561_VCO*.jsonl。重启前先按文件清单、原件摘要与收据逐项对照。没有收据的现场文件不得覆盖或自动清理。
* 初次批量下载每图 480 秒的总上限会截断慢速但仍在传输的响应。补收时每个图号串行读取，连续无响应 100 秒才中断，仅允许同一未完成图号重试一次。服务器限流、拒绝、验证异常或反复中断时停止。resume561.py 仅可对先前进程明确离开的路线执行。用 --status 和对应路线编号做离线清点。--released 还核查初次进程已处理后续组的证据。--closed 只在对应组全部旧进程结束时使用。按路线独立保留续收日志，完整路线自动生成核验与交接草案。交接时只在库根目录放置经负责人核实的输入清单。
~~~~~

## 后期/morning87/bundle87.py

原文 SHA-256 9569593acb60f1db5f7fdca88d06b65e6882d8f23c7b65376c8a951f171f72a6

~~~~~python
"""Verify before creating a separate, non-overwriting package of derived research results."""
from pathlib import Path
import hashlib,sys,re,json,shutil
B=Path(__file__).resolve().parent
D=Path('<local-path>')
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def main():
    if not __debug__:raise RuntimeError('Enable assertions')
    assert D.resolve()==D and D.parent.is_dir() and not D.exists()
    scripts='source87 assign87 ccc87 predict87 evaluate87 pair87 book87 readout87 audit87 replay87'.split()
    result=B/'result'
    keep={f'复算工具/{s}.py':B/(s+'.py')for s in scripts}
    keep.update({'复算工具/'+k:B/k for k in ['复测口径.md','补充口径.md']})
    keep['重算说明.md']=B/'重算说明.md'
    for k in ['33场官方线路复测.xlsx','复测结果.md']:keep[k]=result/k
    for k in '早间基线.csv 隔离复核.csv 复测分折.json 补充分折.json 推理明细.csv 同线剖面.npz 预测冻结.json 逐场复测.csv 同组汇总.csv 复测核对.json 同折升降15.csv 同折配对汇总.csv 同折核对.json'.split():keep['明细/'+k]=result/k
    assert len(keep)==28
    assert digest(result/'33场官方线路复测.xlsx')=='459b02ea41157ae9b224672d398d0c113f4706b6a63635bd6999edcc57aec2f3'
    assert digest(result/'同折核对.json')=='61f25b66230e14807364a6e245343361a6e152c752a6522c7222c00d8b1d2abf'
    for k,p in keep.items():
        assert p.exists()and p.is_file()and p.resolve()==p and p.is_relative_to(B)
        assert (D/k).resolve()==(D/k) and (D/k).is_relative_to(D)
        if k.endswith('.py'):compile(p.read_bytes(),k,'exec')
        if k.endswith('.md'):
            for link in re.findall(r'\]\(([^)]+)\)',p.read_text('utf8')):
                if not link.startswith(('https://','http://')):assert link in keep,link
    record={k:digest(keep[k]) for k in sorted(keep)}
    sig=json.dumps(record,indent=1,ensure_ascii=False).encode('utf8')
    code=hashlib.sha256(sig).hexdigest()
    print(len(record),sum(f.stat().st_size for f in keep.values()),code)
    if len(sys.argv)>1:
        assert sys.argv[1]==code and len(sys.argv)==2
        D.mkdir()
        for sub in ['明细','复算工具']:(D/sub).mkdir()
        for k,v in record.items():
            out=D/k
            assert out.resolve()==out
            with keep[k].open('rb')as src,out.open('xb')as dst:shutil.copyfileobj(src,dst)
            assert digest(out)==v
        with (D/'复测清单.json').open('xb')as fp:fp.write(sig)
        assert digest(D/'复测清单.json')==code
        print('created',D)
if __name__=='__main__':main()
~~~~~

## 后期/morning87/index87.py

原文 SHA-256 bfac938d0a720edcc344af8c0ebb09de2790c275eccb76aca66ad32d022d8d5a

~~~~~python
from pathlib import Path
import hashlib,re,json,sys
D=Path('<local-path>')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def extend(key,base,text):
 f=D/key;assert f.resolve()==f
 prev=f.read_bytes()
 add=('\n\n'+text.strip()+'\n').encode('utf8')
 if prev.endswith(add):return
 assert sha(f)==base==hashlib.sha256(prev).hexdigest()
 for name in re.findall(r'\]\(([^)]+)\)',text):
  q=D/name;assert q.resolve()==q and q.is_file()and q.is_relative_to(D),name
 print(key,len(prev),len(add),hashlib.sha256(prev+add).hexdigest())
 if '--apply'in sys.argv:
  with f.open('a+b')as g:
   g.seek(0);assert g.read()==prev;g.write(add)
  assert f.read_bytes()==prev+add
def run():
 if not __debug__:raise RuntimeError('Enable assertions')
 p=D/'官方线路对照-01'
 m=p/'复测清单.json'
 assert m.resolve()==m and sha(m)=='be6fdd561f7eeebdaf933efeade1c8524754a6bfeb0af67ecccf78299d932378'
 for name,h in json.loads(m.read_bytes()).items():
  f=p/name
  assert f.resolve()==f and f.is_relative_to(p)and sha(f)==h,name
 extend('研究进度.md','2fc67202dd7a60e9612374b446680cecac0c64ca863ee254d7d34f0cecc5e215',"""## 2026-12-26　早间 33 场官方原线的同版复测

[总体对照与逐场数值](官方线路对照-01/复测结果.md)　[Excel 工作簿](官方线路对照-01/33场官方线路复测.xlsx)　[复算入口](官方线路对照-01/重算说明.md)

早间 R36 与研究 18 的第 76 轮 S 复用同一批 JAXA 和 GPX。与公告的三维里程绝对相对差中位数为 0.608% → 0.611%，爬升 3.185% → 3.268%，下降 3.196% → 3.420%。升降同时在 ±3% 内的均为 16 场。CCC 因与训练线路共用附加经纬度粗网格只作展示。严格 32 场的主结论一致。

另在 15 个同版家族核对两个版本各自的家族留出预测。相对独立测绘的平均爬升绝对误差从 48.19 降至 45.03 米，下降从 47.57 降至 44.40 米，主种子两项差值区间均跨零。1.4.0 同组为 42.45 / 41.61 米。原公告对照表保留早间 R36 的全开发权重结果。此次未新增训练或验收轮次，未启用正式预留，未改产品。

[复测清单](官方线路对照-01/复测清单.json) 的 SHA-256 为 be6fdd561f7eeebdaf933efeade1c8524754a6bfeb0af67ecccf78299d932378。""")
 extend('官方数据异常台账.md','b828320488725f5f6fdecd8c5f9a5ed5ee86959a11000099581ae549fd518da2',"""## 2026-12-26　早间 33 场中可与地面同版核对的 15 场

按早间工作簿原口径对比 R36 与最新 S 主种子，有 5 场的爬升在公告与测绘两侧给出相反的变化方向。下列值为累计爬升米，公告与测绘的绝对差变化均取 S 减早间 R36，正号表示远离该参照。本表保留原权重结果以复现当时的比较，R36 的折外结果另见[同折核对](官方线路对照-01/明细/同折升降15.csv)。

|赛事|公告|测绘|早间 R36|S|公告差变化|测绘差变化|
|---|---:|---:|---:|---:|---:|---:|
|Rothrock 50K|1530|1774.8|1784.6|1764.1|−20.6|+0.8|
|Nice 100K|4864|5840.6|5754.5|5786.5|+32.0|−32.0|
|Trail Alsace|4204|4089.5|4128.1|4133.1|−5.0|+5.0|
|Verbier X-Plore|1733|1686.6|1718.6|1709.3|+9.4|−9.4|
|Tenerife 110K|6308|6049.7|6126.5|6136.4|−10.0|+10.0|

[复测来源和完整结果](官方线路对照-01/复测结果.md)保留所有原线，距离沿用早间球面口径。差值由未取整数值计算。此处记录口径分歧，不能仅凭这些数字确认公告错误。""")
if __name__=='__main__':run()
~~~~~

## 后期/new_ground_agent/folder585.py

原文 SHA-256 216263b78f373da13e07ca9ba3f3f6a79d6635659e6b3878a367028abd51e0ba

~~~~~python
from co584 import *
def published(k):
 x=html.fromstring(material(k,585).read_text('utf8'))
 u,=[s.get('href')for s in x.xpath('//a[@href]')if 'GPX and KML'in s.text_content()]
 v=urlsplit(u);assert v.scheme=='https'and v.netloc=='drive.google.com'and re.fullmatch('/drive/folders/[a-zA-Z0-9_-]{15,100}',v.path)
 return v._replace(query='',fragment='').geturl()
def plan():
 u=published('orace50');assert u==published('orace100') and safe(u)
 f=N/'folder_check585.json';out=N/'folder_result585.json'
 assert f.resolve()==f and out.resolve()==out and not out.exists()
 desc=dict(source=[sha(material(k,585))for k in ('orace50','orace100')],method=sha(N/'folder585.py'),host='drive.google.com',scope='仅按官网路径去掉全部查询参数。匿名确认公开访问及可见下载，不登录、不写目录内容，不使用访问参数。不导出文件夹。')
 if not f.exists():
  assert '--get'not in sys.argv
  with f.open('x',encoding='utf8')as g:json.dump(desc,g,ensure_ascii=False,indent=1)
 assert json.loads(f.read_bytes())==desc
 print('registered',sha(f),flush=True)
 if '--get'not in sys.argv:return
 row=dict(method=sha(f),time=datetime.datetime.now(datetime.timezone.utc).isoformat(),host=desc['host'])
 try:
  r=Reader({desc['host']});d=r.rules(u,row)
  b=r.get(u,row,2500000,d);assert b
  x=html.fromstring(b.decode('utf8'));title=' '.join(x.xpath('//title/text()')).strip()
  if re.search('log in|sign in|google accounts|request access|verification|captcha|robot|verify|denied|not found|authorize',title,re.I):
   row['stop']='not public'
  else:
   row['links']=len([v for v in x.xpath('//a/@href')if re.search('[.](gpx|kml)$',v,re.I)and safe(v)])
 except (requests.RequestException,urllib3.exceptions.HTTPError,ValueError,AssertionError,OSError,RuntimeError,etree.Error)as exc:row['stop']=type(exc).__name__
 allowed={'time','http','host','stop','method','links','allowed'}
 log={k:v for k,v in row.items()if k in allowed};log['robot_http']=row.get('robots',{}).get('http')
 with out.open('x',encoding='utf8')as h:json.dump(log,h,indent=1)
 print(log,flush=True)
if __name__=='__main__':plan()
~~~~~

## 后期/new_ground_agent/mart_setup.py

原文 SHA-256 25990c53c2e7393348edf3db1d55655716189c27d3718e12865c241dd75d2572

~~~~~python
"""Local-only inventory and projected footprint. This file contains no network code."""
from stock592 import *
D561=p/'terrain_net_agent/collection561'
assert D561.resolve()==D561
sys.path.insert(0,str(D561))
from stations561 import cells,PROJECT
from sizing561 import pyproj
from mnt561 import wfs
from native561 import CATA,LCSHA,GRIDLOG,PLANSHA
def preview():
 assert sha(CATA)==LCSHA and sha(GRIDLOG)==PLANSHA
 zz=load(N/'短线与新族空间复核592.json');assert sha(N/'短线与新族空间复核592.json')=='10aeee1ce590fbe5923039a02b53a95d3f599092e7329db2e4b997dc0e15f8c2'
 assert sha(N/'已挂测绘反查592.json')==zz['stock']
 s=load(N/'已挂测绘反查592.json')
 assert s['stage']==160 and pyproj.__version__=='3.8.0'and not pyproj.network.is_network_enabled()
 meta=json.loads(CATA.read_bytes());assert any('Licence Ouverte'in x for x in meta['excerpts'])and 'MNT LiDAR HD'in meta['excerpts']
 existing={key for z in map(json.loads,GRIDLOG.read_bytes().splitlines())for key in z['ids']}
 assert len(existing)==134
 obs=next(map(json.loads,(D561/'正式接收561.jsonl').read_bytes().splitlines()))
 obs['length']=int(obs['length'])
 assert obs['status']==200 and obs['length']==16000513 and obs['scale']==[.5,.5,0] and obs['mode']=='F'
 actual={v['版本ID']:v for v in index87('路线分类',160)if v['来源类型']=='赛事原版'and v['赛事或发布机构']=='Martigues Carro Trail'}
 assert len(actual)==2
 sources={v['版本ID']:v for v in index87('路线来源',160)if v['版本ID']in actual}
 out={};required=set()
 for sid,r in actual.items():
  k=sources[sid]['来源编号'];v=zz['rows'][k];row=zz['point_evidence'][k]
  assert v['spatial']and not v['history']and not v['aliases'] and not v['prior']
  assert v['raw']==r['SHA256']==sources[sid]['路线摘要']
  rec,xy=geometry590(r);f=S.locate(r['目标路径']);q,km=lib.points(f);aug,=lib.single.segments(f)
  assert len(q)==row['n'] and not rec['over200']
  ds=lib.single.dist(xy);ys=np.linspace(0.,ds[-1],int(np.ceil(ds[-1]/10.))+1)
  strict=np.column_stack([np.interp(ys,ds,c)for c in xy.T])
  footprint={};hits=Counter()
  for part,raw in [('original',xy),('added',aug),('station',q),('strict',strict)]:
   assert not exclusion68(raw).any();coords=np.column_stack(PROJECT.transform(*raw.T,errcheck=True))
   blocks=cells(coords);footprint[part]=sorted(blocks)
   assert sum(len(xx[0])for o in blocks.values()for xx in o)==4*len(raw)
   for key,masks in blocks.items():hits[key]+=int(sum(len(t[0])for t in masks))
  keys=sorted(hits);assert not set(keys)&existing
  required.update(keys)
  out[k]=dict(version=sid,raw=v['raw'],source=sources[sid]['来源页'],path=r['目标路径'],km=float(km),geometry=rec,stations=len(q),grid=keys,hits=dict(hits),by_group=footprint,reference_records=len(row['refs']))
 tracked={r['路径']:r for r in index87('资源',160)if r['类别']=='独立测绘'}
 reg=re.compile(r'LHD_FXX_(\d{4})_(\d{4})_MNT_(?:O_)?0M50_LAMB93_IGN69[.]tif')
 prior={m[1]+'-'+m[2]for key in tracked if (m:=reg.search(key))}
 in_progress={m[1]+'-'+m[2]for q in T.glob('terrain-*/LHD_FXX_*_MNT_*tif')if(m:=reg.fullmatch(q.name))}
 assert not required&(prior|in_progress)
 epsg_to_lonlat=pyproj.Transformer.from_crs(2154,4326,always_xy=True)
 for n in required:
  i,j=map(int,n.split('-'));a=np.array([[1000.*i+x,1000.*j-y]for x in(-.25,999.75)for y in(-.25,999.75)])
  b=np.column_stack(epsg_to_lonlat.transform(*a.T,errcheck=True));assert not exclusion68(b).any()and np.all((b[:,0]>4.65)&(b[:,1]<44))
 ids=sorted(required);catalog=[wfs(150,ids[i:i+32])for i in range(0,len(ids),32)]
 assert all(len(u)<1600 for u in catalog)
 keys=sorted(out,key=lambda v:out[v]['km'])
 data=dict(inventory=160,method=sha(N/'mart_setup.py'),eligibility=sha(N/'短线与新族空间复核592.json'),evidence={f.name:sha(f)for f in [D561/'stations561.py',D561/'sizing561.py',D561/'mnt561.py',D561/'native561.py',CATA,GRIDLOG]},public_source=meta['url'],attribution='IGN, MNT LiDAR HD. Licence Ouverte. Each 1 km square uses a 0.5 m grid in Lambert 93 and IGN69 if published.',origin='agency metadata WFS first, only official url_mnt fixed tiles after verification',queries=catalog,rows=out,needed=ids,intersect=len(set.intersection(*(set(v['grid'])for v in out.values()))),in_prior=0,unit_bytes_estimate=obs['length'],estimate_bytes=len(ids)*obs['length'],initial=keys[0],initial_size=len(out[keys[0]]['grid'])*obs['length'])
 target='Martigues原生格网预审.json';put(target,data)
 print(sha(N/target),[(k,len(v['grid']))for k,v in out.items()],data['intersect'],len(required),len(catalog),data['estimate_bytes'],data['initial_size'],flush=True)
if __name__=='__main__':preview()
~~~~~

## 后期/new_ground_agent/probe595.py

原文 SHA-256 56248dd8223b02c0b0a56c2793efa2bc58ecd5909168bb141e94624be9f52279

~~~~~python
"""Offline by default. One preapproved, whole published MNT sheet only after a separate release."""
from ign594 import verify594,FOOT,RAW,LOG,PIN,parse,plan561,robot,H
from mart_setup import CATA,LCSHA,GRIDLOG,PLANSHA,D561,T,N,load,sha
from native561 import inspect as inspect561,exclude as exclude561
from verify561 import test as test561
from finish561 import previous
from PIL import Image
import io,hashlib,time,sys,json,datetime,requests,traceback,os,urllib3
import numpy as np
DEST=T/'terrain-20261227-595'
PLAN=N/'IGN595_固定首幅.json';CHECK=N/'IGN595_离线自验.json';ATTEMPT=N/'IGN595_接收登记.json';RESULT=N/'IGN595_回执.json'
KEY='0863-6252';LIMIT=16100000
META='3026f5a4a4a7414c5b0d270754aadd6c0d338f0fbfeddc0419f7018ddc19917f'
def at_rest():
 assert __debug__ and os.name=='nt'
 assert T.is_dir()and T.resolve()==T and DEST.resolve()==DEST and DEST.parent==T and not DEST.is_junction()
 assert all(f.parent==N and f.resolve()==f for f in (PLAN,CHECK,ATTEMPT,RESULT))
 assert not(T.parent/'写入.lock').exists()
 assert load(T.parent.parent/'文档/采集规范/当前版本.json')['spec']=='1.0.1'
def put_once(f,d):
 assert f.resolve()==f and f.parent==N
 if not f.exists():
  with f.open('x',encoding='utf8')as fp:json.dump(d,fp,ensure_ascii=False,indent=1)
 assert load(f)==json.loads(json.dumps(d));return sha(f)
def version(meta):
 assert meta['coordonnees_nw']==KEY and meta['code_mission']=='21LHD7OQ'and meta['date_edition']=='2025-03-12Z'
 assert meta['date_debut_acquisition']=='2021-06-13Z'and meta['date_fin_acquisition']=='2021-10-17Z'
 fname=verify594(meta)
 return dict(id=KEY,url=meta['url_mnt'],file=fname,edition=meta['date_edition'],mission=meta['code_mission'],start=meta['date_debut_acquisition'],end=meta['date_fin_acquisition'])
def frozen():
 at_rest()
 assert sha(LOG)==META and sha(PIN)==load(LOG)['plan']and sha(FOOT)==load(PIN)['forecast']
 assert sha(RAW)==load(LOG)['sha']and load(LOG)['complete'] and sha(GRIDLOG)==PLANSHA and sha(CATA)==LCSHA
 tags,stock=plan561();assert len(stock)==134
 records=parse('grid',RAW.read_bytes())['items'];items={x['coordonnees_nw']:x for x in records}
 assert len(items)==len(records)==21 and set(items)==set(load(PIN)['expected'])and not set(items)&set(stock)
 for v in records:verify594(v)
 q=load(FOOT);k=q['initial'];assert k=='mart_2026_340711'
 r=q['rows'][k];assert r['grid'][0]==KEY and len(r['grid'])==12 and r['hits'][KEY]==428
 assert KEY not in q['rows']['mart_2026_340714']['grid']
 item=version(items[KEY]);assert item['file']not in {z['file']for z in stock.values()}and item['url']not in {z['url']for z in stock.values()}
 assert set(load(LOG)['names']).isdisjoint(x['file']for x in stock.values())
 return dict(hash=sha(N/'probe595.py'),design=sha(N/'IGN595_设计.md'),receipt=META,registry=sha(RAW),checker=sha(N/'ign594.py'),license=LCSHA,active_grid=PLANSHA,helpers={f.name:sha(f)for f in (D561/'native561.py',D561/'verify561.py',D561/'finish561.py',D561/'sources561.py')},target=DEST.name,primary=k,reference=r['raw'],item=item,budget=LIMIT),stock,items[KEY]
def check_unused(item):
 at_rest()
 assert not DEST.exists()and not any(T.glob('terrain-*/'+item['file']))
 known=exclude561({KEY:item})
 logs,good=previous();assert not any(r.get('status')in(401,403,429,503)or r.get('invalid')for r in logs)
 assert KEY not in good and all(r['file']!=item['file']and r['url']!=item['url']for r in good.values())
 return known|{r['sha']for r in good.values()}
def headers(status,h):
 assert status==200
 assert h.get('Content-Type')=='image/geotiff'
 assert not h.get('Content-Range')and h.get('Content-Encoding','identity')=='identity'
 size=h.get('Content-Length')
 if size:assert 16000000<int(size)<=LIMIT
 return int(size)if size else None
def validate(b,key,length):
 assert 16000000<len(b)<=LIMIT and (not length or len(b)==length)
 q=inspect561(b,key)
 assert q['mode']=='F'and q['compression']==1 and not q['tiled']and q['strips']==1
 x,y=map(int,key.split('-'))
 with Image.open(io.BytesIO(b))as image:
  t=image.tag_v2
  assert tuple(t[33550])==(.5,.5,0.)and tuple(t[33922])==(0.,0.,0.,x*1000-.25,y*1000+.25,0.)
  assert t[259]==1 and len(t[273])==1 and t[279][0]==16000000 and t[273][0]+t[279][0]<=len(b)
  assert int(t[42113])==-9999
  keys=t[34735][4:];a={keys[i]:keys[i+3]for i in range(0,len(keys)-3,4)}
  assert (a[1024],a[1025],a[3076],a[3075])==(1,1,9001,8)
  assert tuple(t[34736])==(49.,44.,3.,46.5,700000.,6600000.) and t[34737].strip('|')=='EPSG:2154'
  z=np.asarray(image);valid=z!=-9999.
  assert np.isfinite(z).all()and ((z[valid]>-500.)&(z[valid]<5000.)).all()and valid.sum()==q['ok']
 return {**q,'size':len(b),'sha':hashlib.sha256(b).hexdigest()}
def selftest():
 spec,stock,meta=frozen();item=spec['item']
 assert not ATTEMPT.exists()and not RESULT.exists()
 check_unused(item)
 ref=next(map(json.loads,(D561/'正式接收561.jsonl').read_bytes().splitlines()))
 assert ref['validated']and ref['id']in stock and ref['id']!=KEY
 test561(ref,stock[ref['id']])
 src=T/'terrain-20261227-561'/ref['file'];assert src.resolve()==src and sha(src)==ref['sha']
 b=src.read_bytes();w={'Content-Type':ref['mime'],'Content-Length':ref['length']}
 n=headers(ref['status'],w);v=validate(b,ref['id'],n);assert v['sha']==ref['sha']and v['ok']==ref['ok']
 negatives={}
 reject={'partial_status':lambda:headers(206,w),'rate_limit':lambda:headers(429,w),'access_denied':lambda:headers(403,w),'unexpected_mime':lambda:headers(200,{**w,'Content-Type':'text/html'}),'too_large':lambda:headers(200,{**w,'Content-Length':str(LIMIT+1)}),'partial_header':lambda:headers(200,{**w,'Content-Range':'bytes 0-9/10'}),'wrong_length':lambda:validate(b,ref['id'],n+1),'wrong_tile':lambda:validate(b,KEY,n),'wrong_mission':lambda:version({**meta,'code_mission':'invalid'}),'wrong_date':lambda:version({**meta,'date_edition':'invalid'}),'wrong_crs':lambda:version({**meta,'systeme_planimetrique':'invalid'})}
 for k,callback in reject.items():
  try:callback()
  except AssertionError:negatives[k]=True
  else:raise RuntimeError(k)
 assert len(negatives)==11 and not DEST.exists()
 p=put_once(PLAN,spec);d=put_once(CHECK,dict(plan=p,helper=spec['helpers'],existing_raw=ref['sha'],known_good=True,expected_rejections=negatives,no_overlap_561=True,network_requests=0))
 print(KEY,p,d,len(negatives),'offline',flush=True)
def commit_response(b,q,item):
 known=check_unused(item)
 assert q['sha']not in known and hashlib.sha256(b).hexdigest()==q['sha']
 f=DEST/item['file'];temp=DEST/(item['file']+'.receiving')
 assert f.parent==temp.parent==DEST and f.resolve()==f and temp.resolve()==temp and not f.exists()and not temp.exists()
 DEST.mkdir(exist_ok=False)
 assert DEST.resolve()==DEST and not DEST.is_junction()
 with temp.open('xb')as w:assert w.write(b)==len(b)
 assert sha(temp)==q['sha']and temp.stat().st_size==len(b) and not f.exists()
 # Same-directory Windows rename has no replace semantics.
 temp.rename(f)
 assert f.resolve()==f and sha(f)==q['sha']and f.stat().st_size==q['size']
 return f.relative_to(T.parent.parent).as_posix()
def single(release):
 spec,stock,meta=frozen();assert load(PLAN)==spec and load(CHECK)['plan']==sha(PLAN)and release==sha(CHECK)
 assert not ATTEMPT.exists()and not RESULT.exists()
 item=spec['item'];check_unused(item)
 with ATTEMPT.open('x',encoding='utf8')as out:json.dump(dict(test=release,plan=sha(PLAN),key=KEY,time=datetime.datetime.now(datetime.timezone.utc).isoformat()),out)
 t=time.monotonic();row=dict(launch=sha(ATTEMPT),plan=sha(PLAN),key=KEY,url=item['url'],received=0,committed=False)
 try:
  with requests.Session()as sess:
   sess.auth=lambda r:r;sess.headers.update({'User-Agent':'PublicTerrainResearch/1.0','Accept-Encoding':'identity'})
   bot,rules=robot(sess,H,[item['url']]);row['policy']=rules
   assert bot and bot.can_fetch('*',item['url'])and bot.can_fetch('PublicTerrainResearch',item['url'])
   rate=bot.request_rate('PublicTerrainResearch')
   time.sleep(max(12.,rules['delay'],bot.crawl_delay('PublicTerrainResearch')or 0.,rate.seconds/rate.requests if rate else 0.))
   check_unused(item)
   with sess.get(item['url'],stream=True,allow_redirects=False,timeout=(15,100))as res:
    row['status']=res.status_code;row['headers']={k:res.headers[k]for k in ('Content-Type','Content-Length','Content-Range','ETag','Last-Modified','Accept-Ranges','Content-Encoding')if k in res.headers}
    length=headers(res.status_code,res.headers);raw=bytearray();next_mark=1000000
    for block in res.iter_content(65536):
     raw.extend(block);row['received']=len(raw);assert len(raw)<=LIMIT
     if len(raw)>=next_mark:
      print('received',len(raw),round(time.monotonic()-t,1),flush=True);next_mark+=2000000
    b=bytes(raw)
   summary=validate(b,KEY,length)
   row.update(check=summary,file=commit_response(b,summary,item),committed=True)
 except Exception as exc:
  row.update(failure=type(exc).__name__,line=traceback.extract_tb(exc.__traceback__)[-1].lineno)
 finally:
  row['seconds']=round(time.monotonic()-t,1)
  print('closed',put_once(RESULT,row),row['received'],row.get('failure'),row['committed'],flush=True)
 if not row['committed']:raise SystemExit(1)
if __name__=='__main__':
 if sys.argv[1:]==['--offline']:selftest()
 elif len(sys.argv)==3 and sys.argv[1]=='--released':single(sys.argv[2])
 else:raise SystemExit('offline requires --offline')
~~~~~

## 后期/new_ground_agent/ready584.py

原文 SHA-256 e59579db91dcbdb7eb51a505251a2399e880757f4f2fd5c6b1cef22fcb813411

~~~~~python
"""Revalidate ground and JAXA/NASA availability by public fixed grid, no held-out samples."""
from co584 import *
sys.path.insert(0,str(P))
from common87 import S,index87,ROOT87,asset68
from PIL import Image
from urllib.parse import parse_qs
import numpy as np
def pin(k,v):
 f=N/k;assert f.resolve()==f and f.parent==N
 if not f.exists():
  with f.open('x',encoding='utf8')as out:json.dump(v,out,ensure_ascii=False,indent=1)
 assert json.loads(f.read_bytes())==json.loads(json.dumps(v))
 print(k,sha(f),flush=True)
def available():
 f=N/'美国空闲复核583.json';assert sha(f)=='2b34931eaa584aa784b52d275ac0868709d24cea404f348528496115861832b1'
 a=json.loads(f.read_bytes());assert a['route_count']==1807 and a['window_count']==95942
 free={v['grid']:v for v in a['rows']if v['area']in ('-107_38','-108_37','-108_38')}
 assert len(free)==55 and all(v['witnesses']==256 for v in free.values())
 pool=index87('资源',159)
 grids={asset68(v):v for v in pool if v.get('产品')=='3DEP'and asset68(v)in free}
 assert free.keys()==grids.keys()
 links=defaultdict(set)
 for x in index87('路线资源',159):links[x['资源路径']].add(x['版本ID'])
 sources={};degrees=set()
 for k,v in grids.items():
  assert v['类别']=='独立测绘'and v['发布机构']=='USGS'and v['来源'].startswith('<source-url>
  f=S.locate(v['路径']);assert f.resolve()==f and v['SHA256']==sha(f) and v['字节数']==f.stat().st_size
  spec=parse_qs(urlsplit(v['来源']).query)
  i,j=map(int,k.split('_'));box=np.array([i,j,i+1,j+1])*512/10800.
  np.testing.assert_allclose(np.array(spec['bbox'][0].split(','),float),box,rtol=0,atol=2e-9)
  assert spec['bboxSR']==spec['imageSR']==['4326']and spec['size']==['512,512']and spec['interpolation']==['RSP_BilinearInterpolation']
  corners=box.reshape(2,2)+np.array([[-.0008,-.0008],[.0008,.0008]])
  for lon in range(int(np.floor(corners[0,0])),int(np.floor(corners[1,0]))+1):
   for lat in range(int(np.floor(corners[0,1])),int(np.floor(corners[1,1]))+1):degrees.add((lon,lat))
  with Image.open(f)as im:
   assert im.size==(512,512)and im.mode=='F'
   t=im.tag_v2;g={p:c for p,_,_,c in np.array(t[34735][4:]).reshape(-1,4)}
   assert g[1025]==1 and g[2048]==4326
   np.testing.assert_allclose(t[33550][:2],[1/10800.,1/10800.],rtol=0,atol=1e-11)
   np.testing.assert_allclose(t[33922][:5],[0,0,0,box[0],box[3]],rtol=0,atol=2e-9)
   a=np.asarray(im);valid=np.isfinite(a)&(a>=-500)&(a<9000)
   if 42113 in t:valid&=a!=np.float32(t[42113])
   sources[k]=dict(sha=v['SHA256'],file=v['路径'],url=v['来源'],size=v['字节数'],used=len(links[v['路径']]),ok=int(valid.sum()),void=int((~valid).sum()),area=free[k]['area'])
 maps={};miss=[]
 for typ in ('JAXA','NASA'):
  rows={(r['西南角经度'],r['西南角纬度']):r for r in pool if r.get('类别')==typ and r.get('产品版本')in ('aw3d30-v3.2','nasadem-hgt-v001')}
  for pos in sorted(degrees):
   key=typ+'_'+str(pos[0])+'_'+str(pos[1])
   if pos not in rows:miss.append(key);continue
   v=rows[pos];f=S.locate(v['路径']);assert f.resolve()==f and v['SHA256']==sha(f)
   with Image.open(f)as im:
    d=3600 if typ=='JAXA'else 3601;assert im.size==(d,d)
    np.testing.assert_allclose(im.tag_v2[33922][:5],[0.,0.,0.,pos[0],pos[1]+1],rtol=0,atol=1e-9)
   maps[key]=dict(sha=v['SHA256'],file=v['路径'])
 out=dict(stage=159,base=ROOT87,method=sha(N/'ready584.py'),screen=sha(N/'美国空闲复核583.json'),sources=sources,maps=maps,missing_envelope=miss,source_grid='USGS 3DEP virtual elevation service, 1/3 arcsec sampling grid. Not a native high-resolution LiDAR acquisition.')
 print(len(sources),sum(x['size']for x in sources.values()),sum(x['void']for x in sources.values()),sum(x['used']for x in sources.values()),len(maps),miss,flush=True)
 pin('科罗拉多底图584.json',out)
if __name__=='__main__':available()
~~~~~

## 后期/new_ground_agent/resume595.py

原文 SHA-256 caf4ce15808ab9442ea7e856c290218505fb1515cff091cce4c922af93cd2f15

~~~~~python
"""Only one IGN tile. Default status is offline. Never repeats a send or starts a second item."""
from pathlib import Path
import os,sys,hashlib,json
HERE=Path(__file__).resolve().parent
LIB=Path('<local-path>')
DIR=LIB/'待导入/采集任务/terrain-20261227-595'
PRIOR=LIB/'待导入/采集任务/terrain-20261227-594/IGN_Martigues_LHD_MNT_21.json'
LAUNCH=HERE/'IGN595_接收登记.json';OUT=HERE/'IGN595_回执.json';STATIONS=HERE/'IGN595_单幅站位.json'
pinned={'probe595.py':'56248dd8223b02c0b0a56c2793efa2bc58ecd5909168bb141e94624be9f52279',
        'station595.py':'d0a17613bc041e38a07ed7a2b0fa9bf04305feaa50c751a6df15e087aec76809',
        'ign594.py':'27cc7f57d46a485fecc69c33e2e38d8dff6947daa82b3d7336a187463f2d1b49',
        'ign594_check.py':'3001d7de13002f2b95dc60e0fa326363a9cf349b635442dda57a5290e2b10dfa',
        'IGN594_回执.json':'3026f5a4a4a7414c5b0d270754aadd6c0d338f0fbfeddc0419f7018ddc19917f',
        'IGN595_固定首幅.json':'1127f71f5d2f163299f4761061be361e1c5746a9d986fdc683ee623670bfae59',
        'IGN595_离线自验.json':'d7f9b23e4819d3f32642a26d31a7bda51de0034d61e0a0dc77ba3377775b0489',
        'IGN595_站位预检.json':'1daef568f25d2c28d593efe367b7e80ff227ffdf486b71ca7fdae2fe3d4f69e9'}
def hash595(f):
 assert f.is_file()and f.resolve()==f
 return hashlib.sha256(f.read_bytes()).hexdigest()
def read595(f):
 assert f.is_file()and f.resolve()==f
 return json.loads(f.read_bytes())
def state():
 assert __debug__ and os.name=='nt' and HERE==Path.cwd()/'temp/terrain40/new_ground_agent'
 assert LIB.resolve()==LIB and DIR.resolve()==DIR and not DIR.is_junction()
 assert all(x.resolve()==x for x in (OUT,LAUNCH,STATIONS))
 assert all(hash595(HERE/k)==digest for k,digest in pinned.items())
 assert hash595(PRIOR)==read595(HERE/'IGN594_回执.json')['sha']
 batch=read595(HERE/'IGN595_固定首幅.json')
 assert batch['target']==DIR.name and batch['item']['id']=='0863-6252'
 if not LAUNCH.exists():
  assert not any(x.exists() for x in (DIR,OUT,STATIONS))
  return 'not-started'
 assert read595(LAUNCH)['plan']==pinned['IGN595_固定首幅.json']
 if not OUT.exists():
  assert not STATIONS.exists()
  return 'in-progress-or-interrupted'
 r=read595(OUT);assert r['launch']==hash595(LAUNCH)and r['plan']==pinned['IGN595_固定首幅.json']
 if not r['committed']:
  assert not STATIONS.exists()
  return 'stopped-'+str(r.get('failure','unknown'))
 raw=DIR/batch['item']['file']
 assert raw==LIB/r['file'] and raw.parent==DIR and raw.resolve()==raw and list(DIR.iterdir())==[raw]
 assert r['check']['sha']==hash595(raw) and raw.stat().st_size==r['check']['size']==r['received']
 if not STATIONS.exists():return 'station-check-pending'
 result=read595(STATIONS)
 assert result['receipt']==hash595(OUT) and result['data_sha']==r['check']['sha']and result['full_line']is False
 return 'single-tile-valid'if result['missing']==0 else 'single-tile-with-gaps'
def run():
 args=sys.argv[1:]or['--status']
 assert args in (['--status'],['--offline'],['--receipt'],['--released-one'])
 current=state();print('595',current,flush=True)
 if args==['--status']:return
 assert read595(LIB/'文档/采集规范/当前版本.json')['spec']=='1.0.1'and not(LIB/'待导入/写入.lock').exists()
 os.environ.update(CUDA_VISIBLE_DEVICES='',PROJ_NETWORK='OFF',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
 from ign594_check import replay
 from probe595 import single,selftest
 from station595 import evaluate
 if args==['--receipt']:
  assert current in ('station-check-pending','single-tile-valid','single-tile-with-gaps')
  evaluate(True);print('595',state(),flush=True);return
 assert current=='not-started'
 replay();selftest();evaluate(False);assert state()=='not-started'
 if args==['--offline']:return
 single(pinned['IGN595_离线自验.json'])
 assert state()=='station-check-pending'
 evaluate(True);print('595',state(),flush=True)
if __name__=='__main__':run()
~~~~~

## 后期/new_ground_agent/station595.py

原文 SHA-256 d0a17613bc041e38a07ed7a2b0fa9bf04305feaa50c751a6df15e087aec76809

~~~~~python
"""Read-only per-tile check at original vertices and station geometry. No interpolation over voids."""
from probe595 import *
from mart_setup import geometry590,index87,lib,S,PROJECT,cells,exclusion68
from urllib.parse import urlsplit
def station_groups():
 q=load(FOOT);pub=q['rows'][q['initial']];spec=load(PLAN)
 assert spec['reference']==pub['raw']and spec['item']['id']==KEY and spec['hash']==sha(N/'probe595.py')
 v,=[v for v in index87('路线分类',160)if v['版本ID']==pub['version']and v['来源类型']=='赛事原版']
 assert v['SHA256']==pub['raw'] and v['目标路径']==pub['path']
 info,raw=geometry590(v);assert info==pub['geometry']
 gp=S.locate(pub['path']);q,km=lib.points(gp);aug,=lib.single.segments(gp)
 d=lib.single.dist(raw);xs=np.linspace(0.,d[-1],int(np.ceil(d[-1]/10.))+1)
 strict=np.column_stack([np.interp(xs,d,u)for u in raw.T])
 assert len(q)==1517 and len(raw)==583 and not exclusion68(np.vstack([raw,aug,q,strict])).any()
 return dict(original=raw,added=aug,station=q,strict=strict)
def counts(group,arr=None):
 grid=np.column_stack(PROJECT.transform(*group.T,errcheck=True));parts=cells(grid)
 mask=parts[KEY];contact=np.zeros(len(grid),int);weights=np.zeros(len(grid));good=np.zeros(len(grid),int)
 for ix,x,y,w in mask:
  assert np.all((x>=0)&(x<2000)&(y>=0)&(y<2000))and np.all(w>0)
  contact[ix]+=1;weights[ix]+=w
  if arr is not None:
   vals=arr[y,x];ok=np.isfinite(vals)&(vals!=-9999.)
   good[ix]+=ok
 assert np.all((contact>=0)&(contact<=4))
 assert np.allclose(weights[contact==4],1.,rtol=0.,atol=1e-10)
 obs=dict(points=len(grid),all_four=int((contact==4).sum()),cross_tile=int(((contact>0)&(contact<4)).sum()),outside=int((contact==0).sum()),corners=int(contact.sum()))
 assert obs['points']==obs['all_four']+obs['cross_tile']+obs['outside']
 if arr is not None:
  obs.update(valid_corners=int(good.sum()),missing_corners=int(contact.sum()-good.sum()),complete_station=int((good==4).sum()),invalid_points=int((good<contact).sum()))
 return obs
def evaluate(live=False):
 assert sha(PLAN)=='1127f71f5d2f163299f4761061be361e1c5746a9d986fdc683ee623670bfae59'and sha(CHECK)=='d7f9b23e4819d3f32642a26d31a7bda51de0034d61e0a0dc77ba3377775b0489'
 q=load(FOOT);samples=station_groups()
 spec=load(PLAN)
 pre={k:counts(x)for k,x in samples.items()};assert sum(v['corners']for v in pre.values())==q['rows'][q['initial']]['hits'][KEY]==428
 summary=dict(code=sha(N/'station595.py'),plan=sha(PLAN),id=KEY,probe_only=True,sets=pre)
 path=N/'IGN595_站位预检.json'
 if not live:
  print(put_once(path,summary),pre,flush=True);return
 assert load(path)==summary and RESULT.is_file()
 obs=load(RESULT);assert obs['committed'] and obs['launch']==sha(ATTEMPT) and obs['plan']==sha(PLAN)and obs['url']==spec['item']['url']
 raw=DEST/spec['item']['file'];assert raw.resolve()==raw and raw.parent==DEST and raw.relative_to(T.parent.parent).as_posix()==obs['file']
 n=headers(obs['status'],obs['headers']);b=raw.read_bytes()
 m=validate(b,KEY,n);assert json.loads(json.dumps(m))==obs['check']and sha(raw)==m['sha']
 with Image.open(io.BytesIO(b))as terrain:
  a=np.asarray(terrain);assess={k:counts(x,a)for k,x in samples.items()}
 missing=sum(v['missing_corners']for v in assess.values());complete=missing==0
 evidence=dict(script=sha(N/'station595.py'),forecast=sha(path),receipt=sha(RESULT),data_sha=m['sha'],sets=assess,missing=missing,all_observed_corners_valid=complete,full_line=False)
 print(put_once(N/'IGN595_单幅站位.json',evidence),assess,flush=True)
if __name__=='__main__':
 assert sys.argv[1:]in (['--offline'],['--receipt'])
 evaluate(sys.argv[1:]!=['--offline'])
~~~~~

## 后期/new_ground_agent/tail551.py

原文 SHA-256 f5622bc8f0685ca107ac705a419ab8a1582c71a997798669d2bd36acb1a962dc

~~~~~python
"""Discarded pre-allocation experiment. Never run. No files or requests made."""
raise RuntimeError("未启用。禁止用原件路径预占，既有队列独立完成。")
from parallel551 import *
from urllib3.exceptions import HTTPError
TAIL='加拿大区间尾回执551.jsonl'
def settings():
 check_file(N,'parallel551.py','ef9ec74e30cea1ddffbe2c41fd5bbd86c60c0ef691e32b2a84596acb5425bf0f')
 plan,files=check_prior();table,parts=blockplan(plan,files)
 assert len(parts)==32 and load(check_file(N,PLAN,BLOCK))['parts']==parts
 assert [(p['lo'],p['hi'])for p in parts[30:]]==[(15256169941,15257120768),(15258864346,15260887490)]
 assert DEST.parent==T and DEST.resolve()==DEST and not DEST.is_junction()
 return table,parts,[names(p['lo'],p['hi'])for p in parts]
def execute():
 table,parts,names0=settings()
 a=receipt();b=sides()
 assert len(a)==20 and len(b)==13 and set(names0[16:29])==set(b)
 old={(r['size'],r['modified'])for r in (a|b).values()}
 assert len(old)==1 and not (N/TAIL).exists()
 assert {f.name for f in DEST.iterdir()}==set(a)|set(b) and not any(list(T.glob('terrain-*/'+n))for n in names0[30:])
 with requests.Session()as http:
  http.auth=lambda x:x;http.headers['Accept-Encoding']='identity'
  with http.get('https://canelevation-dem.s3.ca-central-1.amazonaws.com/robots.txt',stream=True,allow_redirects=False,timeout=(15,45))as r:
   print('robots',r.status_code,flush=True);assert r.status_code in (200,404)
   s=r.raw.read(512001,decode_content=True);assert len(s)<=512000
   bot=rp.RobotFileParser();bot.parse(s.decode('utf8').splitlines()if r.status_code==200 else[])
   assert bot.can_fetch('*',URL)and not bot.crawl_delay('*')and not bot.request_rate('*')
  last=time.monotonic()
  # Existing worker can only leave slot 29 after creating the file AND its receipt.
  # It cannot request slot 30 if the native slot-30 pathname already exists.
  for idx in (30,31):
   part=parts[idx];lo=part['lo'];hi=part['hi'];fn=names0[idx];dest=DEST/fn
   assert not list(T.glob('terrain-*/'+fn))and dest.resolve()==dest and not dest.exists()
   if idx==30 and (DEST/names0[29]).exists():print('handoff cancelled: 29 complete',flush=True);return
   total=hi-lo+1;buf=bytearray()
   with dest.open('xb')as out:
    if idx==30:assert not (DEST/names0[29]).exists()
    assert (DEST/names0[30]).exists()and DEST.resolve()==DEST and dest.resolve()==dest
    print('reserved',idx,total,flush=True)
    for attempt in range(3):
     start=lo+len(buf);headers={'Range':f'bytes={start}-{hi}','If-Match':ETAG}
     time.sleep(max(0.,last+4.-time.monotonic()));last=time.monotonic()
     try:
      with http.get(URL,headers=headers,stream=True,allow_redirects=False,timeout=(16,90))as r:
       hd=r.headers;assert r.status_code==206,(r.status_code,idx)
       assert hd['Content-Range'].startswith(f'bytes {start}-{hi}/')and hd['ETag']==ETAG and hd.get('Content-Encoding','identity')=='identity'
       size=int(hd['Content-Range'].split('/')[-1]);assert (size,hd['Last-Modified'])in old
       assert int(hd['Content-Length'])==hi-start+1
       while len(buf)<total:
        block=r.raw.read(min(65536,total-len(buf)),decode_content=False)
        if not block:raise EOFError()
        buf.extend(block)
        if len(buf)%262144==0 or len(buf)==total:print('received',idx,len(buf),total,flush=True)
        if time.monotonic()-last>1200 and len(buf)<total:raise TimeoutError()
       break
     except (requests.exceptions.Timeout,requests.exceptions.ConnectionError,HTTPError,EOFError,TimeoutError)as exc:
      print('transport',type(exc).__name__,idx,len(buf),attempt,flush=True)
      if attempt==2:raise
    assert total==len(buf) and dest.resolve()==dest and DEST.resolve()==DEST
    out.write(buf)
   h=sha(dest);assert h==hashlib.sha256(buf).hexdigest()
   rec=dict(url=URL,lo=lo,hi=hi,size=size,modified=hd['Last-Modified'],etag=ETAG,status=206,file=fn,sha=h,length=total)
   for ident,body in payload(part,table):assert native(body).shape==(512,512)
   with (N/TAIL).open('a',encoding='utf8')as w:w.write(json.dumps(rec)+'\n')
   print('verified',idx,h,flush=True)
def assemble():
 table,parts,names0=settings();a=receipt();b=sides()
 assert len(a)==20 and len(b)==14 and set(names0[16:30])==set(b)
 t=[json.loads(v)for v in (N/TAIL).read_bytes().splitlines()]
 assert [v['file']for v in t]==names0[30:]
 assert len({(v['size'],v['modified'])for v in list(a.values())+list(b.values())+t})==1
 for v in t:
  assert v['url']==URL and v['etag']==ETAG and v['status']==206 and v['length']==v['hi']-v['lo']+1
  check_file(DEST,v['file'],v['sha'])
 with (N/SIDE).open('ab')as w:w.write((N/TAIL).read_bytes())
 assert set(sides())==set(names0[16:])
 print('side complete',len(sides()),sha(N/SIDE))
if __name__=='__main__':
 assert sys.argv[1]in ('get','assemble')
 execute()if sys.argv[1]=='get'else assemble()
~~~~~

## 后期/terrain_net_agent/collection561/collect561.py

原文 SHA-256 445e0333d529464f43ed92506cecbee02b8e60fff2dc661b8907852b9de9fe9f

~~~~~python
"""One intake, original fixed sheets only. Two streaming calls at most, starts >= 6s apart."""
from verify561 import *
from stream561 import get
from concurrent.futures import ThreadPoolExecutor, wait,FIRST_COMPLETED
from threading import local

TLS=local()
MAX=16100000


def pull(src,policy,known):
    if not hasattr(TLS,"client"):
        TLS.client=requests.Session()
        TLS.client.auth=lambda req:req
    r=get(TLS.client,src,BUDGET-MAX,set(known))
    if "sha"in r:
        try:
            test(r,src)
            r["validated"]=True
        except Exception as e:
            r["invalid"]=type(e).__name__
    return r


def schedule():
    tags,src=plan()
    refs=exclude(src)
    rows,good=journal()
    if not good:
        raise RuntimeError("no checked pilot")
    probe=tags["VCO12595"][len(tags["VCO12595"])//2]
    reserved=(set() if LEDGER.exists() else {probe})
    known={r["id"]for r in rows}|reserved
    held=sum(r["size"]for r in good.values())+MAX*len(reserved)
    estimates=held
    targets=[]
    for k in sorted(tags,key=lambda v:len(tags[v])):
        remain=[i for i in tags[k]if i not in known]
        if not remain:
            continue
        if estimates+len(remain)*MAX>BUDGET:
            print(k,"deferred for budget",len(remain),flush=True)
            continue
        targets.append((k,remain))
        estimates+=len(remain)*MAX
        known.update(remain)
    assert estimates<=BUDGET
    for i,r in good.items():
        test(r,src[i])
        refs.add(r["sha"])
    assert all(not (DEST/src[i]["file"]).exists()for _,batch in targets for i in batch)
    print("checked",len(good),"plan",[(k,len(t))for k,t in targets],"current + reserved",held,"limit",estimates,flush=True)
    if sys.argv[1:]!=["--verified-sheets"]or not targets:
        return
    with requests.Session()as s:
        bot,policy=robot(s,H,[src[i]["url"]for k,t in targets for i in t])
    assert bot and all(bot.can_fetch("*",src[i]["url"])for k,t in targets for i in t)
    interval=max(6.,policy["delay"])
    next_at=time.monotonic()+interval
    stop=False
    with ThreadPoolExecutor(max_workers=2)as pool:
        for route,order in targets:
            pending={}
            left=list(order)
            while pending or (left and not stop):
                if left and not stop and len(pending)<2 and time.monotonic()>=next_at:
                    ident=left.pop(0)
                    future=pool.submit(pull,src[ident],policy,frozenset(refs))
                    pending[future]=ident
                    next_at=time.monotonic()+interval
                    continue
                timeout=max(.05,next_at-time.monotonic()) if left and not stop and len(pending)<2 else 45
                if not pending:
                    time.sleep(timeout)
                    continue
                finished,_=wait(pending,timeout,return_when=FIRST_COMPLETED)
                for future in finished:
                    i=pending.pop(future)
                    r=future.result()
                    append(BULK,r)
                    assert r["id"]==i
                    if r.get("sha"):
                        held+=r["size"]
                        assert held<=BUDGET and r["sha"]not in refs
                        refs.add(r["sha"])
                    print(route,i,r.get("status"),r.get("failure"),r.get("invalid"),"remain",len(pending)+len(left),"held",held,flush=True)
                    if r.get("status")in (403,429,503)or r.get("invalid")or r.get("failure")in ("AssertionError","length"):
                        stop=True
                    if not r.get("validated"):
                        left.clear()
                if stop and not pending:
                    return
            if stop:
                break


if __name__=="__main__":
    schedule()
~~~~~

## 后期/terrain_net_agent/collection561/compressed561.py

原文 SHA-256 bb19d7ff8476c4f9b8dcf98acd5df9775207382d3b580f4455f05397a356dc01

~~~~~python
"""Serial replacement for a released route after three interrupted responses. Same fixed official URLs."""
from cooldown561 import *

def recover(key,route):
    assert __debug__
    selftest()
    tags,src=plan()
    assert len(src)==134 and sum(map(len,tags.values()))==len(src)
    rows,done=checked_archive(src)
    attempts=Counter(r["id"]for r in rows if r["id"]in tags[route])
    remaining=set(tags[route])-set(done)
    todo=sorted(i for i in remaining if attempts[i]<2)
    deferred=remaining-set(todo)
    print("group",route,"available",len(tags[route])-len(remaining),"planned",len(todo),"deferred",sorted(deferred),flush=True)
    if not todo:
        return
    known=exclude({i:src[i]for i in remaining})
    known.update(r["sha"] for r in done.values())
    assert all(not (DEST/src[i]["file"]).exists()for i in remaining)
    for i in set(tags[route])&set(done):
        test(done[i],src[i])
    assert key in ("--status","--closed-serial")
    if key=="--status":
        return
    failures=0
    with requests.Session()as s:
        urls=[src[i]["url"]for i in todo]
        bot,policy=robot(s,H,urls)
        assert bot and all(bot.can_fetch("*",u)for u in urls)
        for i in todo:
            while attempts[i]<2:
                time.sleep(max(policy["delay"],90 if attempts[i]or failures else 20))
                rows,have=checked_archive(src)
                assert i not in have and sum(r["id"]==i for r in rows)==attempts[i]
                assert not (DEST/src[i]["file"]).exists()
                known.update(r["sha"]for r in have.values())
                print("request",route,i,attempts[i]+1,flush=True)
                row=download(s,src[i],known,sha(Path(__file__).resolve()))
                row["recovery"]="HTTP content-encoding negotiation on released group with network interruptions"
                append(HERE/("续收561_"+route+".jsonl"),row)
                print("result",route,i,row.get("status"),row.get("secs"),row.get("failure"),row.get("validated"),flush=True)
                if row.get("validated"):
                    failures=0
                    break
                attempts[i]+=1
                failures+=1
                if row.get("status")not in (None,200) or row.get("failure")not in NET or row.get("sha")or failures>=3:
                    raise RuntimeError("stopped on transport or data quality gate")
    if set(tags[route])<=set(previous()[1]):
        sys.argv=[sys.argv[0],route]
        handoff561.main()


if __name__=="__main__":
    assert len(sys.argv)==3
    recover(*sys.argv[1:])
~~~~~

## 后期/terrain_net_agent/collection561/contracts561.py

原文 SHA-256 9fe4f848c0cf23b807127b10d5d596e9b046e4bfd6925541880f0fb2716ffe6b

~~~~~python
"""Raw product catalogue and public WCS descriptions only. No spatial queries."""
from sources561 import *
from urllib.parse import urlencode
C="https://data.geoscience.fr/"
LOG=HERE/"契约561.jsonl"


def docs():
    u=check()
    assert sha(META)=="fb0df4363044d5217d11cb855a1a92ad242e94529317abf6ddf0ffba824529e1"
    rec={r["tag"]:r for r in map(json.loads,META.read_text("utf8").splitlines())}
    t=rec["metadata"]
    assert t["sha"]=="09f958d39a8860c5f4814b38c91b02c6b0eac7c5356eb37b11d9dc0950820109"
    assert "Licence Ouverte / Open License (compatible ODC-BY, CC-BY 2.0)"in t["excerpts"]
    feed=H+"telechargement/resource/RGEALTI"
    assert feed in t["links"]
    row,=[r for r in rec["opendta"]["rows"] if r["org"]=="Bureau de Recherches Géologiques et Minières"]
    wcs=C+"api/rgealti/wcs?service=WCS&request=GetCapabilities"
    assert row["license"]=="lov2"and wcs in row["urls"]
    <local-option>
    assert token in rec["listing"]["excerpts"]
    ws=u["listing"].split("?")[0]
    query=dict(SERVICE="WFS",VERSION="2.0.0",REQUEST="DescribeFeatureType",TYPENAMES=token)
    return dict(wcs=wcs,release=feed,lidar=ws+"?"+urlencode(query))


def allow(s,host,urls):
    if host!=C:
        return robot(s,host,urls)
    assert all(u.startswith(C+"api/rgealti/wcs?")for u in urls)
    s.auth=lambda r:r
    with s.get(host+"robots.txt",timeout=(13,35),allow_redirects=False)as r:
        if r.status_code not in (200,404)or (r.status_code==200 and b"<html" in r.content.lower()):
            return None,dict(status=r.status_code)
        p=robotparser.RobotFileParser()
        p.parse(r.text.splitlines()if r.status_code==200 else [])
    return p,dict(status=r.status_code,delay=max(5,p.crawl_delay("*") or 0))


def fields(tag,b):
    assert b"<!DOCTYPE"not in b.upper()and b"<!ENTITY"not in b.upper()
    if b.lstrip().startswith(b"{"):
        obj=json.loads(b)
        return dict(type="json",fields=list(obj)[:20])
    root=etree.fromstring(b,etree.XMLParser(no_network=True,resolve_entities=False))
    form=etree.QName(root).localname
    if tag=="release":
        rows=[]
        all_=root.findall("./{*}entry")
        for e in all_:
            t=" ".join(e.itertext()).strip()
            refs=[x.get("href")for x in e.findall("{*}link") if x.get("href")]
            if re.search("(?i)D0(14|27|35|50|76)[_-]",t+str(refs)) and "1M"in (t+str(refs)).upper():
                rows.append(dict(title=t[:260],links=[u for u in refs if safeurl(u)][:3]))
        return dict(type=form,count=len(all_),rows=rows[:20],
            first=etree.tostring(all_[0],encoding="unicode")[:1200] if all_ else "",
            navigation=[e.get("href")for e in root.findall("./{*}link")if safeurl(e.get("href",""))])
    if tag=="lidar":
        return dict(type=form,fields=[(n.get("name"),n.get("type"))for n in root.findall(".//{*}element")][:40])
    keep=("CoverageId","Identifier","formatSupported","crsSupported","GridEnvelope","low","high","pos",
          "axisLabels","offsetVector","Envelope","GridFunction","Description","name","Title","coverageSubtype","LowerCorner","UpperCorner","ExceptionText","supportedCRS")
    res={}
    for n in root.iter():
        if not isinstance(n.tag,str):continue
        k=etree.QName(n).localname
        if k not in keep:continue
        v=(n.text or "").strip()if n.text and n.text.strip()else dict(n.attrib)
        if k=="crsSupported"and "2154"not in str(v):
            continue
        if v not in res.setdefault(k,[]) and len(res[k])<25:
            res[k].append(v)
    return dict(type=form,version=root.get("version"),terms=res)


def fetch(plan,journal):
    assert not journal.exists()
    cache={}
    with requests.Session() as s:
        for tag,u in plan.items():
            row=dict(tag=tag,url=u)
            host="https://"+urlsplit(u).netloc+"/"
            try:
                if host not in cache:
                    cache[host]=allow(s,host,[v for v in plan.values() if v.startswith(host)])
                p,policy=cache[host]
                row.update(policy=policy)
                if p is None or not p.can_fetch("*",u):
                    row["stop"]="policy"
                    continue
                time.sleep(policy["delay"])
                with s.get(u,timeout=(15,58),stream=True,allow_redirects=False)as r:
                    row.update(status=r.status_code,mime=r.headers.get("Content-Type"))
                    if r.status_code==200:
                        b=r.raw.read(8000001,decode_content=True)
                        assert len(b)<=8000000
                        row.update(sha=hashlib.sha256(b).hexdigest(),size=len(b))
                        row.update(fields(tag,b))
                    elif r.is_redirect and safeurl(r.headers["Location"]):
                        row["next"]=r.headers["Location"]
            except Exception as e:
                row["error"]=type(e).__name__
            finally:
                append(journal,row)
                print(tag,row.get("status"),row.get("error"),row.get("stop"),row.get("type"),flush=True)


if __name__=="__main__":
    assert not DEST.exists()
    fetch(docs(),LOG)
~~~~~

## 后期/terrain_net_agent/collection561/cooldown561.py

原文 SHA-256 6ff71035c809fd950e5a3d9a42d0b1b0fc208fe6678b116632370dabdb53fa88

~~~~~python
"""Record transport-only failures before an isolated, delayed retry. No changes to official image or URL."""
from finish561 import *
import handoff561
import zlib,gzip
from datetime import datetime,timezone

CAP=16_100_000
NET={"ChunkedEncodingError","ReadTimeout","ReadTimeoutError","ConnectionError","TimeoutError","ProtocolError"}


def checked_archive(src):
    rows,done=previous()
    assert set(done)<=set(src)and len(done)==len({r["sha"]for r in done.values()})
    assert sum(r["size"]for r in done.values())<=BUDGET and len(src)*CAP<=BUDGET
    assert all(r.get("status")in (200,None) and not r.get("invalid") for r in rows)
    return rows,done


def checkpoint(name,src):
    rows,done=checked_archive(src)
    out={}
    for i,item in src.items():
        prior=[r for r in rows if r["id"]==i]
        if i not in done and len(prior)==2 and all(r.get("failure")in NET for r in prior):
            assert not (DEST/item["file"]).exists()
            out[i]=[hashlib.sha256(json.dumps(r,sort_keys=True).encode()).hexdigest()for r in prior]
    assert out
    path=HERE/name
    assert not path.exists() and path.parent==HERE
    now=datetime.now(timezone.utc)
    print(out.keys(),save(name,dict(eligible=out,as_of_utc=now.isoformat(),plan=PLANSHA,code=sha(Path(__file__).resolve()))))


def representation(raw,encoding,limit=CAP):
    transport=hashlib.sha256()
    decoded=bytearray()
    decoder=zlib.decompressobj(16+zlib.MAX_WBITS)if encoding=="gzip"else None
    total=0
    last=0
    for block in raw:
        total+=len(block)
        assert total<=limit+100000
        transport.update(block)
        decoded.extend(decoder.decompress(block,limit+1-len(decoded))if decoder is not None else block)
        assert len(decoded)<=limit
        if len(decoded)-last>=4_000_000:
            print("transfer",total,"bytes","original",len(decoded),flush=True)
            last=len(decoded)
    if decoder is not None:
        assert decoder.eof and not decoder.unconsumed_tail and not decoder.unused_data
        assert not decoder.flush()
    return bytes(decoded),total,transport.hexdigest()


def selftest():
    original=b"abc"*1000
    zipped=gzip.compress(original)
    for encoding,b in [("identity",original),("gzip",zipped)]:
        buf,n,h=representation([b[:8],b[8:]],encoding)
        assert buf==original and n==len(b)and h==hashlib.sha256(b).hexdigest()
    for v,lim in [(zipped[:-1],3500),(zipped+b"extra",3500),(zipped,100)]:
        try:
            representation([v],"gzip",lim)
        except AssertionError:
            pass
        else:
            raise ValueError("missing integrity gate")


def download(s,item,known,mark):
    start=time.monotonic()
    row=dict(**item,record=mark,recovery="HTTP content-encoding negotiation after cooldown")
    try:
        with s.get(item["url"],stream=True,allow_redirects=False,timeout=(16,100),
                   headers={"Accept-Encoding":"gzip, identity"})as r:
            row.update(status=r.status_code,etag=r.headers.get("ETag"),mime=r.headers.get("Content-Type"),
                    length=r.headers.get("Content-Length"),accept=r.headers.get("Accept-Ranges"),
                    span=r.headers.get("Content-Range"),modified=r.headers.get("Last-Modified"),
                    encoding=r.headers.get("Content-Encoding","identity").lower())
            print("official response",item["id"],row["status"],row["mime"],row["encoding"],row["length"],flush=True)
            if row["status"]!=200:
                return row
            assert row["mime"]=="image/geotiff" and row["encoding"]in ("gzip","identity")and row["span"]is None
            assert not row["length"]or int(row["length"])<=CAP+100000
            original,n,digest=representation(r.raw.stream(65536,decode_content=False),row["encoding"])
            assert not row["length"]or int(row["length"])==n
            row.update(wire=n,wirehash=digest)
            meta=inspect(original,item["id"])
            assert meta["mode"]=="F" and meta["compression"]==1
            row.update(meta)
            commit(row,original,BUDGET-CAP,known)
            test(row,item)
            row["validated"]=True
    except Exception as e:
        row.update(failure=type(e).__name__)
    finally:
        row["secs"]=round(time.monotonic()-start,1)
    return row


def main():
    selftest()
    tags,src=plan()
    op,key=sys.argv[1:3]
    assert re.fullmatch("[0-9]{8}T[0-9]{4}",key)
    name="断流记录561_"+key+".json"
    if op=="--checkpoint":
        assert len(sys.argv)==3
        checkpoint(name,src)
        return
    assert op in ("--status","--one-closed-missing")
    info=json.loads((HERE/name).read_bytes())
    assert info["code"]==sha(Path(__file__).resolve())and info["plan"]==PLANSHA
    elapsed=(datetime.now(timezone.utc)-datetime.fromisoformat(info["as_of_utc"])).total_seconds()
    route=sys.argv[3]
    missing=sys.argv[4]
    rows,done=checked_archive(src)
    remain=set(tags[route])-set(done)
    print(route,"absent",len(remain),"elapsed",int(elapsed),flush=True)
    if op=="--status":
        return
    assert elapsed>=3600 and remain=={missing} and missing in info["eligible"]
    prior=[hashlib.sha256(json.dumps(r,sort_keys=True).encode()).hexdigest()for r in rows if r["id"]==missing]
    assert len(prior)==2 and prior==info["eligible"][missing]
    item=src[missing]
    assert not (DEST/item["file"]).exists()
    known=exclude({missing:item})
    known.update(r["sha"]for r in done.values())
    with requests.Session()as s:
        robotfile,contract=robot(s,H,[item["url"]])
        assert robotfile and robotfile.can_fetch("*",item["url"])
        time.sleep(max(15.,contract["delay"]))
        r=download(s,item,known,sha(HERE/name))
        append(HERE/("续收561_"+route+".jsonl"),r)
        print(route,missing,r.get("status"),r.get("failure"),r["secs"],r.get("validated"),flush=True)
        if not r.get("validated"):
            raise RuntimeError("delayed retry failed")
    sys.argv=[sys.argv[0],route]
    handoff561.main()


if __name__=="__main__":
    main()
~~~~~

## 后期/terrain_net_agent/collection561/finish561.py

原文 SHA-256 67b6bdc98f931aafe14bafe961205de3a451789aa582f5ed0278ca02cc4997bf

~~~~~python
"""Serial fallback only for a route the parallel reader has already left.
Re-read the first timed-out official sheet at most once. Preserve every validated TIFF already held.
"""
from verify561 import *
from stream561 import get
import urllib3
SUPP=HERE/"补收561.jsonl"


def previous():
    items,good=journal()
    extra=[json.loads(s) for log in (SUPP,*sorted(HERE.glob("续收561_VCO*.jsonl")))if log.exists()
           for s in log.read_text("utf8").splitlines()]
    for r in extra:
        if "sha"in r:
            assert r["id"]not in good
            good[r["id"]]=r
    return items+extra,good


def stream(session,src,known):
    start=time.monotonic()
    record=dict(**src)
    try:
        with session.get(src["url"],headers={"Accept-Encoding":"identity"},stream=True,allow_redirects=False,timeout=(15,100))as r:
            record.update(status=r.status_code,etag=r.headers.get("ETag"),mime=r.headers.get("Content-Type"),
                  length=r.headers.get("Content-Length"),accept=r.headers.get("Accept-Ranges"),
                  span=r.headers.get("Content-Range"),modified=r.headers.get("Last-Modified"))
            if r.status_code!=200:
                return record
            assert r.headers.get("Content-Encoding","identity")=="identity" and record["mime"]=="image/geotiff"
            assert record["length"] is None or int(record["length"])<=16100000
            b=bytearray()
            next_report=4000000
            for block in r.iter_content(65536):
                b.extend(block)
                assert len(b)<=16100000
                if len(b)>=next_report:
                    print("checkpoint",src["id"],len(b),round(time.monotonic()-start,1),flush=True)
                    next_report+=4000000
            assert not record["length"]or len(b)==int(record["length"])
            b=bytes(b)
            metadata=inspect(b,src["id"])
            assert metadata["mode"]=="F" and metadata["compression"]==1
            record.update(metadata)
            commit(record,b,BUDGET-16100000,known)
            test(record,src)
            record["validated"]=True
    except Exception as ex:
        record.update(failure=type(ex).__name__)
    finally:
        record["secs"]=round(time.monotonic()-start,1)
    return record


def todo():
    sheets,source=plan()
    assert len(source)*16100000<=BUDGET
    assert sum(map(len,sheets.values()))==len(source)
    known=exclude(source)
    received,done=previous()
    assert not any(r.get("invalid")or r.get("status")in (403,429,503)for r in received)
    tasks={}
    for label in sys.argv[2:]:
        ids=sheets[label]
        # The primary worker discards the remainder of a route after a single failed request,
        # finishes only its one pending item and moves onto the following cohort.
        batch=[r for r in received if r["id"] in ids]
        assert any(r.get("failure")in ("TimeoutError","ConnectionError","ReadTimeout","ReadTimeoutError","SSLError") for r in batch)
        assert any(r["id"]not in ids for r in received[received.index(batch[-1])+1:]) or (label=="VCO12595" and
              batch[-1]["id"]=="0381-6852"and batch[-2].get("failure")=="TimeoutError")
        attempts=Counter(r["id"]for r in batch)
        for i in ids:
            if i in done:
                test(done[i],source[i])
                known.add(done[i]["sha"])
            elif attempts[i]<2:
                assert not (DEST/source[i]["file"]).exists()
                tasks[i]=source[i]
    print("supplemental sheets",len(tasks),"unique",len(done),flush=True)
    if not tasks or sys.argv[1]!="--recover":
        return
    with requests.Session()as s:
        p,rules=robot(s,H,[a["url"]for a in tasks.values()])
        assert p and all(p.can_fetch("*",a["url"])for a in tasks.values())
        for i,item in tasks.items():
            time.sleep(max(12,rules["delay"]))
            if (DEST/item["file"]).exists():
                raise FileExistsError(i)
            row=stream(s,item,known)
            append(SUPP,row)
            print(i,row.get("status"),row.get("secs"),row.get("failure"),row.get("validated"),flush=True)
            if not row.get("validated"):
                break


if __name__=="__main__":
    todo()
~~~~~

## 后期/terrain_net_agent/collection561/grids561.py

原文 SHA-256 dc7d6a96e04fe4336802cfb814a62717940f2b09f9e07c992fb9e97590f607d6

~~~~~python
"""Integer public km sheet identifiers only, sorted independently of geometry."""
from mnt561 import *
from sizing561 import xy_of,np,stages
CATA=HERE/"地面契约561.jsonl"
LAY="IGNF_LIDAR-HD_MNT_ELEVATION.ELEVATIONGRIDCOVERAGE.LAMB93"
ID="IGNF_MNT-LIDAR-HD"
GRIDLOG=HERE/"整数图幅561.jsonl"


def look():
    cf=check()
    cap=SRC/"terrain-20261226-187/caps.xml"
    g=etree.parse(str(cap),etree.XMLParser(no_network=True,resolve_entities=False))
    target,=[r for r in g.findall(".//{*}Layer") if r.findtext("{*}Name")==LAY]
    assert target.findtext("{*}Title")=="MNT issu de LiDAR HD"
    assert target.findtext("{*}CRS")=="EPSG:2154"
    labels={r.findtext("{*}Name"):r.findtext("{*}Title")for r in target.findall("{*}Style")}
    assert labels["normal"]=="Données Brutes"
    refs={v for x in g.findall(".//{*}OnlineResource") for v in x.attrib.values()}
    link=cf["metadata"].replace("ID=IGNF_RGE-ALTI","ID="+ID)
    assert link in refs
    return link


def calculate():
    check()
    assert sha(DISC)=="a9a4a93073d7211afa406fd5625c1e180ef76633dfb885647e0465efc04d41af"
    item,=json.loads(DISC.read_text("utf8").splitlines()[0])["items"]
    assert item["coordonnees_nw"]=="0371-6389"and "LHD_FXX_0371_6389_MNT_O_0M50_LAMB93_IGN69.tif"in item["url_mnt"]
    sheets={}
    for key,row in json.loads((ROOT/"空间登记533.json").read_bytes())["rows"].items():
        p=xy_of(row)
        refs=set()
        for q in [-1,1]:
            for r in [-1,1]:
                # Official pixel centres at whole and half metres, upper-left image corner offset by 0.25m.
                b=np.floor((p+[q+.25,r-.25])/1000).astype(int)
                refs.update(f"{int(x):04d}-{int(y+1):04d}" for x,y in set(map(tuple,b)))
        sheets[key]=sorted(refs)
    return sheets


def preload():
    assert not DEST.exists()
    m=calculate()
    ids=sorted(set().union(*m.values()))
    print(len(ids),{k:len(v)for k,v in m.items()},flush=True)
    return ids


def public():
    ids=preload()
    c=json.loads(CATA.read_text("utf8").splitlines()[0])
    assert c["url"]==look() and c["status"]==200 and c["size"]>3000
    assert any("Licence Ouverte"in v for v in c["excerpts"])
    assert not GRIDLOG.exists()
    docs=[(ids[i:i+32],wfs(150,ids[i:i+32]))for i in range(0,len(ids),32)]
    with requests.Session()as s:
        p,policy=robot(s,H,[url for _,url in docs])
        for keys,url in docs:
            assert len(url)<1600 and p.can_fetch("*",url)
            time.sleep(policy["delay"])
            row=dict(ids=keys,request=url,policy=policy)
            try:
                with s.get(url,allow_redirects=False,stream=True,timeout=(15,50))as r:
                    row.update(status=r.status_code)
                    if r.status_code==200:
                        b=r.raw.read(1200001,decode_content=True)
                        assert len(b)<1200000
                        row.update(sha=hashlib.sha256(b).hexdigest(),**parse("grid",b))
                        assert all(v["coordonnees_nw"]in keys for v in row.get("items",[]))
            except Exception as e:
                row["error"]=type(e).__name__
            append(GRIDLOG,row)
            print(len(keys),row.get("status"),row.get("found"),row.get("error"),flush=True)
            if row.get("error")or row.get("status")!=200 or not row.get("items"):
                break


if __name__=="__main__":
    if sys.argv[1:]==["--metadata"]:
        get(dict(mnt=look()),CATA)
    elif sys.argv[1:]==["--official-ids"]:
        public()
    else:
        print(look())
        preload()
~~~~~

## 后期/terrain_net_agent/collection561/handoff561.py

原文 SHA-256 9dc13e01a9d37f3beab58fba45e12cd7dcfbc13b646752998d6e77864577f823

~~~~~python
"""Read-only per-route receipt verification. Draft is rooted under library only when adopted by lead."""
from verify561 import *
from finish561 import previous
from urllib.parse import parse_qs

PILOT="0d1347f0c4460f0c4c369992711052644bd9abaa031b0d47bebbfb8f98ea0f4d"
SPACE="b4d5e2b3c4c3d2768f3a025691b4f0eda6495b30c100ef2de2f86f93fb587d79"


def pixels(r,src):
    a=test(r,src)
    p=DEST/r["file"]
    with Image.open(p)as im:
        offset,=im.tag_v2[273]
        length,=im.tag_v2[279]
    with p.open("rb")as f:
        order=f.read(4)
    assert order in (b"II*\x00",b"MM\x00*")and offset+length==p.stat().st_size
    q=np.memmap(p,mode="r",dtype="<f4" if order[:2]==b"II"else ">f4",offset=offset,shape=(2000,2000))
    assert np.array_equal(np.where(np.isfinite(a),a,-9999.),q)
    return a


def coverage(key,r,sets,n,nt,done,source):
    values=np.zeros(nt)
    hits=np.zeros(nt,dtype=int)
    missing=np.zeros(nt,dtype=int)
    weights=np.zeros(nt)
    counts={}
    refs=[]
    for ident,entries in sorted(sets.items()):
        if ident not in done:
            continue
        doc=done[ident]
        a=pixels(doc,source[ident])
        count=0
        good=0
        for inds,x,y,w in entries:
            z=a[y,x]
            ok=np.isfinite(z)
            values[inds]+=w*z
            weights[inds]+=w
            hits[inds]+=1
            missing[inds]+=~ok
            count+=len(inds)
            good+=int(ok.sum())
        counts[ident]=dict(total=count,good=good,sha=doc["sha"],size=doc["size"])
        if good>0:
            basis=(f'IGN MNT LiDAR HD，Licence Ouverte，出典 IGN。编号 {ident}，任务 {doc["mission"]}，发布 {doc["edition"]}。'
                f'官方 url_mnt 原生整公里 GeoTIFF，RGF93 Lambert-93，IGN69，高度米。2000×2000，格距 0.5 米，PixelIsArea，'
                f'无值 −9999。覆盖 {key} 的原顶点、加密点与约十米站所需 {count} 个邻点引用，其中 {good} 个有效。'
                '来自分类激光点云的地面、水面和虚拟点，水面与桥面须区分。与旧 RGE ALTI 同线分列。')
            refs.append(dict(文件=(DEST/doc["file"]).relative_to(LIB).as_posix(),SHA256=doc["sha"],来源=doc["url"],
                         发布机构="IGN",产品="MNT-LiDAR-HD",地区="法国",批次="20261227-561",关联依据=basis))
    ok=(hits==4)&(missing==0)
    assert np.all(np.isfinite(values[ok]))and np.max(abs(weights[ok]-1),initial=0)<1e-8
    nv=r["count"]
    ns=r["samples"]
    audit=dict(key=key,version=r["version"],gpx=r["raw"],tiles=len(sets),received=len(counts),
         unavailable=sorted(set(sets)-set(counts)),covered=int(ok.sum()),required=nt,incomplete=int((hits<4).sum()),
         bad=int(((hits==4)&(missing>0)).sum()),vertices=[int(ok[:nv].sum()),nv],
         dense=[int(ok[nv:-ns].sum()),n],stations=[int(ok[-ns:].sum()),ns],
         touched=counts,complete=bool(ok.all()))
    return audit,refs


def draft(r,refs):
    job=SRC/"terrain-20261227-529/job.json"
    assert sha(job)==PILOT
    item,=[v for v in json.loads(job.read_bytes())["items"]if v["SHA256"]==r["raw"]]
    gpx=job.parent/item["文件"]
    assert gpx.resolve()==gpx and gpx.parent==job.parent and sha(gpx)==r["raw"]
    item.update(文件=gpx.relative_to(LIB).as_posix(),路线ID=r["version"].rsplit("-",1)[0],独立测绘=refs)
    assert item["已核对"] and item["来源类型"]=="公共步道"
    return dict(items=[item])


def main():
    assert sha(HERE/"空间核验561.json")==SPACE
    sheets,sources=plan()
    ledger,done=previous()
    assert all(r["size"]<=16100000 for r in done.values()) and sum(r["size"]for r in done.values())<=BUDGET
    assert len(done)==len({r["sha"]for r in done.values()})
    print("sheets",len(done),"attempts",len(ledger),"bytes",sum(r["size"]for r in done.values()),flush=True)
    for key,r,b,n,t in station_inputs():
        if sys.argv[1:]and key not in sys.argv[1:]:
            continue
        assert set(b)==set(sheets[key])
        have=set(b)&set(done)
        if not have:
            continue
        report,refs=coverage(key,r,b,n,t,done,sources)
        print(key,report["received"],report["tiles"],report["vertices"],report["stations"],report["bad"],flush=True)
        if report["received"]==report["tiles"]:
            report.update(code=sha(Path(__file__).resolve()),sources=PLANSHA,project=STUDY,license=LCSHA,existing=SPACE)
            print("audit",save("核验561_"+key+".json",report))
            if report["complete"]:
                print("draft",save("交接561_"+key+".json",draft(r,refs)))


if __name__=="__main__":
    main()
~~~~~

## 后期/terrain_net_agent/collection561/head561.py

原文 SHA-256 778aa9cd9314fe77d7c5130422ebf1a5596d7204b846cb15556149aa3c585b66

~~~~~python
"""Header-only capacity test against a separate published sheet. No response body."""
from native561 import *
if __name__=="__main__":
    tags,sources=plan()
    exclude(sources)
    ordered=sorted(tags,key=lambda k:len(tags[k]))
    probe=tags[ordered[0]][len(tags[ordered[0]])//2]
    # One official sheet from a second release cohort.
    item=next(sources[k]for k in tags[ordered[1]] if sources[k]["edition"]!=sources[probe]["edition"])
    out=HERE/"响应头561.json"
    assert not out.exists()
    with requests.Session()as s:
        bot,policy=robot(s,H,[item["url"]])
        assert bot and bot.can_fetch("*",item["url"])
        time.sleep(policy["delay"])
        with s.head(item["url"],timeout=(20,45),allow_redirects=False,headers={"Accept-Encoding":"identity"})as r:
            h={k:r.headers[k]for k in ("Content-Length","Accept-Ranges","ETag","Content-Type","Last-Modified","Content-Encoding","Transfer-Encoding")if k in r.headers}
            print(r.status_code,h)
            print(save(out.name,dict(id=item["id"],status=r.status_code,headers=h)))
~~~~~

## 后期/terrain_net_agent/collection561/mnt561.py

原文 SHA-256 4c8f723f95e19382eeabedbe97e322427babca645dd5017aced21f0f362c6cb9

~~~~~python
"""Published IGN WFS non-geometry descriptors. No line coordinates, no clipping or routing queries."""
from contracts561 import *
from urllib.parse import parse_qs
from collections import Counter
DISC=HERE/"格号契约561.jsonl"
TYPE="IGNF_LIDAR-HD_METADONNEE:metadata"
ATTR=("coordonnees_nw","url_mnt","date_edition","code_mission","systeme_altimetrique","systeme_planimetrique","date_debut_acquisition","date_fin_acquisition","capteur")


def wfs(count,ids=()):
    assert sha(LOG)=="879b0035e864bcf96ea5425607c90be96098c788afffa7f16c0229dbeb0b9d92"
    a,b,c=map(json.loads,LOG.read_text("utf8").splitlines())
    assert c["tag"]=="lidar"and set(ATTR)<={x[0]for x in c["fields"]}
    url=H+"wfs/ows"
    assert c["url"].startswith(url+"?")
    params=dict(SERVICE="WFS",VERSION="2.0.0",REQUEST="GetFeature",TYPENAMES=TYPE,
                PROPERTYNAME=",".join(ATTR),OUTPUTFORMAT="application/json",COUNT=count)
    if ids:
        assert all(re.fullmatch(r"\d{4}-\d{4}",z)for z in ids)
        params["CQL_FILTER"]="coordonnees_nw IN ("+",".join("'"+z+"'"for z in ids)+")"
    return url+"?"+urlencode(params)


def definitions():
    u=docs()
    address=json.loads(META.read_text("utf8").splitlines()[0])["url"]
    assert address.endswith("ID=IGNF_RGE-ALTI")
    data={tag:address.replace("IGNF_RGE-ALTI",val)for tag,val in [("metadata","IGNF_LIDAR-HD_METADONNEE"),("lidar","IGNF_LIDAR-HD_MNT")]}
    return dict(grid=wfs(1),**data)


def parse(tag,b):
    if tag=="grid":
        if b.lstrip().startswith(b"{"):
            d=json.loads(b)
            attrs=[{k:r["properties"][k]for k in ATTR}for r in d["features"]]
            assert all(not v["url_mnt"]or safeurl(v["url_mnt"]) for v in attrs)
            return dict(found=d.get("numberMatched"),items=attrs)
        return dict(message=fields("failure",b))
    if tag=="download":
        return fields("release",b)
    if tag=="wfs":
        root=etree.fromstring(b,etree.XMLParser(no_network=True,resolve_entities=False))
        result=[]
        for row in root.findall(".//{*}FeatureType"):
            name=row.findtext("{*}Name")
            title=row.findtext("{*}Title")
            if name and ("LIDAR-HD"in name or "RGEALTI"in name or "LiDAR HD"in str(title)):
                result.append(dict(name=name,title=title,urls=[v for t in row.findall("{*}MetadataURL")for v in t.attrib.values() if safeurl(v)]))
        return dict(catalog=result)
    return summarize("metadata",b)


def get(docs,out):
    assert not out.exists() and all(u.startswith(H) for u in docs.values())
    with requests.Session()as s:
        bot,rules=robot(s,H,docs.values())
        assert bot
        for tag,u in docs.items():
            assert bot.can_fetch("*",u)
            time.sleep(rules["delay"])
            row=dict(tag=tag,url=u,rules=rules)
            try:
                with s.get(u,timeout=(15,50),allow_redirects=False,stream=True) as r:
                    row.update(status=r.status_code,mime=r.headers.get("Content-Type"))
                    if r.status_code==200:
                        b=r.raw.read(12000001,decode_content=True)
                        assert len(b)<=12000000
                        row.update(size=len(b),sha=hashlib.sha256(b).hexdigest())
                        row.update(parse(tag,b))
            except Exception as e:
                row["failure"]=type(e).__name__
            append(out,row)
            print(tag,row.get("status"),row.get("failure"),row.get("size"),flush=True)
            if row.get("status") in (403,429,503):
                break


if __name__=="__main__":
    assert not DEST.exists()
    get(definitions(),DISC)
~~~~~

## 后期/terrain_net_agent/collection561/native561.py

原文 SHA-256 8098ae05daa9074330bc5587229e52f14645f986bf21ab1e0fedab5ea0fbe2b1

~~~~~python
"""Consume unchanged published 1 km MNT product URLs only. Record any interrupted request."""
from grids561 import *
import io
from PIL import Image
from collections import defaultdict
BUDGET=2200000000
LEDGER=HERE/"接收561.jsonl"
PLANSHA="e9dfb6d1bd600fcc3467b42f610ad105c0890e2a411cffec1d966d11559bb252"
LCSHA="48b9448b2a991a0773f593d82e82840694adfb6e8e2888b9c3c81d45182c8728"


def plan():
    assert sha(CATA)==LCSHA and sha(GRIDLOG)==PLANSHA
    info=json.loads(CATA.read_text("utf8"))
    assert info["url"]==look()and any("Licence Ouverte"in x for x in info["excerpts"])
    assert "MNT LiDAR HD"in info["excerpts"]
    tags=calculate()
    sources={}
    for v in map(json.loads,GRIDLOG.read_text("utf8").splitlines()):
        assert v["found"]==len(v["items"])==len(v["ids"])
        assert set(v["ids"])=={a["coordonnees_nw"]for a in v["items"]}
        for r in v["items"]:
            key=r["coordonnees_nw"]
            assert key not in sources
            url=r["url_mnt"]
            x,y=map(int,key.split("-"))
            assert url.startswith(H+"wms-r") and safeurl(url)
            p=urlsplit(url)
            q=parse_qs(p.query,keep_blank_values=True)
            fname,=q["FILENAME"]
            assert re.fullmatch(f"LHD_FXX_{x:04d}_{y:04d}_MNT_(?:O_)?0M50_LAMB93_IGN69[.]tif",fname)
            assert p.path in ("/wms-r","/wms-r/"+fname)
            values=dict(SERVICE="WMS",VERSION="1.3.0",EXCEPTIONS="text/xml",REQUEST="GetMap",LAYERS=LAY,
                FORMAT="image/geotiff",STYLES="",CRS="EPSG:2154",WIDTH="2000",HEIGHT="2000",FILENAME=fname)
            assert set(q)==set(values)|{"BBOX"} and all(q[k]==[a]for k,a in values.items())
            # Validate public product URL against its own integer NW sheet number. Do not construct a route query.
            assert list(map(float,q["BBOX"][0].split(",")))==[x*1000-.25,y*1000-999.75,x*1000+999.75,y*1000+.25]
            assert r["systeme_altimetrique"]=="IGN69" and r["systeme_planimetrique"]=="LAMB93"
            sources[key]=dict(id=key,url=url,file=fname,edition=r["date_edition"],mission=r["code_mission"])
    assert len(sources)==134 and set(sources)==set().union(*tags.values())
    return tags,sources


def prior():
    rows=[json.loads(line)for line in LEDGER.read_text("utf8").splitlines()]if LEDGER.exists()else []
    done={r["id"]:r for r in rows if r.get("sha")}
    assert len(done)==sum(bool(r.get("sha"))for r in rows)
    return rows,done


def exclude(sources):
    p=next(base/"变更/目录与索引/资源索引/资源.jsonl"for base in stages() if (base/"变更/目录与索引/资源索引/资源.jsonl").is_file())
    paths={r["file"]for r in sources.values()}
    links={r["url"]for r in sources.values()}
    hashed=set()
    with p.open(encoding="utf-8-sig") as f:
        for line in f:
            x=json.loads(line)
            assert x["来源"] not in links
            if x["类别"]=="独立测绘":
                assert Path(x["路径"]).name not in paths
                hashed.add(x["SHA256"])
    assert not any(v.parent!=DEST and v.name in paths for v in SRC.glob("terrain-*/LHD_FXX_*_MNT_*.tif"))
    return hashed


def raw_size(done):
    files={r["file"]:r["size"]for r in done.values()}
    on_disk={p.name:p.stat().st_size for p in DEST.iterdir() if p.is_file()and p.resolve()==p and not p.is_symlink()}if DEST.exists()else {}
    assert files==on_disk
    return sum(files.values())


def commit(row,b,held,known):
    assert held+len(b)<=BUDGET
    name=row["file"]
    assert re.fullmatch(r"LHD_FXX_\d{4}_\d{4}_MNT_(?:O_)?0M50_LAMB93_IGN69[.](?:tif|bin)",name)
    digest=hashlib.sha256(b).hexdigest()
    assert digest not in known
    f=DEST/name
    if not DEST.exists():
        DEST.mkdir(exist_ok=False)
    assert DEST.resolve()==DEST and DEST.parent==SRC and not DEST.is_junction()
    assert f.parent==DEST and f.resolve()==f and not f.exists()
    with f.open("xb")as data:
        data.write(b)
    assert sha(f)==digest
    row.update(size=len(b),sha=digest)
    known.add(digest)


def inspect(b,key):
    assert b[:4]in (b"II*\x00",b"MM\x00*")
    with Image.open(io.BytesIO(b))as im:
        assert im.format=="TIFF"and im.size==(2000,2000)
        tags=im.tag_v2
        report=dict(mode=im.mode,compression=int(tags[259]),tiled=324 in tags,scale=tags.get(33550),tie=tags.get(33922),
            nodata=tags.get(42113),keys=tags.get(34735),strips=len(tags.get(273,[])))
        if im.mode=="F":
            a=np.asarray(im)
            ok=np.isfinite(a)&(a>-500)&(a<5000)
            report["ok"]=int(ok.sum())
            report["min"]=float(a[ok].min())if ok.any()else None
            report["max"]=float(a[ok].max())if ok.any()else None
        return report


def fetch_one(s,item,probe,held,known):
    h=dict(**item)
    headers={"Accept-Encoding":"identity"}
    if probe:
        headers["Range"]="bytes=0-65535"
    try:
        with s.get(item["url"],stream=True,allow_redirects=False,timeout=(16,100),headers=headers)as res:
            h.update(status=res.status_code,etag=res.headers.get("ETag"),mime=res.headers.get("Content-Type"),
                     length=res.headers.get("Content-Length"),accept=res.headers.get("Accept-Ranges"),
                     span=res.headers.get("Content-Range"),modified=res.headers.get("Last-Modified"))
            if res.status_code not in (200,206):return h
            assert res.headers.get("Content-Encoding","identity")=="identity"
            maxsize=min(24500000,BUDGET-held)
            if h["length"] and int(h["length"])>maxsize:
                h["failure"]="length"
                return h
            b=res.raw.read(maxsize+1,decode_content=False)
            assert len(b)<=maxsize and (not h["length"]or len(b)==int(h["length"]))
            if b[:4] not in (b"II*\x00",b"MM\x00*"):
                h["failure"]="not-geotiff"
                return h
            if res.status_code==206:
                assert probe and re.fullmatch(r"bytes 0-65535/[0-9]+",h["span"])and len(b)==65536
                if not h["etag"]or h["etag"].startswith("W/"):
                    h["failure"]="no strong etag"
                    return h
                h.update(file=item["file"].replace(".tif",".bin"),prefix=True)
            else:
                h.update(inspect(b,item["id"]))
            commit(h,b,held,known)
    except Exception as e:
        h.update(failure=type(e).__name__)
    return h


def main():
    tags,sources=plan()
    known=exclude(sources)
    rows,done=prior()
    held=raw_size(done)
    targets=sorted(tags,key=lambda k:len(tags[k]))
    print([(k,len(tags[k]),sum(q in done for q in tags[k]))for k in targets],held,flush=True)
    if sys.argv[1:]!=["--first-sheet"]:
        return
    assert not rows and not DEST.exists()
    key=tags[targets[0]][len(tags[targets[0]])//2]
    a=sources[key]
    with requests.Session()as s:
        bot,policy=robot(s,H,[a["url"]])
        assert bot and bot.can_fetch("*",a["url"])
        time.sleep(policy["delay"])
        r=fetch_one(s,a,True,held,known)
        append(LEDGER,r)
        print({k:v for k,v in r.items()if k not in ("url","file","id")},flush=True)


if __name__=="__main__":
    main()
~~~~~

## 后期/terrain_net_agent/collection561/resume561.py

原文 SHA-256 5c3f7fc8231c7028bd398ce2d94adf78ba1e098e27e085f584f952975d1fabcc

~~~~~python
"""Slow, one writer per previously released group. Receipts isolated by route; never use a task twice."""
from finish561 import *
import handoff561


def main():
    tags,src=plan()
    allkeys=sorted(tags,key=lambda k:len(tags[k]))
    assert len(src)==sum(len(t)for t in tags.values())==134 and len(src)*16100000<=BUDGET
    mode=sys.argv[1]
    allowed=sys.argv[2:]
    assert mode in ("--status","--released","--closed")and all(k in allkeys for k in allowed)
    assert len(allowed)==len(set(allowed))
    primary=journal()[0]
    active=set(r["id"]for r in primary)
    rows,have=previous()
    assert not any(r.get("invalid") or r.get("status")in (403,429,503)for r in rows)
    assert len(have)==len(set(x["sha"]for x in have.values()))
    assert set(have)<=set(src)and all(x["size"]<=16100000 for x in have.values())
    attempts=Counter(r["id"]for r in rows)
    for k in allkeys:
        print(k,sum(i in have for i in tags[k]),'/',len(tags[k]),'attempts',sum(attempts[i]for i in tags[k]),flush=True)
    targets={}
    for k in allowed:
        if mode=="--released":
            assert k!="VCO12595" and any(i in active for x in allkeys[allkeys.index(k)+1:] for i in tags[x])
        for i in tags[k]:
            if i in have:
                test(have[i],src[i])
            elif attempts[i]<2:
                assert not (DEST/src[i]["file"]).exists()
                targets[i]=src[i]
    known=exclude(targets)
    known.update(r["sha"]for r in have.values())
    print("selected",len(targets),flush=True)
    if mode=="--status" or not targets:
        return
    with requests.Session()as s:
        urls=[item["url"]for item in targets.values()]
        bot,rules=robot(s,H,urls)
        assert bot and all(bot.can_fetch("*",u)for u in urls)
        errors=0
        for k in allowed:
            log=HERE/("续收561_"+k+".jsonl")
            for i in tags[k]:
                if i not in targets:
                    continue
                while attempts[i]<2:
                    time.sleep(max(12 if attempts[i]==0 else 45,rules["delay"]))
                    last,good=previous()
                    assert all(r.get("status")not in (403,429,503)and not r.get("invalid")for r in last)
                    assert not (DEST/src[i]["file"]).exists() and not i in good
                    assert sum(r["id"]==i for r in last)==attempts[i]
                    known.update(q["sha"]for q in good.values())
                    print("start",k,i,attempts[i]+1,flush=True)
                    r=stream(s,src[i],known)
                    append(log,r)
                    attempts[i]+=1
                    print(k,i,r.get("status"),r.get("failure"),r.get("validated"),r["secs"],flush=True)
                    if r.get("validated"):
                        errors=0
                        break
                    errors+=1
                    if ("sha"in r or r.get("status") not in (None,200)or errors>=3 or
                            r.get("failure")not in ("ReadTimeout","ReadTimeoutError","TimeoutError","ConnectionError","ChunkedEncodingError")):
                        return
            if set(tags[k])<=set(previous()[1]):
                saved=sys.argv
                sys.argv=[saved[0],k]
                try:
                    handoff561.main()
                finally:
                    sys.argv=saved


if __name__=="__main__":
    main()
~~~~~

## 后期/terrain_net_agent/collection561/review561.py

原文 SHA-256 7811b18724bc552db19d484d8b321dc962325b49be2da1af01bcf25538f0ef9d

~~~~~python
"""Status only, no native data reads or writes. Must use handoff561.py for full acceptance."""
from pathlib import Path
from collections import Counter
import json
HERE=Path(__file__).resolve().parent
STORE=Path("<local-path>")
if __name__=="__main__":
    logs=["接收561.jsonl","流式561.jsonl","正式接收561.jsonl","补收561.jsonl"]+[f.name for f in sorted(HERE.glob("续收561_VCO*.jsonl"))]
    rows=[json.loads(line) for log in logs if (HERE/log).exists()
          for line in (HERE/log).read_text("utf8").splitlines() if line.endswith("}")]
    current={r["id"]:r for r in rows if "sha"in r}
    assert len(current)==sum(bool(r.get("sha"))for r in rows)
    masks=Counter((r.get("status"),r.get("failure"),r.get("invalid"))for r in rows)
    print("files",len(current),"/ 134, bytes",sum(r["size"]for r in current.values()),"complete transport",masks)
    print("remaining after errors",sorted({r["id"]for r in rows}-set(current)))
    print([(r["id"],r.get("secs"),r.get("validated"))for r in sorted(rows,key=lambda x:(STORE/x["file"]).stat().st_mtime if (STORE/x["file"]).is_file()else 0)[-3:]])
~~~~~

## 后期/terrain_net_agent/collection561/sizing561.py

原文 SHA-256 cba7ff59032effd2d31baf2aee60ec69604d8b46b7322dafe44cfe3dc7b0581b

~~~~~python
"""Offline count only. No source coordinates published."""
from sources561 import *
import numpy as np
from collections import Counter
deps=ROOT.parent/"terrain-china/deps"
assert deps.is_dir() and deps.resolve()==deps
sys.path.insert(0,str(deps))
import pyproj
assert pyproj.__version__=="3.8.0" and pyproj.proj_version_str=="9.8.1"
pyproj.network.set_network_enabled(False)
PROJECT=pyproj.Transformer.from_crs(4326,2154,always_xy=True)


def stages():
    return sorted([p for p in INDEX.iterdir()if p.name.isdigit() and p.is_dir()],reverse=True)


def file(rel,h):
    assert rel.startswith(("线路/公共步道/徒步/法国/Via Columbani/","其他数据源/独立测绘/法国/IGN/"))
    for base in [LIB/"数据"]+[p/"变更"for p in stages()]:
        f=base/rel
        if f.is_file():
            assert f.resolve()==f and f.is_relative_to(base) and sha(f)==h
            return f
    raise FileNotFoundError(rel)


def xy_of(row):
    p=file(row["path"],row["raw"])
    body=p.read_bytes()
    assert b"<!DOCTYPE" not in body.upper() and b"<!ENTITY"not in body.upper()
    root=etree.fromstring(body,etree.XMLParser(no_network=True,resolve_entities=False))
    seg,=root.findall(".//{*}trkseg")
    points=np.array([(float(a.get("lon")),float(a.get("lat"))) for a in seg.findall("{*}trkpt")])
    assert len(points)==row["count"]
    z=np.column_stack(PROJECT.transform(*points.T))
    edges=np.linalg.norm(np.diff(z,axis=0),axis=1)
    assert abs(sum(edges)/1000-row["km"])<.15 and max(edges)<500
    n=np.maximum(np.ceil(edges/3).astype(int),1)
    return np.vstack([a+(b-a)*(np.arange(m)/m)[:,None] for a,b,m in zip(z[:-1],z[1:],n)]+[z[-1]])


def inventory():
    check()
    stock=stages()
    current=next(p/"变更/目录与索引/资源索引/资源.jsonl"for p in stock if (p/"变更/目录与索引/资源索引/资源.jsonl").exists())
    catalog={}
    with current.open(encoding="utf-8-sig")as f:
        for line in f:
            a=json.loads(line)
            if a["类别"]=="独立测绘" and a["路径"].startswith("其他数据源/独立测绘/法国/"):
                catalog[a["路径"]]=a
    docs=json.loads((ROOT/"空间登记533.json").read_bytes())["rows"]
    assert len(docs)==6
    report={}
    kmset=set()
    old=set()
    for key,row in docs.items():
        assert row["key"]==key and row["family"]=="VCO"
        for tag,rec in row["surface"].items():
            assert catalog[rec["路径"]]["SHA256"]==rec["SHA256"]
            p=file(rec["路径"],rec["SHA256"])
            assert p.stat().st_size==512*512*4
            assert "WIDTH=512&HEIGHT=512"in rec["来源"]and "CRS=CRS%3A84"in rec["来源"]
            old.add(rec["SHA256"])
        q=xy_of(row)
        cells=set()
        for ox in [-1,1]:
            for oy in [-1,1]:
                cells.update(map(tuple,np.floor((q+[ox,oy])/1000).astype(int)))
        kmset|=cells
        report[key]=dict(sha=row["raw"],surface=len(row["surface"]),approx_cells=len(cells),length_km=row["km"])
    num=len(kmset)
    stats=dict(stage=stock[0].name,catalog=sha(current),origins=STUDY,old_tiles=len(old),products=Counter(a["产品"]for a in catalog.values()),
         rows=report,approx_cells=num,bytes_1m_f32=num*4000000,bytes_half_m_f32=num*16000000)
    print(stats["products"],num,stats["bytes_1m_f32"],stats["bytes_half_m_f32"],len(old))
    print(save("容量561.json",stats))


if __name__=="__main__":
    inventory()
~~~~~

## 后期/terrain_net_agent/collection561/snapshot561.py

原文 SHA-256 d4c1e8c84b5ac1f94bf0c3cda8ce6ad1cf7540bea8058209f6c22ad705cbd85b

~~~~~python
"""Preserve immutable receipt evidence of the original 561 queues before future handoff."""
from handoff561 import *
from collections import Counter

def snapshot():
    tags,src=plan()
    ledger,done=previous()
    assert len(done)==30 and len(ledger)==58 and raw_size(done)==480015390
    assert len({r["sha"]for r in done.values()})==len(done)
    counts=Counter(v["id"]for v in ledger)
    assert all(r.get("status")in (None,200) for r in ledger)
    logs=list(HERE.glob("续收561_VCO*.jsonl"))+[HERE/k for k in ("接收561.jsonl","流式561.jsonl","正式接收561.jsonl","补收561.jsonl")]
    evidence=[HERE/k for k in ("整数图幅561.jsonl","地面契约561.jsonl","空间核验561.json","说明561.md","交接说明561.md","断流记录561_20261227T2237.json")]
    sources=[*logs,*evidence,*HERE.glob("*561.py")]
    notes={}
    for key,r,b,n,t in station_inputs():
        assert set(b)==set(tags[key])
        report,refs=coverage(key,r,b,n,t,done,src)
        assert not report["complete"]and report["received"]==len(refs)
        report["attempts"]={i:counts[i]for i in sorted(tags[key])}
        notes[key]=report
        print(key,report["received"],report["tiles"],report["vertices"],report["dense"],report["stations"],report["bad"])
    result=dict(instant="2026-12-27T22:44:51+08:00",files={p.name:sha(p)for p in sorted(sources)},size=480015390,
           total=134,received=len(done),attempts=len(ledger),pending=134-len(done),distinct_attempted=len(counts),
           events=dict(Counter(v.get("failure","complete")for v in ledger)),groups=notes,
           received_hash={k:r["sha"]for k,r in sorted(done.items())})
    print(result["events"],result["distinct_attempted"])
    print(save("收件快照561_20261227T2244.json",result))


if __name__=="__main__":
    snapshot()
~~~~~

## 后期/terrain_net_agent/collection561/sources561.py

原文 SHA-256 9a0f34493d868b210458f7bf3eac78980b7c4836f8d62ed31fbf73b442ca7eec

~~~~~python
"""IGN public product metadata only. Task 561 contract. No route information sent."""
from pathlib import Path
import sys,json,re,time,hashlib
from urllib.parse import urlsplit,urljoin
from urllib import robotparser
import requests
from lxml import etree,html
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from inventory_es import INDEX,LIB,BATCH,sha,PIN
SRC=LIB/"待导入/采集任务"
ROOT=HERE.parents[1]
DEST=SRC/"terrain-20261227-561"
H="https://data.geopf.fr/"
G="https://cartes.gouv.fr/"
D="https://www.data.gouv.fr/"
CAPS="3a85933add5a222f359a0e24c0f7615b122df068d871c692f60083f887ebd7ca"
STUDY="469f3404a16b279080475bb24ce90dc24bec22ad0503778775523e3e584157a2"
META=HERE/"目录561.jsonl"


def save(name,doc):
    p=HERE/name
    assert p.parent==HERE and p.resolve()==p
    b=(json.dumps(doc,ensure_ascii=False,indent=1,allow_nan=False)+"\n").encode()
    if p.exists():
        assert b==p.read_bytes()
    else:
        with p.open("xb")as f:
            f.write(b)
    return sha(p)


def append(path,doc):
    assert path.parent==HERE and path.resolve()==path and path.suffix==".jsonl"
    with path.open("a",encoding="utf8")as f:
        f.write(json.dumps(doc,ensure_ascii=False)+"\n")


def check():
    assert __debug__ and HERE.name=="collection561"
    for p in (SRC,DEST,HERE,LIB,ROOT):
        assert p.resolve()==p and not p.is_junction() and not p.is_symlink()
    assert sha(LIB/"数据/SHA256SUMS.txt")==BATCH
    assert json.loads((LIB/"文档/采集规范/当前版本.json").read_bytes())["spec"]=="1.0.1"
    cat=ROOT/"法国高程图层187.json"
    assert sha(cat)==CAPS and sha(ROOT/"空间登记533.json")==STUDY
    r=json.loads(cat.read_bytes())
    x=SRC/"terrain-20261226-187/caps.xml"
    assert sha(x)==r["hash"]
    name="ELEVATION.ELEVATIONGRIDCOVERAGE.HIGHRES"
    record=r["layers"][name]
    assert record["label"]=="Modèle Numérique de Terrain issu du RGEALTI"
    page,meta=[r[0]for r in record["links"]]
    assert page==G+"rechercher-une-donnee/dataset/IGNF_RGE-ALTI" and meta.startswith(H+"csw?REQUEST=GetRecordById") and meta.endswith("ID=IGNF_RGE-ALTI")
    return dict(metadata=meta,official=page,public=H+"telechargement/capabilities",
           listing=H+"wfs/ows?SERVICE=WFS&VERSION=2.0.0&REQUEST=GetCapabilities",
           opendta=D+"api/1/datasets/?q=RGE%20ALTI&page_size=10",lidar=D+"api/1/datasets/?q=IGN%20LiDAR%20HD%20MNT&page_size=10")


def robot(s,base,links):
    assert base in (H,G,D) and all(q.startswith(base) for q in links)
    s.auth=lambda r:r
    with s.get(base+"robots.txt",timeout=(12,35),allow_redirects=False) as r:
        if r.status_code not in [200,404] or (r.status_code==200 and b"<html" in r.content.lower()):
            return None,dict(status=r.status_code)
        p=robotparser.RobotFileParser()
        p.parse(r.text.splitlines()if r.status_code==200 else [])
        return p,dict(status=r.status_code,delay=max(5.,p.crawl_delay("*")or 0.))


def safeurl(u):
    s=urlsplit(u)
    return s.scheme=="https" and not s.username and not s.fragment and len(s.netloc)<65 and len(u)<=550 and not re.search("(?i)token|signature|password|authorization|key=|x-amz",u)


def summarize(tag,b):
    tokens=["rgealti","rge alti","rge-alti","lidar hd","lidarhd","lidar_hd","lidar-hd","mnt 1m","licence","licens","etalab"]
    if tag in ("opendta","lidar"):
        rows=[]
        for a in json.loads(b)["data"]:
            refs=[w["url"]for w in a["resources"]if safeurl(w["url"])]
            rows.append(dict(id=a["id"],title=a["title"],org=(a.get("organization")or{}).get("name"),license=a["license"],page=a["page"],resources=len(refs),urls=refs[:6]))
        return dict(rows=rows)
    if b"<!doctype html"in b[:300].lower()or b"<html"in b[:300].lower():
        g=html.fromstring(b)
        urls=[q for q in g.xpath("//a/@href")if safeurl(q)and any(t in q.lower()for t in tokens)]
        return dict(links=urls[:20],title=g.xpath("//title/text()")[:1])
    if b.lstrip().startswith((b"[",b"{")):
        d=json.loads(b)
        seq=d if isinstance(d,list)else list(d.values())
        sel=[str(e)[:500]for e in seq if re.search("(?i)rge.?alti|lidar.?hd",str(e))][:13]
        return dict(items=len(seq),selected=sel)
    assert b"<!DOCTYPE"not in b.upper() and b"<!ENTITY"not in b.upper()
    root=etree.fromstring(b,etree.XMLParser(no_network=True,resolve_entities=False))
    names=[]
    refs=[]
    for e in root.iter():
        if not isinstance(e.tag,str):
            continue
        if e.text and any(t in e.text.lower() for t in tokens):
            names.append(" ".join(e.text.split())[:530])
        for v in [e.text or "",*e.attrib.values()]:
            if v.startswith("https://") and safeurl(v) and (tag=="metadata" or any(k in v.lower()for k in tokens)):
                refs.append(v)
    return dict(root=etree.QName(root).localname,excerpts=list(dict.fromkeys(names))[:35],links=list(dict.fromkeys(refs))[:35])


def catalog():
    docs=check()
    assert not DEST.exists()and not META.exists()
    permits={}
    with requests.Session() as s:
        for tag,u in docs.items():
            note=dict(tag=tag,url=u)
            try:
                root="https://"+urlsplit(u).netloc+"/"
                if root not in permits:
                    permits[root]=robot(s,root,[v for v in docs.values() if v.startswith(root)])
                p,policy=permits[root]
                note.update(rules=policy)
                if p is None or not p.can_fetch("*",u):
                    note.update(skip="rules")
                    continue
                time.sleep(policy["delay"])
                with s.get(u,stream=True,allow_redirects=False,timeout=(15,55)) as a:
                    note.update(status=a.status_code,mime=a.headers.get("Content-Type"))
                    if a.status_code==200:
                        b=a.raw.read(18000001,decode_content=True)
                        assert len(b)<=18000000
                        note.update(sha=hashlib.sha256(b).hexdigest(),size=len(b))
                        note.update(summarize(tag,b))
                    elif a.is_redirect and safeurl(a.headers["Location"]):
                        note.update(next=a.headers["Location"])
            except Exception as ex:
                note.update(error=type(ex).__name__)
            finally:
                append(META,note)
                print(tag,note.get("status"),note.get("size"),note.get("error"),note.get("skip"),flush=True)


if __name__=="__main__":
    print(len(check()),DEST.exists())
    if sys.argv[1:]==["--public-catalog"]:
        catalog()
~~~~~

## 后期/terrain_net_agent/collection561/space561.py

原文 SHA-256 721baaa04fbfca59543ab27e13d6551eaa22ca964ebfeed7a3938cf64ee3ecda

~~~~~python
"""Geometric cross-check against 1659 allowed base geometries plus 135 development extras.
No reserved sources, ground arrays or profiles. Verify static public exclusion rules separately.
"""
from stations561 import *
from scipy.spatial import cKDTree
from probe import INPUTS,locked,checked
import pyproj
from collections import Counter

EXT="1cde7ceada815020d716eabb69c392d6ee905d66eae22a88b456a16697f03086"
SPACE="e66520cd36ae207b29c7feaae0aff40f56608dc2b29ceaaaca4ece66520deb65"
EXCLUDE="220d59d7fd16398e68eec3747626121ba7cab6475ba06845770b03df7c5fff68"
PREVIOUS="2c5e9ba5630d6137b0c13973116d47146c892453fb761adf9cc9cd6dfdab4422"


def cart(p):
    lon,lat=np.radians(p.T)
    return 6371000*np.column_stack([np.cos(lon)*np.cos(lat),np.sin(lon)*np.cos(lat),np.sin(lat)])


def forbidden(p):
    x,y=p.T
    return ((x>3.35)&(x<4.65)&(y>46.45)&(y<47.8))|((x>-.75)&(x<1.2)&(y>42.35)&(y<43.65))


def versions():
    old=json.loads((ROOT/"空间登记533.json").read_bytes())
    assert old["space"]==SPACE and old["code"]==sha(ROOT/"space533.py")
    name,pin=next(iter(old["inputs"].items()))
    assert sha(ROOT/name)==pin and json.loads((ROOT/name).read_bytes())["code"]==sha(ROOT/"receipt533.py")
    assert old["design"]==sha(ROOT/"设计533.md")
    for k in ("eligible","future"):
        assert old["eligibility"]["VCO"][k]==list(range(10))
    assert not old["eligibility"]["VCO"]["blocked"]
    assert sha(ROOT/"西北计量535.json")==PREVIOUS
    past=json.loads((ROOT/"西北计量535.json").read_bytes())
    assert past["count"]==6 and all(sha(ROOT/name)==h for name,h in past["files"].items())
    assert sha(ROOT/"windows68.py")==EXCLUDE
    return old


def baseline(spec,skip):
    head=locked(15,"研究清单69.json","7d0bd33b25bfe08671d03ed9f9101fd00bc9374cc58815f632fa77de6be72e61")
    paths=[(checked(15,k,head[k]),size)for k,size in INPUTS]
    for tag,n in [("新增监督124",220),("增补监督100",155)]:
        f=ROOT/(tag+".json")
        assert sha(f)==spec["pins"][f.name]
        raw=ROOT/(tag+".npz")
        assert sha(raw)==json.loads(f.read_bytes())["files"][raw.name]
        paths.append((raw,n))
    i=0
    for path,n in paths:
        with np.load(path,allow_pickle=False)as arc:
            for j in range(n):
                if i not in skip:
                    yield i,spec["rows"][i],arc[f"p{j}"]
                i+=1
    assert i==1672
    assert sha(ROOT/"扩域入选340.json")==EXT
    ext=json.loads((ROOT/"扩域入选340.json").read_bytes())
    assert ext["gate"] and len(ext["extra"])==135
    from contextlib import ExitStack
    with ExitStack() as stack:
        files={}
        for name in {v["inputs"]for v in ext["extra"]}:
            assert name in ("新增九列282.npz","扩域九列340.npz")
            assert sha(ROOT/name)==(ext["prior"]|ext["files"])[name]
            files[name]=stack.enter_context(np.load(ROOT/name,allow_pickle=False))
        for r in ext["extra"]:
            assert i==r["idx"]
            p=files[r["inputs"]]["p"+str(r["slot"])]
            assert 2*len(p)-1==r["n"]
            yield i,r,p
            i+=1
    assert i==1807


def main():
    plan_ids,_=plan()
    old=versions()
    inv=pyproj.Transformer.from_crs(2154,4326,always_xy=True)
    pool=[]
    labels=set()
    for key,row in old["rows"].items():
        points,dense=track(row)
        q=np.column_stack(inv.transform(*points.T))
        assert not forbidden(q).any()
        pool.append(q)
        labels.add(row["raw"])
    raw=np.vstack(pool)
    sheets={v for group in plan_ids.values()for v in group}
    for key in sheets:
        a,b=map(int,key.split("-"))
        bounds=np.array([(1000*a+dx,1000*b+dy)for dx in (-.25,999.75)for dy in (.25,-999.75)])
        cover=np.column_stack(inv.transform(*bounds.T))
        # All issued boards are well north of both previously defined regional exclusion boxes.
        assert cover[:,1].min()>48 and not forbidden(cover).any()
    main=cart(raw)
    low=main.min(0)
    high=main.max(0)
    search=cKDTree(main)
    mesh=set(map(tuple,np.floor(main/10000)))
    cells=set(map(tuple,np.floor(raw*[8.6,11.1])))
    spec=locked(39,"空间冻结140.json",SPACE)
    skip=set(locked(60,"原位取样224.json","7c5b7495d686fb25e5c2c9c6a0dcc58b1122067ea77750c3e59b7acbbb6fbde2")["missing"])
    assert len(skip)==13
    seen={}
    groups=set()
    for i,r,p in baseline(spec,skip):
        assert i not in skip and i not in seen and np.isfinite(p).all()
        v=cart(p)
        bound=float(np.linalg.norm(np.maximum(0,np.maximum(v.min(0)-high,low-v.max(0)))))
        ceiling=100000. if i<1672 else 2000000.
        d=min(ceiling,float(search.query(v,distance_upper_bound=ceiling)[0].min()))if bound<=ceiling else ceiling
        assert d>5100 and not mesh.intersection(map(tuple,np.floor(v/10000)))
        assert not cells.intersection(map(tuple,np.floor(p*[8.6,11.1])))
        words=re.sub("[^a-z0-9]",""," ".join(str(r.get(x,""))for x in ["source","key","group"]).lower())
        assert "viacolumbani" not in words and not any(k.lower()in words for k in old["rows"])
        assert r.get("raw")not in labels
        groups.add(r["group"])
        seen[i]=d
    assert len(seen)==1794
    basegap=min(seen[i]for i in seen if i<1672)
    extra=min(seen[i]for i in seen if i>=1672)
    assert extra<2000000 and basegap<100000
    folds=[]
    for s in spec["splits"][:10]:
        tr=set(s["train"])-skip
        te=set(s["test"])-skip
        assert tr and te and tr.isdisjoint(te) and (tr|te)<=set(seen)
        assert not ({spec["rows"][i]["group"] for i in tr}&{spec["rows"][i]["group"] for i in te})
        folds.append(dict(fold=s["fold"],train_n=len(tr),test_n=len(te),
                          train_min_capped_100km=min(seen[i]for i in tr),
                          test_min_capped_100km=min(seen[i]for i in te),extra135=extra))
    item=dict(study=STUDY,scope=SPACE,extra=EXT,observed=PREVIOUS,code=sha(Path(__file__).resolve()),
             previous_gap=old["eligibility"]["VCO"]["gap"],basegap=basegap,extra_gap=extra,ids=1807,checked=len(seen),
             public_exclusion_pin=EXCLUDE,checked_sheets=len(sheets),checked_stations=len(raw),skipped=len(skip),
             blocked=[],legal=list(range(10)),folds=folds,already_observed=True,nominal_families=1,new_independent_routes=0)
    print(basegap,extra,len(seen),len(groups))
    print(save("空间核验561.json",item))


if __name__=="__main__":
    main()
~~~~~

## 后期/terrain_net_agent/collection561/state561.py

原文 SHA-256 24b99a44e61ea77310076e65ceaba99f68f842f7e225e1b9cde03fef91c19dee

~~~~~python
"""Local receipt status. Never starts a connection, schedules work or changes the raw library."""
from finish561 import *
from datetime import datetime

def run():
    assert sys.argv[1:]in ([],["--hash"])
    strict=bool(sys.argv[1:])
    tags,src=plan()
    rows,done=previous()
    pending_failures=Counter(r["id"]for r in rows if "sha"not in r and r["id"]not in done)
    assert len(src)==sum(map(len,tags.values()))==134 and set(done)<=set(src)
    assert len(done)==len({r["sha"]for r in done.values()})
    for i,r in done.items():
        f=DEST/r["file"]
        assert r["file"]==src[i]["file"] and f.resolve()==f and f.stat().st_size==r["size"]
        if strict:
            assert sha(f)==r["sha"]
    disk={f.name for f in DEST.glob("*.tif")if f.is_file()}
    extra=disk-{r["file"]for r in done.values()}
    size=sum(r["size"]for r in done.values())
    assert size<=BUDGET
    print(datetime.now().astimezone().isoformat(timespec="seconds"),"verified"if strict else "size-only",len(done),"/",len(src),
        size,"bytes, attempts",len(rows),"unlogged",sorted(extra))
    stop=[r["id"] for r in rows if r.get("invalid") or r.get("status")not in (None,200)]
    errors=[r for r in rows if not r.get("sha")]
    if errors:
        print("first failure",errors[0]["id"],errors[0].get("failure"),errors[0].get("secs"),"recovered",errors[0]["id"]in done)
    for key in sorted(tags,key=lambda k:len(tags[k])):
        allids=set(tags[key])
        received=allids&set(done)
        unreceived=allids-set(done)
        attempts={i:pending_failures[i]for i in sorted(unreceived)if pending_failures[i]}
        name=HERE/f"交接561_{key}.json"
        print(key,len(received),"/",len(allids),"remaining",len(unreceived),"no receipt",len(unreceived)-len(attempts),
              "after error",attempts,"draft",name.is_file())
    if extra or stop:
        raise RuntimeError("Check active transfers, unexpected files or service denial before any new request.")


if __name__=="__main__":
    run()
~~~~~

## 后期/terrain_net_agent/collection561/stations561.py

原文 SHA-256 efc082c71fbe408a9293444e655da6bfff75319f23cf6bdbec06964e90588cb7

~~~~~python
"""Local-only checks of published MNT sheets at all GPX vertices and 10 m stations."""
from native561 import *
from sizing561 import PROJECT,file
from functools import lru_cache


def track(r):
    root=etree.parse(str(file(r["path"],r["raw"])),etree.XMLParser(no_network=True,resolve_entities=False))
    seg,=root.findall(".//{*}trkseg")
    xy=np.array([(float(t.get("lon")),float(t.get("lat")))for t in seg.findall("{*}trkpt")])
    assert len(xy)==r["count"]
    def dist(a):
        lon,lat=np.radians(a.T)
        return np.r_[0.,np.cumsum(12742000*np.arcsin(np.sqrt(np.sin(np.diff(lat)/2)**2+np.cos(lat[:-1])*np.cos(lat[1:])*np.sin(np.diff(lon)/2)**2)))]
    num=np.maximum(1,np.ceil(np.diff(dist(xy))/10).astype(int))
    dens=np.vstack([a+(b-a)*(np.arange(m)/m)[:,None] for a,b,m in zip(xy[:-1],xy[1:],num)]+[xy[-1]])
    step=dist(dens)
    station=np.linspace(0,step[-1],2*round(step[-1]/20)+1)
    line=np.column_stack([np.interp(station,step,v) for v in dens.T])
    assert len(line)==r["samples"] and abs(step[-1]-1000*r["km"])<.02
    raw=np.vstack([xy,dens,line])
    projected=np.column_stack(PROJECT.transform(*raw.T))
    return projected,len(dens)


def cells(v):
    # NW corner is 0.25 m west of the first pixel centre and 0.25 m north of it.
    world=np.array([2.,-2.])*v
    base=np.floor(world).astype(int)
    blocks=defaultdict(list)
    for x,y in ((0,0),(1,0),(0,1),(1,1)):
        pos=base+[x,y]
        cell=pos//2000
        local=pos%2000
        coeff=np.prod(1-abs(world-pos),axis=1)
        for i,j in set(map(tuple,cell)):
            keep=np.flatnonzero((cell[:,0]==i)&(cell[:,1]==j))
            key=f"{i:04d}-{-j:04d}"
            blocks[key].append((keep,local[keep,0],local[keep,1],coeff[keep]))
    return blocks


def station_inputs():
    expected,_=plan()
    items=json.loads((ROOT/"空间登记533.json").read_bytes())["rows"]
    for k,r in items.items():
        p,n=track(r)
        b=cells(p)
        assert set(b)<=set(expected[k]),(k,set(b)-set(expected[k]))
        yield k,r,b,n,len(p)


if __name__=="__main__":
    for k,r,b,n,t in station_inputs():
        print(k,len(b),t,n,r["samples"])
~~~~~

## 后期/terrain_net_agent/collection561/stream561.py

原文 SHA-256 7cfc5186bef7a5905eda57e71c73a8c923edf0d20c8a25b1d38db602565da245

~~~~~python
"""Normal GET of one other official product, audited headers and progress before further intake."""
from native561 import *
STREAM=HERE/"流式561.jsonl"


def get(s,item,held,known):
    note=dict(**item)
    start=time.monotonic()
    try:
        with s.get(item["url"],headers={"Accept-Encoding":"identity"},stream=True,allow_redirects=False,timeout=(12,40))as r:
            note.update(status=r.status_code,etag=r.headers.get("ETag"),mime=r.headers.get("Content-Type"),
                  length=r.headers.get("Content-Length"),accept=r.headers.get("Accept-Ranges"),
                  span=r.headers.get("Content-Range"),modified=r.headers.get("Last-Modified"))
            print(note["status"],note["mime"],note["length"],note["accept"],round(time.monotonic()-start,2),flush=True)
            if r.status_code!=200:
                if "xml"in (note["mime"]or ""):
                    xml=r.raw.read(1200,decode_content=False)
                    if b"<!DOCTYPE"not in xml.upper():
                        red=etree.fromstring(xml,etree.XMLParser(no_network=True,resolve_entities=False))
                        note["message"]=[" ".join(v.split())[:220]for v in red.itertext()if v.strip()and "http"not in v][:2]
                return note
            assert r.headers.get("Content-Encoding","identity")=="identity"
            maxsize=min(24500000,BUDGET-held)
            if note["length"]and int(note["length"])>maxsize:
                note["failure"]="length"
                return note
            raw=bytearray()
            announce=0
            for chunk in r.iter_content(65536):
                raw.extend(chunk)
                assert len(raw)<=maxsize
                if len(raw)>=announce:
                    print("bytes",len(raw),round(time.monotonic()-start,2),flush=True)
                    announce+=4000000
                if time.monotonic()-start>480:
                    raise TimeoutError()
            b=bytes(raw)
            assert not note["length"] or len(b)==int(note["length"])
            assert b[:4] in (b"II*\x00",b"MM\x00*")
            note.update(inspect(b,item["id"]))
            commit(note,b,held,known)
    except Exception as e:
        note.update(failure=type(e).__name__)
    finally:
        note.update(secs=round(time.monotonic()-start,1))
    return note


if __name__=="__main__":
    tags,src=plan()
    known=exclude(src)
    probe=tags["VCO12595"][len(tags["VCO12595"])//2]
    other=tags["VCO12595"][0]
    assert probe!=other
    assert not STREAM.exists()
    r=src[other]
    assert not (DEST/r["file"]).exists()
    with requests.Session()as s:
        bot,policy=robot(s,H,[r["url"]])
        assert bot and bot.can_fetch("*",r["url"])
        time.sleep(policy["delay"])
        result=get(s,r,24500000,known)
        append(STREAM,result)
        print({k:v for k,v in result.items()if k not in ("url","file","id")})
~~~~~

## 后期/terrain_net_agent/collection561/verify561.py

原文 SHA-256 4e7a26676252a4837e9b95576814e6c7d1cc004b8735a867bb099de2161e4ff6

~~~~~python
"""Read-only georeferencing, Lambert 93 projection parameters and raw pixel counts."""
from stations561 import *
from stream561 import STREAM
BULK=HERE/"正式接收561.jsonl"


def test(r,src,diagnostic=False):
    assert all(r[k]==v for k,v in src.items())
    f=DEST/r["file"]
    assert f.parent==DEST and sha(f)==r["sha"]and f.stat().st_size==r["size"]
    assert r["status"]==200 and r["mime"]=="image/geotiff" and r["mode"]=="F"
    x,y=map(int,r["id"].split("-"))
    with Image.open(f)as im:
        t=im.tag_v2
        if diagnostic:
            print({k:t.get(k)for k in [256,257,258,259,262,273,277,278,279,339,33550,33922,34736,34737,42113]})
        assert im.format=="TIFF"and im.mode=="F"and im.size==(2000,2000)
        assert tuple(t[33550])==(.5,.5,0.)and tuple(t[33922])==(0.,0.,0.,x*1000-.25,y*1000+.25,0.)
        assert t[259]==1 and len(t[273])==1 and t[279][0]==16000000
        assert int(t[42113])==-9999
        keys=t[34735][4:]
        a={keys[i]:keys[i+3] for i in range(0,len(keys)-3,4)}
        assert a[1024]==1 and a[1025]==1 and a[3076]==9001
        assert a[3075]==8 and tuple(t[34736])==(49.,44.,3.,46.5,700000.,6600000.)
        assert t[34737].strip("|")=="EPSG:2154"
        z=np.array(im,dtype=float)
        valid=(z!=-9999.)
        assert np.isfinite(z).all() and ((z[valid]>-500)&(z[valid]<5000)).all()
        assert valid.sum()==r["ok"]
        z[~valid]=np.nan
        return z


def journal():
    rows=[]
    for f in [LEDGER,STREAM,BULK]:
        if f.exists():
            rows.extend(json.loads(r)for r in f.read_text("utf8").splitlines())
    good={v["id"]:v for v in rows if "sha"in v}
    assert len(good)==sum("sha"in v for v in rows)
    return rows,good


if __name__=="__main__":
    tags,src=plan()
    records,good=journal()
    for r in good.values():
        test(r,src[r["id"]],True)
~~~~~

## 后期/terrain_net_agent/public_es.py

原文 SHA-256 4a7243a91b504b9f96158442525a076818719f7e9b3299a709940772d7b11488

~~~~~python
"""Read only public agency documentation, never send route information or persist pages."""
import hashlib
import html
import json
import re
import sys
import time
from urllib.parse import urljoin,urlsplit
from urllib.robotparser import RobotFileParser

import requests
from lxml import html as htm
from lxml import etree

SITES = {
    "ide": ["https://www.idee.es/web/idee/datos-de-alto-valor","https://www.idee.es/web/idee/servicios"],
    "pnoa": ["https://pnoa.ign.es/web/portal/pnoa-lidar/especificaciones-tecnicas"],
    "lidar": ["https://pnoa.ign.es/web/portal/pnoa-lidar/visualizadores-y-servicios-web",
              "https://pnoa.ign.es/web/portal/pnoa-lidar/segunda-cobertura"],
    "eu": ["<source-url>"],
    "icv": ["https://data.europa.eu/api/hub/search/datasets/spaicv030201_2009cval0500",
            "<source-url>"],
    "val": ["<source-url>"],
    "icv_list": ["<source-url>"],
    "icv_info": ["<source-url>"],
    "national": ["https://data.europa.eu/api/hub/search/datasets/spaignmdt05~~3",
                 "https://data.europa.eu/api/hub/search/datasets/spaignmdt05"],
    "processes": ["<source-url>"],
    "coverages": ["<source-url>",
                  "<source-url>"],
    "detail": ["<source-url>",
               "https://api-coverages.idee.es/openapi",
               "<source-url>"],
    "html_docs": ["<source-url>",
                  "<source-url>",
                  "<source-url>"],
    "xyz_docs": ["https://xyz-mdt.idee.es/"],
    "xyz_list": ["https://xyz-mdt.idee.es/1.0.0/"],
    "eu_xyz": ["<source-url>"],
    "lu_rules": ["https://download.data.public.lu/resources/unesco-walking-trail-luxembourg-old-town-and-fortifications/20190404-141910/2018-unesco-vdl-sentier.gpx",
                 "https://download.data.public.lu/resources/bd-l-lidar2024-releve-3d-du-territoire-luxembourgeois/20241223-093912/MNT_Lidar2024.tif"],
    "elev": ["<source-url>",
             "<source-url>"],
    "datos": ["https://datos.gob.es/apidata/catalog/dataset/title/MDT05.json"],
    "legal": ["https://pnoa.ign.es/aviso-legal","https://pnoa.ign.es/web/portal/pnoa-lidar/primera-cobertura"],
    "wcs": ["<source-url>",
            "<source-url>"]
}


def get(url,limit):
    # No redirects, netrc or dispatch of credentials. Only fixed, reviewed public URLs.
    with requests.get(url,auth=lambda req:req,stream=True,timeout=(8,14),allow_redirects=False,
                      headers={"User-Agent":"terrain-data-research/1.0"}) as response:
        print(response.status_code,url,flush=True)
        if response.status_code!=200:
            target=response.headers.get("location","")
            if target and not urlsplit(target).query and not urlsplit(target).username:
                print("redirect",target[:180],flush=True)
            return response.status_code,b""
        b=response.raw.read(limit+1,decode_content=True)
        if len(b)>limit:
            raise ValueError("size limit")
        return 200,b


def read(group):
    entries = SITES[group]
    base = urlsplit(entries[0])
    assert base.scheme=="https" and all(urlsplit(u).netloc==base.netloc for u in entries)
    status,raw=get(urljoin(entries[0],"/robots.txt"),200000)
    if status not in (200,404) or (status==200 and b"<html" in raw.lower()):
        print("rules unavailable",flush=True)
        return
    rules=RobotFileParser()
    rules.parse(raw.decode("utf8","replace").splitlines())
    if group=="lu_rules":
        print("rules only",hashlib.sha256(raw).hexdigest(),flush=True)
        for url in entries:
            print("robots allowed",urlsplit(url).path.split("/")[-1],rules.can_fetch("*",url),rules.can_fetch("terrain-data-research",url),flush=True)
        return
    for url in entries:
        if not rules.can_fetch("*",url) or not rules.can_fetch("terrain-data-research",url):
            print("disallowed",flush=True)
            continue
        time.sleep(max(3.,rules.crawl_delay("*") or 0,rules.crawl_delay("terrain-data-research") or 0))
        code,body=get(url,3500000)
        if code!=200:
            break
        print("sha256",hashlib.sha256(body).hexdigest(),flush=True)
        if group=="detail" and body.lstrip().startswith(b"{"):
            obj=json.loads(body)
            if "paths" in obj:
                print("API",str(obj.get("info"))[:660])
                for k,v in obj["paths"].items():
                    if "coverage" in k.lower() and ("4258_5_PB" in k or "{" in k) and k.lower().endswith("coverage"):
                        view=v["get"]
                        print("URL",k,view.get("description"),view.get("summary"))
                        params=obj.get("components",{}).get("parameters",{})
                        for param in view.get("parameters",[]):
                            if "$ref" in param:
                                param=params.get(param["$ref"].split("/")[-1],param)
                            print("PARAM",str(param)[:440])
                        print("OUTPUT",str(view.get("responses"))[:460])
                        break
            else:
                print("metadata",json.dumps({k:v for k,v in obj.items() if k!="links"},ensure_ascii=False)[:1350])
                for link in obj.get("links",[]):
                    print(link.get("type"),link.get("href"))
            continue
        if group=="coverages" and body.lstrip().startswith(b"{"):
            obj=json.loads(body)
            for entry in obj.get("collections",[]):
                print("coverage",entry.get("id"),str(entry.get("title"))[:160])
                if re.search(r"(\b5\s*m|_5\b|MDT0?5|MDT0?2|\b2\s*m)",str(entry.get("id"))+str(entry.get("title")),re.I):
                    print("selected",json.dumps(entry,ensure_ascii=False)[:1750])
            if not obj.get("collections"):
                for key in ("title","description","links"):
                    print(key,json.dumps(obj.get(key),ensure_ascii=False)[:1800])
            continue
        if group=="elev" and body.lstrip().startswith(b"{"):
            obj=json.loads(body)
            for k in ("id","title","description","inputs","outputs","links","version","jobControlOptions","outputTransmission","licence"):
                if k in obj:
                    print(k,json.dumps(obj[k],ensure_ascii=False)[:2600])
            continue
        if group=="processes" and body.lstrip().startswith(b"{"):
            for entry in json.loads(body).get("processes",[]):
                print("process",entry.get("id"),str(entry.get("title"))[:130],str(entry.get("description"))[:170])
            continue
        if group in ("eu","datos","icv","val","national","eu_xyz") and body.lstrip().startswith(b"{"):
            data=json.loads(body)
            res=data.get("result",{})
            items=res.get("items",res.get("results",[]))
            if isinstance(res,dict) and "title" in res:
                items=[res]
            print("items",len(items),list(res.keys())[:10])
            for item in items[:20]:
                local=lambda o:o.get("es",o.get("en","")) if isinstance(o,dict) else str(o)
                title = local(item.get("title",""))
                if not re.search("terreno|MDT|VALENCI|Valencia|DTM|xyz|raster.dem",title,re.I):
                    continue
                print(title[:155],str(item.get("id",""))[:170])
                print(local(item.get("description",""))[:1250])
                for d in item.get("distribution",item.get("distributions",[]))[:6]:
                    print("lic",str(d.get("licence",d.get("license","")))[:180])
                    for field in ["accessURL","downloadURL","access_url","download_url"]:
                        if field in d:
                            val=str(d[field])
                            if not re.search("token|password|api.?key",val,re.I):
                                print(field,val[:970])
            continue
        if group in ("wcs","icv_info"):
            t=etree.fromstring(body,etree.XMLParser(no_network=True,resolve_entities=False))
            print("root",t.tag)
            for node in t.iter():
                if not isinstance(node.tag,str):
                    continue
                key=etree.QName(node).localname
                if key in ("CoverageId","nativeFormat","formatSupported","pos","high","low","offsetVector","ExceptionText","Title","Name","axisLabels","lowerCorner","upperCorner","nilValue","AccessConstraints","Fees","Abstract") and node.text:
                    print(key,node.text.strip()[:320])
                if key=="Envelope":
                    print(dict(node.attrib))
            if "Capabilities" not in t.tag or b"Elevacion4258_5" not in body:
                break
            continue
        tree=htm.fromstring(body.decode("utf8","replace"))
        if group in ("html_docs","xyz_docs","xyz_list"):
            print("heading",tree.xpath("//title/text()")[:1])
            print("named links",[el.get("href")[:170] for el in tree.xpath("//a[@href]") if "?" not in el.get("href")][:15])
            if body.lstrip().startswith(b"{"):
                print("schema",json.dumps(json.loads(body),ensure_ascii=False)[:1150])
                continue
            for line in body.decode("utf8","replace").splitlines():
                if re.search(r"bbox|\?f=COG|coverage[?]|GeoTIFF|descarga|solicitud|ejemplo|\.pdf|altura|ejecuci|raster-dem|terrain.rgb|formatos|limit|api-coverages|tilesize|zoom",line,re.I):
                    if not re.search("token|apikey|password",line,re.I):
                        print("doc",line.strip()[:430])
            continue
        if group=="icv_list":
            print("title",tree.xpath("//title/text()")[:2])
            print("forms",[(x.get("action","").split("?")[0],x.get("method")) for x in tree.xpath("//form")][:3])
            print("links",len(tree.xpath("//a[@href]")))
            print("fields",[(x.tag,x.get("name")) for x in tree.xpath("//select|//input")][:12])
            print("options",[x.text_content()[:50] for x in tree.xpath("//option")][:8])
            links = [urljoin(url,x.get("href")) for x in tree.xpath("//a[@href]")]
            print("sheet links",[v for v in links if re.search(r"tif|hoja|.zip",v,re.I) and not re.search(r"token|password|api.?key",v,re.I)][:5])
        for el in tree.xpath("//p|//tr|//li[not(ancestor::nav)]"):
            label = " ".join(el.text_content().split())
            if 15<len(label)<1200 and re.search("wcs|cobertura de|servicios? (web|de descargas)|ortométrica|[0-9] puntos|licencia|reutilizaci|Valencia|WMS|ATOM|MDT|PNOA-LiDAR|ETRS89|STAC|modelo digital del terreno",label,re.I):
                print(label)
        rows=set()
        for elem in tree.xpath("//a[@href]"):
            link=urljoin(url,elem.get("href"))
            label=" ".join(elem.text_content().split())
            bits=urlsplit(link)
            if bits.scheme!="https" or bits.username or bits.query or bits.fragment or len(link)>300:
                continue
            if group=="lidar" and (bits.hostname=="pnoa.ign.es" and "/web/portal/" in link):
                continue
            if group=="lidar" or re.search(r"mdt|modelos.digital|terreno|elevaci|coberturas|datos.abiertos|lidar|licencia|api[. -]|wcs|stac|ortomet|acceso.a|geoserveis|atom|documentaci|.xlsx|.csv",label+link,re.I):
                rows.add((link,label[:90]))
        for link,label in sorted(rows):
            print(link,html.unescape(label))
        print("done",flush=True)


if __name__=="__main__":
    try:
        read(sys.argv[1])
    except requests.RequestException as exc:
        print(type(exc).__name__,type(exc.__context__).__name__,type(getattr(exc.__context__,"reason",None)).__name__,flush=True)
        sys.exit(3)
~~~~~
