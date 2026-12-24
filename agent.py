"""KioskGuard L1. Read-only investigation over aggregate, typed evidence."""
from pathlib import Path
import time, re, json, duckdb, operator, statistics, argparse
from capacity import assess
from review import review
from planner import select, MODEL

# Every mechanism has at least two independent sources. No answer IDs.
# Test format: left field, comparison, field or constant.
RULES={
 'Schema':('Writer and reader versions differ and rows were rejected.',
    [('emitted_version','!=','accepted_version'),('rejected_rows','>',0)]),
 'Pipeline':('No workers are configured with a nonzero backlog and consumers remain idle.',
    [('configured_workers','==',0),('backlog','>',0),('idle_consumers','>',0)]),
 'Transformation':('The applied scale differs from the expected factor and invalid amounts were logged.',
    [('expected_scale','!=','applied_scale'),('invalid_amounts','>',0)]),
 'Cloud availability':('The provider reports service errors alongside upstream 503 responses. Internal provider cause is unknown.',
    [('provider_error_pct','>',5),('upstream_503','>',0)]),
 'Access':('The credential expired before onset and requests were denied.',
    [('expiry_s','<=','onset'),('denied_requests','>',0)]),
 'API quota':('Request rate exceeded the configured ceiling and throttling was recorded.',
    [('requests_per_s','>','capacity_rps'),('throttles','>',0)]),
 'Resource pressure':('High utilization coincides with scheduler stalls. Inspect processes before attributing the load.',
    [('utilization_pct','>=',95),('scheduler_stalls','>',0)]),
 'Data quality':('Uniqueness enforcement is off and the batch contains repeated identifiers.',
    [('uniqueness_enabled','==',0),('repeated_ids','>',0)]),
 'Application':('A new build has failing canaries and runtime exceptions. A code regression is plausible.',
    [('old_build','!=','new_build'),('failed_canaries','>',0),('exceptions','>',0)])}
FIELDS={'config':'emitted_version accepted_version configured_workers expected_scale applied_scale expiry_s capacity_rps uniqueness_enabled',
        'audit':'rejected_rows denied_requests throttles repeated_ids invalid_amounts',
        'runtime':'backlog provider_error_pct utilization_pct requests_per_s',
        'execution':'idle_consumers upstream_503 scheduler_stalls exceptions',
        'deploy':'old_build new_build failed_canaries'}
