# nba2k11 - ReXGlue Recompiled Project
#
# The SDK package provides rexglue_project and the rexglue_setup_* functions.

cmake_minimum_required(VERSION 3.25)
project(nba2k11 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

if (REXSDK_DIR)
  add_subdirectory("${REXSDK_DIR}" rexglue-sdk)
else ()
  find_package(rexglue 0.16.1 REQUIRED CONFIG)
endif ()
rexglue_project(nba2k11 OUTPUT_DIR generated/default)

# Host sources. src/main.cpp stays on the executable.
set(NBA2K11_HOST_SOURCES src/nba2k11_hooks.cpp)

# OBJECT and never STATIC, an archive drops the REX_EXPORT symbols.
add_library(nba2k11_common OBJECT ${NBA2K11_HOST_SOURCES})
rexglue_setup_host_library(nba2k11_common)

if (WIN32)
  add_executable(nba2k11 WIN32 src/main.cpp)
else ()
  add_executable(nba2k11 src/main.cpp)
endif ()

rexglue_setup_target(nba2k11)
target_link_libraries(nba2k11 PRIVATE nba2k11_common)

option(NBA_MENU_TEST "Enable game-local SDL menu testing" OFF)
if (NBA_MENU_TEST)
  find_package(SDL3 CONFIG REQUIRED)
  target_link_libraries(nba2k11 PRIVATE SDL3::SDL3)
  target_compile_definitions(nba2k11 PRIVATE NBA_MENU_TEST)
  target_compile_definitions(nba2k11_common PRIVATE NBA_MENU_TEST)
endif()

# ReXGlue 0.16.1 registers this build's entry as xstart, but emits one
# direct call using its address name. Keep both names on the same function.
if (APPLE)
  target_sources(nba2k11 PRIVATE src/perf_overlay.cpp)
  target_link_libraries(nba2k11 PRIVATE "-framework IOKit" "-framework CoreFoundation")
  target_link_options(nba2k11 PRIVATE "LINKER:-alias,_xstart,_sub_85F58F78")
endif ()
