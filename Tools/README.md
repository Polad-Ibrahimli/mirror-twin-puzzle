# Tools: how the cave assets were generated

Python scripts that **generate** the extra meshes and textures (nothing was downloaded).
This folder is outside `Assets`, so Unity ignores it.

Needs Python 3 with `numpy`, `scipy` and `pillow`. Run from the `Assignment#2` folder:

| Script | Makes | Command |
|---|---|---|
| `make_meshes.py` | `GemCut.obj`, `SpikeCone.obj` (old single spike) | `python Tools/make_meshes.py Assets/Models` |
| `make_spike_trap.py` | `SpikeTrapGlow.obj`, `SpikeTrapIron.obj`, `SpikeTrapSteel.obj` (one material each) used by SpikeTile: `grate` = glowing grate (in use), `bed` = spike bed | `python Tools/make_spike_trap.py Assets/Models grate` |
| `make_cave_meshes.py` | `RedCrystalCluster.obj`, `ExitPortal.obj`, `ExitArch.obj`, `Boulder.obj` | `python Tools/make_cave_meshes.py Assets/Models` |
| `make_textures.py` | `CaveRock_Albedo/Normal.png`, `CaveFloor_Albedo/Normal.png` | `python Tools/make_textures.py Assets/Textures` |
| `make_boulder_texture.py` | `BoulderRock_Albedo.png` | `python Tools/make_boulder_texture.py Assets/Textures` |
| `make_materials.py` | first versions of `CaveRock`, `CaveRockLong`, `CaveRockShort`, `CaveFloor`, `ArchVoid` | `python Tools/make_materials.py Assets` |

**Note:** the materials were tuned after `make_materials.py` ran: warm tint on the rock, cool tint on the floor, and new materials `BoulderMoss` and `SpikeMetal`. Running it again would undo those tints, so don't run it unless you want to start over. The other scripts are safe to re-run: they always give the same result, because their random numbers use a fixed seed.

After generating, Unity imports the files automatically. The meshes were then put on the prefabs by hand (Mesh Filter → Mesh) and the materials dragged onto objects.
