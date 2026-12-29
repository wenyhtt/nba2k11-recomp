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
| Scaled presentation | Verified 854×480, 960×540 and 1280×720 at 1×, plus 1708×960 Retina control |
| Renoir 480p intro, 50–72 s | Shared Vulkan buffer: 11.63 and 11.70 title FPS vs 2.41 stock; [method](docs/DEBUGGING.md) |
| Live match | User confirmed play, estimated ~10 FPS; no instrumented match yet |
| Audio output, saves, full match completion | Unverified |

The six data files in `private/` matched the ISO byte-for-byte on a second
pass. Next: verify tip-off and live controls. A separate existing-profile
menu transition and a full match remain unverified.
