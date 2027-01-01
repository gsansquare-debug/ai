"""매물 G0000130 릴스 영상과 표지를 만든다.
사용법: python3 scripts/make_reels.py 원본영상.mp4 Pretendard폰트폴더 [결과폴더]
필요: ffmpeg, pillow, numpy, Pretendard OTF 폰트
"""
import os,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
if len(sys.argv)<3: sys.exit(__doc__)
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A=os.path.join(ROOT,"assets","")
src=os.path.abspath(sys.argv[1]); D=os.path.join(os.path.abspath(sys.argv[2]),"Pretendard-%s.otf")
out=os.path.join(os.path.abspath(sys.argv[3] if len(sys.argv)>3 else "output"),""); os.makedirs(out,exist_ok=True)
tmp=tempfile.TemporaryDirectory(); os.chdir(tmp.name)
F=lambda w,s:ImageFont.truetype(D%w,s)
W,H=1080,1920; BLUE=(21,101,168); SKY=(30,155,215); INK=(25,32,44); GR=(105,115,130)
wm=Image.open(A+"logo_watermark.png").convert("RGBA")
from PIL import ImageFilter
wm.putalpha(wm.getchannel("A").point(lambda v:int(v*.65)))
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
def cap(big,small):
    c=base(); d=ImageDraw.Draw(c); fb,fs=F("ExtraBold",88),F("SemiBold",52)
    w=max(d.textlength(big,fb),d.textlength(small,fs))+100
    d.rounded_rectangle((50,1250,50+w,1490),18,fill=BOX); d.rectangle((50,1280,60,1460),fill=SKY)
    return put(c,[((95,1325),big,fb,"white"),((95,1426),small,fs,"white")])
def title():
    c=base(); d=ImageDraw.Draw(c)
    d.rounded_rectangle((40,930,1040,1500),28,fill=BOX); d.rounded_rectangle((80,970,420,1042),36,fill=SKY+(215,))
    d.text((250,1006),"선유도역 임대",font=F("Bold",46),fill="white",anchor="mm")
    return put(c,[((80,1110),"선유도역2차 아이에스비즈타워",F("ExtraBold",74),"white"),((80,1207),"지식산업센터 · 전용 49.55평 · 11층",F("SemiBold",54),"white"),((80,1332),"보증금 5,000 / 월 500만원",F("ExtraBold",81),"white"),((80,1434),"VAT별도 · 즉시입주 가능",F("SemiBold",50),"white")])
