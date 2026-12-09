"""python mcp.py code arquivo.py | look [json] | list   -> fala com o Blender aberto pelo MCP"""
import json,os,subprocess,threading,queue,sys,base64
c=json.load(open(os.path.expanduser('~/.claude.json'),encoding='utf8'))['mcpServers']['blender']
p=subprocess.Popen([c['command'],*c['args']],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,env={**os.environ,**c['env']},text=True,encoding='utf8')
q=queue.Queue(); threading.Thread(target=lambda:[q.put(l) for l in p.stdout],daemon=True).start()
def send(m): p.stdin.write(json.dumps(m)+'\n'); p.stdin.flush()
def req(i,m,a):
    send(dict(jsonrpc='2.0',id=i,method=m,params=a))
    while True:
        r=json.loads(q.get(timeout=170))
        if r.get('id')==i and 'method' not in r: return r
def call(i,n,a):
    r=req(i,'tools/call',dict(name=n,arguments=a)); r=r.get('result',r)
    for k,x in enumerate(r.get('content',[r])):
        if x.get('type')=='image': open(f'look{k}.png','wb').write(base64.b64decode(x['data'])); print('imagem',f'look{k}.png')
        else: print(x.get('text',x))
try:
    req(1,'initialize',dict(protocolVersion='2024-11-05',capabilities={},clientInfo=dict(name='cli',version='1')))
    send(dict(jsonrpc='2.0',method='notifications/initialized'))
    if sys.argv[1]=='list':
        for t in req(2,'tools/list',{})['result']['tools']:
            if t['name'] in('look','execute_blender_code','get_addon_status'): print(t['name'],t['description'][:2500],json.dumps(t['inputSchema'])[:2500],'\n')
    elif sys.argv[1]=='code': call(2,'execute_blender_code',{'code':open(sys.argv[2],encoding='utf8').read()})
    else: call(2,sys.argv[1],json.loads(sys.argv[2]) if len(sys.argv)>2 else {})
finally: p.kill()
