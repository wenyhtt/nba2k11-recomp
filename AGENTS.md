# Repository notes

- Use scoped Conventional Commits, e.g. `feat(input): add keyboard controls`, `fix(cache): handle missing entries`, `chore(build): update SDK`.

- Update `PROGRESS.md` and `ROADMAP.md` at milestones. Append a dated `docs/DEVLOG.md` entry each session with results, blockers and next action. Keep measured codegen counts separate from manual decompilation and actual gameplay.
- Record verified commands in `docs/BUILD.md`, analysis in `docs/RECOMPILATION.md`, failures and fixes in `docs/DEBUGGING.md`, and SDK changes in `patches/` plus `docs/PATCHES.md`. Never include game code or assets in docs.
- The project uses `private/default.xex` (supplied separately) and writes to `generated/default/`. Never patch generated files.

- Target is a native macOS x86_64 recompilation of the Xbox 360 NBA 2K11 build.
- Baseline: `game.iso` SHA-256 `6f44e5696e67d86f272d4253b02d7d2ea4b340bc16793d1263f4677bedc05fd7`; title `5454087A`, media `758FC84B`. The on-disc XEX is encrypted. The macOS linker alias in `CMakeLists.txt` depends on this build's entry address.
- Primary SDK: ReXGlue in `tools/rexglue-sdk`; use the `mac-amd64` CMake preset for Intel macOS.
- Treat `game.iso` and any extracted game data or generated game code as local inputs. Do not overwrite, move, commit, or distribute them; keep proprietary game-derived files out of version control.
- `itsvolkee/nba2k18-recomp` is a reference for workflow and project structure, not reusable NBA 2K11 analysis/config or a macOS build recipe. Verify any borrowed assumptions against this game's own executable and target runtime.
