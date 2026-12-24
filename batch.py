"""Offline test harness. Only the scorer reads the separate evaluator key."""
import json, csv, time, sys, resource, statistics
from pathlib import Path
from agent import investigate,database
def evaluate_all(root,target):
    target.mkdir(exist_ok=True,parents=True)
    stats=[]
    with database(root/'evidence/network.duckdb') as d:
        days=[x[0] for x in d.execute('select day from calendar order by day').fetchall()]
        for day in days:
            for policy in (['adaptive','exhaustive'] if day%2 else ['exhaustive','adaptive']):
                t=time.perf_counter()
                r=investigate(d,day,policy=policy)
                if policy=='adaptive':
                    (target/('%02d.json'%day)).write_text(json.dumps(r,indent=2))
                stats.append(dict(day=day,policy=policy,verdict=r['verdict'],domains='|'.join(sorted(f['domain'] for f in r['findings'])),tools=r['usage']['tools'],ms=r['usage']['ms'],tokens=r['usage']['tokens'],model_calls=r['usage']['model_attempts'],peak_process_rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
            print(day,r['summary'],flush=True)
    return stats
def score(root,target,stats):
    labels={'contract':'Schema','workers':'Pipeline','access':'Access','transform':'Transformation','limit':'API quota','duplicate':'Data quality','cpu':'Resource pressure','cloud':'Cloud availability','build':'Application','missing':'Unresolved','unknown':'Unresolved'}
    truth={x['day']:x for x in json.loads((root/'evaluator_only/truth.json').read_text())}
    for s in stats:
        t=truth[s['day']]
        expected='|'.join(sorted(labels[k] for k in t['zones'].values()))
        verdict={'healthy':'False alarm','rush':'Demand pressure'}.get(t['condition'],'Technical incident')
        s.update(expected=expected,expected_verdict=verdict,match=int(s['domains']==expected and s['verdict']==verdict))
    with (target/'comparison.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(stats[0]));w.writeheader();w.writerows(stats)
    for mode in ['adaptive','exhaustive']:
        a=[s for s in stats if s['policy']==mode]
        print(mode,sum(s['match'] for s in a),'of',len(a),sum(s['tools'] for s in a),'reads',round(sum(s['ms'] for s in a),2),'ms')
if __name__=='__main__':
    folder=Path(sys.argv[1] if len(sys.argv)>1 else 'data')
    target=Path(sys.argv[2] if len(sys.argv)>2 else 'outputs')
    stats=evaluate_all(folder,target)
    score(folder,target,stats)

