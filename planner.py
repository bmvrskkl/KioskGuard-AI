"""Optional hosted tool selection. Receives local vocabulary only."""
import os, json, urllib.request
PROMPT = ("Select one allowed evidence source to test the remaining diagnostic hypotheses. "
          "Prefer a source used by several open hypotheses. You cannot diagnose or run code.")
MODEL="gpt-4.1-mini-2025-04-14"
def select(scores,states,usage,transport=None):
    names=list(scores)
    if transport is None and not os.getenv("OPENAI_API_KEY"):
        usage['fallback']='No API key configured'
        return
    body={'model':MODEL,'store':False,'temperature':0,'max_completion_tokens':90,
      'messages':[{'role':'system','content':PROMPT},
       {'role':'user','content':json.dumps({'hypotheses':states,'relative_utility':scores})}],
      'tools':[{'type':'function','function':{'name':'inspect_'+s,'description':'Read typed '+s+' measurements',
        'strict':True,'parameters':{'type':'object','properties':{},'required':[],'additionalProperties':False}}} for s in names],
      'parallel_tool_calls':False,'tool_choice':'required'}
    usage['model_attempts']+=1
    try:
        if transport is not None:payload=transport(body)
        else:
            req=urllib.request.Request('https://api.openai.com/v1/chat/completions',data=json.dumps(body).encode(),
                 headers={'Content-Type':'application/json','Authorization':'Bearer '+os.environ['OPENAI_API_KEY']})
            with urllib.request.urlopen(req,timeout=10) as res:payload=json.load(res)
        usage['model_responses']+=1
        usage['tokens']+=int(payload['usage']['total_tokens'])
        fn=payload['choices'][0]['message']['tool_calls'][0]['function']
        if json.loads(fn['arguments'])=={}:
            for s in names:
                if fn['name']=='inspect_'+s:return s
        usage['fallback']='Disallowed selection ignored'
    except Exception:
        usage['fallback']='Hosted planner unavailable or invalid response. Tokens for failed calls may be unknown.'

