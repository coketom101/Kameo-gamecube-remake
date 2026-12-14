cmake_minimum_required(VERSION 3.20)
project(Shapebloom VERSION 0.23.0 LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
if(NOT CMAKE_BUILD_TYPE AND NOT CMAKE_CONFIGURATION_TYPES)
  set(CMAKE_BUILD_TYPE Release)
endif()

option(K64_BUILD_GAME "Build the SDL3 desktop executable" ON)
option(K64_BUILD_TESTS "Build headless tests and screenshot tool" ON)

# ---------------------------------------------------------------------------
# Engine core (no SDL dependency, runs headless)
# ---------------------------------------------------------------------------
add_library(k64core STATIC
  src/core/log.cpp
  src/render/raster.cpp
  src/render/textures.cpp
  src/render/meshbuild.cpp
  src/render/font.cpp
  src/render/modelimport.cpp
  src/audio/synth.cpp
  src/game/creatures.cpp
  src/game/settings.cpp
  src/game/world.cpp
  src/game/models.cpp
  src/game/player.cpp
  src/game/game.cpp
  src/game/hud.cpp
  src/game/boss.cpp
  src/game/companions.cpp
  src/game/menus.cpp
  src/game/regions.cpp
  src/game/quests.cpp
  src/game/golem.cpp
    src/game/hydra.cpp
    src/game/hailmother.cpp
    src/game/wyrm.cpp
    src/game/seneschal.cpp
    src/game/gloomeel.cpp
    src/game/veilwing.cpp
    src/game/thornwarden.cpp
)
target_include_directories(k64core PUBLIC src)
target_compile_definitions(k64core PUBLIC K64_VERSION="${PROJECT_VERSION_MAJOR}.${PROJECT_VERSION_MINOR}")
# Vendored single-header libraries (cgltf: MIT, stb_image: MIT/public domain). See third_party/README.md.
target_include_directories(k64core PRIVATE third_party)
if(NOT MSVC)
  set_source_files_properties(src/render/modelimport.cpp PROPERTIES COMPILE_OPTIONS "-Wno-missing-field-initializers;-Wno-unused-function;-Wno-sign-compare")
endif()
if(MSVC)
  target_compile_options(k64core PRIVATE /W3 /fp:fast)
else()
  target_compile_options(k64core PRIVATE -Wall -Wextra -Wno-unused-parameter -ffast-math)
endif()
find_package(Threads)
if(Threads_FOUND)
  target_link_libraries(k64core PUBLIC Threads::Threads)
endif()

# ---------------------------------------------------------------------------
# SDL3 desktop game
# ---------------------------------------------------------------------------
if(K64_BUILD_GAME)
  find_package(SDL3 CONFIG QUIET)
  if(NOT SDL3_FOUND)
    include(FetchContent)
    set(SDL_SHARED OFF CACHE BOOL "" FORCE)
    set(SDL_STATIC ON CACHE BOOL "" FORCE)
    set(SDL_TEST_LIBRARY OFF CACHE BOOL "" FORCE)
    set(SDL_TESTS OFF CACHE BOOL "" FORCE)
    set(SDL_EXAMPLES OFF CACHE BOOL "" FORCE)
    FetchContent_Declare(SDL3
      GIT_REPOSITORY https://github.com/libsdl-org/SDL.git
      GIT_TAG release-3.2.26
      GIT_SHALLOW TRUE)
    FetchContent_MakeAvailable(SDL3)
  endif()

  add_executable(shapebloom WIN32 src/platform/main_sdl.cpp)
  target_link_libraries(shapebloom PRIVATE k64core SDL3::SDL3)
  if(MINGW)
    target_link_options(shapebloom PRIVATE -static -static-libgcc -static-libstdc++)
  endif()
  install(TARGETS shapebloom RUNTIME DESTINATION .)
  install(FILES README.md BUILD.md KNOWN_ISSUES.md DESTINATION .)
endif()

# ---------------------------------------------------------------------------
# Tests and tools
# ---------------------------------------------------------------------------
if(K64_BUILD_TESTS)
  enable_testing()
  add_executable(k64_tests tests/test_main.cpp)
  target_link_libraries(k64_tests PRIVATE k64core)
  target_compile_definitions(k64_tests PRIVATE K64_SOURCE_DIR="${CMAKE_SOURCE_DIR}")
  add_test(NAME k64_tests COMMAND k64_tests)

  add_executable(k64_shots tools/shots.cpp)
  target_link_libraries(k64_shots PRIVATE k64core)
  add_executable(k64_modelcheck tools/modelcheck.cpp)
  target_link_libraries(k64_modelcheck PRIVATE k64core)
  if(MINGW)
    target_link_options(k64_tests PRIVATE -static -static-libgcc -static-libstdc++)
    target_link_options(k64_shots PRIVATE -static -static-libgcc -static-libstdc++)
    target_link_options(k64_modelcheck PRIVATE -static -static-libgcc -static-libstdc++)
  endif()
endif()
