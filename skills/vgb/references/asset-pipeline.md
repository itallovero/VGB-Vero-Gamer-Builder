# Art production and reference-driven 3D

Original VERO workflow informed by Godogen asset-gen and IMG2ThreeJS architecture. Goal: eliminate premature low-detail final art, not impose photorealism where stylization is intended. Use for game assets, reference models and rendered 3D objects. Do not promise exact reconstruction of invisible geometry from a single photograph. Respect image rights, model licenses, consent for identifiable people/voices and user budget.

## Select method per asset

| Asset | Preferred route | Verify |
|---|---|---|
| Mechanical part, car, architecture | Dimensioned reference and Blender/procedural mesh; separate articulation | Silhouette, scale, wheel/door pivots, tolerances, collision and engine import |
| Organic prop/character | Local or authorized image-to-mesh, then topology, materials and rig repair; Blender where exact | Multi-angle likeness, topology/deformation, skin weights, motion, performance |
| Web configurable model | Code-defined Three.js factory when appropriate | Actual browser render, material/color-space, named parts, sockets, interactions |
| Sprite/texture | Cohesive style sheet, alpha, atlas/mip/normal handling | Target display size, edges, seams, compression, animation frames |
| Audio | Licensed/created effects, ambience and music; local generator if feasible | Playback, loop clicks, levels, format support, sync |

Before generating or downloading assets, search the VGB library via `asset-library.md`; check candidate rights, actual files and import compatibility. Prefer licensed existing assets or original procedural work for zero budget. A local generative pipeline may require large downloads, disk and VRAM, authentication and model licenses. Never assume it runs on the user's GPU. Inventory tools and benchmark one small asset first. Godogen documents an optional separate local GPU toolchain for image/mesh/rig/motion/audio; its setup has significant disk/network requirements. Do not auto-download model weights or accept paid API calls just because a key exists. Use a sequential GPU queue by default; monitor RAM/VRAM, safe cache locations, disk and failure logs. Use official sources, reviewed pins and explicit approval for external downloads/expenses.

## Eight controlled asset passes

Before any implementation: validate the source image and intended use; identify visible/unknown features; create a spec of dimensions, materials, axes, components, hierarchy, attachment positions, articulation, collision and quality budget. Split complex objects into functional parts; define scale and camera. If images are available, select front/side/rear or orbit views and identify which are inferred. Do not claim accuracy of invisible parts.

1. **blockout**: overall mass, negative spaces, proportions, bounding boxes; no material camouflage. Compare target views. If the brief requests realism, placeholders are not accepted as final.
2. **structure**: named parts, mounting/joints, symmetry/handedness, correct attachment and thickness; prevent overlaps and disconnected floating pieces unless intentional.
3. **form**: refine silhouette and internal features, curves, chamfers, topology, normals and deformation-ready edge flow; correct scale/axes and clipping.
4. **material**: region-specific PBR, color space, roughness, metallic, normal and UV mapping; never copy an albedo into unrelated maps as evidence of realism. Inspect under neutral lighting and multiple angles.
5. **surface**: believable smaller geometry/details, texel density, seams, decals, controlled variation. Don't use a texture to disguise missing geometry.
6. **lighting**: actual engine lights/environment, exposure, shadow/contact, reflections; verify under target scene lighting and in neutral lookdev. Distinguish authored asset from scene enhancement.
7. **interaction**: pivots, sockets, colliders, joint ranges, rig/skin weights, locomotion, foot contact and animation stress poses; for props verify grasp/attachment; for vehicles verify wheel spin, steering and suspension. Test all required states in engine.
8. **optimization**: geometry and texture budgets, LODs, compression, draw calls, memory; export/reimport and confirm visual quality under motion and performance constraints. Preserve editable source separately.

Each pass has separate deterministic and visual evidence; do not let pretty renders override geometry, collision, rig or functional failure. Save current revision, spec, artifact hashes, multi-view contact sheet or targeted comparison, measured checks and a human/agent visual decision with rationale. Compare the same camera, scale, environment and asset revision. A silhouette score alone misses internal geometry; use local region comparisons and inspect details. Record unknown parts and approximation rather than claiming perfect likeness. Advance only after the preceding pass is supported. If failed, choose one: revise spec, revise implementation, request essential reference, or stop. Set a bounded correction budget and reserve final engine import time.

## Asset manifest

Record per asset: ID, type, intended role, source/reference rights, creator/tool/model/license, generation cost, units, bounds, pivot/up/forward, files and SHA-256, topology/triangles, textures and color space, rig/sockets/collider/LOD, engine import version, test evidence and known limitations. Keep private reference files local. Use glTF/GLB, FBX or native resources only according to tested engine workflow. Do not assume a Three.js factory is a GLB or that export preserves materials/rig. Verify import explicitly; separate code-only deliverable from engine mesh deliverable.

## Upstream adapters

Godogen engine-guide/asset-gen are candidates for supported engines and asset generation. IMG2ThreeJS is a candidate for reference-driven procedural Three.js; its base skill, plugin harness and optional domain plugins are separate install decisions. Private or missing domain plugins cannot be assumed available. Run upstream preflight, verify pins, review schema/commands, and keep its native stage validators authoritative when using it. No plugin should silently degrade to generic if the project needs its features. Do not install optional specialized domains unrelated to the asset.

Use `game-tools.py gate` with the asset profile to validate artifact references and ordered pass records. This is VERO's evidence tracker, not a replacement for the original project's validators, visual review, or Blender/engine verification.
