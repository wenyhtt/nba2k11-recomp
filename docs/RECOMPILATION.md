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
