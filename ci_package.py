import hashlib,json,pathlib,zipfile
a=pathlib.Path('app');out=pathlib.Path('dist');out.mkdir(exist_ok=True)
excluded={'Test-Dateien.json','Testbericht-Lokal.txt','Windows-Testbericht.json','Formulare-Downloadbericht.json'}
files={p.relative_to(a).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in a.rglob('*') if p.is_file() and p.name not in excluded and '__pycache__' not in p.parts}
(a/'Test-Dateien.json').write_text(json.dumps(files,indent=2))
with zipfile.ZipFile(out/'Bremen_Buroservice_PRO_V28.zip','w',zipfile.ZIP_DEFLATED,compresslevel=7) as z:
    for p in sorted(a.rglob('*')):
        if p.is_file() and '__pycache__' not in p.parts:z.write(p,p.relative_to(a))
print('Artifact contains original blank PDFs only when downloaded successfully; see reports.')
