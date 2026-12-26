"""Reassemble the exact application source and open-source PDF/OCR dependencies for CI."""
import base64,hashlib,io,pathlib,shutil,subprocess,urllib.request,zipfile,json
r=pathlib.Path('.').resolve();a=r/'app';a.mkdir(exist_ok=True)
encoded=''.join(p.read_text() for p in sorted((r/'ci-source').glob('*.b64')))
raw=base64.b64decode(encoded,validate=True)
expected=(r/'ci-source'/'sha256.txt').read_text().strip()
assert hashlib.sha256(raw).hexdigest()==expected,'source archive mismatch'
with zipfile.ZipFile(io.BytesIO(raw)) as z:z.extractall(a)
n=r/'node_modules';assets=a/'assets';assets.mkdir(exist_ok=True)
pdf=n/'pdfjs-dist';shutil.copyfile(n/'pdf-lib'/'dist'/'pdf-lib.min.js',assets/'pdf-lib.bundle.js')
for x in ['pdf.mjs','pdf.worker.mjs']:
    shutil.copyfile(pdf/'build'/x,assets/x)
for x in ['cmaps','standard_fonts','wasm','iccs']:
    shutil.copytree(pdf/x,assets/x,dirs_exist_ok=True)
ocr=assets/'ocr';ocr.mkdir(exist_ok=True);lang=ocr/'lang';lang.mkdir(exist_ok=True)
for x in ['tesseract.min.js','worker.min.js','tesseract.min.js.LICENSE.txt','worker.min.js.LICENSE.txt']:
    shutil.copyfile(n/'tesseract.js'/'dist'/x,ocr/x)
shutil.copyfile(n/'tesseract.js'/'LICENSE.md',ocr/'LICENSE.md')
for x in ['tesseract-core-lstm.js','tesseract-core-lstm.wasm','LICENSE']:
    shutil.copyfile(n/'tesseract.js-core'/x,ocr/x)
shutil.copyfile(ocr/'LICENSE',lang/'LICENSE')
model_shas={'deu':'97ed7b2b60f2771c07040660ef0f6daf596dc7bf','tur':'1f0b331ef29f50ceb7c44da58e38c7ec42314d0a','bul':'1e65588d127d918ef3ba95b785b446f15827d60f'}
for lg in ['deu','tur','bul','eng']:
    url=f'https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/main/{lg}.traineddata'
    with urllib.request.urlopen(url,timeout=60) as response:data=response.read(12*1024*1024)
    if lg in model_shas:
        sha=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
        assert sha==model_shas[lg],f'{lg} model changed'
    (lang/(lg+'.traineddata')).write_bytes(data)
print('CI source and OCR/PDF dependencies rebuilt')
