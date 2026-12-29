#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export REX_MAC_RETINA=0
# Keep the 512 MiB guest buffer out of scarce private GPU memory on Renoir.
export REX_MAC_SHARED_BUFFER="${REX_MAC_SHARED_BUFFER:-1}"
size=
input=controller
low_vram=false
metal=false
while [ "$#" -gt 0 ]; do
  case "$1" in
    -h|--help)
      cat <<'EOF'
Usage: ./scripts/play.sh [launcher options] [ReXGlue flags]
  --controller       Physical gamepad (default)
  --keyboard         Map keys to a virtual gamepad
  --720p             Use a 1280x720 window
  --retina           Enable high-density output
  --fps              Print frame statistics to the terminal
  --perf             Show frame history, CPU, GPU and memory in game
  --no-crowd         Hide known arena spectator draws (experimental)
  --low-vram         Reduce Vulkan texture cache limits
  --metal            Use experimental Xenalloy instead of Vulkan
EOF
      exit 0 ;;
    --controller) input=controller ;;
    --keyboard) input=keyboard ;;
    --720p) size=1280x720 ;;
    --low|--480p)
      echo "Removed window preset: $1. Use --720p." >&2
      exit 2 ;;
    --retina) export REX_MAC_RETINA=1 ;;
    --fps) export NBA_LOG_FPS=1 ;;
    --perf) export NBA_PERF=1 ;;
    --no-crowd) export NBA_NO_CROWD=1 ;;
    --low-vram) low_vram=true ;;
    --metal) metal=true ;;
    *) break ;;
  esac
  shift
done
if [ "$metal" = true ]; then
  if [ ! -f ./out/build/mac-amd64/Release/librexgpu-xenos-xenalloy.dylib ]; then
    echo "Missing Xenalloy driver. See docs/BUILD.md for the experimental Metal build." >&2
    exit 1
  fi
  if [ "$low_vram" = true ]; then
    echo "--low-vram controls the ReXGlue texture cache and cannot be combined with --metal." >&2
    exit 2
  fi
  export REX_METAL_CACHE="${REX_METAL_CACHE:-$PWD/build/xenalloy-cache}"
  set -- --gpu.driver=xenalloy "$@"
fi
if [ "$low_vram" = true ]; then
  set -- --gpu.xenos.texture_cache_memory_limit_soft=96 \
    --gpu.xenos.texture_cache_memory_limit_hard=192 \
    --gpu.xenos.texture_cache_memory_limit_soft_lifetime=2 "$@"
fi
if [ -n "$size" ]; then
  # Windowed mode avoids the full desktop swapchain on Retina displays.
  set -- --ui.fullscreen=false --ui.resolution="$size" \
    --ui.window_width="${size%x*}" --ui.window_height="${size#*x}" \
    --gpu.resolution_scale_x=1 --gpu.resolution_scale_y=1 "$@"
fi
game=./out/build/mac-amd64/Release/nba2k11
if [ ! -x "$game" ]; then
  echo "Missing Release executable. See docs/BUILD.md." >&2
  exit 1
fi
if [ "$input" = keyboard ]; then
  set -- --hid.mnk_mode=true --hid.mnk_mouse=false --hid.mnk_passthrough=false \
  --hid.keybind_start=Return --hid.keybind_back=Tab \
  --hid.keybind_a=Space,J --hid.keybind_b=Backspace,K \
  --hid.keybind_x=U --hid.keybind_y=I \
  --hid.keybind_dpad_up=Up --hid.keybind_dpad_down=Down \
  --hid.keybind_dpad_left=Left --hid.keybind_dpad_right=Right \
  --hid.keybind_lstick_up=W --hid.keybind_lstick_down=S \
  --hid.keybind_lstick_left=A --hid.keybind_lstick_right=D \
  --hid.keybind_rstick_up=T --hid.keybind_rstick_down=G \
  --hid.keybind_rstick_left=F --hid.keybind_rstick_right=H \
  --hid.keybind_lstick_press=C --hid.keybind_rstick_press=V \
  --hid.keybind_left_trigger=Q --hid.keybind_right_trigger=E \
  --hid.keybind_left_shoulder=1 --hid.keybind_right_shoulder=3 \
  "$@"
else
  set -- --hid.mnk_mode=false "$@"
fi
exec "$game" --title.game_root=private "$@"
