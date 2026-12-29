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

## FSR frame generation on Radeon Renoir (2026-12-30)

**Recommendation:** defer integration. The previous Metal match averaged
12.08 title FPS at 854×480 presentation, or about 83 ms between real frames.
One interpolated frame per interval would give roughly 24 displayed FPS
before overhead. Input and simulation still depend on the real frames.
This is an estimate, not a 720p measurement. [AMD's FSR 3 guidance](https://gpuopen.com/fidelityfx-super-resolution-3/)
recommends at least 60 FPS before interpolation and advises avoiding inputs
below 30 FPS.

- [AMD's platform requirements](https://gpuopen.com/amd-fsr-framegeneration/)
  list Windows 10/11 for analytical generation and Windows 11 with RX 9000
  class hardware for the ML path. The SDK lists DX12 and Vulkan. There is
  no documented native Metal backend or supported Renoir/macOS combination.
- [Analytical interpolation](https://github.com/GPUOpen-LibrariesAndSDKs/FidelityFX-SDK/blob/main/Kits/FidelityFX/docs/techniques/frame-interpolation.md)
  describes one intermediate image between two real images. The API's frame
  count field alone does not establish 3× or 4× support on this hardware.
- [The Vulkan swapchain integration](https://github.com/GPUOpen-LibrariesAndSDKs/FidelityFX-SDK/blob/main/Kits/FidelityFX/docs/techniques/frame-interpolation-swap-chain.md)
  replaces image acquisition and presentation and handles pacing. MoltenVK
  compatibility would need separate validation. ReXGlue's Vulkan `IssueSwap`
  requests a color texture and calls `RefreshGuestOutput`; it does not hand
  off the full [frame generation inputs](https://gpuopen.com/manuals/fsr_sdk/techniques/frame-interpolation-api/).
- Xenalloy's temporal path in `metal_scene_upscale.cc`
  gates temporal tracking on scene metadata and enlarged presentation.
  `metal_scene_upscaler.mm` builds depth and motion textures for MetalFX.
  No matching NBA 2K11 scene profile was found locally. Correct full-frame
  depth across the two tiles, motion of players and ball, camera parameters
  and separation of the score overlay remain unverified.

First measure CPU and GPU time per pass at 720p, including tile resolves.
Revisit interpolation after improving real frame pacing. Test score changes,
fast passes and camera cuts, and count real and generated frames separately.
