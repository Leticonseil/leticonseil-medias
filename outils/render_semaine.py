import math, os, subprocess
from PIL import Image, ImageDraw, ImageFont
G="/usr/share/fonts/truetype/google-fonts/ofl/crimsontext/"; L="/usr/share/fonts/truetype/liberation/"
NAVY=(15,30,61); GOLD=(201,164,76); WHITE=(255,255,255); QUIET=(174,182,200)
def F(path,s): return ImageFont.truetype(path,s)
def wrap(d,text,font,maxw):
    words=text.split(" "); lines=[]; cur=""
    for w in words:
        t=(cur+" "+w).strip()
        if d.textlength(t,font=font,features=["-liga","-dlig"])<=maxw: cur=t
        else: lines.append(cur); cur=w
    lines.append(cur); return lines
def compass(d,cx,cy,r):
    d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=GOLD,width=3); r2=r*0.86
    d.ellipse([cx-r2,cy-r2,cx+r2,cy+r2],outline=GOLD,width=2)
    n,w=r*0.72,r*0.12
    d.polygon([(cx,cy-n),(cx+w,cy),(cx-w,cy)],fill=GOLD); d.polygon([(cx,cy+n),(cx+w,cy),(cx-w,cy)],outline=GOLD,fill=NAVY)
def render(slide,W,H,idx=None,total=None):
    im=Image.new("RGB",(W,H),NAVY); d=ImageDraw.Draw(im); m=int(W*0.09)
    d.rectangle([40,40,W-40,H-40],outline=GOLD,width=2)
    compass(d,W//2,int(H*0.11),int(W*0.05*(1.4 if H/W>1.6 else 1)))
    sc=W/1080*(1.22 if H/W>1.6 else 1.0)
    st={"kicker":(F(L+"LiberationSans-Bold.ttf",int(34*sc)),GOLD,1.3),"title":(F(G+"CrimsonText-SemiBold.ttf",int(84*sc)),WHITE,1.15),
        "big":(F(G+"CrimsonText-SemiBold.ttf",int(104*sc)),GOLD,1.1),"body":(F(L+"LiberationSans-Regular.ttf",int(44*sc)),WHITE,1.35),
        "quiet":(F(L+"LiberationSans-Regular.ttf",int(34*sc)),QUIET,1.3),"sign":(F(G+"CrimsonText-Italic.ttf",int(56*sc)),GOLD,1.2)}
    blocks=[]
    for kind,text in slide:
        if kind=="stamp": blocks.append(("stamp",text,None,0)); continue
        font,col,lh=st[kind]; size=font.size
        lines=wrap(d,text,font,W-2*m) if kind!="big" else [text]
        if kind=="big":
            while d.textlength(text,font=font)>W-2*m: font=F(G+"CrimsonText-SemiBold.ttf",font.size-4)
            size=font.size
        blocks.append((kind,lines,(font,col),int(size*lh)*len(lines)+int(size*0.55)))
    total_h=sum(b[3] if b[0]!="stamp" else int(220*sc) for b in blocks)
    y=(H-total_h)//2+int(H*0.03)
    for kind,lines,fc,h in blocks:
        if kind=="stamp":
            s=Image.new("RGBA",(int(520*sc),int(200*sc)),(0,0,0,0)); sd=ImageDraw.Draw(s)
            sd.rectangle([6,6,s.width-6,s.height-6],outline=GOLD,width=8)
            f=F(L+"LiberationSans-Bold.ttf",int(130*sc)); tw=sd.textlength(lines,font=f)
            sd.text(((s.width-tw)/2,s.height*0.12),lines,font=f,fill=GOLD); s=s.rotate(-12,expand=True)
            im.paste(s,((W-s.width)//2,y),s); y+=int(220*sc); continue
        font,col=fc; lh=st[kind][2]
        for ln in lines:
            tw=d.textlength(ln,font=font,features=["-liga","-dlig"]); d.text(((W-tw)/2,y),ln,font=font,fill=col,features=["-liga","-dlig"]); y+=int(font.size*lh)
        y+=int(font.size*0.55)
    ff=F(L+"LiberationSans-Bold.ttf",int(26*sc)); t="L E T I C O N S E I L"
    d.text(((W-d.textlength(t,font=ff))/2,H-int(H*0.075)),t,font=ff,fill=GOLD)
    if idx and total:
        pf=F(L+"LiberationSans-Regular.ttf",int(26*sc)); p=f"{idx}/{total}"
        d.text((W-m-d.textlength(p,font=pf),int(H*0.06)),p,font=pf,fill=QUIET)
    return im
def carousel(name,slides,out):
    for i,s in enumerate(slides,1): render(s,1080,1350,i,len(slides)).save(f"{out}/{name}_{i:02d}.png")
def video(name,slides,out,music,dur=3.4,pause_idx=None):
    tmp=f"{out}/_tmp"; os.makedirs(tmp,exist_ok=True); parts=[]
    for i,s in enumerate(slides):
        p=f"{tmp}/{name}_{i:02d}.png"; render(s,1080,1920).save(p)
        dd=dur+(1.4 if i==pause_idx else 0)+(0.8 if i==len(slides)-1 else 0)
        o=f"{tmp}/{name}_{i:02d}.mp4"
        subprocess.run(["ffmpeg","-y","-loglevel","error","-loop","1","-t",str(dd),"-i",p,"-vf",f"fade=t=in:st=0:d=0.35,fade=t=out:st={dd-0.3}:d=0.3,format=yuv420p","-r","30","-c:v","libx264","-preset","veryfast","-crf","20",o],check=True)
        parts.append(o)
    with open(f"{tmp}/{name}.txt","w") as f: f.write("".join(f"file '{os.path.basename(p)}'\n" for p in parts))
    silent=f"{tmp}/{name}_silent.mp4"
    subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",f"{tmp}/{name}.txt","-c","copy",silent],check=True)
    d=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",silent]))
    # version Instagram (musique ajoutee par Instagram) : piste muette
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",silent,"-f","lavfi","-t",str(d),"-i","anullsrc=r=44100:cl=stereo","-c:v","copy","-c:a","aac","-shortest",f"{out}/{name}.mp4"],check=True)
    # version TikTok : musique originale Leticonseil integree
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",silent,"-stream_loop","-1","-i",music,"-map","0:v","-map","1:a","-c:v","copy","-c:a","aac","-b:a","160k","-af",f"afade=t=out:st={max(d-1.5,0)}:d=1.5","-t",str(d),f"{out}/{name}_musique.mp4"],check=True)
if __name__=="__main__":
    # usage : python3 render_semaine.py contenu.json dossier_sortie
    # contenu.json = {"carrousels": {"mardi_15_carrousel": [[["kicker","..."],["title","..."]], ...]},
    #                 "videos": {"lundi_14_video": {"slides": [...], "musique": "calme|rythme", "pause": null}}}
    import json, sys
    c=json.load(open(sys.argv[1])); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
    here=os.path.dirname(os.path.abspath(__file__))
    for n,s in c.get("carrousels",{}).items(): carousel(n,[[tuple(b) for b in sl] for sl in s],out)
    for n,v in c.get("videos",{}).items():
        video(n,[[tuple(b) for b in sl] for sl in v["slides"]],out,f"{here}/musique_{v.get('musique','calme')}.m4a",pause_idx=v.get("pause"))
