// nba2k11 - ReXGlue Recompiled Project

#include <rex/app/title_app.h>
#include <rex/filesystem/file_system.h>
#include <rex/kernel/title_runtime.h>
#include <rex/path_settings.h>

#include "generated/default/nba2k11_init.h"
#ifdef NBA_MENU_TEST
#include <SDL3/SDL.h>
#endif
#include <rex/gpu/graphics_system.h>
#include <chrono>
#include <thread>
#include <cstdlib>
#include <cstdio>

#ifdef __APPLE__
void AddPerfOverlay(rex::ui::IUISystem&, rex::gpu::IGraphicsSystem&);
#endif

class Nba2k11App : public rex::app::TitleApp {
 public:
  Nba2k11App() : TitleApp("nba2k11", GetRecompiledModule()) {}

 protected:
#ifdef NBA_MENU_TEST
  std::jthread test;
#endif
  std::jthread stats;
#ifdef __APPLE__
  bool perf_added = false;
#endif
  void OnTitleExit(rex::kernel::TitleExitReason reason) override {
    stats = {};
#ifdef NBA_MENU_TEST
    test = {};
#endif
    TitleApp::OnTitleExit(reason);
  }
  void StartFrameLog() {
    stats = std::jthread([&gpu = GetGraphics()](std::stop_token stop) {
      using namespace std::chrono;
      const auto start = steady_clock::now();
      while (!stop.stop_requested()) {
        auto frame = gpu.GetFrameStats();
        std::fprintf(stderr, "Frame sample: %llu ms %llu frames %.2f fps %.2f ms/frame\n",
                     static_cast<unsigned long long>(duration_cast<milliseconds>(steady_clock::now() - start).count()),
                     static_cast<unsigned long long>(frame.frame_count), frame.fps, frame.frame_time_ms);
        for (int i = 0; i < 10 && !stop.stop_requested(); ++i) std::this_thread::sleep_for(100ms);
      }
    });
  }
#ifdef NBA_MENU_TEST
  void RunMenuTest() {
    if (!std::getenv("NBA_MENU_TEST")) return;
    if (!stats.joinable()) StartFrameLog();
    int count = 0;
    auto windows = SDL_GetWindows(&count);
    auto id = count == 1 ? SDL_GetWindowID(windows[0]) : 0;
    SDL_free(windows);
    if (!id) return;
    test = std::jthread([id](std::stop_token stop) {
      SDL_Event focus{};
      focus.type = SDL_EVENT_WINDOW_FOCUS_GAINED;
      focus.window.windowID = id;
      for (int i = 0; i < 12; ++i) {
        for (int tick = 0; tick < (i ? 35 : 130); ++tick) {
          if (stop.stop_requested()) return;
          SDL_Delay(100);
        }
        // These events stay inside the test process; never send macOS key events.
        SDL_PushEvent(&focus);
        SDL_Event event{};
        event.key.windowID = id;
        event.key.scancode = i % 3 == 0 ? SDL_SCANCODE_RETURN : SDL_SCANCODE_SPACE;
        std::fprintf(stderr, "Menu test: key %d\n", event.key.scancode);
        for (bool down : {true, false}) {
          event.type = down ? SDL_EVENT_KEY_DOWN : SDL_EVENT_KEY_UP;
          event.key.down = down;
          SDL_PushEvent(&event);
          SDL_Delay(450);
        }
      }
    });
  }
#endif
  rex::Result<void> OnTitleLaunch(rex::kernel::TitleRuntime& title) override {
    if (auto result = TitleApp::OnTitleLaunch(title); !result) return result;
    // The title opens cache:\*.iff before gameplay. Keep writes off the disc mount.
    rex::filesystem::MountEntry cache;
    cache.path = R"(\Device\Nba2k11Cache)";
    cache.flags = rex::filesystem::MountFlags::kWritable;
    const auto root = REX_PATHS().cache_root.Get();
    if (root.empty()) {
      cache.type = rex::filesystem::ProviderType::kMemory;
    } else {
      cache.source = root / "nba2k11";
      std::error_code ec;
      std::filesystem::create_directories(cache.source, ec);
      if (ec) {
        return rex::Err(rex::Error(rex::ErrorCategory::kIO, "Creating NBA 2K11 cache: " + ec.message()));
      }
    }
    auto& fs = title.GetFileSystem();
    if (auto result = fs.Mount(cache); !result) return result;
    if (auto result = fs.Link("cache:", cache.path); !result) return result;
    if (std::getenv("NBA_LOG_FPS")) StartFrameLog();
#ifdef __APPLE__
    if (!perf_added && std::getenv("NBA_PERF")) {
      AddPerfOverlay(GetUI(), GetGraphics());
      perf_added = true;
    }
#endif
#ifdef NBA_MENU_TEST
    RunMenuTest();
#endif
    return rex::Ok();
  }
};

REX_TITLE_APP(Nba2k11App)
