# RouteElevation 高程引擎 · 二进制接入指南

版本 `1.5.0-research.BC`　·　接口 ABI 1　·　权重容器 1.0.0

输入连续的 WGS84 轨迹和地形像元，得到等距高程剖面、累计上升、累计下降、水平距离和三维距离。推理在本地完成。网络结构、地形采样、先验和剖面校准已编译进各平台库。宿主负责准备地形和传入权重。库本身不访问网络、不读取账号，也不修改轨迹文件。

## 选择平台与权重

| 平台 | 文件 | 接入方式 |
|---|---|---|
| Android 7.0+ (API 24) | [arm64-v8a](android/arm64-v8a/libroute_elevation.so) · [armeabi-v7a](android/armeabi-v7a/libroute_elevation.so) · [x86_64](android/x86_64/libroute_elevation.so) | 按 ABI 放入应用的 jniLibs 对应目录，通过 NDK 链接，Kotlin/Java 由应用提供 JNI 桥。C++ 运行库已静态链接。 |
| iOS 13+ | [真机 arm64](ios-arm64/libroute_elevation.a) · [模拟器 arm64 和 x86_64](ios-simulator/libroute_elevation.a) | Xcode 按 SDK 选择一个静态库并链接 libc++。不要把两个 arm64 混用。Swift 可通过桥接头声明下方 C 接口。 |
| Windows x64 | [DLL](windows-x64/route_elevation.dll) · [导入库](windows-x64/route_elevation.lib) | 用 MSVC 导入库链接或动态加载四个符号，DLL 随应用放置，使用 C 调用约定。 |
| macOS 11+ | [通用动态库](macos-universal/libroute_elevation.dylib) | arm64 和 x86_64。嵌入 Frameworks，配置 @rpath，发布应用时用应用团队身份重新签名。 |
| Linux x86_64 | [共享库](linux-x86_64/libroute_elevation.so) | Ubuntu 24.04 构建，需 glibc、libstdc++、libgcc 与 libm。 |
| 网页 | [WebAssembly](web/route_elevation.wasm) | 需支持 Wasm 异常处理和内存增长，推荐在 Web Worker 中运行。见下方导入表。 |

日常选 [324C.e15](../models/324C.e15)（134,012 字节，单套权重）。[324B.e15](../models/324B.e15)（4,020,360 字节，30 套集成）仅作精度对照。每次加载其中一个完整文件。两者不叠加，也无须将 B 随应用打包。按文末 SHA-256 表核对文件。更换时先验证并加载新模型，切换后等旧推理结束再释放，加载失败保持上一版。

## 原生接口

[下载 C 接口头文件](../include/route_elevation.h)。

四个导出均为 C ABI。C++ 调用者使用 C 链接。下表按实参顺序列出类型，u32、i32 各为无符号、有符号 32 位整数，f64 为 IEEE 754 双精度，指针宽度跟随平台。所有数组均连续，长度以元素计，只有权重长度以字节计。

| 名称 | 参数（从左至右） | 返回值 |
|---|---|---|
| `re_abi` | 无 | u32，必须为 1 |
| `re_load` | 只读字节指针、u32 字节数 | 模型句柄（void 指针），失败为空。返回后宿主可释放权重输入缓冲。 |
| `re_run` | 模型句柄、只读 f64 坐标指针、u32 点数、采样函数指针、void 上下文指针、f64 统计指针、f64 高度指针、u32 高度容量 | i32，成功为写入高度个数 N，失败为负值 |
| `re_release` | 模型句柄 | 无返回值。只释放一次，之后不再使用该句柄。 |

采样回调 `re_sample` 接收 i32 x、i32 y 和原样传回的上下文指针，返回 f64 米。原生端将此回调指针作为第 4 个参数。回调须同步返回，不能跨接口抛出异常。输入、回调和输出缓冲在调用期间保持有效，禁止重叠。长轨迹放在工作线程执行。

### 一次计算

1. 核 ABI 和文件摘要后加载模型。每段传入经度、纬度交替排列的 2 × 点数个 f64，单位为度。至少 2 点、至多 1,000,000 点，绝对纬度小于 89.999°，经度在 −180° 到 180°。相邻点不得超过 500 米，段长须大于零且不超过 20,000 千米。按真实中断分段，不跨段连接，不预先平滑。
2. 准备至少 6 个 f64 的统计缓冲。高度容量可先按水平米数除以 20 向上取整再加 2 估计。也可先传空高度指针和容量 0，得到 −4 后按统计第 6 项分配并重算。后者会重复取样，推荐直接预分配。
3. 成功后统计数组下标 0 至 5 依次为水平米数 L、累计上升米数、累计下降米数、三维距离米数、算法分支、N。升降均为非负数。第 i 个高度对应的水平里程为 L × i / (N − 1)，i 从 0 到 N − 1。完整保留这些站点才能复算剖面。多段仅相加各段统计，不叠加断点间的落差和距离。
4. 分支 0 表示多尺度先验，分支 1 表示神经网络。段长达到 30 km 或先验升降均值达到 1,000 m 时走分支 0，故两套模型在这些段上可能相同。
5. 失败码 −1 表示参数或路线无效，−2 表示缺地形或触及研究保留区，−3 表示其他运算失败，−4 表示容量不足。仅 −4 可读本次统计数组，所有负值均不得使用高度输出。宿主可在缺图时补齐后再试，或另行展示标为原始来源的轨迹高度。

