#include <rex/gpu/graphics_system.h>
#include <rex/ui/ui_system.h>
#include <imgui.h>
#include <CoreFoundation/CFNumber.h>
#include <IOKit/IOKitLib.h>
#include <mach/mach.h>
#include <sys/resource.h>

#include <array>
#include <chrono>
#include <cstdio>
#include <memory>
#include <string>

namespace {
using Clock = std::chrono::steady_clock;
constexpr double MiB = 1024 * 1024;

struct Hardware {
  double cpu = -1, rss = -1, activity = -1, video = -1, free_video = -1;
  double last_cpu = 0;
  Clock::time_point last{};

  void Update(Clock::time_point now) {
    rusage usage{};
    cpu = -1;
    if (getrusage(RUSAGE_SELF, &usage) == 0) {
      auto seconds = [](timeval t) { return t.tv_sec + t.tv_usec / 1e6; };
      double total = seconds(usage.ru_utime) + seconds(usage.ru_stime);
      if (last != Clock::time_point{})
        cpu = 100 * (total - last_cpu) / std::chrono::duration<double>(now - last).count();
      last_cpu = total;
      last = now;
    }
    mach_task_basic_info_data_t info{};
    mach_msg_type_number_t count = MACH_TASK_BASIC_INFO_COUNT;
    rss = task_info(mach_task_self(), MACH_TASK_BASIC_INFO,
                    reinterpret_cast<task_info_t>(&info), &count) == KERN_SUCCESS
              ? info.resident_size / MiB : -1;

    // macOS exposes these per accelerator, shared by all applications.
    activity = video = free_video = -1;
    io_iterator_t devices = 0;
    if (IOServiceGetMatchingServices(kIOMainPortDefault, IOServiceMatching("IOAccelerator"),
                                     &devices) != KERN_SUCCESS) return;
    while (auto device = IOIteratorNext(devices)) {
      auto value = IORegistryEntryCreateCFProperty(device, CFSTR("PerformanceStatistics"),
                                                   kCFAllocatorDefault, 0);
      IOObjectRelease(device);
      if (!value) continue;
      if (CFGetTypeID(value) == CFDictionaryGetTypeID()) {
        auto read = [value](CFStringRef key) {
          auto item = CFDictionaryGetValue(static_cast<CFDictionaryRef>(value), key);
          double n = -1;
          if (item && CFGetTypeID(item) == CFNumberGetTypeID())
            CFNumberGetValue(static_cast<CFNumberRef>(item), kCFNumberDoubleType, &n);
          return n;
        };
        activity = read(CFSTR("GPU Activity(%)"));
        if (activity < 0) activity = read(CFSTR("Device Utilization %"));
        video = read(CFSTR("inUseVidMemoryBytes")) / MiB;
        free_video = read(CFSTR("vramFreeBytes")) / MiB;
      }
      CFRelease(value);
      if (activity >= 0 || video >= 0) break;
    }
    IOObjectRelease(devices);
  }
};

std::string Metric(double value, const char* unit) {
  if (value < 0) return "n/a";
  char text[48];
  std::snprintf(text, sizeof(text), "%.0f%s", value, unit);
  return text;
}

struct Panel {
  Hardware hw;
  rex::gpu::FrameStats frame;
  std::array<float, 60> fps{};
  int next = 0;
  Clock::time_point refresh{}, sample{};

  void Draw(ImGuiIO& io, const std::string& driver) {
    ImGui::SetNextWindowPos({12, 12});
    ImGui::SetNextWindowBgAlpha(0.84f);
    constexpr auto flags = ImGuiWindowFlags_NoDecoration | ImGuiWindowFlags_NoInputs |
        ImGuiWindowFlags_NoNav | ImGuiWindowFlags_NoSavedSettings |
        ImGuiWindowFlags_NoFocusOnAppearing | ImGuiWindowFlags_AlwaysAutoResize;
    if (ImGui::Begin("##nba_perf", nullptr, flags)) {
      ImGui::TextColored({0.4f, 0.9f, 1, 1}, "%s   |   UI %.0f x %.0f", driver.c_str(),
                         io.DisplaySize.x, io.DisplaySize.y);
      ImGui::Text("%.0f FPS", frame.fps);
      ImGui::SameLine();
      if (frame.frame_time_ms > 0) ImGui::Text("  %.2f ms", frame.frame_time_ms);
      else ImGui::TextUnformatted("  -- ms");
      ImGui::SameLine();
      ImGui::Text("  #%llu",
                  static_cast<unsigned long long>(frame.frame_count));
      ImGui::PlotLines("##fps", fps.data(), int(fps.size()), next, "Title FPS", 0, 60,
                       {ImGui::GetFontSize() * 16, ImGui::GetFontSize() * 2.4f});
      ImGui::Text("CPU %s    RSS %s", Metric(hw.cpu, "%").c_str(), Metric(hw.rss, " MiB").c_str());
      ImGui::Separator();
      ImGui::Text("System GPU   %s", Metric(hw.activity, "%").c_str());
      ImGui::Text("VRAM %s used", Metric(hw.video, " MiB").c_str());
      ImGui::Text("     %s free", Metric(hw.free_video, " MiB").c_str());
    }
    ImGui::End();
  }
};

class PerfOverlay final : public rex::ui::DialogBase {
 public:
  explicit PerfOverlay(rex::gpu::IGraphicsSystem& gpu) : gpu_(gpu), driver_(gpu.GetDriverName()) {}

  bool Draw(ImGuiIO& io) override {
    using namespace std::chrono_literals;
    const auto now = Clock::now();
    if (now >= panel_.sample) {
      panel_.frame = gpu_.GetFrameStats();
      panel_.fps[panel_.next] = float(panel_.frame.fps);
      panel_.next = (panel_.next + 1) % panel_.fps.size();
      panel_.sample = now + 250ms;
    }
    if (now >= panel_.refresh) {
      panel_.hw.Update(now);
      panel_.refresh = now + 1s;
    }
    panel_.Draw(io, driver_);
    return true;
  }

 private:
  rex::gpu::IGraphicsSystem& gpu_;
  std::string driver_;
  Panel panel_;
};
}  // namespace

void AddPerfOverlay(rex::ui::IUISystem& ui, rex::gpu::IGraphicsSystem& gpu) {
  ui.AddDialog(std::make_unique<PerfOverlay>(gpu));
}
