"""매물 설정 파일로 릴스 영상과 표지를 만든다.
사용법: python3 scripts/make_reels.py listings/매물번호.json 원본영상.mp4 Pretendard폰트폴더 [결과폴더]
필요: ffmpeg, pillow, numpy, Pretendard OTF 폰트
"""
import json,os,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
if len(sys.argv)<4: sys.exit(__doc__)
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A=os.path.join(ROOT,"assets","")
C=json.load(open(sys.argv[1],encoding="utf-8")); NO=C["number"]
src=os.path.abspath(sys.argv[2]); D=os.path.join(os.path.abspath(sys.argv[3]),"Pretendard-%s.otf")
out=os.path.join(os.path.abspath(sys.argv[4] if len(sys.argv)>4 else "output"),""); os.makedirs(out,exist_ok=True)
tmp=tempfile.TemporaryDirectory(); os.chdir(tmp.name)
F=lambda w,s:ImageFont.truetype(D%w,s)
W,H=1080,1920; BLUE=(21,101,168); SKY=(30,155,215); INK=(25,32,44); GR=(105,115,130)
O=json.load(open(os.path.join(ROOT,"listings","office.json"),encoding="utf-8"))
wm=Image.open(A+"logo_watermark.png").convert("RGBA")
from PIL import ImageFilter
wm=wm.resize((round(wm.width*1.5),round(wm.height*1.5)),Image.LANCZOS)
wm.putalpha(wm.getchannel("A").point(lambda v:int(v*.22)))
BOX=(18,26,40,70)
def base():
    c=Image.new("RGBA",(W,H),(0,0,0,0)); c.alpha_composite(wm,(W-wm.width-30,190)); return c
def put(c,items):
    t=Image.new("RGBA",c.size,(0,0,0,0)); d=ImageDraw.Draw(t)
    for xy,x,f,col in items:
        assert xy[0]+d.textlength(x,f)<1010,(x,d.textlength(x,f)); d.text(xy,x,font=f,fill=col,anchor="lm")
    al=t.getchannel("A")
    for r,k in((10,1.0),(3,.9)):
        sh=Image.new("RGBA",c.size,(8,12,22,0)); sh.putalpha(al.filter(ImageFilter.GaussianBlur(r)).point(lambda v:min(255,int(v*k)))); c.alpha_composite(sh)
    c.alpha_composite(t); return c
def fit(w,s,x,room=925):
    while F(w,s).getlength(x)>room: s-=1
    return F(w,s)
def cap(big,small):
    c=base(); d=ImageDraw.Draw(c); fb,fs=F("ExtraBold",88),F("SemiBold",52)
    w=max(d.textlength(big,fb),d.textlength(small,fs))+100
    d.rounded_rectangle((50,1250,50+w,1490),18,fill=BOX); d.rectangle((50,1280,60,1460),fill=SKY)
    return put(c,[((95,1325),big,fb,"white"),((95,1426),small,fs,"white")])
def title():
    c=base(); d=ImageDraw.Draw(c)
    d.rounded_rectangle((40,930,1040,1500),28,fill=BOX); d.rounded_rectangle((80,970,420,1042),36,fill=SKY+(215,))
    d.text((250,1006),C["tag"],font=F("Bold",46),fill="white",anchor="mm")
    a,b,p,e=C["title"]
    return put(c,[((80,1110),a,fit("ExtraBold",74,a),"white"),((80,1207),b,fit("SemiBold",54,b),"white"),((80,1332),p,fit("ExtraBold",81,p),"white"),((80,1434),e,fit("SemiBold",50,e),"white")])
