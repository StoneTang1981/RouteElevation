set -euo pipefail
flags=(-std=c++17 -fPIC -O2 -fno-fast-math -ffp-contract=off -fvisibility=hidden -fvisibility-inlines-hidden -Iinclude)
mkdir -p out/macos-universal out/ios-arm64 out/ios-simulator
clang++ "${flags[@]}" -arch arm64 -arch x86_64 -mmacosx-version-min=11.0 -dynamiclib -Wl,-install_name,@rpath/libroute_elevation.dylib src/{abi,elevation15}.cpp -o out/macos-universal/libroute_elevation.dylib
strip -x out/macos-universal/libroute_elevation.dylib
codesign --force -s - out/macos-universal/libroute_elevation.dylib
clang++ -std=c++17 -Iinclude tests/abi.cpp -Lout/macos-universal -lroute_elevation -Wl,-rpath,@executable_path/out/macos-universal -o check
./check
for pair in iphoneos:arm64 iphonesimulator:arm64 iphonesimulator:x86_64; do
  sdk=${pair%:*}
  arch=${pair#*:}
  target="$arch-apple-ios13.0"
  if [ "$sdk" = iphonesimulator ]; then target="$target-simulator"; fi
  for file in abi elevation15; do
    xcrun --sdk "$sdk" clang++ -isysroot "$(xcrun --sdk "$sdk" --show-sdk-path)" -target "$target" "${flags[@]}" -c src/$file.cpp -o "$file.o"
  done
  xcrun libtool -static -o "$pair.a" abi.o elevation15.o
  xcrun --sdk "$sdk" clang++ -isysroot "$(xcrun --sdk "$sdk" --show-sdk-path)" -target "$target" -std=c++17 -Iinclude tests/abi.cpp "$pair.a" -o "$pair.bin"
done
mv iphoneos:arm64.a out/ios-arm64/libroute_elevation.a
lipo -create iphonesimulator:*.a -output out/ios-simulator/libroute_elevation.a
lipo -info out/ios-simulator/libroute_elevation.a
