set -euo pipefail
mkdir -p web
em++ -std=c++17 -O2 -fno-fast-math -ffp-contract=off -fwasm-exceptions -Iinclude src/abi.cpp src/elevation15.cpp -sSTANDALONE_WASM=1 -sALLOW_MEMORY_GROWTH=1 -sERROR_ON_UNDEFINED_SYMBOLS=0 -sEXPORTED_FUNCTIONS='["_malloc","_free","_re_abi","_re_load","_re_release","_re_run"]' --no-entry -o web/route_elevation.wasm
node tests/abi.mjs
