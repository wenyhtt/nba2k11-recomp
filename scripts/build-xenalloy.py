"""Build the pinned Xenalloy checkout for macOS x86_64. Optionally install beside Vulkan."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys

if sys.version_info < (3, 11):
    raise SystemExit("Run this script with Python 3.11 or newer.")

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--install", action="store_true", help="copy the driver into Release")
args = parser.parse_args()
root = Path(__file__).resolve().parents[1]
project = root / "tools/Xenalloy"
rex = root / "tools/rexglue-sdk"
sdk = rex / "out/install/mac-amd64"
if not (sdk / "lib/librexgpu.dylib").is_file():
    raise SystemExit("Install the mac-amd64 ReXGlue SDK first.")
if not (project / "work/XeniOS/CMakeLists.txt").is_file():
    raise SystemExit("Prepare the Xenalloy checkout with fetch.sh first.")
if any(c.isspace() for c in str(root)):
    raise SystemExit("Xenalloy's upstream build script requires paths without whitespace.")

def revision(path):
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=path, text=True).strip()

if revision(project) != "5dfa6fb365a590d85f87d81871d76148689ab1b5":
    raise SystemExit("Unexpected Xenalloy revision. See docs/BUILD.md.")
if revision(project / "work/XeniOS") != (project / "XENIOS_COMMIT").read_text().strip():
    raise SystemExit("Unexpected XeniOS revision.")

work = project / "work"
cache_script = project / "renderer/xenia/gpu/metal/shader_cache_version.cmake"
(work / cache_script.name).write_text("cmake_policy(SET CMP0057 NEW)\n" + cache_script.read_text())
# Mac-family GPUs require matching depth and stencil attachment formats.
metal = cache_script.parent
targets = (metal / "metal_render_target_cache.cc").read_text()
start = targets.index("  // No PixelFormatView", targets.index("MetalRenderTargetCache::CreateDepthTexture("))
end = targets.index("    if (stencil) {", start)
targets = targets[:start] + """  desc->setUsage(MTL::TextureUsageRenderTarget | MTL::TextureUsageShaderRead |
                 MTL::TextureUsagePixelFormatView);
  desc->setStorageMode(MTL::StorageModePrivate);
  MTL::Texture* texture = device_->newTexture(desc);
  if (texture) {
    MTL::Texture* stencil = texture->newTextureView(MTL::PixelFormatX32_Stencil8);
""" + targets[end:]
targets = targets.replace("return MTL::PixelFormatDepth32Float;",
                          "return MTL::PixelFormatDepth32Float_Stencil8;")
(work / "metal_render_target_cache.cc").write_text(targets)
pipelines = (metal / "metal_pipeline_cache.cc").read_text().replace(
    "*depth_format = MTL::PixelFormatDepth32Float;",
    "*depth_format = MTL::PixelFormatDepth32Float_Stencil8;")
(work / "metal_pipeline_cache.cc").write_text(pipelines)
# Expand unsupported packed formats in the load shader, before Metal blits.
gpu = metal.parent
overlay = work / "x64-overlay"
(overlay / "shaders").mkdir(parents=True, exist_ok=True)
(overlay / "metal").mkdir(exist_ok=True)
formats = {
    "r5g6b5_b5g6r5": ("R5G6B5ToB5G6R5", (5, 6, 5)),
    "r5g5b5a1_b5g5r5a1": ("R5G5B5A1ToB5G5R5A1", (5, 5, 5, 1)),
    "r5g5b6_b5g6r5_swizzle_rbga": ("R5G5B6ToB5G6R5WithRBGASwizzle", (5, 5, 6)),
    "r4g4b4a4_a4r4g4b4": ("RGBA4ToARGB4", (4, 4, 4, 4)),
}
cache = (gpu / "texture_cache.cc").read_text()
for name, (key, widths) in formats.items():
    cache = cache.replace("{2, 4},   // k" + key, "{4, 4},   // k" + key)
    channels = []
    for i, width in enumerate(widths):
        mask = (1 << width) - 1
        channels.append(f"(((((v >> {sum(widths[:i])}u) & {mask}u) * 255u + {mask//2}u) / {mask}u) << {8*i}u)")
    if len(widths) == 3:
        channels.append("0xff000000u")
    shader = '#include "texture_load.xesli"\nuint expandPacked(uint v) { return ' + " | ".join(channels) + '; }\n'
    shader += """
XE_TEXTURE_LOAD_ENTRY(16)
{
  XeTextureLoadInfo info = XeTextureLoadGetInfo(pass_push_consts_xe);
  uint3_xe pos = in_global_thread_id_xe << uint3_xe(4u, 0u, 0u);
  if (any(greater_than_equal_xe(pos.xy, info.size_blocks.xy))) return;
  uint dst = info.host_offset + uint(XeTextureHostLinearOffset(
      int3_xe(pos), info.host_pitch, info.size_blocks.y, 4u));
  uint src = XeTextureLoadSourceAddress(info, pos, 1u);
  for (uint i = 0u; i < 2u; ++i) {
    uint4_xe p = XeEndianSwap16(byte_buffer_align16_load16_xe(xe_texture_load_source, src), info.endian_32);
    byte_buffer_align16_store16_xe(xe_texture_load_dest, dst,
        uint4_xe(expandPacked(p.x), expandPacked(p.x >> 16), expandPacked(p.y), expandPacked(p.y >> 16)));
    byte_buffer_align16_store16_xe(xe_texture_load_dest, dst + 16u,
        uint4_xe(expandPacked(p.z), expandPacked(p.z >> 16), expandPacked(p.w), expandPacked(p.w >> 16)));
    dst += 32u;
    src += XeTextureLoadLocalXAddressXor(8u, 1u, info.is_tiled);
  }
}
entry_code_end_compute_xe
"""
    for suffix in ("", "_scaled"):
        prefix = "#define XE_TEXTURE_LOAD_RESOLUTION_SCALED\n" if suffix else ""
        (overlay / f"shaders/texture_load_{name}{suffix}.cs.slang").write_text(prefix + shader)
(overlay / "texture_cache.cc").write_text(cache)
textures = (metal / "metal_texture_cache.cc").read_text()
for fmt in ("BGR5A1Unorm", "A1BGR5Unorm", "B5G6R5Unorm", "ABGR4Unorm"):
    textures = textures.replace(f"return MTL::PixelFormat{fmt};",
                                "return MTL::PixelFormatRGBA8Unorm;", 1 if fmt == "ABGR4Unorm" else -1)
textures = textures.replace("return XE_GPU_MAKE_TEXTURE_SWIZZLE(R, B, G, G);",
                            "return xenos::XE_GPU_TEXTURE_SWIZZLE_RGBB;")
textures = textures.replace("case xenos::TextureFormat::k_4_4_4_4:\n    case xenos::TextureFormat::k_DXT3A_AS_1_1_1_1:",
                            "case xenos::TextureFormat::k_4_4_4_4:\n      return xenos::XE_GPU_TEXTURE_SWIZZLE_RGBA;\n    case xenos::TextureFormat::k_DXT3A_AS_1_1_1_1:")
(overlay / "metal/metal_texture_cache.cc").write_text(textures)
# On Renoir, apply the title's red/blue swap in the gamma kernel. Texture
# view swizzling alone left the guest picture blue on this driver.
commands = (metal / "metal_command_processor.cc").read_text()
crowd = rex / "src/gpu/xenos/vulkan/nba_crowd.h"
if not crowd.is_file():
    raise SystemExit("Apply patches/rexglue-mac-crowd.patch to the SDK first.")
shutil.copy2(crowd, overlay / "metal/nba_crowd.h")
anchor = "  bool memexport_used = memexport_used_vertex || memexport_used_pixel;"
if commands.count(anchor) != 1:
    raise SystemExit("Unexpected Xenalloy draw path; check the pinned revision.")
commands = '#include "nba_crowd.h"\n' + commands.replace(anchor, anchor + """
  if (pixel_shader && nba2k11::SkipCrowd(vertex_shader->ucode_data_hash(),
                                        pixel_shader->ucode_data_hash(), memexport_used)) {
    return true;
  }""")
commands = commands.replace("bool force_swap_rb = has_swap_dest_swap && swap_dest_swap;",
                            "bool force_swap_rb = false;")
(overlay / "metal/metal_command_processor.cc").write_text(commands)
for name in ("apply_gamma_table.xesli", "apply_gamma_pwl.xesli"):
    shader = (gpu / "shaders" / name).read_text().replace(
        "texel_fetch_2d_xe(xe_apply_gamma_source, pixel_index, 0).rgb",
        "texel_fetch_2d_xe(xe_apply_gamma_source, pixel_index, 0).bgr")
    (overlay / "shaders" / name).write_text(shader)
driver = (project / "driver/metal_driver.mm").read_text()
start = driver.index("class MetalXenosProvider final")
end = driver.index("  std::span<const rex::DriverRegistration> GetDrivers()", start)
driver = driver[:start] + """class MetalXenosProvider final : public rex::Module, public rex::IDriverModule {
 public:
  REX_MODULE_NAME("rexgpu-xenos-xenalloy")
  REX_SERVES(::rex::IDriverModule)
  REX_NEEDS(::rex::gpu::IGraphicsSystem)
""" + driver[end:]
(work / "metal_driver_x64.mm").write_text(driver)

script = (project / "build.sh").read_text()
for old, new in [
    ('"$S/src/xenia/"', '"$S/src/xenia/"\ncp "$D/work/shader_cache_version.cmake" "$D/work/metal_render_target_cache.cc" "$D/work/metal_pipeline_cache.cc" "$S/src/xenia/gpu/metal/"\nrsync -a --checksum "$D/work/x64-overlay/" "$S/src/xenia/gpu/"'),
    ("-DCMAKE_BUILD_TYPE=Release", '-DCMAKE_BUILD_TYPE=Release -DPython3_EXECUTABLE="$PYTHON"'),
    ("CMAKE_OSX_ARCHITECTURES=arm64", "CMAKE_OSX_ARCHITECTURES=x86_64"),
    ("-arch arm64", "-arch x86_64"),
    ("-std=gnu++23", "-std=gnu++23 -fexperimental-library"),
    ("-c $D/driver/metal_driver.mm", "-I$D/driver -c $D/work/metal_driver_x64.mm"),
    ('ninja -C "$B"', 'ninja -j 4 -C "$B"'),
    ("work/build-$P", "work/build-$P-x64"),
    ("work/objects-$P", "work/objects-$P-x64"),
    ("out/$P", "out/$P-x64"),
]:
    if old not in script:
        raise SystemExit(f"Unexpected build script: missing {old}")
    script = script.replace(old, new)

result = subprocess.run(["/bin/sh", "-c", script, str(project / "build.sh"), "mac"],
                        cwd=project, env=dict(os.environ, PYTHON=sys.executable,
                                              REXGLUE_SOURCE=str(rex), REXGLUE_SDK=str(sdk)))
if result.returncode:
    sys.exit(result.returncode)
library = project / "out/mac-x64/librexgpu-xenos-xenalloy.dylib"
subprocess.run(["lipo", library, "-verify_arch", "x86_64"], check=True)
if args.install:
    release = root / "out/build/mac-amd64/Release"
    if not (release / "nba2k11").is_file():
        raise SystemExit("Build the Release host before installing Xenalloy.")
    shutil.copy2(library, release)
