#!/usr/bin/env python3
"""Is the folder button on screen?  Runs out/A314MountGUI on Copperline's A1200 (Kickstart
3.2.3, fast memory, AGA Workbench) and looks for the button's blue at the end of the Image row.
Up to 0.1.3 its image was in fast memory, where the blitter can't read it, and it was missing.

    python tools/test_folder.py [path/to/A314MountGUI]      (Windows, needs Pillow)
"""
import os, subprocess, sys, tempfile
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLTEST = r'C:\projects\tools\copperline\cltest.ps1'
gui = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'out', 'A314MountGUI'))
shot = os.path.join(tempfile.mkdtemp(), 'shot.png')
subprocess.run(['pwsh', '-NoProfile', '-File', CLTEST, '-Files', gui, '-Run', 'Run >NIL: Test:A314MountGUI',
                '--', '--screenshot-after', '48', shot], check=True)
im = Image.open(shot).convert('RGB')
blue = sum(1 for x in range(555, 590) for y in range(66, 82)
           if im.getpixel((x, y))[2] > im.getpixel((x, y))[0] + 40)
print('folder button: %d blue pixels - %s' % (blue, 'PASS' if blue > 40 else 'FAIL (%s)' % shot))
sys.exit(0 if blue > 40 else 1)
