import json,sys,urllib.request
URL='http://127.0.0.1:27182/mcp'
def call(payload,session=None):
 h={'Content-Type':'application/json','Accept':'application/json, text/event-stream'}
 if session:h['MCP-Session-Id']=session
 req=urllib.request.Request(URL,json.dumps(payload).encode(),h)
 with urllib.request.urlopen(req,timeout=180) as r:
  raw=r.read().decode(); sid=r.headers.get('MCP-Session-Id',session)
 if not raw:return {},sid
 if raw.startswith('event:') or raw.startswith('data:'):
  raw='\n'.join(x[6:] for x in raw.splitlines() if x.startswith('data: '))
 return json.loads(raw),sid
init,sid=call({'jsonrpc':'2.0','id':1,'method':'initialize','params':{'protocolVersion':'2024-11-05','capabilities':{},'clientInfo':{'name':'codex-tsa','version':'1.0'}}})
call({'jsonrpc':'2.0','method':'notifications/initialized'},sid)
arg=json.load(open(sys.argv[1]))
res,_=call({'jsonrpc':'2.0','id':2,'method':'tools/call','params':arg},sid)
if len(sys.argv)>2:json.dump(res,open(sys.argv[2],'w'),indent=2)
else:print(json.dumps(res,indent=2))
