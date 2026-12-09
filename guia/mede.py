import json,struct,os,sys
R=os.path.abspath(sys.argv[1]); P=chr(92)*2+'?'+chr(92)
for d in sorted(os.listdir(R)):
  for f in sorted(os.listdir(R+'/'+d)):
    if not f.endswith('.glb'): continue
    b=open(P+os.path.abspath(os.path.join(R,d,f)),'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); lo=[9e9]*3;hi=[-9e9]*3;t=0
    for nd in j['nodes']:
      if 'mesh' in nd:
        tr=nd.get('translation',[0,0,0])
        for p in j['meshes'][nd['mesh']]['primitives']:
          a=j['accessors'][p['attributes']['POSITION']]; t+=j['accessors'][p['indices']]['count']//3
          for i in range(3): lo[i]=min(lo[i],a['min'][i]+tr[i]); hi[i]=max(hi[i],a['max'][i]+tr[i])
    print(d[:9],f[:-4],[round(x,2) for x in lo],[round(x,2) for x in hi],t,sum(len(m['primitives']) for m in j['meshes']),[a['name'] for a in j.get('animations',[])],[nd.get('name') for nd in j['nodes'] if 'mesh' not in nd][:1])
