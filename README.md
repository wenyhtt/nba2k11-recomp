# NBA 2K11 — Xbox 360 to macOS x86_64

Experimental static recompilation using ReXGlue 0.16.1. The project targets
Intel-compatible macOS with x86-64-v3 CPU features. No playable build has been verified.

Start with [build instructions](docs/BUILD.md), [current results](PROGRESS.md)
and the [roadmap](ROADMAP.md). Supply your own matching game files locally.
Keep `private/`, `generated/`, SDK binaries and build products out of commits.

This unofficial project contains no NBA 2K11 executable, game assets or
generated game code. The SDK patch and ReXGlue template portions are
covered by the [ReXGlue license](patches/ReXGlue-LICENSE.txt).

## Keyboard quick test

Run `./scripts/play-keyboard.sh` from the project root. Focus the game
window, press Return for Start, navigate with arrows and confirm with Space.
Use the regular [launch command](docs/BUILD.md) for controller testing.

| Xbox 360 control | Keys |
| --- | --- |
| Start / Back | Return / Tab |
| A / B | Space or J / Delete (Backspace) or K |
| X / Y | U / I |
| D-pad | Arrow keys |
| Left stick | W A S D |
| Right stick | T F G H (up, left, down, right) |
| LT / RT | Q / E |
| LB / RB | 1 / 3 |
| Left / right stick click | C / V |

Keys give digital input. Mouse movement is disabled for this layout.

### Smaller windows

Put the preset first, before any SDK flags. Omit it for normal launch.

| Command | Requested mode | Output on this 2× display |
| --- | --- | --- |
| `./scripts/play-keyboard.sh --low` | 960×540 | 1920×1080 |
| `./scripts/play-keyboard.sh --480p` | 854×480 | 1708×960 |
| `./scripts/play-keyboard.sh --720p` | 1280×720 | Untested |

These presets use windowed mode and 1× draw scaling. The game may use
fixed internal render targets. Compare speed at the same point in gameplay.

Technical notes: [architecture](docs/ARCHITECTURE.md), [recompilation](docs/RECOMPILATION.md),
[research](docs/RESEARCH.md), [SDK patches](docs/PATCHES.md),
[debugging](docs/DEBUGGING.md) and [development log](docs/DEVLOG.md).
