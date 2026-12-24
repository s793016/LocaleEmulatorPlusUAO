"""Allow /delayload:kernel32.dll in OUR COPY of link.exe 14.44.35230 (one byte; see MAINTAINING.md 'patched link.exe')."""
from pathlib import Path
p = Path(__file__).resolve().parents[2] / 'out/msvc/link/link.exe'; b = p.read_bytes()
old = bytes.fromhex('488bcbe8001800004c8b4708'.replace('4c8b4708', '')) + bytes.fromhex('4c8b470833c984c0740cba62100000')
new = old.replace(bytes.fromhex('84c0740c'), bytes.fromhex('32c0740c'))
if b.count(new) == 1: print('already patched')
elif b.count(old) == 1: p.write_bytes(b.replace(old, new)); print('patched')
else: raise SystemExit('pattern not found; linker version changed')
