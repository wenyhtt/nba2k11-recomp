# Milestones

## Performance priorities

**Goal: sustain at least 30 rendered FPS during live play on Radeon Renoir
with 1280×720 output.** Count generated frames separately.

1. [ ] **Profile live gameplay.** Compare repeated Vulkan and native Metal
   runs at 720p. Separate cold shader stalls from warm-cache play. Measure
   CPU and GPU time per pass, including both arena tiles, resolves and
   presentation. Record frame times and memory use over the same match window.
2. [ ] **Reduce internal resolution.** Prototype 960×540 scene rendering
   with 720p output. Verify smaller render targets, viewport, scissor and
   resolve regions. Check tile seams, court lines, players and HUD clarity.
3. [ ] **Test disabling 2× MSAA.** Compare 1× and 2× at the same internal
   resolution. Check depth, stencil, resolves and edge quality before
   combining this change with resolution scaling.
4. [ ] **Verify sustained 30+ FPS.** Repeat the 240–300 s live-play window
   across matched runs. Report average title FPS and 95th-percentile frame
   time against a 33.3 ms budget. Check input response and full-match stability.
5. [ ] **Explore Metal frame interpolation** once real frame pacing is
   stable at 30+ FPS. Validate depth, camera and object motion, and HUD
   separation. Check fast passes, camera cuts, latency and GPU overhead.
   [AMD recommends 60 FPS before interpolation](docs/RESEARCH.md#fsr-frame-generation-on-radeon-renoir-2026-12-30).

## Completed milestones

- [x] Verify disc and supplied XEX identity.
- [x] Build the ReXGlue CLI and run a synthetic PowerPC test.
- [x] Initialize the CMake host, preserve the SDK patch and document the build.
- [x] Validate the executable and generate C++ locally.
- [x] Install the Release SDK locally.
- [x] Link and verify the x86_64 executable.
- [x] Stage and verify data archives without replacing the supplied XEX.
- [x] Trace startup and check file access (missing mounts logged).
- [x] Add opt-in keyboard controls and verify controller detection at launch.
- [x] Confirm visible main menu and keyboard response (user test).
- [x] Add windowed resolution presets and verify smaller presentation sizes.
- [x] Verify 1× drawable scaling, Retina opt-in and automated menu input.
- [x] Measure intro frame rate and reduce Renoir VRAM eviction stalls.
- [x] Test a smaller texture cache during the match and expose `--low-vram`.
- [x] Build Xenalloy for x86_64 and verify native Metal live play on Renoir.
- [x] Measure main viewport, scissor and multisampling in the arena sequence.
- [x] Measure CPU submission and Vulkan timestamp spans during the arena sequence.
- [x] Compare tiled draw lists and measure spectator removal in a match.
- [x] Independently verify tip-off, possessions and the live scoreboard.
- [x] Add opt-in title FPS history, process and GPU counters.
- [x] Add opt-in filter for the two observed spectator shader pairs.
- [x] Confirm a match can be played (user report) and add optional FPS logging.
- [x] Reproduce cache retries and verify fresh-profile transition into the arena.

## Remaining validation

- [ ] Compare normal and `--no-crowd` play at matched internal resolution; inspect multiple arena views.
- [ ] Check overlay legibility and overhead on Vulkan and native Metal.
- [ ] Verify an existing profile's menu path and live gameplay at tip-off.
- [ ] Test audio, timing and a full offline Quick Game.
- [ ] Verify saves across restarts, Jordan Challenge, My Player and Association.
- [ ] Verify the documented build from a fresh checkout and publish the benchmark procedure.
