import sys,glob,os
from PIL import Image
F=sorted(glob.glob(os.path.abspath(sys.argv[1]+'/*.png')),key=os.path.getmtime); n=int(sys.argv[2]); W=int(sys.argv[3]) if len(sys.argv)>3 else 900
I=[Image.open(f).convert('RGB') for f in F]; h=int(W*I[0].height/I[0].width); S=Image.new('RGB',(W*n,h*-(-len(I)//n)))
for k,i in enumerate(I): S.paste(i.resize((W,h),Image.LANCZOS),(k%n*W,k//n*h))
S.save(sys.argv[1]+'/../folha.jpg',quality=88); print([os.path.basename(f) for f in F])
