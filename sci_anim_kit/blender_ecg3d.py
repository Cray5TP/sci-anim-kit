"""12-lead ECG as a glowing 3D waterfall. Runs INSIDE Blender (it imports bpy); use `sci-anim ecg3d` to drive it.

blender -b --factory-startup --python blender_ecg3d.py -- data=beats.npz out=frames/f_#### [res=640x360] [frames=96] [fps=24] [samples=16] [still=N]

data = npz with `t` (seconds), `beats` (12, len(t)) and `names`. Axes: x = time, y = voltage, z = lead index.
Camera: slow push-in on the front view (looks like a normal ECG strip), then it swings to a 3/4 view and the leads
fan out in depth; leads colour up (limb = cyan, chest = pink) and the QRS window of each lead glows.
"""
import json
import sys
import time
from pathlib import Path

import bpy
import numpy as np
from mathutils import Matrix, Vector

A = dict(x.split("=", 1) for x in sys.argv[sys.argv.index("--") + 1:] if "=" in x) if "--" in sys.argv else {}
D = np.load(A["data"])
T, B, NAMES = D["t"], D["beats"], [str(n) for n in D["names"]]
LABEL = {"AVR": "aVR", "AVL": "aVL", "AVF": "aVF"}
CHEST = {"V1", "V2", "V3", "V4", "V5", "V6"}
SX, SY, SZ = 6.0, 0.8, 0.7          # world units per second, per mV, per lead step
GREY, CYAN, PINK = (0.82, 0.84, 0.88), (0.2, 0.9, 0.8), (1.0, 0.19, 0.56)
N, FPS = int(A.get("frames", 96)), int(A.get("fps", 24))


def smooth(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * u * (u * (6 * u - 15) + 10)


def emit(name, col, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*col, 1)
    e.inputs["Strength"].default_value = strength
    o = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(e.outputs[0], o.inputs[0])
    return m, e


def curve(name, pts, mat, depth):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", depth, 3
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, (x, y, z) in zip(sp.points, pts):
        p.co = (x, y, z, 1)
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    cu.materials.append(mat)
    return ob


def look_at(p, target, up=Vector((0, 1, 0))):
    """Camera rotation with world up = +Y (to_track_quat('-Z', 'Y') flips the image for a camera looking down -Z)."""
    f = (target - p).normalized()
    r = f.cross(up).normalized()
    u = r.cross(f)
    return Matrix((r, u, -f)).transposed().to_euler()


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.world = bpy.data.worlds.new("w")
    sc.world.use_nodes = True
    sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.006, 0.006, 0.008, 1)
    keep = (T >= -0.12) & (T <= 0.55)
    t = T[keep]
    lead_mats, glow_mats = {}, {}      # glow_mats: name -> (emission node, curve object)
    base_m, _ = emit("base", (0.35, 0.35, 0.4), 0.35)
    for li, ld in enumerate(NAMES):
        y, z = B[li][keep] * SY, -li * SZ
        m, lead_mats[ld] = emit(f"m_{ld}", GREY, 1.4)
        curve(f"lead_{ld}", [(tt * SX, yy, z) for tt, yy in zip(t, y)], m, 0.011)
        curve(f"base_{ld}", [(t[0] * SX, 0, z), (t[-1] * SX, 0, z)], base_m, 0.003)
        gm, ge = emit(f"g_{ld}", (1.0, 0.9, 0.5), 0.0)
        s = (t >= -0.05) & (t <= 0.07)       # QRS window around the R peak
        glow_mats[ld] = (ge, curve(f"qrs_{ld}", [(tt * SX, yy, z) for tt, yy in zip(t[s], y[s])], gm, 0.022))
        tx = bpy.data.curves.new(f"lab_{ld}", "FONT")
        tx.body, tx.size, tx.align_x = LABEL.get(ld.upper(), ld), 0.17, "RIGHT"
        to = bpy.data.objects.new(f"lab_{ld}", tx)
        sc.collection.objects.link(to)
        to.location = (t[0] * SX - 0.1, -0.05, z)
        tx.materials.append(m)
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    sc.collection.objects.link(cam)
    sc.camera, cam.data.lens = cam, 42
    sc.frame_start, sc.frame_end, sc.render.fps = 1, N, FPS
    mid = Vector((((t[0] + t[-1]) / 2) * SX, 0.1, -(len(NAMES) - 1) * SZ / 2))
    return sc, cam, mid, lead_mats, glow_mats


def pose(i, cam, mid, lead_mats, glow_mats):
    """Camera and glow state for frame index i (a pure function of i, so any single frame can be rendered)."""
    u = i / max(1, N - 1)
    PA, P0, P1 = Vector((mid.x, 0.3, 6.4)), Vector((mid.x, 0.3, 5.6)), mid + Vector((4.8, 3.9, 11.8))
    p = PA.lerp(P0, smooth(u / 0.33)) if u < 0.33 else P0.lerp(P1, smooth((u - 0.33) / 0.42))
    cam.location = p
    cam.rotation_euler = look_at(p, mid + Vector((0, -0.45, 0)))
    k = smooth((u - 0.62) / 0.15)                                        # colours come on late in the shot
    for ld, e in lead_mats.items():
        col = CYAN if ld.upper() not in CHEST else PINK
        e.inputs["Color"].default_value = (*[g + (c - g) * k for g, c in zip(GREY, col)], 1)
        e.inputs["Strength"].default_value = 1.4 + 1.6 * k
    g = 7.0 * smooth((u - 0.78) / 0.12)
    for e, ob in glow_mats.values():
        e.inputs["Strength"].default_value = g
        ob.hide_render = g <= 0          # an emission of 0 would render as a black tube


def main():
    sc, cam, mid, lm, gm = build()
    w, h = (int(v) for v in A.get("res", "640x360").split("x"))
    sc.render.engine = "CYCLES"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.render.image_settings.file_format = "PNG"
    sc.cycles.device, sc.cycles.samples = "CPU", int(A.get("samples", 16))
    sc.cycles.use_denoising, sc.cycles.denoiser = True, "OPENIMAGEDENOISE"
    try:
        sc.view_settings.view_transform = "Standard"
    except TypeError:
        pass
    out, times = A.get("out", "frames/f_####"), []
    frames = [int(A["still"])] if "still" in A else range(N)
    for i in frames:
        pose(i, cam, mid, lm, gm)
        sc.render.filepath = out.replace("####", f"{i:04d}")
        t0 = time.perf_counter()
        bpy.ops.render.render(write_still=True)
        times.append(time.perf_counter() - t0)
    print("ECG3D_TIMES " + json.dumps(times), flush=True)


main()
