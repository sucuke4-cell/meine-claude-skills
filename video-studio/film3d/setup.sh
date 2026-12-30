#!/bin/bash
# film3d: Blender as a Python module + free CC0 assets. Nothing here costs money. ~2 GB, 2-3 minutes.
# Usage: bash setup.sh   (FILM3D_WORK = work folder, default /home/user/v1work; not in git)
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"; W="${FILM3D_WORK:-/home/user/v1work}"; mkdir -p "$W"/{base,ph,out}; cd "$W"
[ -x bv/bin/python ] || { python3.13 -m venv bv; bv/bin/pip -q install bpy==5.3.1 pillow scipy; }
if ! ls base/*/human_base_meshes_bundle.blend >/dev/null 2>&1; then
  (cd base && curl -sO https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip && unzip -qo ./*.zip)   # Blender Studio, CC0
fi
# Poly Haven, CC0
bv/bin/python "$HERE/fetch_assets.py" $(for t in wood_floor_worn dark_wooden_planks wood_table white_plaster_02 weathered_plank_siding grey_roof_01 worn_asphalt leafy_grass concrete_pavement floral_jacquard wood_planks_grey; do echo t:$t:2k; done) \
  $(for t in cotton_jersey knitted_fleece poly_wool_herringbone hessian_230; do echo t:$t:1k; done) \
  $(for m in wall_clock rubber_boots hanging_picture_frame_01 hanging_picture_frame_02 hanging_picture_frame_03 potted_plant_04; do echo m:$m:1k; done)
echo "film3d ready in $W"
