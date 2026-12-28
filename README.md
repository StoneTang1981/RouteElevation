# RouteElevation · 路线高程引擎

给定一段连续的 WGS84 路线和已校验的 AW3D30 v3.2 图幅，计算校准高程剖面、累计上升、下降、水平距离和三维距离。C++17 静态库，无 Qt、Python、GPU 或网络运行时依赖。当前引擎标识为 `1.5.0-research.BC`，模型容器为 `1.0.0`。PCS 端接入尚待完成。

[各平台预编译库与接入指南](prebuilt/README.md) · [PCS 集成说明](docs/PCS高程集成说明_Codex.md) · [精度与适用范围](docs/高程算法精度比较.md) · [离线看板](docs/对比看板.html) · [汇总 CSV](docs/精度比较.csv)

| 目录 | 内容 |
|---|---|
| [include](include/elevation15.hpp) | 公开 C++ 接口 |
| [src](src/elevation15.cpp) | 地形取样、1.0 先验、神经网络推理与剖面投影 |
| [models](models) | 首选 [C 单套权重](models/324C.e15)，另有 [B 集成权重](models/324B.e15) 供对照 |
| [prebuilt](prebuilt/README.md) | Android、iOS、Windows、macOS、Linux 和 WebAssembly 的 ABI 1 交付件及 SHA-256 校验值 |
| [tests](tests) | 权重完整性、边界、数值基准和 GPX 读写参考用例 |
| [docs](docs) | 集成契约和精度评估 |

## 构建与验证

使用支持 C++17 的编译器和 CMake 3.16 以上版本。在仓库根目录执行，构建目录放在工程外。GPX 测试可选用 Python 3.9 以上版本，仅依赖标准库。Windows 后台测试沿用开发环境的受保护测试入口。

~~~sh
cmake -S . -B ../RouteElevation-build -DBUILD_TESTING=ON -DCMAKE_BUILD_TYPE=Release
cmake --build ../RouteElevation-build --config Release --parallel
cmake -E chdir ../RouteElevation-build ctest -C Release --output-on-failure
~~~

默认独立构建启用 CTest。完整运行应通过四组测试，缺少 Python 时仅注册前三组。验证权重也可直接执行 `cmake -P tests/verify_models.cmake`。作为子项目接入时不注册测试，链接目标为 `elevation15::core`。

## 最小用法

~~~cpp
#include "elevation15.hpp"

// 由宿主核验权重包，提供可定位的二进制流、连续路线和原始像元读取回调。
elevation15::Profile calculate(std::istream& verified,
                               const elevation15::Route& vertices,
                               const elevation15::Pixel& pixel,
                               const elevation15::Stop& stop) {
    const auto model = elevation15::Model::read(verified);
    auto segment = elevation15::Segment::fromRoute(vertices, pixel, stop);
    return segment.evaluate(model, stop);
}
~~~

实际批处理只载入一次权重。每个连续段单独调用，原始点距上限 500 米。回调接收全球有符号角秒格号，缺测返回 NaN。地形覆盖不足或命中研究保留区域会抛出 `MissingTerrain`，任务取消抛出 `Cancelled`。两者的处理不同，参见集成说明。

## 维护边界

预编译库集中放在 `prebuilt/`，权重统一从 `models/` 加载。训练输入、原始轨迹、图幅、单条路线研究数据和临时构建产物保留在工程外。更换权重时同步核验来源、兼容性、摘要和数值基准，重新运行回归。当前工程没有附带 PCS 宿主、安装包或模型更新服务。
