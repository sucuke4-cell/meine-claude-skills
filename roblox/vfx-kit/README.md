# VfxKit – reusable Roblox VFX architecture

Our own kit (2026-12-21). Client-side effects with one Heartbeat loop, timeline cues, clean-up, quality levels and
server-validated replication.

| Path | What |
|---|---|
| `src/VfxKit/init.luau` | `register`, `play(name, ctx) -> handle`, `setQuality`, `stopAll` |
| `src/VfxKit/Runner.luau` | jobs, cues (`at`), per-frame updaters (`every`), `onCleanup`, graceful `stop` |
| `src/VfxKit/Build.luau` | safe part/attachment/emitter/beam/trail/card/light builders, `ns`/`cs` sequence helpers |
| `src/VfxKit/Motion.luau` | easing, bezier, `animate`, `grow`, `orbit`, `spin` |
| `src/VfxKit/Screen.luau` | camera shake, colour pulse (always undone) |
| `src/VfxKit/Quality.luau` | 0..3 level, `count()`, `allows()` |
| `src/VfxKit/Textures.luau` | texture ids (paste after upload; "" = placeholder) |
| `src/VfxKitNet.luau` | server `fire` (allow-list, rate limit, range) / client `listen` |
| `src/Effects/` | effect definitions (demos) |
| `textures/` + `tools/make_textures.py` | our own white/greyscale VFX textures |
| `tools/ForgeAudit.luau` | read-only scan of a Studio place for VFX Forge leftovers |
| `tools/check.sh` | type-check (luau-lsp + Roblox types) and compile everything |

Rules: client only; one loop; every effect is a Model destroyed at its end; bursts use `Emit()`; textures stay white
and are tinted in code; never invent asset ids.
