#!/usr/bin/env python3
"""Prints an HTML page to PDF with headless Chrome and reports the page count.
usage: print_page.py IN.html OUT.pdf
Set CHROME_BIN to the browser binary if it is not at the default macOS location."""
import os, shutil, subprocess, sys, tempfile, time

src, pdf = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
CH = os.environ.get('CHROME_BIN', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
prof = tempfile.mkdtemp(prefix='print-profile-')
if os.path.exists(pdf):
    os.remove(pdf)
proc = subprocess.Popen([CH, '--headless=new', '--disable-gpu', '--no-sandbox', f'--user-data-dir={prof}',
                         '--no-pdf-header-footer', '--allow-file-access-from-files', '--timeout=20000',
                         f'--print-to-pdf={pdf}', f'file://{src}'],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
for _ in range(60):
    time.sleep(1)
    if proc.poll() is not None:
        break
    if os.path.exists(pdf) and os.path.getsize(pdf) > 1000:
        time.sleep(2)
        break
try:
    proc.terminate()
    proc.wait(timeout=10)
except Exception:
    pass
shutil.rmtree(prof, ignore_errors=True)
if not os.path.exists(pdf):
    sys.exit('NO PDF')
info = subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout
print(info.split('Pages:')[1].split('\n')[0].strip() if 'Pages:' in info else 'printed')
