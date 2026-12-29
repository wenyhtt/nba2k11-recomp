# Building on macOS x86_64

This machine uses macOS 15.8.3, Apple Clang 17 (Xcode 16.4), Ninja,
CMake 3.31.12 and Vulkan 1.4.363 with MoltenVK. Upstream recommends Xcode 26+
and a Vulkan SDK >= 1.4.328. The preset targets x86-64-v3.

For a fresh SDK checkout only, from the project root:

```sh
git clone https://github.com/rexglue/rexglue-sdk.git tools/rexglue-sdk
git -C tools/rexglue-sdk checkout 62ca06cdb403dcd7c3b87407d8295d6ec90d5e60
git -C tools/rexglue-sdk submodule update --init --recursive
git -C tools/rexglue-sdk apply ../../patches/rexglue-appleclang.patch
git -C tools/rexglue-sdk apply ../../patches/rexglue-mac-retina.patch
git -C tools/rexglue-sdk apply ../../patches/rexglue-mac-shared-buffer.patch
git -C tools/rexglue-sdk apply ../../patches/rexglue-mac-crowd.patch
```

Configure from `tools/rexglue-sdk`:

```sh
cmake --preset mac-amd64
cmake --build out/build/mac-amd64 --config Release --target rexglue -j 4
ctest --test-dir out/build/mac-amd64 -C Release -R '^rexglue_exit_code_(version|help)$' --output-on-failure
cmake --build out/build/mac-amd64 --config Release --target install -j 4
```

From the project root, with the [verified input](RECOMPILATION.md) locally available:

```sh
mkdir -p build
tools/rexglue-sdk/out/mac-amd64/Release/rexglue codegen nba2k11_manifest.toml > build/codegen.log 2>&1
```

Save earlier logs before rerunning. Check the exit status and validation summary.
CLI success alone does not establish that the game links or launches.

For runtime data, run `python3 -B scripts/stage_data.py` from the root.
It checks the entire ISO hash before using disc-specific offsets, copies
six files to `private/` and excludes the on-disc executable and system update.
Run it a second time to compare the files byte-for-byte. Existing files
are never overwritten; a mismatch stops the script.

Configure the host from the repository root and start the Release build:

```sh
cmake --preset mac-amd64 -DCMAKE_PREFIX_PATH="$PWD/tools/rexglue-sdk/out/install/mac-amd64"
cmake --build --preset mac-amd64-release -j 4 > build/native.log 2>&1
```

Launch from the repository root:

```sh
./out/build/mac-amd64/Release/nba2k11 --title.game_root=private
```

Keep the adjacent runtime libraries and `vulkan/` directory. `otool -L`
also reports `/opt/local/lib/libiconv.2.dylib` on this build.

