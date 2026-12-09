"""Tira o perfil de cor (ICC) e comentarios dos JPEG dentro dos GLB: o Godot 4.7 recusa a imagem com eles. Sem perda."""
import json,struct,os,sys
P=chr(92)*2+'?'+chr(92)
def limpa(d):
    o=[d[:2]]; i=2
    while d[i]==0xFF and d[i+1]!=0xDA:
        n=2+struct.unpack('>H',d[i+2:i+4])[0]
        if d[i+1] not in (0xE1,0xE2,0xED,0xFE): o.append(d[i:i+n])
        i+=n
    return b''.join(o)+d[i:]
for R in sys.argv[1:]:
    c=0
    for r,_,F in os.walk(os.path.abspath(R)):
        for f in F:
            if not f.endswith('.glb'): continue
            p=P+os.path.join(r,f); b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); B=bytearray(b[28+n:])
            for im in j.get('images',[]):
                v=j['bufferViews'][im['bufferView']]; a=v.get('byteOffset',0); d=bytes(B[a:a+v['byteLength']])
                if d[:2]==b'\xff\xd8': q=limpa(d); B[a:a+len(d)]=q+bytes(len(d)-len(q)); v['byteLength']=len(q); c+=len(q)<len(d)
            J=json.dumps(j,separators=(',',':')).encode(); J+=b' '*(-len(J)%4); open(p,'wb').write(b'glTF'+struct.pack('<II',2,28+len(J)+len(B))+struct.pack('<I',len(J))+b'JSON'+J+struct.pack('<I',len(B))+b'BIN\0'+B)
    print(R,'imagens limpas',c)
