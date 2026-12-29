# Diagnosed failures

## Automated transition test — supersedes the cache hypotheses below

Run 012 logged delete-on-close for index zero, then repeated name misses.
Thread samples and analysis identified deletion of stale files, not missing
required assets. See [hook scope](RECOMPILATION.md). Debug `Stat` misses
remain expected; check for `NtCreateFile failed path='cache:` instead.

In fresh-profile `--480p` tests, frames sampled every three seconds showed
the title at 27 s, mostly black loading frames at 30–48 s and the tunnel
at 51 s with and without the cache changes. The long run also reached the
arena. Cache retries alone do not explain the loading time. No unrecompiled
address was reported. This test does not cover every menu path.

## Run 009 — cache file misses after mounting

The drive link succeeded. `0xc0000034` (name not found) replaced the old
missing-path errors. The guest probed three `.iff` families (`tr`, `seq`,
`ts`) for indices 0–130, 33 attempts each: 12,969 failed opens. The last
probe was just before termination, so the log does not show completion.
Only three zero-length index-zero files were present afterward. Do not seed
fake cache files. Next, trace the requesting guest call site and whether
the game falls back to reading its archives or attempts cache writes.

## Black screen after the main menu

`nba2k11_005.log` showed 2,904 missing `cache:\` mount messages and
repeated `.iff` open failures (`0xc000003a`). No unresolved call was logged.
`src/main.cpp` now mounts `cache:` before guest launch, backed by
`{app.cache_root}/nba2k11` or memory if the cache root is disabled.
The 26-second startup test confirmed the link and no cache mount errors,
but did not reproduce the menu selection. The separate `UPDATE:` lookup
and physical allocation warnings remain.

Run `./scripts/play-keyboard.sh --log.categories.filesystem=debug` and
repeat the same menu selection. Inspect the newest log under
`out/build/mac-amd64/Release/logs/` for `cache:`, `.iff` and GPU errors.
If the screen stays black with successful file access, capture guest
thread stacks and frame activity before changing any function mappings.

- Initial Release link: unresolved `_sub_85F58F78`. The SDK registers that
  entry as `xstart` but a direct caller uses its address name. The Apple
  linker alias in `CMakeLists.txt` fixed it. `nm -g` confirmed both names
  resolve to the same address. Recheck before changing XEX or SDK.
- First startup (`build/boot.log`): missing `UPDATE:` and `cache:` mounts,
  physical allocation protection errors, unknown XMA register, skipped frame
  during pipeline creation, MoltenVK primitive restart and texture dimension
  warnings. None was established as fatal during the 20-second run.

- Missing xxHash, SDL3 and Catch2 CMake files: configuration raced the recursive checkout. Completing the pinned submodules and reconfiguring resolved it.
- Nonconstant template argument during SDK build: see [Apple Clang patch](PATCHES.md).

## Renoir stalls (2026-12-29)

MoltenVK reported 3072 MB available but sparse binding was unavailable.
The SDK allocated a full 512 MiB device-local guest buffer. During the
480p transition, system-wide free VRAM dipped below 2 MiB, eviction waits
appeared and the swapout counter rose by 23,891 pages. Pressure samples
remained normal. `-NRedUMA` was present; the upstream NootedRed checkout
at `9ff85a6` lacked that literal flag. The installed build's behavior is unknown.

Using the first and last title frame counters sampled within 50–72 seconds
of launch gave 2.41 FPS stock and 11.63 / 11.70 FPS with the shared buffer.
Both shared runs recorded zero eviction wait samples above zero and no new
swapouts, though free VRAM still dipped low. Disabling primary-buffer-end
submissions and anisotropic filtering together gave 11.60 FPS; dropped both
overrides. These are fresh-profile, time-based comparisons, with no visual
scene matching, desktop latency measurement or live gameplay verification.

Follow-up: `--gpu.vulkan.render_target_path=fsi` stalled at three title
frames and required forced shutdown. Keep the default framebuffer path.
Disabling occlusion queries yielded 12.71 FPS versus 12.52 with defaults
in a subsequent 50–72 s control. A single pair cannot establish a benefit.
- Standalone synthetic test: direct Clang invocation needed `-fexperimental-library` for `std::jthread` and `-DREX_PHYSICAL_OFFSET_IN_CODE=0` to match this SDK build. Prefer the SDK's CMake targets for the game.
