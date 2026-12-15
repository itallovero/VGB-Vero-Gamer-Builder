# Importação por engine

Regra geral: importe com `asset-engine.py import ... --engine <e>` (copia dependências e grava créditos) e depois abra/importe na engine. As rotas abaixo vêm da documentação oficial (links em `catalog/rules/engine-compat.json`); status "por formato, não testado" até você executar o teste e registrá-lo em `catalog/compat-tests.json`. Verifique sempre: escala (glTF = metros; FBX ver `extra.unit_scale_factor`, 100 = cm→m aplicado pelo exportador), eixo up (glTF Y-up; FBX `up_axis`; DAE `Z_UP` comum), pivô, materiais/texturas, rig, clipes e colisão.

| Engine | Formato preferido | Também nativo | Exige |
|---|---|---|---|
| Unreal Engine 5 | FBX (skeletal/static), glTF/GLB (Interchange) | OBJ | DAE/STL/PLY → converter |
| Unity 6 | FBX | OBJ, DAE | glTF/GLB via pacote glTFast (`com.unity.cloud.gltfast`) |
| Godot 4 | GLB/glTF | FBX (ufbx), DAE, OBJ | STL/PLY → converter |
| Roblox Studio | FBX, glTF/GLB | OBJ | DAE/STL → converter |
| Three.js | GLB/glTF (GLTFLoader) | FBXLoader, OBJLoader+MTLLoader, ColladaLoader, STLLoader, PLYLoader | — |
| Babylon.js | GLB/glTF | OBJ, STL (`@babylonjs/loaders`) | FBX/DAE → converter |
| Bevy | GLB/glTF | — | outros → converter |
| Defold | glTF/GLB | DAE | outros → converter |
| Phaser, PixiJS, LÖVE, pygame, Ebitengine (2D) | — | — | sprites via `thumbnails` (Blender) |

## Unreal Engine 5

1. `import <ids> --project <Projeto> --engine unreal --dest VGB_Import` (fora de `Content/`; o Editor gera os `.uasset`).
2. Editor: **Content Drawer → Import** (ou arrastar) para `/Game/VGB/<pacote>`. glTF de cena: **File → Import Into Level** (Interchange). Personagem FBX: Skeletal Mesh, importar animações, criar Physics Asset; reaproveite o Skeleton entre clipes do mesmo rig.
3. Automação: `UnrealEditor-Cmd.exe <proj>.uproject -run=pythonscript -script=<script.py>` com `unreal.AssetImportTask` (precisa do plugin Python Editor Script). Ver `unreal-windows.md`.
4. Verificar: escala (UE usa cm), Nanite só em estáticos, colisão (UCX_ ou automática), LODs, materiais, retarget IK quando o esqueleto difere do Manny.

## Unity 6

1. `import <ids> --project <Projeto> --engine unity --dest Assets/VGB` (a Unity importa ao focar o Editor; não edite `.meta`).
2. FBX: Rig → Humanoid/Generic conforme o esqueleto; Animation → clipes; Materials → extrair. OBJ/DAE: estático.
3. glTF/GLB: adicionar `com.unity.cloud.gltfast` no Package Manager (manifest.json) e reimportar; ou converter para FBX com `convert`.
4. Batch: `Unity -batchmode -projectPath <p> -executeMethod <Classe.Metodo> -quit -logFile -`.
5. Verificar: Scale Factor, eixo, materiais URP/HDRP (converter shaders), Avatar válido, Read/Write se precisar de malha em runtime.

## Godot 4

1. `import <ids> --project <projeto com project.godot> --engine godot --dest assets/vgb`.
2. Godot importa ao abrir/focar; headless: `godot --headless --path <proj> --import` (4.x) e um script de validação `godot --headless --path <proj> --script res://validate.gd`.
3. GLB/glTF recomendados. FBX via ufbx (padrão nas versões recentes). OBJ não tem esqueleto/animação. Texturas externas precisam estar nos caminhos relativos copiados.
4. Cena: instanciar o `.glb` como `PackedScene`, `AnimationPlayer` para clipes, gerar colisão (Mesh → Create Collision Shape) ou usar sufixos `-col`.

## Roblox Studio

1. `import <ids> --project <pasta-de-trabalho> --engine roblox` (Studio importa de qualquer pasta).
2. **Home/Avatar → Import 3D** (3D Importer): FBX/glTF/OBJ. Confira tamanho (studs ≈ 0,28 m), pivô, textura (SurfaceAppearance para PBR), rig R15 para avatares.
3. Limites: malhas com limite de triângulos por MeshPart (consulte a doc atual) — use `--max-tris` na busca; divida modelos grandes.
4. Publicação de assets na conta é ação externa: só com autorização. Com Rojo, mantenha os scripts no repositório e os modelos como assets do Studio.

## Three.js

```js
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
const gltf = await new GLTFLoader().loadAsync('vgb-assets/kaykit/adventurers/.../Knight.glb');
scene.add(gltf.scene);
const mixer = new THREE.AnimationMixer(gltf.scene); // clipes: gltf.animations
```

Sirva por HTTP (não `file://`). Texturas glTF: `colorSpace = SRGBColorSpace` já tratado pelo loader. Fixe a versão (importmap ou npm). Descarte geometrias/materiais ao trocar de cena. Testar no navegador real: console sem erros, rede 200, captura de tela.

## Babylon.js

```js
import "@babylonjs/loaders/glTF";
const result = await BABYLON.ImportMeshAsync("vgb-assets/.../Knight.glb", scene);
```

OBJ/STL com `@babylonjs/loaders`. FBX: converter para GLB (`convert`). Verificar `result.animationGroups`, escala (glTF já em metros), colisões.

## Bevy

`asset_server.load("models/knight.glb#Scene0")` dentro de `assets/`. Animações: `#Animation0`. Só glTF.

## Defold

Copie glTF/GLB ou DAE para o projeto, crie um componente Model apontando para o arquivo e um material; animações de skin via glTF.

## Engines 2D

Use `thumbnails <ids> --size 256` para renderizar sprites/ícones a partir dos modelos (licença do modelo continua valendo; registre em `VGB-CREDITS.md`).

## Registrar um teste real

Após validar na engine, acrescente em `catalog/compat-tests.json`:

```json
{"tests": [{"engine": "godot", "version": "4.x", "asset": "<rel_path>", "format": ".glb", "result": "PASS", "date": "AAAA-MM-DD", "evidence": "o que foi observado (log/captura)"}]}
```

e rode `asset-engine.py refresh-rules` para refletir `testado-ok` naquele asset.
