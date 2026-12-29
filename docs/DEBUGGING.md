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

With the unmodified draw area, `MVK_CONFIG_PREFILL_METAL_COMMAND_BUFFERS=1`
versus default yielded 10.19 vs 10.14 title FPS at 50–72 s and 7.94 vs
7.94 at 90–112 s. One fresh-profile run per setting; kept the default.
See [arena measurements](RECOMPILATION.md#arena-sequence-at-480p-2026-12-29).

### Submission and resource binding tests

`MVK_CONFIG_PERFORMANCE_TRACKING=1` with periodic reports coincided with
two access violations at the same address, during device destruction and
GPU submission respectively. Cause unresolved. Avoid that profiler here.

With temporary timing probes removed, 90–112 s title FPS was 7.81 default,
7.77 async and 8.14 with discrete resource indexes on a repeat launch.
The first discrete run had a long startup delay. The repeat reached a
different frame range (3005–3172 vs 2958–3125 default), so the difference
does not establish a gain. Keep default bindings and submission settings.

### Live match comparison

At 480p, 661 title frames in 58.314 s with full stands (11.34 FPS)
versus 688 in 59.231 s with a spectator shader pair omitted (11.62 FPS).
Both used the first and last samples in the 240–300 s window, including
gameplay and camera cuts. One run per mode, with different plays and
periodic frame readbacks. The difference does not justify missing spectators.
Removed all omission logic, capture code and draw logging.

### Texture budget on Renoir

At 1× draw scale, `--low-vram` sets the soft/hard cache limits to 96/192
MiB and the soft lifetime to 2 s (defaults 384/768 MiB and 30 s). ReXGlue
retains textures still used by outstanding submissions. These limits apply
only to the texture cache. The 512 MiB shared guest buffer is unchanged.

| 480p run | Median video memory in use, 240–300 s | Median free | Title FPS | Nonzero eviction wait samples, whole run |
| --- | ---: | ---: | ---: | ---: |
| Default | 1010.4 MiB | 11.4 MiB | 10.51 | 7 |
| Smaller cache | 915.6 MiB | 8.8 MiB | 11.53 | 0 |
| Smaller cache repeat | 941.2 MiB | 15.1 MiB | 11.30 | 0 |

The driver reports free and in-use memory independently. Free memory stayed
low. Different plays and background allocations limit FPS comparisons.
All three tests exited cleanly without failed cache opens. A separate 16 MiB
VMA block experiment showed no clear additional benefit and logged eight
failed opens for one cache file. Cause unknown; reverted the allocator
experiment and reran the cache-only preset successfully.

### Xenalloy build checks

Xcode's Python 3.9 failed in `patch_asm_table.py`. Pass Python 3.11+
explicitly to CMake. Apple Clang 16 needs `-fexperimental-library` for
ReXGlue's `std::stop_token`. The pinned Metal driver used the removed
`REX_MODULE_SERVES` macro. The x86_64 wrapper creates a working copy
using `rex::Module`, `REX_MODULE_NAME`, `REX_SERVES` and `REX_NEEDS` as
in the SDK's Vulkan provider. Both the adapted driver and ImGui overlay
passed Apple Clang syntax checks. An isolated launch without the plugin
confirmed the loader requests `rexgpu-xenos-xenalloy` beside the executable.

The shader cache CMake script needed CMP0057 set to NEW for `IN_LIST`.
The first native launch aborted on mismatched depth/stencil formats. A
combined attachment fixed it. The next 3D transition aborted on pixel
format 40 (B5G6R5Unorm). Expanding packed textures in the load shaders
allowed the transition. Captures still showed blue skin and court markings
until the gamma shaders swapped red and blue. See [patches](PATCHES.md).

One early shutdown exceeded eight seconds. Some intermediate runs logged
an indirect ring-buffer failure near termination. The final match test
exited 0, with three stale physical page protections recovered at shutdown.
The Metal strip merge optimization rejected the title's side-by-side tiles.
Cold pipeline compilation stalls and full-match stability need more testing.
- Standalone synthetic test: direct Clang invocation needed `-fexperimental-library` for `std::jthread` and `-DREX_PHYSICAL_OFFSET_IN_CODE=0` to match this SDK build. Prefer the SDK's CMake targets for the game.
