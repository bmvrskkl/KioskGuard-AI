"""Read-only replay of independent queues using simulated arrivals and occupancy times."""
from collections import defaultdict,deque
import heapq

def replay(arrivals,machines):
    if machines<=0:
        return dict(machines=0,unserved=len(arrivals),over_minute=None,peak_queue=len(arrivals),wait_seconds=None)
    free=[0]*machines
    waiting=deque()
    long=peak=total=0
    for at,duration in arrivals:
        start=max(at,free[0])
        heapq.heapreplace(free,start+duration)
        while waiting and waiting[0]<=at:
            waiting.popleft()
        if start>at:waiting.append(start)
        peak=max(peak,len(waiting))
        total+=start-at
        long+=int(start-at>60)
    return dict(machines=machines,unserved=0,over_minute=long,peak_queue=peak,wait_seconds=total)

def assess(db,lo,hi):
    equipment={(s,k):n for s,k,n in db.execute("select station,kind,count(distinct device) from devices group by 1,2").fetchall()}
    pools=defaultdict(list)
    records=db.execute("""select s.station,d.kind,s.arrival_s,s.service_s,s.wait_s,s.status,s.device,s.fare_inr
        from sessions s join devices d on d.station=s.station and d.device=s.device
        where s.arrival_s>=? and s.arrival_s<? order by s.arrival_s,s.tx""",[lo,hi]).fetchall()
    for station,kind,*row in records:
        if kind in ('TVM','AVM'):pools[station,kind].append(row)
    results=[]
    for (station,kind),items in pools.items():
        n=equipment[station,kind]
        arrivals=[(x[0],x[1]) for x in items]
        baseline=replay(arrivals,n)
        total=sum(x[2] for x in items)
        waits=sum(x[2]>60 for x in items)
        uncertain=sum(x[3]!='complete' for x in items)
        review=sum(x[5] for x in items if x[3] in ('unfulfilled','unverified'))
        valid=baseline['wait_seconds']==total and baseline['over_minute']==waits
        scenarios=[replay(arrivals,n-k) for k in range(1,min(n,2)+1)] if valid else []
        results.append(dict(station=int(station),kind=kind,machines=n,attempts=len(items),
            devices_with_completion=len({x[4] for x in items if x[3]=='complete'}),
            exceptions=uncertain,review_inr=review,over_minute=waits,wait_seconds=total,
            peak_queue=baseline['peak_queue'] if valid else None,scenarios=scenarios))
    results.sort(key=lambda r:(-r['exceptions'],-r['over_minute'],-r['wait_seconds'],-r['attempts'],r['station'],r['kind']))
    return dict(ref='E3',assumption='One station and machine type at a time. Replay the same arrivals and service times with fewer machines, starting empty. No rerouting to other stations or retries.',
                pools=results,attempts=sum(x['attempts'] for x in results))
