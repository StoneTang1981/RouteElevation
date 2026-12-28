# Freeze the exact tested bundles, independent of the caller's working directory.
function(check_bundle name bytes digest)
    set(path "${CMAKE_CURRENT_LIST_DIR}/../models/${name}")
    file(SIZE "${path}" actual_size)
    file(SHA256 "${path}" actual_digest)
    if(NOT actual_size EQUAL bytes OR NOT actual_digest STREQUAL digest)
        message(FATAL_ERROR "Unexpected model file: ${name}")
    endif()
endfunction()

check_bundle(324C.e15 134012 2da43c3c44be4417a67c0418901ab946a410f300218756a4ea6a52baf8f8c730)
check_bundle(324B.e15 4020360 49f8d6c9bf20141ffb54e973850b352ac2e823403c4773a71f29dc56879fa77d)
