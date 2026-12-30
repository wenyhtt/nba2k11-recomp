# Development log

## 2026-12-28

Inventoried the disc read-only and identified the encrypted on-disc XEX.
Tested a synthetic PowerPC function with XenonRecomp, then switched to
ReXGlue for runtime support. Removed the old checkout and smoke build.
Configured `mac-amd64`, fixed the SDK compiler issue and passed five
configuration checks, two CLI checks and a synthetic register-return test (`r3 = 42`).

## 2026-12-29

Verified the supplied XEX identity, preserved the local SDK patch and
started the Release install. Staged `rexglue init` under `build/scaffold/`,
copied its host and CMake files and adjusted manifest paths for the project
root. Started the first NBA 2K11 analysis using the built CLI.

Code generation passed on the first attempt. Recorded [output counts and
three size diagnostics](RECOMPILATION.md). Next: finish the SDK install and
test native compilation.

Staged `0A`, `1A`–`1D` and `nxeart` from the hash-verified ISO using
`scripts/stage_data.py`. A second run verified all six files byte-for-byte.
The script excludes the encrypted disc XEX. Local documentation links passed.

SDK Release installation completed successfully. Started the `mac-amd64-release`
build with four jobs and the local SDK prefix. Check `build/native.log` for
compiler or linker diagnostics before verifying the executable.

All generated sources compiled. Fixed an entry-point naming mismatch with
an Apple linker alias (`build/relink.log`). Verified Mach-O x86_64, matching
symbol addresses and dylib dependencies. Launched against `private/`,
observed Vulkan draw activity and stopped the process at the 20-second
test limit. Next: verify actual frame presentation and menu input.

Added keyboard support using ReXGlue's virtual gamepad. Checked
27 SDK options and 26 distinct keys. A 15-second launch from `build/`
logged SDL initialization and user 0 connection (`build/keyboard-boot.log`).
The missing `gamecontrollerdb.txt` warning persisted. Next: check Return,
arrows and Space in a focused game window; no live key presses were tested.

User confirmed working keyboard controls and a black screen after the main
menu. Traced repeated missing cache paths in run 005. Added a writable
`cache:` device in the host launch hook. Fixed initial compile errors by
propagating SDK `Result<void>` directly and wrapping filesystem errors in
`rex::Err`. Rebuilt with `cmake --build --preset mac-amd64-release -j 4`.
`build/cache-test.log` confirms the mount and link on startup. Next:
retest the exact transition; the black screen fix remains unconfirmed.

Reviewed run 009: `cache:` linked successfully, but 393 names returned
`0xc0000034` 33 times each. Added optional windowed presets to the
launcher. Two 13-second tests confirmed 1920×1080 (`--low`) and 1708×960
(`--480p`) presentation on the 2× screen, with controller detection in both.
No FPS measurement or gameplay verification. Next: trace cache fallbacks.

Automated the transition with SDL events and isolated profiles. Short
keypresses missed the path; 450 ms holds with game-local focus events
reproduced 1,221 failures. Stack samples identified retrying deletes.
Added a missing-leaf cleanup hook. macOS window capture was unavailable;
sampled the game's own Vulkan output temporarily. Baseline: 4,059 failed
opens; experimental paired run: zero. Both reached the tunnel around 51 s.
Dropped an experimental cleanup-counter shortcut because it did not shorten
loading. A longer run with only the delete hook reached the arena, with zero
failed cache opens. Restored the stock Vulkan library and repeated the log
test (12 inputs, zero failed cache opens, clean shutdown). Rebuilt Release
with automation disabled. Next: verify tip-off and existing-profile play.

Added a macOS SDL density switch and made 1× the launcher default.
Verified `--480p`, `--low` and `--720p` at their requested Vulkan output
dimensions. `--480p --retina` restored 1708×960. The 1× 480p automated run
sent 12 inputs, reached cache cleanup, reported zero failed cache opens and
exited cleanly. Rebuilt with automation off and compared the deployed SDL UI
library with the installed copy. Next: measure frame times at the same scene;
the smaller presentation surface alone does not establish an FPS gain.

Prepared the public source repository on `main` with scoped Conventional
Commits. Kept SDK checkouts, game inputs, generated translations, local
test captures and binaries outside the initial commit.

### 2026-12-29 — Renoir memory pressure

Added test-only frame counters and macOS memory sampling. Reproduced
2.41 FPS during the intro and measured 11.63 and 11.70 FPS with the
512 MiB shared buffer. All four tests sent 12 inputs and exited cleanly
without cache failures. Installed the SDK patch, rebuilt with automation
off, compared deployed and installed Vulkan libraries and smoke-tested
both allocation modes. Next: investigate remaining stalls at matched scenes.

### 2026-12-29 — First user-confirmed match

User reported roughly 10 FPS in a match. The latest launch used 854×480
and a host-coherent buffer. Interlock stalled; disabling occlusion queries
showed little difference. Kept renderer defaults. Verified `--fps` in
Release with automation off. Next: capture repeatable live play with frame
samples and separate GPU timing from CPU submission time.

