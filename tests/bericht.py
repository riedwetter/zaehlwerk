# Copyright (C) 2027 riedwetter.com
# SPDX-License-Identifier: GPL-3.0-or-later
"""PDF-Bericht. Braucht Node.js, weil das PDF im Browser entsteht."""
import shutil, subprocess, sys
from pathlib import Path

if shutil.which('node'):
    sys.exit(subprocess.run(['node', str(Path(__file__).with_suffix('.js')), *sys.argv[1:]]).returncode)
print('ok übersprungen, Node.js ist nicht installiert')
