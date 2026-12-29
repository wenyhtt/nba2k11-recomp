# NBA 2K11 — Xbox 360 to macOS x86_64

Experimental static recompilation using ReXGlue 0.16.1. The project targets
Intel-compatible macOS with x86-64-v3 CPU features. A user reached a match
but reported severe slowdown (roughly 10 FPS).

Start with [build instructions](docs/BUILD.md), [current results](PROGRESS.md)
and the [roadmap](ROADMAP.md). Supply your own matching game files locally.
Keep `private/`, `generated/`, SDK binaries and build products out of commits.

This unofficial project contains no NBA 2K11 executable, game assets or
generated game code. The SDK patch and ReXGlue template portions are
covered by the [ReXGlue license](patches/ReXGlue-LICENSE.txt).

## Play

Run `./scripts/play.sh` from the project root. Physical controllers are the
default. Connect a DualShock 4 by USB or Bluetooth, focus the game window,
and use Options for Start and Cross for A. The game displays Xbox prompts.

| Input | Command |
| --- | --- |
| Controller | `./scripts/play.sh` |
| Keyboard | `./scripts/play.sh --keyboard` |

Both modes support the same graphics options. Run `./scripts/play.sh --help`
to list them.

### Keyboard layout

With `--keyboard`, press Return for Start, navigate with arrows and confirm with Space.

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

### Scaled resolution

The launcher defaults to one drawable pixel per window point.
macOS scales the result to the display. Add `--retina` for sharper output.
Put launcher options before SDK flags.

| Command | Verified Vulkan output |
| --- | --- |
| `./scripts/play.sh --480p` | 854×480 |
| `./scripts/play.sh --low` | 960×540 |
| `./scripts/play.sh --720p` | 1280×720 |
| `./scripts/play.sh --480p --retina` | 1708×960 on a 2× display |

These presets use windowed mode and 1× draw scaling. The game may use
fixed internal render targets. Compare speed at the same point in gameplay.

The launcher also requests shared storage for ReXGlue's 512 MiB Vulkan
buffer. On Radeon Renoir this reduced eviction stalls during the intro.
Compare with `REX_MAC_SHARED_BUFFER=0 ./scripts/play.sh --480p`.
Add `--fps` to print title frame counts and FPS to the terminal once per
second.

On memory-constrained GPUs, try `./scripts/play.sh --480p --low-vram`.
This optional preset trims cached textures sooner. The two Renoir tests
reported 69–95 MiB lower median system-wide VRAM use during the match.
Other scenes may reload textures more often. Omit the flag to restore defaults.

### Experimental native Metal

After [building Xenalloy](docs/BUILD.md#experimental-xenalloy-driver), run:

```sh
./scripts/play.sh --480p --metal --fps
```

Omit `--metal` to
use Vulkan via MoltenVK. `--low-vram` only applies to the Vulkan path.
On Radeon Renoir, a warm-cache Metal run reached live play at 12.08 title
FPS in the 240–300 s window. Expect first-use shader stalls. Full-match
stability and other GPUs are unverified.

Technical notes: [architecture](docs/ARCHITECTURE.md), [recompilation](docs/RECOMPILATION.md),
[research](docs/RESEARCH.md), [SDK patches](docs/PATCHES.md),
[debugging](docs/DEBUGGING.md) and [development log](docs/DEVLOG.md).
