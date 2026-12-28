set -euo pipefail
flags=(-std=c++17 -fPIC -O2 -fno-fast-math -ffp-contract=off -fvisibility=hidden -fvisibility-inlines-hidden -Iinclude -shared src/abi.cpp src/elevation15.cpp -Wl,--version-script=sdk/exports.map -Wl,-soname,libroute_elevation.so -Wl,-z,defs -s)
mkdir -p out/linux-x86_64
g++ "${flags[@]}" -o out/linux-x86_64/libroute_elevation.so
g++ -std=c++17 -Iinclude tests/abi.cpp -Lout/linux-x86_64 -lroute_elevation -Wl,-rpath,'$ORIGIN/out/linux-x86_64' -o check
./check
bin="$ANDROID_NDK_HOME/toolchains/llvm/prebuilt/linux-x86_64/bin"
for pair in arm64-v8a:aarch64 armeabi-v7a:armv7a x86_64:x86_64; do
  dest="out/android/${pair%:*}"
  mkdir -p "$dest"
  compiler="$bin/${pair#*:}-linux-android24-clang++"
  if [[ $pair == armeabi* ]]; then compiler="$bin/armv7a-linux-androideabi24-clang++"; fi
  "$compiler" "${flags[@]}" -static-libstdc++ -Wl,-z,max-page-size=16384 -o "$dest/libroute_elevation.so"
  "$compiler" -std=c++17 -Iinclude tests/abi.cpp -L"$dest" -lroute_elevation -o check-android
  "$bin/llvm-readelf" -d "$dest/libroute_elevation.so" | grep NEEDED
done
