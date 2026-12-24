"""Offline validation. No secrets or network needed."""
from start import restore,DB,ROOT
from agent import database,investigate,evaluate,FIELDS
from planner import select
import json,os,hashlib
from unittest.mock import patch
def run():
    restore()
    original=hashlib.sha256(DB.read_bytes()).hexdigest()
    with database(DB) as d:
        assert d.execute("select current_setting('enable_external_access')").fetchone()[0]==False
        assert d.execute('select count(*) from sessions').fetchone()[0]==1000000
        assert d.execute('select count(*) from events').fetchone()[0]==6467540
        assert d.execute('select count(*) from sessions where start_s<arrival_s or wait_s<>start_s-arrival_s').fetchone()[0]==0
        assert d.execute("select count(*) from sessions s left join payments p using(tx) where p.tx is null or p.amount_inr<>s.fare_inr").fetchone()[0]==0
        assert 'truth' not in str(d.execute('show tables').fetchall())
        for n in [1,2,4,15,23,25,34]:
            a=investigate(d,n)
            b=json.loads((ROOT/'outputs'/('%02d.json'%n)).read_text())
            assert a['summary']==b['summary'] and a['impact']==b['impact']
            assert a['review']==b['review']
            c=a['trace'][2]['result']['continuity']
            assert c==b['trace'][2]['result']['continuity']
            assert c['attempts']==a['impact']['attempts']
            assert sum(x['wait_seconds'] for x in c['pools'])==a['impact']['total_wait_s']
            from capacity import replay
            assert replay([(0,90),(1,5)],1)['over_minute']==1
            assert replay([(0,90),(1,5)],0)['unserved']==2
            assert a['review']['applied'] is False and a['review']['decision']=='Pending engineer review'
            assert all(t['check'] for t in a['review']['findings'])
            assert 'FAKE_ONLY' not in json.dumps(a)
            if n==15:assert a['flags'] and a['impact']['paid_no_qr']==653
            for g in a['findings']:assert set(g['refs'])<={e['ref'] for e in a['trace']}
        assert investigate(d,15,omit='audit')['confidence']=='Low'
        with patch.dict(os.environ,{},clear=True):
            x=investigate(d,15,hosted=True)
            assert x['usage']['model_attempts']==0 and x['usage']['fallback']
    assert hashlib.sha256(DB.read_bytes()).hexdigest()==original
    usage=dict(model_attempts=0,model_responses=0,tokens=0)
    def fake(name):
        return lambda body:dict(usage=dict(total_tokens=21),choices=[dict(message=dict(tool_calls=[dict(function=dict(name=name,arguments='{}'))]))])
    assert select({'config':1,'audit':2},{},usage,fake('inspect_config'))=='config'
    assert select({'config':1,'audit':2},{},usage,fake('write_data')) is None
    assert usage['tokens']==42
    # Mechanism checks on novel numeric values and conflicting measurements
    f={'emitted_version':64,'accepted_version':63,'rejected_rows':2,'onset':567,'expiry_s':560,'denied_requests':1}
    h=evaluate(f,set(FIELDS))[0]
    assert h['Schema']==h['Access']=='supported'
    print('PASS: database, 7 window replays, sensitivity, evidence, redaction, hosted mocks, no-key fallback and conflict checks.')
if __name__=='__main__':run()