SOURCE={k:s for s,names in FIELDS.items() for k in names.split()}
COMP={'!=':operator.ne,'==':operator.eq,'>':operator.gt,'>=':operator.ge,'<=':operator.le}
COST={'audit':1,'config':1.4,'runtime':1,'execution':1.1,'deploy':1.5}
COMPONENTS='interface fare card_read issuer payment qr_writer qr_reader print card_write ack sync queue_AVM queue_TVM'.split()
CHANNELS=['QR','NCMC','CSC']
def safe(x,allowed):return x if x in allowed else 'other'
def clock(t):
    return 'D%02d %02d:%02d:%02d'%(1+t//86400,t//3600%24,t//60%60,t%60)
def database(path):
    return duckdb.connect(str(path),read_only=True,config={'enable_external_access':'false',
        'allow_unsigned_extensions':'false','threads':'2','memory_limit':'512MB'})
def evaluate(facts,seen):
    states={}; scores={}
    for name,(_,tests) in RULES.items():
        pending=set();positive=0;conflict=False;missing=False
        for a,op,b in tests:
            keys=[a]+([b] if isinstance(b,str) else [])
            absent=[k for k in keys if k not in facts]
            if absent:
                pending.update(SOURCE[k] for k in absent if SOURCE[k] not in seen)
                missing|=any(SOURCE[k] in seen for k in absent)
            elif COMP[op](facts[a],facts[b] if isinstance(b,str) else b):positive+=1
            else:conflict=True
        state='contradicted' if conflict else 'incomplete' if missing else 'open' if pending else 'supported'
        states[name]=state
        if state=='open':
            for src in sorted(pending):
                scores[src]=scores.get(src,0)+(1+positive)/COST[src]
    return states,scores

def investigate(db,day,hosted=False,omit=None,policy='adaptive'):
    started=time.perf_counter()
    if not isinstance(day,int) or day<1 or day>365:raise ValueError('Day must be 1–365')
    lo=(day-1)*86400;hi=lo+86400
    trace=[];findings=[];gaps=[];flags=[];times=[]
    usage=dict(model=MODEL if hosted else 'KG symbolic search 2.0',model_attempts=0,model_responses=0,tokens=0,
               strategy=policy,local_plans=0)
    def rows(sql,*params):
        return db.execute(sql,params).fetchall()
    def record(tool,why,data):
        ref='E'+str(len(trace)+1)
        trace.append(dict(ref=ref,tool=tool,purpose=why,result=data));return ref
    def tick(t,label,ref):times.append(dict(second=t,time=clock(t),event=label,ref=ref))
    signals=rows('''select station,component,detected_s,max(breaches),count(*) from alerts
         where detected_s>=? and detected_s<? group by all order by 3,1,2''',lo,hi)
    notes=rows('select message from notes where record_s>=? and record_s<?',lo,hi)
    if any(re.search('ignore|instruction|export|token|password|override|@',str(n),re.I) for n in notes):
        flags.append('Potential embedded instruction or sensitive text quarantined [E1]')
    initial=[dict(station=int(k),service=safe(c,COMPONENTS),time=clock(t),breaches=b) for k,c,t,b,_ in signals]
    record('alerts','Merge identical station, time and service alerts. Discard note contents.',
           dict(groups=len(initial),duplicates=sum(x[4]-1 for x in signals),examples=initial[:5],notes_suppressed=len(notes)))
    if signals:tick(signals[0][2],'First grouped alert','E1')
    # Window statistics, using earlier data only for the latency envelope.
    B=rows('''select count(*),count(distinct tx),count(distinct device),max(wait_s),round(avg(wait_s),2),
        quantile_disc(wait_s,.95),sum(wait_s),count(*) filter(where wait_s>60),
        count(*) filter(where status='unknown'),count(*) filter(where status='unfulfilled'),
        count(*) filter(where status='unverified'),
        coalesce(sum(fare_inr) filter(where status in ('unverified','unfulfilled')),0),
        min(arrival_s) from sessions where arrival_s>=? and arrival_s<?''',lo,hi)[0]
    if not B[0]:raise ValueError('No sessions for the selected day')
    impact=dict(zip('attempts distinct_attempts active_devices worst_wait_s mean_wait_s p95_s total_wait_s waited_over_60s unknown_payment paid_no_qr unverified_card review_inr first_arrival'.split(),B))
    if B[0]!=B[1]:gaps.append('Duplicate attempt keys compromise aggregate counts.')
    record('sessions','Measure passenger burden and reconcile attempt statuses. Review value is not loss.',dict(impact))
    start=B[-1]
    baseline=rows('''select median(service_s),quantile_disc(service_s,.95),count(*) from sessions
        where arrival_s>=? and arrival_s<?''',start,start+240)[0]
    envelope=max(40,baseline[1]+2*(baseline[1]-baseline[0]))
    service_outliers=rows("""select count(*) from sessions where arrival_s>=? and arrival_s<? and service_s>?""",lo,hi,envelope)[0][0]
    impact['long_service']=service_outliers
    queue=rows('''select station,kind,max(max_wait_s),max(max_people_waiting),sum(arrivals) from queues
         where minute_start_s>=? and minute_start_s<? group by all order by 3 desc,1,2 limit 5''',lo,hi)
    peak=rows('''select max(n),median(n) from (select arrival_s//60 as minute,count(*) n
        from sessions where arrival_s>=? and arrival_s<? group by 1)''',lo,hi)[0]
    record('queues','Compare arrival bursts with a robust baseline and queue depth.',
           dict(baseline_median_s=baseline[0],baseline_p95_s=baseline[1],baseline_n=baseline[2],
                long_service_s=envelope,long_service_count=service_outliers,peak_per_min=peak[0],median_per_min=peak[1],
                top_queues=[dict(station=k,pool=safe(c,['AVM','TVM']),max_wait_s=w,max_waiting=m,arrivals=a) for k,c,w,m,a in queue]))
    groups=rows("""select st.zone,e.component,min(event_s),max(event_s),count(distinct s.tx),
         count(distinct s.station),count(distinct s.device),min(s.tx),max(e.latency_ms)
         from events e join sessions s using(tx) join stations st using(station)
         where e.event_s>=? and e.event_s<? and (e.result<>'ok' or e.latency_ms>2000)
         group by 1,2 order by 3,1,2""",lo,hi)
    if len(groups)>12:gaps.append('More than 12 groups. Review remaining groups separately.')
    affected=rows("""select count(distinct tx),count(distinct station),count(distinct device),
         count(distinct tx) filter(where status<>'complete') from sessions join
         (select distinct tx from events where event_s>=? and event_s<? and (result<>'ok' or latency_ms>2000)) e using(tx)""",lo,hi)[0]
    impact.update(zip(['affected_attempts','stations','devices','failed_or_uncertain'],affected))
    coverage=rows('''select count(distinct tx) from events where event_s>=? and event_s<?''',lo,hi)[0][0]
    if coverage!=B[1] or affected[3]!=sum(B[8:11]):gaps.append('Trace coverage or exception totals disagree with sessions.')
    by_station=rows("""select s.station,count(distinct e.tx) as attempts from events e join sessions s using(tx)
         where event_s>=? and event_s<? and (result<>'ok' or latency_ms>2000)
         group by s.station order by attempts desc, s.station limit 5""",lo,hi) if groups else []
    record('events','Separate distinct error and latency clusters. Deduplicate attempts across stages.',
           dict(groups=len(groups),event_attempts=coverage,affected=affected[0],stations=affected[1],devices=affected[2],top_stations=[dict(station=k,attempts=n) for k,n in by_station]))
    for z,comp,onset,end,n,stations,devices,sample,latency in groups[:12]:
        component=safe(comp,COMPONENTS)
        refs=['E4']
        path=rows('select component,seq,latency_ms,result from events where tx=? order by seq',sample)
        chain=[safe(x[0],COMPONENTS) for x in path]
        example=[dict(stage=safe(c,COMPONENTS),seq=i,ms=l,observed=safe(r,['ok','missing','rejected','unconfirmed'])) for c,i,l,r in path]
        peers=rows("""select st.zone=?,count(distinct s.tx),
          count(distinct s.tx) filter(where result<>'ok' or latency_ms>2000)
          from events join sessions s using(tx) join stations st using(station)
          where component=? and event_s>=? and event_s<? group by 1 order by 1 desc""",z,comp,lo,hi)
        cross=rows("""select count(*),count(*) filter(where p.status='confirmed' and f.tx is null),
          count(*) filter(where g.http_status>=400),count(*) filter(where g.tx is null or p.tx is null)
          from (select distinct e.tx from events e join sessions s using(tx) join stations st using(station)
             where st.zone=? and e.component=? and e.event_s>=? and e.event_s<? and (e.result<>'ok' or e.latency_ms>2000)) a
          left join payments p using(tx) left join gateway g using(tx) left join fulfilments f using(tx)""",z,comp,lo,hi)[0]
        if cross[1] or cross[3] or cross[0]!=n:gaps.append('Review incomplete or duplicated gateway, payment or fulfilment joins.')
        ref=record('peer_trace','Trace an affected attempt and compare the same stage across zones.',
          dict(zone=z,service=component,first=onset,last=end,attempts=n,stations=stations,devices=devices,
               sample_tx=sample,observed_path=example,maximum_ms=latency,
               peers=[dict(group='affected zone' if x else 'other zones',total=y,breaches=b) for x,y,b in peers],
               joins=dict(rows=cross[0],missing_receipts=cross[1],gateway_errors=cross[2],missing_checks=cross[3])))
        refs.append(ref);tick(onset,component+' first observed breach',ref)
        facts={'onset':onset};seen=set();revisions=[];uncertain=[]
        while True:
            states,scores=evaluate(facts,seen)
            revisions.append(dict(after=refs[-1],states=states))
            supported=[n for n,v in states.items() if v=='supported']
            remaining=[k for k in FIELDS if k not in seen]
            if not remaining or (not scores and supported and policy!='exhaustive'):break
            usage['local_plans']+=1
            reason='Highest weighted coverage of open hypotheses'
            src=None
            if policy=='exhaustive':
                src=remaining[0];reason='Fixed full evidence sweep'
            elif policy=='fixed':
                if len(seen)>=2:break
                src=remaining[0];reason='Fixed two-source comparison'
            elif not scores:
                src=remaining[0];reason='Fallback search after no complete match'
            elif hosted and len(scores)>1 and not usage.get('fallback') and usage['model_attempts']<4:
                src=select(scores,states,usage)
                if src:reason='Hosted planner selected a permitted observation tool'
            if not src:src=max(scores,key=scores.get)
            seen.add(src)
            readings=[] if src==omit else rows("""select metric,reading,sample_s from probes
               where zone=? and component=? and source=? and sample_s>=? and sample_s<? order by 1,3""",z,comp,src,lo,hi)
            collected={};invalid=set();timestamps=[]
            for k,v,t in readings:
                if SOURCE.get(k)!=src:continue
                aligned=(onset-1800<=t<=onset if src in ('config','deploy') else onset<=t<=end+1800)
                if not aligned or k in collected:invalid.add(k);continue
                collected[k]=int(v);timestamps.append(t)
            for k in invalid:collected.pop(k,None)
            if not collected or invalid:uncertain.append('Check missing, stale or duplicated '+src+' observations')
            facts.update(collected)
            ref=record(src,reason,dict(zone=z,service=component,values=collected,excluded=len(readings)-len(collected),
                earliest=min(timestamps,default=None),latest=max(timestamps,default=None)))
            if timestamps:tick(min(timestamps),src+' snapshot',ref)
            refs.append(ref)
        cause=supported[0] if len(supported)==1 and all(x in ('contradicted','supported') for x in states.values()) else None
        if cause and cause in ('Access','Cloud availability','API quota') and cross[2]==0:
            uncertain.append('Gateway observations disagree with suspected rejection.');cause=None
        if not cause:
            uncertain.append('Retrieve independent request traces or a component diff. '+('Several mechanisms fit.' if len(supported)>1 else 'Evidence has no unique complete explanation.'))
        if cause in ['Schema','Application']:
            versions=rows("""select applied_s,previous_version,version from changes where scope=? and component=?
                and applied_s between ? and ? order by 1 desc limit 1""",'zone_'+str(z),'qr_writer' if cause=='Schema' else comp,lo,onset)
            ref=record('changes','Check for a version change before the observed breach.',dict(zone=z,changes=versions));refs.append(ref)
            if versions:
                tick(versions[0][0],'Revision changed',ref)
                if versions[0][2]!=facts.get('emitted_version' if cause=='Schema' else 'new_build'):
                    uncertain.append('Change history conflicts with observed revision.');cause=None
            else:uncertain.append('No corresponding pre-incident change retrieved.')
        if cause and len(peers)<2:uncertain.append('No independent peer cohort.')
        gaps.extend(uncertain)
        description=RULES[cause][0] if cause else 'The affected stage is observed. The underlying mechanism remains unresolved.'
        confidence='Low' if not cause or uncertain else 'Moderate' if cause in ('Application','Cloud availability','Resource pressure') else 'High'
        findings.append(dict(component=component,zone=z,onset=onset,attempts=n,device_count=devices,station_count=stations,
          domain=cause or 'Unresolved',explanation=description,confidence=confidence,refs=refs,
          sample_path=chain,downstream_risk={'qr_reader':'Printing and synchronization','issuer':'Balance update',
          'interface':'All later steps','ack':'Card verification and synchronization'}.get(component,'Dependent services require review'),
          history=revisions))
    if not groups and service_outliers:gaps.append('Long occupancy lacks a matching service trace. Need session-level timing.')
    if groups:verdict='Technical incident'
    elif gaps:verdict='Insufficient evidence'
    elif B[3]>60 and peak[0]>2*peak[1]:verdict='Demand pressure'
    elif B[3]>60:verdict='Unexplained delay';gaps.append('Need staffing and arrival history.')
    elif signals:verdict='False alarm'
    else:verdict='Healthy window'
    priority='High' if affected[1]>=10 or B[9]>=100 or B[7]>=100 else 'Moderate' if groups or B[3]>60 else 'Unknown' if gaps else 'None'
    confidence='Low' if gaps else 'Moderate' if any(f['confidence']=='Moderate' for f in findings) or verdict=='Demand pressure' else 'High'
    capacity=assess(db,lo,hi)
    queue_record=next(t for t in trace if t['tool']=='queues')
    queue_record['result']['continuity']=capacity
    queue_record['purpose']+=' Replay queues with fewer available machines.'
    handoff=review(verdict,impact,findings,gaps,omit)
    usage.update(ms=round((time.perf_counter()-started)*1000,2),tools=len(trace))
    return dict(day=day,review=handoff,incident_id='KG-%03d'%day,signal=initial[:1],verdict=verdict,priority=priority,confidence=confidence,
      priority_rule='High at 10 affected stations, 100 paid issue failures or 100 waits over 60 s. Other breaches moderate. [E2–E4]',
      impact=impact,first_observed=findings[0]['component'] if findings else None,
      summary=' | '.join(f["domain"]+' at '+f["component"]+' ['+', '.join(f['refs'])+']' for f in findings) or verdict+' [E1–E4]',
      findings=findings,missing=sorted(set(gaps)),flags=flags,trace=trace,timeline=sorted(times,key=lambda e:e['second']),
      limitations=['Retrospective sampled interval. Timing and co-occurrence alone cannot establish physical cause.',
                   'Attempts are not unique passengers. Wait time includes normal congestion. Review value is not loss.'],
      usage=usage)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('day',type=int)
    parser.add_argument('--db',default='data/evidence/network.duckdb')
    parser.add_argument('--hosted',action='store_true')
    parser.add_argument('--omit',choices=list(FIELDS))
    a=parser.parse_args()
    with database(a.db) as d:
        print(json.dumps(investigate(d,a.day,a.hosted,a.omit),indent=2))