### 2026-12-29 — Startup resolution

After committing the performance baseline, verified that both 480p and
720p windows receive a 720p guest front buffer during startup. Next:
check scene render targets during the arena sequence before changing scaling.

### 2026-12-29 — Arena draw workload

Measured a dominant 720p viewport with 2× MSAA. Quarter-area clipping
saved about 14 ms of a 125 ms frame in adjacent late blocks but broke
the picture. Removed both probes. MoltenVK prefill and default each gave
7.94 FPS late in the sequence. All four tests exited cleanly with zero
cache failures. Restored Release with automation off. Next: time encoding
and GPU execution separately before changing the draw path.

### 2026-12-29 — Submission timing

MoltenVK performance tracking crashed twice. Used temporary CPU timers
and Vulkan timestamps instead. Async submission moved work off the calling
thread but failed to improve uninstrumented FPS. Discrete bindings showed
no clear gain. Removed probes, restored the installed driver and rebuilt
Release with automation off. Next: group draw costs by pass and tile.

### 2026-12-29 — Tip-off and live play

Confirmed separate left/right tile passes. Extended the isolated test
through tip-off and live play; extra Start presses were unnecessary.
Measured 11.34 FPS in the match window. Hiding spectators gave 11.62 FPS
and visibly empty stands. Discarded that change, restored the installed
Vulkan driver byte-for-byte and rebuilt with automation off. Next: measure
live pass costs, especially resolves and presentation. Live input response
and a complete match still need independent verification.

### 2026-12-29 — Texture memory

Added an opt-in texture budget and long-run memory summary. Median video
memory use fell by 69–95 MiB across two comparisons with one control.
Free VRAM remained low. Reverted a separate allocator experiment after an
inconclusive result and file errors. Rebuilt with automation off. Next:
test Xenalloy against the installed SDK, CPU and Metal device.

### 2026-12-29 — Native Metal

Built the pinned Xenalloy driver for x86_64 against ReXGlue 0.16.1.
Resolved CMake, driver API, depth/stencil, packed texture and channel-order
issues. Verified correct court colors and active scoreboard from guest
frames. At 480p with a warm shader cache, the 240–300 s interval averaged
12.08 title FPS and 965.9 MiB median system-wide video memory in use.
The test sent 12 inputs, logged zero failed cache opens and exited 0.
Removed temporary capture code, rebuilt with automation off, smoke-tested
both launch paths and verified the stock Vulkan library. Metal remains
opt-in. Next: isolate remaining GPU passes and check shutdown warnings.

### 2026-12-29 — Shared launcher

Renamed the launcher to `scripts/play.sh`. Physical controllers are the
default; automated menu tests explicitly select `--keyboard`. Verified
help, 480p FPS logging and clean shutdown with default Vulkan, keyboard
plus low VRAM, and controller mode plus Metal. No physical gamepad was
detected during these checks. Next: verify live controller input.

### 2026-12-29 — Window presets

Retired the 480p and 540p window presets and switched automated menu tests
to 720p. Both retired flags exit with a usage error. Verified 1280×720
Vulkan presentation, FPS logging and clean shutdown. Earlier match results
retain their original output sizes. Next: benchmark both drivers at 720p.

### 2026-12-29 — Opt-in performance overlay

Added `--perf` through ReXGlue's UI dialog API. Built Release and checked
launcher syntax and help. A standalone ImGui harness produced draw data for
idle and simulated 12 FPS frames with real macOS counters and no keyboard
or mouse capture. No game launch. Next: verify placement, controller input
and monitoring overhead in both renderers.

### 2026-12-30 — Optional crowd filter

Used saved Vulkan pass traces to identify two exact spectator VS/PS pairs,
and confirmed the four hashes in prior Xenalloy shader logs. Added a shared
memory-export-safe helper for Vulkan and Metal plus `--no-crowd`. Applied
the SDK patch without disturbing its three unrelated local edits; rebuilt
and installed ReXGlue, rebuilt the Xenalloy plugin (61 sources, 0 failed)
and relinked Release. Standalone checks cover both pairs, exact-match
behavior, memory-export preservation and default-off behavior. No game
launch was performed. Next: compare normal and filtered live play.

### 2026-12-30 — FSR frame generation feasibility

Reviewed AMD's SDK and both local presentation paths. Documented the
platform gap, unverified motion inputs and low source frame rate in
[research notes](RESEARCH.md#fsr-frame-generation-on-radeon-renoir-2026-12-30).
No game launch or renderer changes. Next: time the 720p rendering passes.

### 2026-12-30 — Performance roadmap

Prioritized live profiling, internal scaling and MSAA comparisons before
the 30 FPS checkpoint and optional Metal interpolation research. No new
measurements. Next: establish matched 720p baselines on both renderers.

### 2026-12-30 — Project license

Added the BSD 3-Clause license for original project work and linked it from
the README alongside the separate ReXGlue notice. No blockers. Next: resume
the planned 720p benchmarks.
