import tarfile
from pathlib import Path

from guest import check_guest


def run(image, work, output_dir):
    transfer = work / "transfer.raw"
    with transfer.open("wb") as f:
        f.truncate(32 << 20)
    fixture = (Path(__file__).parent / "fixtures" / "cube.py").read_text()
    script = f"""
cd /tmp
test -z "$(find /usr/local/share -name cube.py -print -quit)"
cat > cube.py <<'CUBE_FIXTURE'
{fixture}
CUBE_FIXTURE
blender --background --factory-startup --python-exit-code 1 --python cube.py -- /tmp
blender -b cube.blend --python-exit-code 1 --python-expr 'import bpy; assert len(bpy.data.objects["Cube"].data.vertices) == 8; bpy.ops.export_scene.gltf(filepath="/tmp/cube.glb", export_format="GLB", export_apply=True)' -o //cube- -F PNG -f 1
blender --background --factory-startup --python-exit-code 1 --python-expr 'import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath="/tmp/cube.glb"); meshes = [o for o in bpy.data.objects if o.type == "MESH"]; assert len(meshes) >= 1 and sum(len(o.data.vertices) for o in meshes) > 0'
python3 -c 'import numpy; from PIL import Image; im = Image.open("/tmp/cube-0001.png"); assert im.size == (480, 360), im.size'
tar -cf /dev/vdc cube.blend cube.glb cube-0001.png
sync"""
    check_guest(image, work, "ubuntu:noble", script, size="8G", timeout=1800,
                extra=["-drive", f"file={transfer},if=virtio,format=raw"])
    output_dir.mkdir(parents=True, exist_ok=True)
    with tarfile.open(transfer) as archive:
        checks = [
            ("cube.blend", "cube.blend", b"BLENDER"),
            ("cube.glb", "cube.glb", b"glTF"),
            ("cube-0001.png", "cube.png", b"\x89PNG\r\n\x1a\n"),
        ]
        for src, dst, magic in checks:
            data = archive.extractfile(src).read()
            if not data.startswith(magic):
                raise ValueError(f"Invalid {src}")
            (output_dir / dst).write_bytes(data)
