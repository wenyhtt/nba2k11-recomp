# ReXGlue patches

`patches/rexglue-appleclang.patch` targets SDK commit `62ca06c`.
Apple Clang 17 rejected `std::size(title.words)` as a template argument
because `title` is a reference parameter. Use a shared compile-time element
count derived from the original array bound. The SDK CLI then built successfully.
The checked-out SDK already contains this edit; the [build guide](BUILD.md)
applies it only on a fresh checkout.

Check whether the edit is present:

```sh
git -C tools/rexglue-sdk apply --reverse --check ../../patches/rexglue-appleclang.patch
```

The [cache cleanup fix](RECOMPILATION.md) lives in the project hooks.
A temporary SDK Vulkan swapchain readback probe was used for local visual
diagnosis only. Its source change was reversed, the GPU target rebuilt,
and the deployed library compared byte-for-byte with the original.

## macOS drawable density

`patches/rexglue-mac-retina.patch` targets the SDL3 UI driver at the same
SDK revision. When `REX_MAC_RETINA=0`, clear `SDL_WINDOW_HIGH_PIXEL_DENSITY`
before window creation so SDL uses point dimensions for the Metal drawable.
The SDK keeps its upstream default when unset. The launcher sets
zero unless `--retina` is passed. No global display settings are changed.

## Vulkan guest buffer on macOS

`patches/rexglue-mac-shared-buffer.patch` lets `REX_MAC_SHARED_BUFFER=1`
prefer host-visible, coherent memory for the non-sparse guest buffer.
If no compatible coherent type exists, the device-local selection remains.
The launcher opts in by default. Other Vulkan allocations are unchanged.

## Xenalloy x86_64 compatibility

`scripts/build-xenalloy.py` adapts a pinned third-party checkout under
`tools/Xenalloy/work/`. It leaves the upstream renderer inputs, ReXGlue
SDK and generated game code alone. It selects x86_64, updates the driver
module declaration for ReXGlue 0.16.1, sets CMake CMP0057 for the shader
cache script, and applies the following changes for the tested Radeon:

- Use a combined Depth32Float_Stencil8 attachment and X32_Stencil8 view.
- Expand 565, 5551, 556 and 4444 textures into RGBA8 on upload and adjust
  texture layout and swizzles. Other packed formats remain unverified.
- Swap red and blue in the gamma kernels instead of relying on a view
  swizzle. This is specific to this title and tested GPU.

Do not reuse these choices for other titles or upstream architectures
without testing. No upstream submission is required.

## Optional NBA 2K11 spectator filter

`patches/rexglue-mac-crowd.patch` adds an opt-in exact shader-pair filter to
ReXGlue's Vulkan Xenos command processor. The Xenalloy wrapper copies the
same helper into its working renderer and applies it to the Metal command
processor. `scripts/play.sh --no-crowd` sets `NBA_NO_CROWD=1`; filtering
requires an exact VS/PS pair match and never skips a memory-export draw.
The hashes and evidence are recorded in
[recompilation notes](RECOMPILATION.md#opt-in-spectator-filtering-2026-12-30).
This is title-specific and may not hide every spectator.
