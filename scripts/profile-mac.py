"""Run the menu smoke test while recording system-wide macOS memory counters."""
import csv
from pathlib import Path
import re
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
sys.exit(test.returncode)
