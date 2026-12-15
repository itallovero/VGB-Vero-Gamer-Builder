# Primary source audit — 0.2.0-candidate, 2026-12-14

The four URLs below were explicitly supplied by the user after version 0.1. Item 5 is blank. These supersede the earlier guessed scope as PRIMARY; the 15 prior sources remain supplemental. No fifth source was inferred. This is an architectural/documentation review and original integration, not an exhaustive source-code/security audit. The execution container could not resolve github.com during `git ls-remote`; source pages were accessible through web retrieval. No upstream repository was cloned or code executed, no pinned commit verified, and no third-party code is bundled. License labels below are observed repository labels, not per-file clearance for redistribution. Validate at a pinned commit in Claude Code before copying or invoking code.

## S1 — gamedev-skills/awesome-gamedev-agent-skills
- https://github.com/gamedev-skills/awesome-gamedev-agent-skills (README/catalog)
- https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/main/router/SKILL.md
- https://github.com/gamedev-skills/awesome-gamedev-agent-skills/blob/main/skills/workflows/game-loop/SKILL.md
- Observed Apache-2.0 repository label. Catalog lists 82 specialist entries across nine categories, 12 engines and a separate router. Native workflows include full-game iteration, focused features, real browser input and checkpoint/resume. The source describes its own routing benchmark, which does not measure VERO performance.
- Adopt: engine/version-aware routing, real playtest, compare/refine and replay, bounded iteration and recoverable state. Index all 82 names in gamedev-catalog.json (catalog-level observation, not individual SKILL.md review). Do not vendor/install all at once. VERO uses its own pass budgets and one supervisor. `game-production.md` and `game-tools.py route` are implemented locally. On demand, inspect each selected upstream guide and applicable references.
- Claude Code integration: clone at immutable commit in staging; inspect router, catalog, selected specialist docs/scripts/tests. Review Node/skills CLI before use; prefer project-scoped selective install. Verify upstream documented validators against pinned version. Do not import the whole global catalog by default.

## S2 — cranebeaker/coop-anything
- https://github.com/cranebeaker/coop-anything (README/tool inventory)
- https://github.com/cranebeaker/coop-anything/blob/main/AGENTS.md
- https://github.com/cranebeaker/coop-anything/blob/main/playbook/automated-qa.md
- https://github.com/cranebeaker/coop-anything/blob/main/playbook/networking.md
- Observed MIT repository label. Project focuses on co-op modifications and has reusable synchronization tooling, bot scenarios, local test sessions, network impairment, trace comparison, seeded invariants and MCP discovery. No claim that it makes every game multiplayer. Detailed tool code and many linked pages remain unreviewed.
- Adopt: multiplayer authority/ownership contract, fake-world to real-client QA, adversarial delivery and disconnect tests, mutation tests, isolation and privacy. `multiplayer-coop.md` and `game-tools.py gate` define independent evidence checks. Use engine-supported networking for new games. For authorized existing mods only, evaluate specific code and license; do not bypass DRM/anti-cheat, touch unauthorized online environments or distribute copyrighted assets. Exclude automatic publication and unconditional upstream AGENTS.md instructions.
- Claude Code integration: optional MCP after schema/permissions/source audit; inspect selected test harness and dependency manifests, start with local fixtures, then real clients. Never execute unknown game binaries or upstream scripts without review and authorization.

## S3 — htdt/godogen
- https://github.com/htdt/godogen (README)
- https://github.com/htdt/godogen/blob/master/skills/engine-guide/SKILL.md
- https://github.com/htdt/godogen/blob/master/skills/asset-gen/SKILL.md
- Observed MIT repository label. Current README lists two skills, engine-guide and asset-gen. Guides cover Godot, Bevy, Babylon.js, Three.js and HTML; local asset tooling is separate from this repo and paid services may be used. Historical versions had a more elaborate orchestration loop; do not assume historical commands remain current.
- Adopt: engine choice grounded in target and availability, real render/capture, visual and audio asset manifests, Blender for exact geometry, sequential GPU work, local-first or budget-approved asset strategy. `game-production.md` and `asset-pipeline.md` contain original rules. Do not assume API access, free unlimited generation or compatibility with 8 GB VRAM. No keys or model weights included.
- Claude Code integration: inspect actual engine docs, setup and scripts at a pin. Separately audit optional godogen_assets and its dependencies/model licenses if approved. The upstream asset-gen instructions mention substantial disk use (~130 GB), NVIDIA and authentication; revalidate requirements before any download. Benchmark one small asset first. Paid APIs off by default.

## S4 — img2threejs/img2threejs
- https://github.com/img2threejs/img2threejs (README)
- https://github.com/img2threejs/img2threejs/blob/main/docs/ARCHITECTURE.md
- Observed Apache-2.0 repository label. The source documents progressive procedural Three.js construction, structured component/material specs, geometry and visual review, checkpoint state, rig/interaction validation and separate optional domain plugins. A browser render is required for visual review; geometry and material checks complement it. Some optional plugins may be private or require services. Direct SKILL.md retrieval at a guessed path failed; exact path and full repository code remain unverified.
- Adopt: bounded staged asset workflow, component hierarchy, region materials, multi-view and visual comparison, rig/colliders/pivots, pre-render structural checks, export/import acceptance. `asset-pipeline.md` and `game-tools.py gate` implement original procedure/evidence contract. This does not embed the upstream reconstruction runtime and does not generate a mesh by itself. Use reviewed upstream implementation for code-only Three.js models when warranted; for Unreal/Godot/Roblox assets require native or tested importable mesh, not a promise that TS exports unchanged.
- Claude Code integration: inspect base skill/forge/runtime and licenses at a pin; review package install behavior and plugin harness separately. Select only relevant public plugins; private plugin availability remains unknown. Verify target browser rendering and stage-native checks before use. Do not substitute a generic domain silently.

## Required local completion

Create a table of commit, exact paths, reviewed files, dependencies, license/NOTICE, capability, risks, decisions and tests for each. Stage each selected integration and execute a minimal representative fixture. Mark missing dependencies or unavailable runtime BLOCKED; never convert docs review into a claim that source ran. Update sources.json with pins only after obtaining them. Keep all specialist schemas and upstream native checks separate from VERO evidence bookkeeping. Do not redistribute upstream code until rights and notices are confirmed. No automatic global installation, purchase, publication or network service.