Use `./scripts/play.sh` for a controller (default) or `./scripts/play.sh --keyboard`
for the [keyboard layout](../README.md#keyboard-layout). Both modes support
the same launch options. Run `./scripts/play.sh --help` for a list.

`./scripts/play.sh --720p --fps` was smoke
tested in Release with automation off. Frame samples go to stderr.

After changing the host, rebuild with `cmake --build --preset mac-amd64-release -j 4`.
Use `./scripts/play.sh --720p --perf` for the [performance overlay](../README.md#performance-overlay).
It uses the installed SDK's ImGui API, IOKit and CoreFoundation.

To check the startup front buffer, run `./scripts/play.sh --720p
--log.categories.gpu=debug --app.user_root="$PWD/build/sizing-user"`.
Compare `XELOG_GPU PRESENT` with `VulkanPresenter: Created`.

The [720p window preset](../README.md#window-size) requests 1× output.
For a direct controller launch, prefix the launch command with
`REX_MAC_RETINA=0` to do the same. Look for `VulkanPresenter: Created`
in the newest Release log to check the actual presentation dimensions.
Existing SDK checkouts need the new patch, SDK install and app relink.
The crowd option requires the project-specific SDK patch above. Rebuild the
SDK, reinstall it and relink the game after applying that patch.

## Automated menu test (macOS, installed SDK)

Tests launch at 1280×720 by default. Earlier 854×480 results use a
different presentation size and should be compared separately.

From the project root after configuring the SDK prefix above:

```sh
cmake --preset mac-amd64 -DNBA_MENU_TEST=ON
cmake --build --preset mac-amd64-release -j 4
python3 -B scripts/menu-test.py
cmake --preset mac-amd64 -DNBA_MENU_TEST=OFF
cmake --build --preset mac-amd64-release -j 4
```

The test sends Return and Space inside the game's SDL queue, with a fresh
`app.user_root` under `build/menu-*/`. It collects stack samples and logs,
then requests shutdown after about 100 seconds. It checks the cache path
was exercised and failed opens did not recur. It does not assert visual
progress. Set `NBA_TEST_BASELINE=1` for a comparison with the hook disabled.
Use `NBA_TEST_SAMPLES=11` for a roughly 200-second run. Restore OFF afterward.

For the longer arena comparison with automation enabled:

```sh
MVK_CONFIG_PREFILL_METAL_COMMAND_BUFFERS=1 NBA_TEST_SAMPLES=6 python3 -B scripts/profile-mac.py
MVK_CONFIG_SYNCHRONOUS_QUEUE_SUBMITS=0 NBA_TEST_SAMPLES=6 python3 -B scripts/profile-mac.py
MVK_CONFIG_USE_METAL_ARGUMENT_BUFFERS=0 NBA_TEST_SAMPLES=7 python3 -B scripts/profile-mac.py
NBA_TEST_SAMPLES=6 python3 -B scripts/profile-mac.py
```

For the fresh-profile match, use `NBA_TEST_SAMPLES=19 python3 -B scripts/profile-mac.py`
with automation enabled. Allow about six minutes. Compare `Frame sample:`
counter deltas between 240 and 300 seconds. The test sends no gameplay
inputs after its initial 12 keypresses. Temporary visual and draw probes
are absent from the standard build. Rebuild with automation off afterward.

For a paired memory test with automation enabled:

```sh
NBA_TEST_SAMPLES=18 python3 -B scripts/profile-mac.py
NBA_TEST_SAMPLES=18 python3 -B scripts/profile-mac.py --low-vram
```

The profiler summarizes the 240–300 s window after a successful long run.
Memory counters cover the first IOAccelerator, including other apps.

## Standalone Metal device probe

From the project root with Xcode installed:

```sh
mkdir -p build
xcrun clang -arch x86_64 -fobjc-arc -Wall -Wextra -Werror -framework Foundation -framework Metal scripts/metal-probe.m -o build/metal-probe
./build/metal-probe
```

This runs a small compute kernel with a 512 MiB shared buffer. It does
not load ReXGlue or change the game's selected driver.

## Experimental Xenalloy driver

Build the normal Release game first. Tested with macOS 15.8.3, Xcode 16.4,
CMake 3.31.12, Ninja and Python 3.13. Use a path without spaces. For a
fresh checkout, run from the project root:

```sh
git clone https://github.com/ibuhs/Xenalloy.git tools/Xenalloy
git -C tools/Xenalloy checkout --detach 5dfa6fb365a590d85f87d81871d76148689ab1b5
sh tools/Xenalloy/fetch.sh
python3.13 -B scripts/build-xenalloy.py --install
./scripts/play.sh --720p --metal --fps
```

`fetch.sh` downloads pinned XeniOS, its submodules, game patch metadata and
Slang. It force-checks out its work tree; use a dedicated disposable checkout.
For rebuilds run only the Python command. Without `--install`, the x86_64
plugin stays in `tools/Xenalloy/out/mac-x64/`. Installation copies it beside
the Release executable. The launcher uses `build/xenalloy-cache` unless
`REX_METAL_CACHE` is set. Keep the cache and all binaries local.

With automation enabled, `NBA_TEST_SAMPLES=18 python3 -B scripts/profile-mac.py --metal`
exercises a fresh profile. Rebuild with automation disabled afterward.
The visual verification used a temporary guest-picture probe, since removed.

With automation enabled, run `NBA_TEST_SAMPLES=4 python3 -B scripts/profile-mac.py`
for `memory.csv` (first IOAccelerator, system counters) and `Frame sample:`
lines in `run.log`. Prefix with `REX_MAC_SHARED_BUFFER=0` for the original
allocation. Run one test at a time and restore OFF as above.
