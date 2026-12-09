import os,sys; from PIL import Image,ImageDraw,ImageFont,ImageFilter
D=os.path.dirname(os.path.abspath(__file__)); P=D+'/p/'; O=os.path.join(D,'..','Caca_as_Cachoeiras','imagens'); os.makedirs(O,exist_ok=True)
F=lambda s,b=1:ImageFont.truetype('C:/Windows/Fonts/'+('seguibl.ttf' if b else 'seguisb.ttf'),s); NV=(30,36,66); BG=(74,71,92)
def tag(im,cx,y,t,s,fill=NV,pad=.55):
    d=ImageDraw.Draw(im); f=F(s); w=d.textlength(t,f); h=int(s*1.5); x=cx-w/2-s*pad; d.rounded_rectangle((x,y,x+w+2*s*pad,y+h),h*.32,fill); d.text((cx,y+h*.48),t,(255,255,255),f,anchor='mm'); return h
def cell(f,w,h,r=18):
    i=Image.open(P+f).convert('RGB'); k=max(w/i.width,h/i.height); i=i.resize((round(i.width*k),round(i.height*k)),Image.LANCZOS); x=(i.width-w)//2; y=(i.height-h)//2; i=i.crop((x,y,x+w,y+h)); m=Image.new('L',(w*2,h*2),0); ImageDraw.Draw(m).rounded_rectangle((0,0,w*2-1,h*2-1),r*2,255); return i,m.resize((w,h),Image.LANCZOS)
def grade(L,cols,w,h,tit=None,lab=30,g=16,cima=False):
    rows=-(-len(L)//cols); top=int(lab*3.1) if tit else g; im=Image.new('RGB',(cols*(w+g)+g,rows*(h+g)+top),BG)
    if tit: tag(im,im.width/2,int(lab*.7),tit,int(lab*1.15))
    for k,(f,t) in enumerate(L):
        r=k//cols; n=min(cols,len(L)-r*cols); x=g+(k%cols)*(w+g)+(cols-n)*(w+g)//2; y=top+r*(h+g); i,m=cell(f,w,h); im.paste(i,(x,y),m); tag(im,x+w/2,y+int(lab*.6) if cima else y+h-int(lab*2.1),t,lab)
    return im
def salva(im,n): im.save(f'{O}/{n}.png',optimize=True); print(n,im.size)
V=[('frente','Frente'),('34','3/4 frente'),('lado','Lado esquerdo'),('costas','Costas'),('lado2','Lado direito'),('34costas','3/4 costas')]; EL=['Guia','Turista','Aventureira','Brigadista','Ambientalista']
for k,n in enumerate(EL): salva(grade([(f'{n}_{a}.png',b) for a,b in V],6,460,760,f'{n}: vistas',26,cima=True),f'0{k+2}_{n.lower()}_vistas')
i=Image.open(P+'grupo.png').convert('RGB'); salva(i,'01_elenco'); salva(Image.open(P+'Guia_pose.png').convert('RGB'),'07_guia_pose')
salva(grade([(f'{n}_pose.png',n) for n in EL],5,560,800,'Personagens jogáveis',28,cima=True),'08_personagens_poses')
EX=[('rosto_Basis.png','Sorriso'),('rosto_Feliz.png','Feliz'),('rosto_Surpresa.png','Surpresa'),('rosto_Bravo.png','Bravo'),('rosto_Piscada.png','Piscada'),('rosto_BocaFechada.png','Boca fechada')]; salva(grade(EX,3,560,560,'Expressões',28),'09_expressoes')
CA=[('Raposa_do_Campo','Raposa do Campo'),('Tatu','Tatu'),('Bem_te_vi','Bem-te-vi'),('Lagarto','Lagarto'),('Sabia','Sabiá'),('Veado_Catingueiro','Veado Catingueiro'),('Cabra','Cabra')]; AQ=[('Peixe_Nativo','Peixe Nativo'),('Tartaruga_de_Agua_Doce','Tartaruga de Água Doce')]; BE=[('Borboleta',)*2,('Abelha',)*2,('Joaninha',)*2]; DE=[('Cobra',)*2,('Escorpiao','Escorpião'),('Javali',)*2,('Carrapato',)*2]; RI=[('Fogo_Florestal','Fogo Florestal'),('Enxurrada',)*2,('Deslizamento',)*2]; IN=[('Pista',)*2,('Bau','Baú'),('Medalha',)*2,('Kit_SOS','Kit SOS')]
IT=[('Mochila',)*2,('Chapeu','Chapéu'),('Binoculo','Binóculo'),('Camera','Câmera'),('Cantil',)*2,('Mapa',)*2,('Bussola','Bússola'),('Cajado',)*2,('Lanterna',)*2,('Lampiao','Lampião'),('Tablet',)*2,('Radio','Rádio')]; CE=[('C_Cachoeira','Cachoeira'),('C_Ponte','Ponte'),('C_Mirante','Mirante'),('C_Placa','Placa'),('C_Barraca','Barraca'),('C_Arvore','Árvore'),('C_Pedra','Pedra'),('C_Cacto','Cacto')]
p=lambda L:[(a+'.png',b) for a,b in L]; G=lambda L,c,t,n:salva(grade(p(L),c,560,560,t,28),n)
G(CA+AQ,3,'Animais da Caatinga e aquáticos','10_animais'); G(BE+DE,4,'Mobs benéficos e de desafio','11_mobs'); G(RI+IN,4,'Riscos ambientais e elementos interativos','12_riscos_e_interativos'); G(IT,4,'Acessórios e itens','13_itens'); G(CE,4,'Cenários e objetos','14_cenarios')
# catalogo completo
W=3600; g=24; im=Image.new('RGB',(W,4600),BG); y=g
i,m=cell('grupo.png',W-2*g-960,1270); im.paste(i,(g,y),m); tag(im,g+i.width/2,y+20,'Personagens jogáveis',46); w=(960-2*g)//2; xs=g+i.width+g
for k,(f,t) in enumerate(EX[:4]): a,b=cell(f,w,(1270-g)//2); xx=xs+(k%2)*(w+g); yy=y+(k//2)*((1270-g)//2+g); im.paste(a,(xx,yy),b); tag(im,xx+w/2,yy+a.height-62,t,30)
y+=1270+g
def secao(S,y,h):
    n=sum(len(L) for _,L in S); gg=g+14; w=(W-2*g-(len(S)-1)*gg-(n-len(S))*8)//n; x=g
    for t,L in S:
        tag(im,x+(w*len(L)+8*(len(L)-1))/2,y,t,36)
        for f,l in p(L):
            a,b=cell(f,w,h,14); im.paste(a,(x,y+70),b); s=26
            while ImageDraw.Draw(im).textlength(l,F(s))>w-s*1.5: s-=1
            tag(im,x+w/2,y+70+h-int(s*2),l,s); x+=w+8
        x+=gg-8
    return y+70+h+g
y=secao([('Animais da Caatinga',CA)],y,500); y=secao([('Aquáticos',AQ),('Mobs benéficos',BE),('Riscos ambientais',RI)],y,440); y=secao([('Mobs de desafio',DE),('Elementos interativos',IN)],y,440); y=secao([('Acessórios',IT)],y,290); y=secao([('Cenários e objetos',CE)],y,440); salva(im.crop((0,0,W,y)),'00_catalogo_completo')
