"""Conservative, local summaries of measured outcomes. No operational tools."""
STAGES = {
    'interface':'Kiosk screen', 'fare':'Fare calculation', 'card_read':'Card read',
    'issuer':'Card provider', 'payment':'Payment', 'qr_writer':'Create QR data',
    'qr_reader':'Read QR data', 'print':'Ticket printing', 'card_write':'Update card',
    'ack':'Confirm update', 'sync':'Sync records', 'queue_AVM':'Recharge queue',
    'queue_TVM':'Ticket queue'}
CHECKS = {
    'Schema': ('The two services use different data formats. Records were rejected.',
               'Compare the format sent by the writer with the format the reader accepts. Check rejected records against the last version change.'),
    'Pipeline': ('Work is piling up with no workers configured to process it.',
                 'Compare worker settings and queue depth before and after the first delay.'),
    'Transformation': ('The fare calculation used a different scale than expected. Invalid amounts were recorded.',
                       'Recalculate a sample fare using the expected scale and compare it with the recorded amount.'),
    'Cloud availability': ('The provider reported errors while requests returned service unavailable. The provider’s internal cause is unknown.',
                           'Compare provider status reports with the times of failed requests.'),
    'Access': ('A credential expired before the failures. Requests were denied.',
               'Check expiry times against the denied requests. Keep credential values private.'),
    'API quota': ('Requests exceeded the service limit and some were throttled.',
                  'Compare requests per second with the permitted rate and check for repeated attempts.'),
    'Resource pressure': ('The system was near capacity when tasks stalled. The source of the load is uncertain.',
                          'Compare processor usage and task delays with an unaffected station.'),
    'Data quality': ('Repeated IDs appeared while duplicate checks were off.',
                     'Compare source IDs with the accepted batch and check for repeated submissions.'),
    'Application': ('A new release failed trial checks and the application reported errors. A software defect is possible.',
                    'Compare the failed trial with the last working release and review the relevant code changes.'),
    'Unresolved': ('We can locate the problem, but the records do not establish a single cause.',
                   'Request an independent transaction trace and compare it with a working transaction.')}
OTHER = {
    'Demand pressure':('Long waits coincided with a surge in arrivals','The recorded steps show no technical failure.',
                       'Compare arrivals and queues at the busiest stations before escalating to engineering.'),
    'Healthy window':('No service breach detected','No measured failure crossed the incident thresholds.',
                      'Continue monitoring for new alerts.'),
    'False alarm':('The alert has no matching service failure','No corresponding error or long queue was found in this sample.',
                   'Check the alert time and threshold against the transaction records.'),
    'Unexplained delay':('Passengers waited longer than a minute','The recorded steps do not explain the delay.',
                         'Request station staffing and arrival records for this period.'),
    'Insufficient evidence':('The records are incomplete','We cannot confirm service health.',
                             'Reconcile missing records before closing the investigation.')}
def review(verdict, impact, findings, gaps, omit):
    a = impact
    facts = []
    for key,label in [('paid_no_qr','confirmed payments without a QR ticket'),
                      ('unverified_card','card updates without confirmation'),
                      ('unknown_payment','payments with an unknown outcome'),
                      ('waited_over_60s','waits longer than a minute')]:
        if a[key]:
            facts.append(f"{a[key]:,} {label}")
    items=[]
    for f in findings:
        reason,check=CHECKS.get(f['domain'],CHECKS['Unresolved'])
        if f['domain']=='Unresolved':
            missing=[s for s in ('audit','config','runtime','deploy','execution') if any(s+' observations' in gap for gap in gaps)]
            if missing:
                check='Check the '+', '.join(missing)+' records for missing or duplicate entries. '+check
        items.append(dict(stage=STAGES.get(f['component'],'Unknown stage'),zone=f['zone'],
                          reason=reason,check=check,refs=f['refs'],confidence=f['confidence']))
    if items:
        title=' · '.join(facts[:2]) or f"{a['affected_attempts']:,} attempts had errors or delays"
        refs=['E2','E4']
    else:
        title,reason,check=OTHER[verdict]
        refs=['E1','E2','E3','E4']
        items.append(dict(stage='Service review',zone=None,reason=reason,check=check,refs=refs))
    return dict(headline=title, observations=facts, refs=refs, findings=items, withheld=omit,
                decision='Pending engineer review', applied=False,
                boundary='The engineer decides what to do next. No change has been made.')
