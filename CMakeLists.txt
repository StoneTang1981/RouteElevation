cmake_minimum_required(VERSION 3.16)
project(RouteElevation VERSION 1.5.0 LANGUAGES CXX)

add_library(elevation15 STATIC src/elevation15.cpp)
add_library(elevation15::core ALIAS elevation15)
target_compile_features(elevation15 PUBLIC cxx_std_17)
target_include_directories(elevation15 PUBLIC "$<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>")
set_target_properties(elevation15 PROPERTIES POSITION_INDEPENDENT_CODE ON)
if(MSVC)
    target_compile_options(elevation15 PRIVATE /fp:strict)
else()
    target_compile_options(elevation15 PRIVATE -fno-fast-math -ffp-contract=off)
endif()

# Do not add tests or change BUILD_TESTING in a consuming application.
if(CMAKE_SOURCE_DIR STREQUAL CMAKE_CURRENT_SOURCE_DIR)
    include(CTest)
    if(BUILD_TESTING)
        set(models "${CMAKE_CURRENT_SOURCE_DIR}/models")
        foreach(name IN ITEMS unit numeric)
            add_executable(route_elevation_${name} tests/${name}.cpp)
            target_link_libraries(route_elevation_${name} PRIVATE elevation15::core)
        endforeach()
        add_test(NAME model_integrity
            COMMAND "${CMAKE_COMMAND}" -P "${CMAKE_CURRENT_SOURCE_DIR}/tests/verify_models.cmake")
        set_tests_properties(model_integrity PROPERTIES FIXTURES_SETUP validated_models)
        add_test(NAME boundary_checks COMMAND route_elevation_unit)
        add_test(NAME numeric_reference COMMAND route_elevation_numeric 324C.e15 324B.e15)
        set_tests_properties(boundary_checks numeric_reference PROPERTIES
            WORKING_DIRECTORY "${models}" FIXTURES_REQUIRED validated_models)

        find_package(Python3 3.9 QUIET COMPONENTS Interpreter)
        if(Python3_Interpreter_FOUND)
            add_test(NAME gpx_roundtrip
                COMMAND "${Python3_EXECUTABLE}" -B "${CMAKE_CURRENT_SOURCE_DIR}/tests/gpx_roundtrip.py"
                        "$<TARGET_FILE:route_elevation_numeric>")
            set_tests_properties(gpx_roundtrip PROPERTIES
                WORKING_DIRECTORY "${models}" FIXTURES_REQUIRED validated_models)
        else()
            message(STATUS "GPX test requires Python 3.9+ and is disabled")
        endif()
    endif()
endif()
