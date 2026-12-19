from PIL import Image
g=Image.open('chars/grid.png').convert('RGB'); W,H=g.size
bg=g.getpixel((1,1))
def d(a,b): return sum(abs(i-j) for i,j in zip(a,b))
def lum(p): return sum(p)/3
# flood-fill background from the border through bg-like and shadow-like pixels
out=set(); stack=[(x,y) for x in range(W) for y in (0,H-1)]+[(x,y) for y in range(H) for x in (0,W-1)]
while stack:
    x,y=stack.pop()
    if (x,y) in out or not(0<=x<W and 0<=y<H): continue
    p=g.getpixel((x,y))
    if d(p,bg)>70 and not (y>=44 and d(p,(205,150,95))<90): continue
    out.add((x,y)); stack+= [(x+1,y),(x-1,y),(x,y+1),(x,y-1)]
def cut(x0,x1):
    im=Image.new('RGBA',(x1-x0,H),(0,0,0,0))
    for y in range(H):
        for x in range(x0,x1):
            if (x,y) not in out: im.putpixel((x-x0,y),g.getpixel((x,y))+(255,))
    return im.crop(im.getbbox())
OUT=(58,26,30)
def clear(im,f):
    for y in range(im.height):
        for x in range(im.width):
            if im.getpixel((x,y))[3] and f(x,y,im.getpixel((x,y))[:3]): im.putpixel((x,y),(0,0,0,0))
def reoutline(im):
    src=im.copy()
    for y in range(im.height):
        for x in range(im.width):
            if src.getpixel((x,y))[3]: continue
            if any(0<=x+a<im.width and 0<=y+b<im.height and src.getpixel((x+a,y+b))[3] and lum(src.getpixel((x+a,y+b))[:3])>110 for a,b in ((1,0),(-1,0),(0,1),(0,-1))):
                im.putpixel((x,y),OUT+(255,))
def is_skin(p): return p[0]>170 and 120<p[1]<200 and p[2]<150 and p[0]-p[2]>60

nana=cut(2,36); dan=cut(84,118); air=cut(44,76)
# Nana: drop the book (left of x=7 on the hand rows), keep the hand
clear(nana, lambda x,y,p: 26<=y<=36 and (x<=6 or (x<=9 and not is_skin(p) and lum(p)>60)))
clear(nana, lambda x,y,p: 26<=y<=36 and x<=6)
reoutline(nana)
# Danial: drop the lantern (right of the hand)
clear(dan, lambda x,y,p: y>=33 and y<=44 and x>=23)
reoutline(dan)
# Airil -> ustaz: white baju melayu / jubah, white kopiah, no backpack straps
WH=[(250,248,240),(232,228,216),(206,200,188)]
for y in range(air.height):
    for x in range(air.width):
        r,gg,b,a=air.getpixel((x,y))
        if not a: continue
        p=(r,gg,b)
        green = gg>r+15 and gg>=b
        grey  = abs(r-gg)<20 and abs(gg-b)<30 and 110<lum(p)<200 and y>20
        strap = y>20 and r>120 and gg<110 and b<80 and r-gg>40
        pants = 34<=y<=42 and b>r and lum(p)<90 and lum(p)>40
        if green or grey or strap or pants:
            L=lum(p); col=WH[0] if L>110 else WH[1] if L>70 else WH[2]
            if pants: col=WH[1] if x%2 else WH[2]
            air.putpixel((x,y),col+(255,))
# kopiah over the top of the hair
for y in range(0,6):
    for x in range(air.width):
        p=air.getpixel((x,y))
        if p[3] and lum(p[:3])<110:
            edge = y==0 or not air.getpixel((x,y-1))[3] or x==0 or not air.getpixel((x-1,y))[3] or x==air.width-1 or not air.getpixel((x+1,y))[3]
            air.putpixel((x,y), OUT+(255,) if edge or y==5 else (WH[0] if y<3 else WH[1])+(255,))
for n,im in (('nana',nana),('danial',dan),('airil',air)):
    im=im.crop(im.getbbox()); im.save(f'chars/{n}.png'); print(n,im.size)
S=10; sheet=Image.new('RGBA',(3*36*S,50*S),(120,170,90,255)); x=0
for n in ('nana','airil','danial'):
    im=Image.open(f'chars/{n}.png'); sheet.alpha_composite(im.resize((im.width*S,im.height*S),Image.NEAREST),(x,0)); x+=36*S
sheet.save('chars/edited.png')

