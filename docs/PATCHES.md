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
The SDK keeps its upstream default when unset. The keyboard launcher sets
zero unless `--retina` is passed. No global display settings are changed.

## Vulkan guest buffer on macOS

`patches/rexglue-mac-shared-buffer.patch` lets `REX_MAC_SHARED_BUFFER=1`
prefer host-visible, coherent memory for the non-sparse guest buffer.
If no compatible coherent type exists, the device-local selection remains.
The keyboard launcher opts in by default. Other Vulkan allocations are unchanged.
