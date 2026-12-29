# NBA 2K11 status — 2026-12-29

| Checkpoint | Evidence |
| --- | --- |
| Input | Supplied unencrypted XEX matches disc title, media and version |
| ReXGlue CLI | 0.16.1 x86_64 built; synthetic PPC test returned 42 |
| Game code generation | Passed; 319 outputs written, 157 C++ files |
| Generated function definitions | 53,109 distinct macro names; see [counting method](docs/RECOMPILATION.md) |
| Manual decompilation | None |
| Native game build | Release linked; verified x86_64 Mach-O |
| Startup | 20-second test reached Vulkan draw processing |
| Keyboard / menu | User confirmed keyboard input and visible main menu |
| Fresh profile at 480p | Title → dark loading screen (~21 s) → tunnel → players → arena confirmed from rendered frames |
| Cache cleanup | Automated test reproduced 33 failed opens per missing entry; patched test had zero failed cache opens |
| Window preset | 1280×720 at 1×. Earlier 480p measurements used a retired preset |
| Renoir 480p intro, 50–72 s | Shared Vulkan buffer: 11.63 and 11.70 title FPS vs 2.41 stock; [method](docs/DEBUGGING.md) |
| Live match | User confirmed play. Independently verified tip-off and possessions; 11.34 title FPS at 480p over the 240–300 s match window |
| Automated arena sequence | 7.94 title FPS at 90–112 s; main viewport 1280×720 at 480p output |
| Submission timing | ~11,685 draws/swap; async submission reduced CPU submit time without a repeatable FPS gain |
| Audio output, saves, full match completion | Unverified |
| Low VRAM preset | Two tests showed 69–95 MiB lower median system-wide video memory in use; see [measurements](docs/DEBUGGING.md#texture-budget-on-renoir) |
| Performance overlay | `--perf` built in Release; verified standalone ImGui draw data and macOS counters. In-game display pending. |
| Optional crowd filter | `--no-crowd` built for Vulkan and Xenalloy; shader-pair filter unit-checked. Visual and matched-FPS comparison pending. |
| Native Metal | Xenalloy x86_64 linked against ReXGlue 0.16.1; live play verified at 854×480, 12.08 title FPS with warm cache at 240–300 s |

The six data files in `private/` matched the ISO byte-for-byte on a second
pass. Next: profile live gameplay and verify live controls. A separate existing-profile
menu transition and a full match remain unverified.
