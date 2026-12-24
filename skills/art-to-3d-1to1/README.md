# Art to 3D, 1:1

A skill for Claude. Give Claude a picture and it builds a textured 3D model that matches it: same outline, same colours, same details. The model is made from the art itself, not "in the style of" it.

## What it can build
- Guns, blades, tools and other side-view things from **one** picture
- Vehicles, buildings, animals, characters, furniture, food and props. Claude first makes pictures of the missing sides, then builds from those
- Monkeys and monsters that walk on their hands, from one front, side and back sheet

You get a `.blend` file, a `.glb` file, the texture, and a comparison sheet with your art beside the model. The "anything" builder also makes a `.glb` cut into blocks under 20,000 triangles for Roblox Studio, and an extra low-poly copy if you ask for one.

## What you need
- Claude with skills and code execution turned on
- Your own picture, or any image generator to make one (Meta AI works and is free). The prompts are in the skill
- No Blender install and no graphics card. If you want to open the `.blend` files yourself, Blender is free

## Install
1. In Claude, open Customize, then Skills: https://claude.ai/customize/skills
2. Upload this ZIP as it is. Do not unzip it
3. Turn the skill on
4. In a new chat, attach a picture and write: "make this a 3D model 1:1"

## Good to know
- Best pictures: the whole object in frame, plain light background, even light, no shadow
- What no picture shows is filled in, for example the underside
- Both sides of a model use the same side picture, so writing is mirrored on the far side
- Wheels, doors and jaws are part of one skin. Models come without a skeleton
- Only use art you are allowed to use

## Licence
GPL-3.0-or-later, see LICENSE.txt. The scripts use Blender's Python API, and Blender asks for that licence. Models you make with the skill are yours.
