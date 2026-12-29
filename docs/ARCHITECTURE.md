# Build and runtime boundaries

`nba2k11_manifest.toml` selects `private/default.xex`. ReXGlue generates
translation units under `generated/default/`. Make analysis corrections in
manifest includes or host hooks; regeneration replaces generated edits.

`src/main.cpp` declares the host app. `src/nba2k11_hooks.cpp` belongs to
the `nba2k11_common` object library: a static archive can discard exports.
`rexglue_setup_target` connects the executable to the SDK. Vulkan via
MoltenVK is the default graphics path. `--metal` selects the separately
installed Xenalloy Xenos driver, which submits directly to Metal. Both
drivers have rendered live play on Radeon Renoir using the same CPU build.

The manifest uses `private/` as the game root. Preserve the supplied XEX
when staging data archives. The disc root contains `0A`, `1A`–`1D` and `nxeart`.
