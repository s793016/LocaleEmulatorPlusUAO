"""Build LocaleEmulatorPlus-Core with our own linker copy; upstream build.py stays untouched."""
import sys, subprocess
from pathlib import Path
G = Path(__file__).resolve().parents[2]; W = G / 'out/msvc'; core = G.parent / 'LocaleEmulatorPlus-Core'  # Core repo sits beside this one
if len(sys.argv) == 1:
    ps = [subprocess.Popen([sys.executable, '-X', 'utf8', __file__, a], stdout=subprocess.PIPE, stderr=subprocess.STDOUT) for a in ('x86', 'x64')]
    rc = 0
    for p in ps:
        out = p.communicate()[0].decode('utf-8', 'replace'); print(out[-3500:]); rc |= p.returncode
    sys.exit(rc)
sys.path.insert(0, str(core)); sys.dont_write_bytecode = True
import build
build.BuildConfig.linker = property(lambda self: W / 'link' / 'link.exe')
sys.exit(build.main([sys.argv[1], '--no-deploy', '--no-log', '--vs-root', (W / 'vs.txt').read_text(encoding='utf-8-sig').strip(), '--sdk-root', str(W / 'sdk')]))
