# Ubuntu 24.04 Blender (Noble)

Use this guest to create and edit `.blend` scenes, export or import glTF 2.0
(`.glb`/`.gltf`) models, inspect rendered images, and render still images
without a display. It includes Bash, Python 3, `numpy`, `PIL` (Pillow),
Blender's `blender` CLI, the Blender Python API (`bpy` inside Blender,
including `io_scene_gltf2`), and the Cycles CPU renderer.
No GPU or network is needed for this example.

**Example (inside the guest):** save Blender's default cube scene in a
writable directory. No helper script is required.

```sh
blender -b --factory-startup --python-exit-code 1 \
  --python-expr 'import bpy, os; bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath("cube.blend"))'
```

Output: `cube.blend` (editable scene).
For a different design, supply your own Blender Python script to `--python`.
Use `blender --version` to inspect the installed version.

**Known limits of this Ubuntu Blender build:**
- OpenImageDenoise is not built in: set `scene.cycles.use_denoising = False`
  before rendering with Cycles on CPU.
- Draco mesh compression (`libextern_draco.so`) is not installed: leave
  `export_draco_mesh_compression_enable=False` when calling
  `bpy.ops.export_scene.gltf`.
- A successful render does not validate dimensions, printability, or
  architectural constraints.
