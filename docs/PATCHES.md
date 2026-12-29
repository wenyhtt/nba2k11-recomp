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