def end():
    c=Image.new("RGBA",(W,H),"white"); d=ImageDraw.Draw(c)
    l=Image.open(A+"logo_color.png").convert("RGBA"); l=l.crop(l.getchannel("A").getbbox()); l.thumbnail((430,230)); c.alpha_composite(l,((W-l.width)//2,120))
    d.text((540,395),C["title"][0],font=F("Bold",66),fill=INK,anchor="mm")
    rows=C["rows"]
    y=485
    for k,v in rows:
        d.text((70,y),k,font=F("SemiBold",43),fill=BLUE,anchor="lm"); d.text((315,y),v,font=fit("SemiBold",47,v,715),fill=INK,anchor="lm"); y+=min(64,704//(len(rows)-1))
    d.rounded_rectangle((40,1235,1040,1640),28,fill=BLUE)
    for yy,x,f in((1300,O["name"],F("Bold",56)),(1400,O["phone"],F("ExtraBold",96)),(1490,f"대표 {O['owner']}  |  개설등록번호 {O['license']}",F("SemiBold",41)),(1546,O["address"],F("SemiBold",41)),(1600,f"매물번호 {NO}",F("Medium",36))):
        d.text((540,yy),x,font=f,fill="white",anchor="mm")
    return c
segs=[(a,b,v,title() if t is None else cap(*t)) for a,b,v,t in C["scenes"]]
X=["-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-r","30","-an"]
def run(i):
    if i==len(segs):
        end().convert("RGB").save("end.png")
        c=["-loop","1","-t","7","-i","end.png","-vf","fade=in:0:10:color=white,setsar=1"]
    else:
        a,b,s,im=segs[i]; im.save(f"ov{i}.png")
        c=["-ss",str(a),"-t",str(b-a),"-i",src,"-i",f"ov{i}.png","-filter_complex",f"[0:v]scale={W}:{H}:flags=lanczos,setpts=(PTS-STARTPTS)/{s},fps=30[v];[v][1:v]overlay,setsar=1"]
    subprocess.run(["ffmpeg","-v","error","-y",*c,*X,f"s{i}.mp4"],check=True)
n=len(segs)+1
with ThreadPoolExecutor(4) as e: list(e.map(run,range(n)))
open("l.txt","w").write("".join(f"file 's{i}.mp4'\n" for i in range(n)))
import numpy as np
COV=out+NO+"_cover.png"
subprocess.run(["ffmpeg","-v","error","-y","-ss",str(C["cover"]["at"]),"-i",src,"-vf",f"scale={W}:{H}:flags=lanczos","-frames:v","1","bg.png"],check=True)
c=Image.open("bg.png").convert("RGBA")
y=np.arange(H); a=np.clip((y-820)/420,0,1)*205
g=Image.fromarray(np.repeat(a.astype("uint8")[:,None],W,1)); k=Image.new("RGBA",(W,H),(10,18,34,0)); k.putalpha(g); c.alpha_composite(k)
c.alpha_composite(Image.open(A+"logo_watermark.png").convert("RGBA"),(40,290))
d=ImageDraw.Draw(c); d.rounded_rectangle((70,985,430,1063),39,fill=SKY); d.text((250,1024),C["tag"],font=F("Bold",50),fill="white",anchor="mm")
h,b,p,e=C["cover"]["text"]
put(c,[((70,1155),h,fit("Black",134,h),"white"),((70,1272),b,fit("Bold",72,b),"white"),((70,1395),p,fit("ExtraBold",80,p),(255,214,64)),((70,1476),e,fit("SemiBold",48,e),"white")])
c=c.convert("RGB"); c.save(COV); c.crop((0,230,1080,1580)).save(out+NO+"_feed_4x5.png")
subprocess.run(["ffmpeg","-v","error","-y","-loop","1","-t","1","-i",COV,"-vf","setsar=1","-c:v","libx264","-preset","veryfast","-crf","16","-pix_fmt","yuv420p","-r","30","-an","cov.mp4"],check=True)
open("l3.txt","w").write("file 'cov.mp4'\n"+open("l.txt").read())
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","l3.txt","-c","copy","-movflags","+faststart",out+NO+"_reels.mp4"],check=True)