def end():
    c=Image.new("RGBA",(W,H),"white"); d=ImageDraw.Draw(c)
    l=Image.open(A+"logo_color.png").convert("RGBA"); l=l.crop(l.getchannel("A").getbbox()); l.thumbnail((430,230)); c.alpha_composite(l,((W-l.width)//2,120))
    d.text((540,395),"선유도역2차 아이에스비즈타워",font=F("Bold",66),fill=INK,anchor="mm")
    rows=[("소재지","서울시 영등포구 양평동4가 80"),("거래","임대 5,000 / 500만원 (VAT별도)"),("면적","전용 163.8㎡ (49.55평)"),("","계약 322.2㎡ (97.47평)"),("층","11층 / 총 15층"),("방향","북동향 (주된 출입구 기준)"),("방/욕실 수","주거용 아니므로 생략"),("관리비","내부 관리규약에 따름"),("주차","가능 (건물 총 281대)"),("용도","공장 (지식산업센터)"),("사용승인일","2014.11.19"),("입주","즉시입주 가능")]
    y=485
    for k,v in rows:
        d.text((70,y),k,font=F("SemiBold",43),fill=BLUE,anchor="lm"); d.text((315,y),v,font=F("SemiBold",47),fill=INK,anchor="lm"); y+=64
    d.rounded_rectangle((40,1235,1040,1640),28,fill=BLUE)
    for yy,x,f in((1300,"우리벤처스퀘어부동산중개사무소",F("Bold",56)),(1400,"02-2631-6661",F("ExtraBold",96)),(1490,"대표 이찬호  |  개설등록번호 11560-2025-00049",F("SemiBold",41)),(1546,"서울특별시 영등포구 선유로 70, B102호",F("SemiBold",41)),(1600,"매물번호 G0000130",F("Medium",36))):
        d.text((540,yy),x,font=f,fill="white",anchor="mm")
    return c
segs=[(0,3.6,1,title()),(3.6,6.6,1,cap("11층 통창 전망","넓은 창으로 들어오는 채광")),(7,12.6,1.25,cap("대표실","유리 칸막이로 분리된 공간")),(14.2,22,1.5,cap("룸 4개 구성","바로 쓰는 풀인테리어")),(24.8,28.6,1.15,cap("탕비실","수납장이 갖춰진 별도 공간")),(30,35.4,1.25,cap("회의실","유리문으로 분리된 룸")),(36.2,39.2,1,cap("즉시입주 가능","전용 49.55평 · 주차 가능"))]
X=["-c:v","libx264","-preset","veryfast","-crf","20","-pix_fmt","yuv420p","-r","30","-an"]
def run(i):
    if i==len(segs):
        end().convert("RGB").save("end.png")
        c=["-loop","1","-t","7","-i","end.png","-vf","fade=in:0:10:color=white,setsar=1"]
    else:
        a,b,s,im=segs[i]; im.save(f"ov{i}.png")
        c=["-ss",str(a),"-t",str(b-a),"-i",src,"-i",f"ov{i}.png","-filter_complex",f"[0:v]setpts=(PTS-STARTPTS)/{s},fps=30[v];[v][1:v]overlay,setsar=1"]
    subprocess.run(["ffmpeg","-v","error","-y",*c,*X,f"s{i}.mp4"],check=True)
n=len(segs)+1
with ThreadPoolExecutor(4) as e: list(e.map(run,range(n)))
open("l.txt","w").write("".join(f"file 's{i}.mp4'\n" for i in range(n)))
import numpy as np
O=out+"G0000130_cover.png"
subprocess.run(["ffmpeg","-v","error","-y","-ss","5","-i",src,"-frames:v","1","bg.png"],check=True)
c=Image.open("bg.png").convert("RGBA")
y=np.arange(H); a=np.clip((y-820)/420,0,1)*205
g=Image.fromarray(np.repeat(a.astype("uint8")[:,None],W,1)); k=Image.new("RGBA",(W,H),(10,18,34,0)); k.putalpha(g); c.alpha_composite(k)
c.alpha_composite(Image.open(A+"logo_watermark.png").convert("RGBA"),(40,290))
d=ImageDraw.Draw(c); d.rounded_rectangle((70,985,430,1063),39,fill=SKY); d.text((250,1024),"선유도역 임대",font=F("Bold",50),fill="white",anchor="mm")
put(c,[((70,1155),"11층 통창 사무실",F("Black",134),"white"),((70,1272),"룸 4개 + 탕비실 · 즉시입주",F("Bold",72),"white"),((70,1395),"보증금 5,000 / 월 500만원",F("ExtraBold",80),(255,214,64)),((70,1476),"전용 49.55평 · VAT별도",F("SemiBold",48),"white")])
c=c.convert("RGB"); c.save(O)
subprocess.run(["ffmpeg","-v","error","-y","-loop","1","-t","1","-i",O,"-vf","setsar=1","-c:v","libx264","-preset","veryfast","-crf","16","-pix_fmt","yuv420p","-r","30","-an","cov.mp4"],check=True)
open("l3.txt","w").write("file 'cov.mp4'\n"+open("l.txt").read())
subprocess.run(["ffmpeg","-v","error","-y","-f","concat","-safe","0","-i","l3.txt","-c","copy","-movflags","+faststart",out+"G0000130_reels.mp4"],check=True)
