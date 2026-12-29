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

Added `scripts/play-keyboard.sh` using ReXGlue's virtual gamepad. Checked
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
`0xc0000034` 33 times each. Added optional windowed presets to the keyboard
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

Prepared the public source repository on `main` with scoped Conventional
Commits. Kept SDK checkouts, game inputs, generated translations, local
test captures and binaries outside the initial commit.