### 地形像元

使用已校验的 JAXA AW3D30 v3.2 北向上 3600 × 3600 栅格。x 和 y 是带符号的全球角秒格号，中心坐标为 ((x + 0.5) / 3600, (y + 0.5) / 3600)。经纬图幅索引分别为 x、y 除以 3600 后向负无穷取整。列号为 x 减去经向图幅索引乘 3600，行号为 3599 减去 y 在纬向图幅内的非负余数。格 (−1, −1) 落在图幅 (−1, −1) 的第 0 行第 3599 列。

返回原始整米值。缺失、掩码、低于 −500 或高于 9,000 米均返回 NaN，保留真实零值与负值。引擎会取中心外的邻格并跨图幅插值，请预备邻图并缓存，避免逐像元发网络请求。研究保留区为东经 3.35° 至 4.65°、北纬 46.45° 至 47.8°，以及西经 0.75° 至东经 1.2°、北纬 42.35° 至 43.65°。任一实际采样触及保留区内部都会返回 −2。

## 网页导入与内存

按二进制读取 Wasm 和权重。服务器可为 Wasm 配置 `application/wasm`。实例化前给出下表导入。实例化后先取得导出的 memory，再调用一次 `_initialize()`，然后调用四个同名 ABI 函数。

| 导入模块 | 函数 | 行为 |
|---|---|---|
| env | re_sample(x, y, context) | 按上方像元规则返回 Number。Web 的 re_run 第 4 个参数固定传 0，第 5 个参数传 32 位上下文编号。 |
| env | emscripten_notify_memory_growth(index) | 返回空。内存增长后重新取得 memory.buffer 上的视图。 |
| wasi_snapshot_preview1 | environ_sizes_get(count, size) | 在两个字节地址分别以小端写入 32 位的 0，返回 0。 |
| wasi_snapshot_preview1 | environ_get(environ, buffer) | 空环境，返回 0。 |
| wasi_snapshot_preview1 | proc_exit(status) | 终止本次实例并报告错误，不继续取结果。 |

所有指针都是本实例内的 32 位字节偏移。通过导出 malloc 分配，检查非零后写入。点列占 16 × 点数个字节，统计占 48 字节，高度占 8 × 容量个字节。权重按 Uint8Array 写入，其余数组用 Float64Array。在 malloc、re_load 和 re_run 后重新获取内存视图。结果复制回宿主后用 free 释放各自分配的缓冲，模型只用 re_release 释放。不要把托管对象地址或其他实例的指针传入。

## 接入自检

用合成轨迹验证调用约定。i 从 0 到 20 共 21 点，经度 (36900 + 9i) / 3600，纬度 (72900 + 3i) / 3600。采样函数返回 200 + 3 × |x mod 34 − 17| + 2 × |y mod 18 − 9| + (x + y) mod 5。结果应为 278 个高度、分支 1，以下单位均为米，绝对误差容限 0.00001。

| 权重 | 水平距离 | 上升 | 下降 | 三维距离 | 高度下标 139 |
|---|---:|---:|---:|---:|---:|
| C | 5535.28415569 | 205.95263174 | 232.35080360 | 5554.88875356 | 248.55660739 |
| B | 5535.28415569 | 218.54820489 | 244.94637675 | 5556.90462828 | 249.79656836 |

## 文件 SHA-256

以下路径相对于本目录。权重与源码共用。

~~~text
d2715882ba1e1f0a86cc27e4407ae9f6a649267748e22c3aee37afd423755845  android/arm64-v8a/libroute_elevation.so
244a9a2c0bd06f763a35c8fd7d01a3ae5eeaa51d913fe2a2ba53709ddbf66e24  android/armeabi-v7a/libroute_elevation.so
558cf4ea2b0be67bdebe1a565c382e4302c110b7aa0e96f68413fb8afcdfe64d  android/x86_64/libroute_elevation.so
3931613d6c177c73647e6922ccacd918b5b40949d271c9a60626f2626ededd7e  ios-arm64/libroute_elevation.a
56a7159ac6c9bda827b559fe55793b92d9d3ca6d55d9470d036ad5fb2832d29c  ios-simulator/libroute_elevation.a
af9e7f4df072c12a017a516ea5b76fc2a7916746cd8e502ea1bf63f3a1577b07  linux-x86_64/libroute_elevation.so
b7b193712d2a0fb2f580d8c5196499ecb9bf94cf0d05268335d2dabd0ec9f573  macos-universal/libroute_elevation.dylib
49f8d6c9bf20141ffb54e973850b352ac2e823403c4773a71f29dc56879fa77d  ../models/324B.e15
2da43c3c44be4417a67c0418901ab946a410f300218756a4ea6a52baf8f8c730  ../models/324C.e15
fe7140a2cf59c5248f1e8a4e6b4f16ce6ed47f088a3366b69bc254cced3137fc  web/route_elevation.wasm
9ab044be36915c8339d3f386faf50113e7ba05da090178a6a5f922c9e0f93bc9  windows-x64/route_elevation.dll
dd5b0c2b757eaac1e571d76a81b235c8aa0cae06e77fac70bf04949000603bf0  windows-x64/route_elevation.lib
~~~
