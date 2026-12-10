"""Verify the frozen hashes, source/module layout and 17-move root. No Lean execution here."""
from pathlib import Path
import hashlib
import json
import re
import sys

P=Path(__file__).resolve().parents[1]
module_ok=re.compile(r'[A-Za-z_][A-Za-z_0-9]*(?:\.[A-Za-z_][A-Za-z_0-9]*)*\Z')

def must(ok,msg):
    if not ok: raise ValueError(msg)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def check():
    frozen={'Submission/SnakyStatement.lean':'49e630b3bab9a3d1006b373edd85cf196eba0f45bdb878e0126db16776ed780b',
            'lake-manifest.json':'7861ef883162a7931bbe75525a823607d90d7810b1d2e39530ec61c56f7a0ca9',
            'strategy.txt':'8be01735ef6b4afb99ca9488f898090b805612fe06526f1871f8dd8320e6cee3'}
    for path,s in frozen.items():
        must(sha(P/path)==s,'Wrong SHA-256 for '+path)
    lines=(P/'strategy.txt').read_text('ascii').splitlines()
    must(len(lines)==10803 and lines[0].split()==
         'snaky-cards-txt-v1 21 21 10801 0 0 0'.split() and int(lines[-1].split()[0])==17,
         'Certificate root mismatch')
    must((P/'lean-toolchain').read_text().strip()=='leanprover/lean4:v4.34.1','Unexpected Lean version')
    must('theorem Race.bound : BigOSpeedrun.Snaky.Bound 17 := Snaky.race_bound_17' in (P/'Submission.lean').read_text('utf-8'),
         'The target is not the expected closed 17-move theorem')
    files=[P/'Submission.lean',*(P/'Submission').rglob('*.lean')]
    sizes=[p.stat().st_size for p in files]
    must(sum(sizes)<=150000000 and max(sizes)<=20000000,'Source exceeds verifier caps')
    mods={'.'.join(p.relative_to(P).with_suffix('').parts):p for p in files}
    external=set();seen=set();active=set()
    def scan(mod):
        must(mod not in active,'Cyclic import at '+mod)
        if mod in seen:return
        must(mod in mods and module_ok.fullmatch(mod),'Invalid local module '+mod)
        active.add(mod)
        for dep in re.findall(r'(?m)^import ([A-Za-z_][A-Za-z_0-9.]*)\s*$',mods[mod].read_text('utf-8')):
            if dep=='Submission' or dep.startswith('Submission.'):scan(dep)
            else:
                must(dep.startswith('Mathlib.') or dep=='Mathlib' or dep.startswith('Std.') or dep=='Std' or dep.startswith('Lean.') or dep=='Lean', 'Unexpected external dependency '+dep)
                external.add(dep)
        seen.add(mod);active.remove(mod)
    scan('Submission')
    for p in (P/'Submission/Gen21s17').glob('*.lean'):
        must('Submission.Gen21s17.'+p.stem in seen,'Unreachable generated module '+p.name)
    print(f'Frozen statement, manifest and strategy SHA-256 matched; {len(mods)} Lean source modules, {len(seen)} reachable from Submission.')
    print(f'{sum(sizes)} bytes of staged Lean files, largest {max(sizes)}. These checks do not run the Lean kernel.')

if __name__=='__main__':check()
