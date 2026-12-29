"""Run the menu smoke test while recording system-wide macOS memory counters."""
import csv
from pathlib import Path
import re
from statistics import median
import subprocess
import sys
import time

start = time.monotonic()
test = subprocess.Popen([sys.executable, "-B", str(Path(__file__).with_name("menu-test.py")), *sys.argv[1:]],
                        cwd=Path(__file__).resolve().parents[1],
                        stdout=subprocess.PIPE, text=True)
run = Path(__file__).resolve().parents[1] / test.stdout.readline().strip()
print(run, flush=True)
keys = ["vramFreeBytes", "inUseVidMemoryBytes", "gartUsedBytes", "vramEvictionWaitTime",
        "GPU Activity(%)"]
with (run / "memory.csv").open("w") as out:
    writer = csv.writer(out)
    writer.writerow(["seconds", *keys, "Swapins", "Swapouts", "pressure_level"])
    while test.poll() is None:
        info = subprocess.check_output(["ioreg", "-r", "-c", "IOAccelerator", "-d", "1"],
                                       text=True)
        line = next((s for s in info.splitlines() if '"PerformanceStatistics"' in s), "")
        gpu = dict(re.findall(r'"([^"]+)"=(\d+)', line))
        vm = dict(re.findall(r"(Swapins|Swapouts):\s+(\d+)", subprocess.check_output(
            ["vm_stat"], text=True)))
        pressure = subprocess.check_output(["sysctl", "-n", "kern.memorystatus_vm_pressure_level"],
                                           text=True).strip()
        writer.writerow([round(time.monotonic() - start, 2), *(gpu.get(k) for k in keys),
                         vm.get("Swapins"), vm.get("Swapouts"), pressure])
        try:
            test.wait(timeout=1)
        except subprocess.TimeoutExpired:
            pass
print(test.stdout.read().strip())
if test.returncode == 0:
    with (run / "memory.csv").open() as source:
        window = [r for r in csv.DictReader(source) if 240 <= float(r["seconds"]) <= 300]
    frames = [(int(ms), int(count)) for ms, count in re.findall(
        r"Frame sample: (\d+) ms (\d+) frames", (run / "run.log").read_text(errors="replace"))
        if 240000 <= int(ms) <= 300000]
    if len(frames) >= 2 and frames[-1][0] - frames[0][0] >= 57000 and window:
        fps = 1000 * (frames[-1][1] - frames[0][1]) / (frames[-1][0] - frames[0][0])
        print(f"240–300 s: {fps:.2f} title FPS; system-wide medians:")
        for key in ("inUseVidMemoryBytes", "vramFreeBytes", "gartUsedBytes"):
            values = [int(r[key]) for r in window if r[key]]
            if values:
                print(f"  {key}: {median(values) / 2**20:.1f} MiB")
sys.exit(test.returncode)
