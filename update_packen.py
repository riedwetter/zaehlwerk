"""Packt app/ zu einer Update-Datei. Aufruf: update_packen.py <app-Ordner> <Zielordner>"""
import hashlib,json,sys,zipfile
from pathlib import Path
app,ziel=Path(sys.argv[1]),Path(sys.argv[2])
v=json.loads((app/'aenderungen.json').read_text('utf-8'))[0]['version']
D={p.name:p.read_bytes() for p in sorted(app.iterdir()) if p.is_file() and p.name!='start.py'}
aus=ziel/f'zaehlwerk-update-{v}.zip'
with zipfile.ZipFile(aus,'w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('update.json',json.dumps({'format':'nebenkosten-update','formatversion':1,'version':v,'dateien':{n:hashlib.sha256(b).hexdigest() for n,b in D.items()}},indent=1))
    for n,b in D.items():z.writestr(n,b)
print(aus)
