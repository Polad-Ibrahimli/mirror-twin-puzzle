"""Create URP Lit materials for the cave from an existing material file as a template."""
import re
import sys
import uuid
from pathlib import Path

ASSETS = Path(sys.argv[1])
MATS = ASSETS / "Materials"
TEMPLATE = (MATS / "SpikeDark.mat").read_text(encoding="utf8")
META = (MATS / "SpikeDark.mat.meta").read_text(encoding="utf8")


def tex_guid(name):
    meta = (ASSETS / "Textures" / f"{name}.png.meta").read_text(encoding="utf8")
    return re.search(r"^guid: (\w+)", meta, re.M).group(1)


def set_float(text, key, value):
    return re.sub(rf"(- {key}: )[-0-9.e]+", rf"\g<1>{value}", text)


def set_color(text, key, rgba):
    r, g, b, a = rgba
    return re.sub(rf"(- {key}: )\{{[^}}]*\}}", rf"\g<1>{{r: {r}, g: {g}, b: {b}, a: {a}}}", text)


def set_tex(text, key, guid, tiling):
    block = (rf"(- {key}:\n        m_Texture: )\{{[^}}]*\}}(\n        m_Scale: )\{{[^}}]*\}}")
    ref = f"{{fileID: 2800000, guid: {guid}, type: 3}}" if guid else "{fileID: 0}"
    return re.sub(block, rf"\g<1>{ref}\g<2>{{x: {tiling[0]}, y: {tiling[1]}}}", text)


def material(name, color, metallic, smoothness, albedo=None, normal=None, tiling=(1, 1),
             emission=None, bump=1.0):
    t = TEMPLATE.replace("m_Name: SpikeDark", f"m_Name: {name}")
    t = set_color(t, "_BaseColor", color)
    t = set_color(t, "_Color", color)
    t = set_float(t, "_Metallic", metallic)
    t = set_float(t, "_Smoothness", smoothness)
    t = set_float(t, "_BumpScale", bump)
    keywords = []
    a_guid = tex_guid(albedo) if albedo else None
    t = set_tex(t, "_BaseMap", a_guid, tiling)
    t = set_tex(t, "_MainTex", a_guid, tiling)
    if normal:
        t = set_tex(t, "_BumpMap", tex_guid(normal), tiling)
        keywords.append("_NORMALMAP")
    if emission:
        t = set_color(t, "_EmissionColor", emission)
        keywords.append("_EMISSION")
        t = t.replace("m_LightmapFlags: 4", "m_LightmapFlags: 2")
    kw = "m_ValidKeywords: []" if not keywords else "m_ValidKeywords:\n" + "".join(f"  - {k}\n" for k in keywords).rstrip("\n")
    t = t.replace("m_ValidKeywords: []", kw)
    (MATS / f"{name}.mat").write_text(t, encoding="utf8")
    meta_path = MATS / f"{name}.mat.meta"
    if not meta_path.exists():                       # keep the GUID if the file already exists
        meta_path.write_text(re.sub(r"^guid: \w+", f"guid: {uuid.uuid4().hex}", META, flags=re.M),
                             encoding="utf8")
    print("wrote", name)


rock = dict(color=(1, 1, 1, 1), metallic=0, smoothness=0.22,
            albedo="CaveRock_Albedo", normal="CaveRock_Normal", bump=1.2)
material("CaveRock", tiling=(1, 1), **rock)            # blocks, archway, exit stones
material("CaveRockLong", tiling=(10, 1), **rock)       # WallLeft / WallRight (20 m long)
material("CaveRockShort", tiling=(6, 1), **rock)       # WallFront / WallBack (12 m long)
material("CaveFloor", color=(1, 1, 1, 1), metallic=0, smoothness=0.32,
         albedo="CaveFloor_Albedo", normal="CaveFloor_Normal", tiling=(5, 9), bump=1.0)
material("ArchVoid", color=(0.01, 0.01, 0.012, 1), metallic=0, smoothness=0)
