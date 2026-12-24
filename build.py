from pathlib import Path
import gzip,json,hashlib
out=Path('outputs')
samples=[json.loads(p.read_text()) for p in sorted(out.glob('*.json'))]
Path('KioskGuard.html').write_text(Path('desk.html').read_text().replace('/*DATA*/',json.dumps(samples).replace('<',r'\u003c')),encoding='utf8')
import sys
if '--desk-only' in sys.argv: sys.exit(0)
inbox=Path('inputs');inbox.mkdir(exist_ok=True)
h=hashlib.sha256()
with open('data/evidence/network.duckdb','rb') as f:
 for i,chunk in enumerate(iter(lambda:f.read(16*1024*1024),b'')):
  h.update(chunk)
  (inbox/('block-%02d.gz'%i)).write_bytes(gzip.compress(chunk,compresslevel=3,mtime=0))
(inbox/'network.sha256').write_text(h.hexdigest())
for r in samples:
 p=out/('%02d.md'%r['day'])
 lines=['# '+r['incident_id']+' · '+r['verdict'],r['summary'],r['priority']+' priority, '+r['confidence']+' confidence',r['priority_rule'],'## Impact',' | '.join(k+' '+str(v) for k,v in r['impact'].items())]
 for g in r['findings']:
  lines.extend(['## '+g['domain']+' · '+g['component'],g['explanation']+' ['+', '.join(g['refs'])+']',' → '.join(g['sample_path']),'Downstream risk — '+g['downstream_risk']])
  for rev in g['history']:lines.append(rev['after']+' · '+', '.join(k+' '+v for k,v in rev['states'].items()))
 lines.extend(r['missing']+r['flags']+r['limitations']+['## Timeline']+[t['time']+' '+t['event']+' ['+t['ref']+']' for t in r['timeline']]+['## Evidence'])
 for e in r['trace']:lines.extend([e['ref']+' '+e['tool']+' · '+e['purpose'],'```json\n'+json.dumps(e['result'],indent=2)+'\n```'])
 p.write_text('\n\n'.join(lines),encoding='utf8')

