# Mirror

A Unity puzzle game for Computer Graphics Assignment 2: one keyboard controls two characters, you and your mirror twin, on either side of a glass wall in a dark cave.

![The cave level: the player in front, cyan gems to collect, red crystals and glowing spike traps to avoid, rocks along the walls and the exit portals at the far end](docs/screenshot.png)

## How to play

| Key | Action |
|---|---|
| **W / S** (or ↑ / ↓) | Forward / back (the twin does the same) |
| **A / D** (or ← / →) | Left / right (the twin goes the **opposite** way) |
| **Shift** (left or right) | Run |
| **R** | Restart the level |

Collect all **6 cyan gems** (3 per side): the exit portals turn green. Win by standing on **both exits at the same time**.
Avoid the **yellow spike traps** and the **red crystals**: touching either sends both characters back to the start.

The two halves are different and the exits are not mirror images, so you have to change the distance to your twin: walk into a rock that exists **only on your side**, and you stop while the twin keeps walking.

## How it works (short)

- **Character:** made with Nano Banana 2 → Hunyuan3D → Modddif → Mixamo (rig + animations, *In Place* off).
- **Animation:** a 2D Freeform Directional blend tree (idle, walk, run, walking and running strafes) driven by `velocityx` / `velocityz`, smoothed with `Vector2.MoveTowards`.
- **Movement:** `MirrorMover.OnAnimatorMove` gives the animation's **root motion** to the **Rigidbody** as its velocity, so walls can stop each character separately.
- **Mirror twin:** the same prefab, with the Animator's **Mirror** parameter on: every clip and its root motion play mirrored.
- **Interactions:** gems, spike traps and exits use **trigger** events; red crystals use **collision** events; a `GameManager` applies the rules.
- **Cave visuals:** meshes, textures and materials generated with the Python scripts in [`Tools/`](Tools/README.md), URP Lit materials with normal maps and emission, point lights and Bloom.

## Open the project

Unity **6000.6.3f1** (Unity 6.6), Universal Render Pipeline, Input System. Open the folder in Unity Hub, then `Assets/Scenes/SampleScene` and press Play.
