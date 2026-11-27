"""Light copy of the rock texture for the boulders.

A material's final colour is  Base Map (texture) x Base Color.
The cave rock texture is very dark (about 20% brightness), so dark x green is still black.
This makes a light grey version (42% to 100%, cracks still darker), so the Base Color shows.

Run from the Assignment#2 folder:  python Tools/make_boulder_texture.py Assets/Textures
"""
import sys
import numpy as np
from PIL import Image

folder = sys.argv[1]
rock = np.asarray(Image.open(f"{folder}/CaveRock_Albedo.png").convert("RGB")).astype(np.float32) / 255
brightness = rock.mean(axis=2)                                   # grey value per pixel
brightness = (brightness - brightness.min()) / (brightness.max() - brightness.min())   # 0..1
light = 0.42 + 0.58 * brightness                                 # squeeze into 0.42..1
Image.fromarray((np.dstack([light] * 3) * 255).astype(np.uint8)).save(f"{folder}/BoulderRock_Albedo.png")
print("BoulderRock_Albedo.png written")
