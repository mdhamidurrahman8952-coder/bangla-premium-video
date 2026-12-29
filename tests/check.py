"""Quick checks without models or a browser: python3 tests/check.py"""
import json,re,subprocess,sys,py_compile
from pathlib import Path
import numpy as np
S=Path(__file__).resolve().parent.parent/'bangla-premium-video';bad=[]
def ok(c,m):print('ok  ' if c else 'FAIL',m);c or bad.append(m)
for f in sorted((S/'scripts').glob('*.py')):
  try:py_compile.compile(str(f),doraise=True);ok(True,f.name)
  except py_compile.PyCompileError as e:ok(False,f'{f.name}: {e}')
for f in [*sorted((S/'assets/engine').glob('*.js')),*sorted((S/'assets/examples').glob('*.js'))]:ok(subprocess.run(['node','--check',str(f)],capture_output=True).returncode==0,f.name)
ok(subprocess.run(['bash','-n',str(S/'scripts/setup.sh')]).returncode==0,'setup.sh')
d=re.search(r'^description: (.*)$',(S/'SKILL.md').read_text(encoding='utf-8'),re.M).group(1);ok(len(d)<=1024,f'skill description has {len(d)} of 1024 characters')
F=S/'assets/engine/fonts';R=json.loads((F/'fonts.json').read_text());names=re.findall(r'[\w-]+\.woff2',json.dumps(R));ok(names and all((F/n).exists() for n in names),f'{len(names)} font files')
sys.path.insert(0,str(S/'scripts'));import soundbank,sounds
for n in soundbank.S:
  x=soundbank.make(n)
  if not(np.isfinite(x).all() and .99<np.abs(x).max()<=1.0001 and len(x)<3*48000):ok(False,f'sound {n}')
ok(True,f'{len(soundbank.S)} sounds made')
for k,(c,g,ch) in sounds.K.items():
  for n,f in ch:
    if not np.isfinite(f(.4)).all():ok(False,f'sound cue {k}/{n}')
ok(all(n in soundbank.S for n in sounds.W),'scene change sounds')
for f in [S/'SKILL.md',*sorted((S/'references').glob('*.md'))]:
  for r in re.findall(r'`((?:references|assets/examples)/[\w./-]+)`',f.read_text(encoding='utf-8')):ok((S/r).exists(),f'{f.name} -> {r}')
print('\nPASSED' if not bad else f'\n{len(bad)} FAILED');sys.exit(bool(bad))
