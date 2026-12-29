# Static recompilation record

## Input fingerprint

The supplied `private/default.xex` is XEX2, 71,864,320 bytes, SHA-256
`699cba55589c4a31f9106c63c977fc29e9373065a4ae3c6e12c72bb38c915425`.
The header reports no encryption, basic compression and entry address
`0x85F58F78`. Title `5454087A`, media `758FC84B` and version `0.0.0.4`
match the disc metadata. The original disc XEX is a different, encrypted file.

## 2026-12-29 — first generation

The [CLI invocation](BUILD.md) completed in 37.1 seconds, exit 0. Register,
Scan, Discover, GapFill, Merge, Validate and Write completed without a reported
validation error. No title-specific overrides were applied.

ReXGlue reported 319 files written. There are 157 `.cpp` files, of which
155 match `nba2k11_recomp.*.cpp`. Counting distinct names on lines beginning
with `DEFINE_REX_FUNC(` across all generated `.cpp` files gives 53,109.
This includes generated helpers and is not a count of recovered original
source functions. No manual decompilation has been performed.

Three size diagnostics exceeded the 1,048,576-byte output threshold:

| Guest address | Reported bytes |
| --- | ---: |
| `0x85C73FB8` | 1,496,145 |
| `0x85C43AF0` | 1,487,485 |
| `0x85C5E1E0` | 1,572,370 |

Check these translation units if compilation hits memory limits. They did
not stop generation. No import coverage, jump-table total or instruction
coverage can be inferred from this log.

## Cache cleanup hook (0.0.0.4 only)

Sampled the file worker at `0x8577E548`. Its delete path through
`0x85F015F0` reattempted failed deletes 32 times. The raw hook at
`0x85F5AC28` checks the caller return address `0x85F0162C`, stack argument
and exact numbered cache filename patterns. Only a VFS `kNotFound` leaf
is treated as already deleted. Other requests use the original function.
No manual source recovery or generated code edits. Revalidate these
addresses and the argument layout before accepting any other XEX.

## Guest output versus window size (2026-12-29)

Two 10-second Release launches with GPU debug logging reported 1280×720
for the swap packet, source, unscaled source and active guest output on
all 353 `--480p` and 414 `--720p` logged presents. Vulkan swapchains were
854×480 and 1280×720 respectively. This identifies the startup front buffer;
individual scene render targets and live match dimensions remain unknown.

## Arena sequence at 480p (2026-12-29)

Sampled every 64th Vulkan dynamic-state update in the automated fresh-profile
sequence. At 90–105 s, 20,727 samples used a 1280×720 viewport, 640×720
scissor, 640-pixel surface pitch and 2× MSAA. Smaller passes included
640×360 and 256×256. The 640-wide clipping region is consistent with tiled
rendering. Swap packets still reported 1280×720. ReXGlue accepts integer
draw scales starting at 1.

A second diagnostic alternated 30 matching frames at full area with 30
clipped to 320×360. Comparing blocks 18–20, excluding each block's first
five frames, mean swap intervals were 124.6, 111.2 and 126.2 ms respectively.
These blocks averaged 11,334–11,443 matching state updates per frame.
Clipping produces incomplete images and leaves vertex work, submissions,
target allocation and resolves in place. Actual downscaling may behave
differently. Both probes were removed.

## Submission timing (2026-12-29)

A temporary Release probe counted Vulkan draws and measured wall time in
deferred replay, queue submission and blocking fence waits. Vulkan top/bottom
timestamps were read after submission fences completed. Averages by swap
between the 90 and 112 second frame samples:

| Mode | Swaps | Draws/swap | Replay ms | Submit ms | Fence wait ms | GPU timestamp span ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Default | 170 | 11,685 | 5.55 | 32.25 | 0.00 | 123.74 |
| Async | 176 | 11,415 | 5.58 | 0.05 | 6.09 | 120.56 |

About three submissions per swap. Timestamp spans sum completed submissions
and may include stalls and overlap, with results arriving on later swaps.
Do not add them to CPU times or interpret them as shader-only time.
The probe was removed before the comparison in DEBUGGING.md.

## Tile and spectator draws (2026-12-29)

Grouped draws by intervening copies, viewport offsets, scissor size and
shader pair. In one 11,791-draw introduction frame the two main groups
each had 5,602 draws. Both clipped to 640×720, with X offsets 0 and −640.
The second pass covers the other half of the screen. A single shader pair
accounted for 9,528 draws; omitting it visibly emptied lower seating.

A longer baseline captured center-court tip-off, changes of possession,
a free throw and scoreboard updates. Sampled swaps 4400, 4800, 5200 and
5600 had 2,279, 1,994, 2,166 and 2,318 draws. A different spectator shader
pair accounted for 514–748 draws per sample. The introduction's peak
draw count is a poor proxy for match performance.

## Opt-in spectator filtering (2026-12-30)

Saved Vulkan traces identify two exact vertex/pixel shader pairs:
`A0F57C18805F87A5:A1C7F7275855FE76` dominated the introduction and
`7E681A37B0DA2D42:6804F75F9236C957` appeared 514–748 times in each of four
sampled live-match swaps. Xenalloy's Metal shader logs contain all four
hashes. `--no-crowd` filters only these exact pairs and preserves draws with
memory exports. It is a title-specific approximation: other spectator
shader pairs or views may remain. The earlier omission test found only a
small FPS change, so no performance gain is claimed.
