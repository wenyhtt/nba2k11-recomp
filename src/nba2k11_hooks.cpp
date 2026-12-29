// nba2k11 - ReXGlue Recompiled Project

#include "generated/default/nba2k11_funcs.h"
#include <rex/filesystem/file_system.h>
#include <rex/kernel/thread_state.h>
#include <rex/kernel/title_runtime.h>
#include <rex/ppc/hook.h>
#include <string_view>
#include <cstdlib>

// Only the three numbered cache cleanup families observed in 0.0.0.4.
static bool IsCacheEntry(std::string_view path) {
  if (path.size() != 19 || !path.starts_with("cache:\\") || !path.ends_with(".iff"))
    return false;
  auto stem = path.substr(7, 8);
  if (stem.starts_with("tr") || stem.starts_with("ts")) stem.remove_prefix(2);
  else if (stem.starts_with("seq")) stem.remove_prefix(3);
  else return false;
  return stem.find_first_not_of("0123456789") == std::string_view::npos;
}

REX_EXTERN(__imp__sub_85F5AC28);
REX_HOOK_RAW(sub_85F5AC28) {
#ifdef NBA_MENU_TEST
  if (std::getenv("NBA_TEST_BASELINE")) return __imp__sub_85F5AC28(ctx, base);
#endif
  // The cleanup caller passes a stack-local ANSI path and retries a failed
  // delete 32 times. A missing leaf already satisfies the cleanup request.
  if (ctx.lr == 0x85F0162C && ctx.r3.u32 == ctx.r1.u32 + 80) {
    const char* name = reinterpret_cast<const char*>(base + ctx.r3.u32);
    if (name[19] == '\0' && IsCacheEntry({name, 19})) {
      auto stat = rex::kernel::GetCurrent().GetFileSystem().Stat({name, 19});
      if (!stat && rex::filesystem::CodeOf(stat.error()) ==
                       rex::filesystem::FileSystemError::kNotFound) {
        ctx.r3.u64 = 1;
        return;
      }
    }
  }
  __imp__sub_85F5AC28(ctx, base);
}
