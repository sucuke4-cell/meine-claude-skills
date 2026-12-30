#!/usr/bin/env python3
# Stand-in for the blender program in a cloud session, using the bpy module: python cloud_blender.py -b --factory-startup -P script.py -- args
# Setup: python3 -m venv ENV && ENV/bin/pip install bpy. Cycles always renders; EEVEE needs VK_ICD_FILENAMES=/opt/lavapipe/lvp_icd.json in front, otherwise it aborts (no graphics card).
import sys, runpy, os
a = sys.argv[1:]; import bpy
pre = a[:a.index('--')] if '--' in a else a
script = None; blend = None; i = 0
while i < len(pre):
    if pre[i] in ('-P', '--python'): script = pre[i+1]; i += 2; continue
    if pre[i].endswith('.blend'): blend = pre[i]
    i += 1
if '--factory-startup' in pre: bpy.ops.wm.read_factory_settings(use_empty=False)
if blend: bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend), use_scripts=False)  # files from others: scripts inside stay off
sys.argv = ['blender'] + a; sys.path.insert(0, os.path.dirname(os.path.abspath(script)))
runpy.run_path(script, run_name='__main__')