# ---------- cleanup + walk sheets ----------
def prune(im):
    for _ in range(2):
        src=im.copy()
        for y in range(im.height):
            for x in range(im.width):
                if not src.getpixel((x,y))[3]: continue
                n=sum(1 for a,b in ((1,0),(-1,0),(0,1),(0,-1)) if 0<=x+a<im.width and 0<=y+b<im.height and src.getpixel((x+a,y+b))[3])
                if n<=1: im.putpixel((x,y),(0,0,0,0))
FW,FH=28,48
def pad(im):
    c=Image.new('RGBA',(FW,FH),(0,0,0,0)); c.alpha_composite(im,((FW-im.width)//2, FH-im.height)); return c
def legs_shift(im, side):
    out=im.copy(); top=FH-12  # leg rows
    mid=FW//2
    for y in range(top,FH):
        for x in range(FW):
            if (x<mid)==(side=='L'): out.putpixel((x,y),(0,0,0,0))
    for y in range(top,FH):
        for x in range(FW):
            if (x<mid)==(side=='L'):
                p=im.getpixel((x,y))
                if p[3] and y-1>=0: out.putpixel((x,y-1),p)
    return out
def neck(im): return 24
def back_view(im, hair):
    out=im.copy(); ny=neck(im)
    pts=[(x,y) for y in range(0,ny) for x in range(FW) if im.getpixel((x,y))[3] and is_skin(im.getpixel((x,y))[:3])]
    if not pts: return out
    x0=min(p[0] for p in pts); x1=max(p[0] for p in pts); y0=min(p[1] for p in pts); y1=max(p[1] for p in pts)
    for y in range(y0,y1+1):
        for x in range(x0,x1+1):
            if im.getpixel((x,y))[3]: out.putpixel((x,y),hair+(255,))
    return out
def side_view(im):
    out=im.copy(); ny=neck(im)
    feats=[(x,y,im.getpixel((x,y))) for y in range(6,ny) for x in range(FW) if im.getpixel((x,y))[3] and not is_skin(im.getpixel((x,y))[:3])
           and all(0<=x+a<FW and is_skin(im.getpixel((x+a,y))[:3]) or (0<=x+a<FW and not is_skin(im.getpixel((x+a,y))[:3]) and im.getpixel((x+a,y))[3]) for a in (-2,2))]
    # erase features (eyes / mouth pixels sitting inside skin), then redraw them shifted 2px to the right, dropping the left eye
    skin=None
    for y in range(6,ny):
        for x in range(FW):
            p=im.getpixel((x,y))
            if p[3] and is_skin(p[:3]): skin=p; break
        if skin: break
    inner=[(x,y,p) for (x,y,p) in feats if is_skin(im.getpixel((x-1,y))[:3]) or is_skin(im.getpixel((x+1,y))[:3]) if 2<=x<FW-2]
    inner=[(x,y,p) for (x,y,p) in inner if lum(p[:3])<120 or (p[0]>140 and p[1]<100)]
    for x,y,p in inner: out.putpixel((x,y),skin)
    cx=FW//2
    for x,y,p in inner:
        if x<cx-1 and lum(p[:3])<80: continue   # far eye hidden
        nx=x+2
        if nx<FW-2 and out.getpixel((nx,y))[3]: out.putpixel((nx,y),p)
    return out
def sheet(name, hair):
    im=pad(Image.open(f'chars/{name}.png'))
    views=[im, back_view(im,hair), im]
    sh=Image.new('RGBA',(FW*9,FH),(0,0,0,0))
    for v,base in enumerate(views):
        frames=[base, legs_shift(base,'L'), legs_shift(base,'R')]
        for f,fr in enumerate(frames):
            if f: fr=fr.transform(fr.size, Image.AFFINE,(1,0,0,0,1,1))
            sh.alpha_composite(fr,(FW*(v*3+f),0))
    return sh
for n,hair in (('nana',(150,36,72)),('danial',(44,34,40)),('airil',(44,34,40))):
    im=Image.open(f'chars/{n}.png').convert('RGBA')
    if n=='danial': clear(im, lambda x,y,p: 29<=y<=44 and x>=24); 
    if n=='nana': clear(im, lambda x,y,p: 24<=y<=37 and x<=1)
    prune(im); reoutline(im); prune(im); im.save(f'chars/{n}.png')
    sheet(n,hair).save(f'chars/{n}-walk.png'); pad(im).save(f'chars/{n}-still.png')
S=6; big=Image.new('RGBA',(FW*9*S,FH*3*S+20),(120,170,90,255))
for i,n in enumerate(('nana','airil','danial')):
    s=Image.open(f'chars/{n}-walk.png'); big.alpha_composite(s.resize((s.width*S,s.height*S),Image.NEAREST),(0,i*FH*S))
big.save('chars/walk_preview.png'); print('sheets ok')
