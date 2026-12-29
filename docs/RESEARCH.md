# Tool selection

- [XenonRecomp](https://github.com/hedge-dev/XenonRecomp) passed a synthetic CPU test here but requires a separate runtime. The old checkout was removed.
- [NBA 2K18 recomp](https://github.com/itsvolkee/nba2k18-recomp) illustrates local-only generated output and game-specific analysis. Its Windows runtime and addresses have not been imported.
- [ReXGlue](https://github.com/rexglue/rexglue-sdk/tree/62ca06cdb403dcd7c3b87407d8295d6ec90d5e60) provides an Intel Mac source preset and runtime. The 0.16.1 release listed only ARM64 for prebuilt macOS packages, so this project builds from source.

## Native Metal on x86_64

[Xenalloy](https://github.com/ibuhs/Xenalloy/tree/5dfa6fb365a590d85f87d81871d76148689ab1b5)
is a ReXGlue Xenos driver. It combines a pinned
[XeniOS](https://github.com/xenios-jp/XeniOS/tree/a743863e5a1d0c773e113d7ac262d81ee1bea1a2)
renderer with ReXGlue title memory, interrupts and surface handling. It
translates shaders through SPIR-V and spirv2air and submits Metal commands
directly. A different CPU recompiler is unnecessary. The upstream recipe
targets Apple silicon and ReXGlue 0.13.1. The CMake architecture and final
link both select arm64. The pinned XeniOS CMake project also has an x86_64
branch, and Xenalloy guards its NEON includes.

The local Metal probe (macOS 15.8.3, Xcode 16.4, Radeon Renoir) reported
Mac2, unified memory, raster order groups, BC compression and 2×/4× MSAA.
The maximum buffer length was 1024 MiB and recommended working set 3072 MiB.
The GPU read and wrote opposite ends of a 512 MiB shared buffer. This checks
addressability, not residency or compatibility with translated game shaders.
The device lacks Apple4 and Apple7. Xenalloy's `SupportsHostRenderTargetFeedback`
requires Apple4 even when raster order groups exist. Its visibility pool
also checks Apple7. Preserve the runtime feature checks when testing AMD.

[ReXGlue PR 634](https://github.com/rexglue/rexglue-sdk/pull/634) was a
separate Metal backend proposal based on [macXenos](https://github.com/bourbonicfisky/macXenos).
It closed without merging. The SDK used here still ships the Vulkan path.
