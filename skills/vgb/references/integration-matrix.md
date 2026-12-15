# Integration decisions (0.2.0)

| Capability | Primary source | Integration now | Optional native adapter / local acceptance |
|---|---|---|---|
| Engine/version-aware specialist choice | S1/S3 | 82-name index and route planner, engine-specific workflow | Resolve selected local SKILL.md; run actual engine smoke |
| Complete game refinement | S1 | Playable slice, measured passes, replay and last-good checkpoint | Original game loop can be selected if audited; no nested loops |
| Real browser playtest | S1/S3 | Input sequence, console, states, captures, target checks | Native browser harness, actual game replay |
| Asset toolchain | S3 | Per-asset method and license/cost/VRAM policy | Local/paid tools only when approved, one asset and reimport |
| Reference image to procedural 3D | S4 | Eight staged VERO asset gates, original evidence checker | Native spec/forge and renderer checks after review |
| Rigging & interaction | S3/S4 | Pivots, skin, poses, motion and engine import acceptance | Actual rig and animation stress test |
| Multiplayer ownership / state sync | S2/S1 | Authoritative contract and ordered evidence gates | Native networking and 2+ real clients |
| Network chaos, trace and fuzz | S2 | Reproducible local QA plan and mandatory evidence | Selected tool after source review; mutation regression |
| Packaging / shipping | S1 + existing Unreal Game Studio | Existing release module retained, packaged game replay | Actual artifact on clean target environment |
| MCP and plugin harness | S2/S4 | Opt-in only; no automatic config writes | Schema, scope, version, security checks and smoke test |
| Game modification | S2 | Authorized isolated test workflow only | Exclude DRM/anti-cheat bypass, unauthorized redistribution |
| Continuous checkpoints | S1/S4 | Pass record and best revision retained | Compare evidence and resume exactly; no background guarantee |

Conflict policy: one VERO supervisor, one chosen engine, one owner of each stage, one authoritative validator per native schema. VERO evidence checks add reporting and cannot override native failures. Choose most specific relevant specialist after review; avoid duplicate instructions. User budget, scope, safety and existing project take precedence. Preserve the prior general engineering routes unchanged.
