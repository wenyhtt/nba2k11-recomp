"""Bounded SDL input smoke test with a separate profile."""
from pathlib import Path
import os
import subprocess
import sys
import time

os.chdir(Path(__file__).resolve().parents[1])
run = Path("build") / f"menu-{time.time_ns()}"
run.mkdir()
print(run, flush=True)
with (run / "run.log").open("wb") as log:
    game = subprocess.Popen(
        ["scripts/play.sh", "--keyboard", "--480p", *sys.argv[1:],
         f"--app.user_root={run.resolve()}/user", "--log.categories.filesystem=debug"],
        env=dict(os.environ, NBA_MENU_TEST=str(run.resolve())), stdout=log, stderr=subprocess.STDOUT)
    try:
        for n in range(int(os.getenv("NBA_TEST_SAMPLES", "5"))):
            try:
                game.wait(timeout=28 if n == 0 else 15)
                sys.exit(f"Unexpected game exit: {game.returncode}")
            except subprocess.TimeoutExpired:
                subprocess.run(["sample", str(game.pid), "1", "10", "-file",
                                str(run / f"sample{n}.txt")], check=False)
    finally:
        if game.poll() is None:
            game.terminate()
            try:
                game.wait(timeout=5)
            except subprocess.TimeoutExpired:
                game.kill()
                game.wait()
    text = (run / "run.log").read_text(errors="replace")
    print("keys", text.count("Menu test:"), "failed cache opens",
          text.count("NtCreateFile failed path='cache:"), "exit", game.returncode)
    if game.returncode != 0:
        sys.exit("Game failed to shut down cleanly")
    if "Menu test:" not in text or "cache:\\tr" not in text:
        sys.exit("Inconclusive: no input or cache transition detected")
    if not os.getenv("NBA_TEST_BASELINE") and "NtCreateFile failed path='cache:" in text:
        sys.exit("Cache failure detected")
