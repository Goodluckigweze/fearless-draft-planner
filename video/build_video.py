#!/usr/bin/env python3
import os, subprocess, textwrap, json
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.expanduser("~/workspace/hackathons/skys-the-limit/video")
OUT = os.path.expanduser("~/workspace/your_files/fearless-draft-planner-demo.mp4")
W, H = 1920, 1080
BG=(13,17,23); PANEL=(22,27,34); LINE=(42,48,56); TEXT=(230,237,243); MUTED=(154,167,180)
BLUE=(47,129,247); RED=(248,81,73); GOLD=(212,160,23); GREEN=(63,185,80)
FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FM="/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
def font(p,s): return ImageFont.truetype(p,s)

SCENES=[
 dict(kicker="SKY'S THE LIMIT  ·  CATEGORY 2", title="Fearless Draft\nSeries Planner",
   lines=["In Fearless Draft, a champion picked in game one","is gone for both teams for the rest of the series.","","By game five, fifty champions can be locked out.","Coaches need to see the pool shrinking, before it bites."],
   narration="In Fearless Draft, a champion picked in game one is gone for both teams for the rest of the series. By game five, fifty champions can be locked out. This planner shows coaches the pool shrinking, before it bites."),
 dict(kicker="SERIES SETUP", title="Set up the series",
   lines=["Best of 1    Best of 3    [ Best of 5 ]","","Blue side or red side. Pick or ban by clicking tiles.","Search and filter all 173 champions by role.","","Live board: goodluckigweze.github.io/fearless-draft-planner"],
   narration="Set up a best of one, three, or five. Act as blue or red, pick or ban by clicking champion tiles, and search or filter all one hundred seventy three champions by role."),
 dict(kicker="GAME 1  ·  PICKS LOCK", title="Finish game. Picks lock.",
   lines=["BLUE:  Aatrox · Sejuani · Ahri · Kai'Sa · Nautilus","","RED:   K'Sante · Vi · Azir · Ashe · Rakan","","Press Finish game, and all ten picks become","Fearless locked for both teams. Bans do not carry over."],
   narration="Draft game one, then press Finish game. All ten picks, from both teams, become Fearless locked for the rest of the series. Bans do not carry over."),
 dict(kicker="GAMES 2 AND 3  ·  POOL SHRINKS", title="Illegal picks are refused",
   lines=["Try Ahri again in game 2:  REFUSED, Fearless locked.","","After two games: 20 champions locked.","top 9 left · jungle 8 · mid 9 · adc 7 · support 7","","Pool depth by role, with dry and thin warnings."],
   narration="Try to pick Ahri again in game two, and the board refuses, naming the Fearless lock. After two games, twenty champions are locked, and pool depth by role shows where each team is running thin."),
 dict(kicker="RECOMMENDATIONS WITH REASONS", title="Every suggestion\nargues its case",
   lines=["Game 3 top picks:","Leona 0.775: fills missing engage, frontline; cheap to spend","Viktor 0.770: fills missing waveclear, scaling","Alistar 0.745: fills missing engage, frontline","","Top bans: Ambessa, Taliyah, Rumble: flex threats,","hard to draft around. Score weighs power, fit,","counters, flex, and what a pick costs later games."],
   narration="Recommendations come with reasons a coach can argue with. In game three, Leona fills missing engage and frontline, and is cheap to spend. Viktor adds waveclear and scaling. The score weighs power, composition fit, counters, flex value, and what a pick costs the later games."),
 dict(kicker="BUILT WITH JUNIE  ·  11 DECEMBER 2026", title="Junie-built series export",
   lines=["Game 2 of best of 5 · Planning for: blue","Fearless locked (10): Aatrox, Ahri, Ashe, Azir,","K'Sante, Kai'Sa, Nautilus, Rakan, Sejuani, Vi","","Top pick: Ornn: engage, frontline, scaling; cheap to spend","","Plain text a coach can paste straight into chat."],
   narration="The plain text series export was built by Junie, JetBrains coding agent, in its first session on the eleventh of December. It renders locks, pool depth, warnings, and reasoned picks and bans, ready to paste into chat."),
 dict(kicker="HONEST TOOL CREDITS", title="What built what",
   lines=["Junie session, 11 Dec 2026: the export, its tests,","package export and README notes. Tests 18 to 25, all passing.","","Earlier engine, board and roster code: not Junie.","","Champion names and tags: Riot Data Dragon.","No GRID data is used or claimed in this demo.","","Repo: github.com/Goodluckigweze/fearless-draft-planner"],
   narration="Honest credits. Junie built the export and its tests, taking the suite from eighteen to twenty five tests, all passing. The earlier engine, board and roster code was not Junie. Champion data comes from Riot Data Dragon, and no GRID data is used or claimed. Try the live board, and read the repo."),
]

def wrap(draw, text, f, maxw):
    words=text.split(); lines=[]; cur=""
    for w in words:
        t=(cur+" "+w).strip()
        if draw.textlength(t,font=f)<=maxw: cur=t
        else: lines.append(cur); cur=w
    if cur: lines.append(cur)
    return lines

def slide(scene, caption, path):
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
    d.rectangle([0,0,W,10],fill=GOLD)
    d.text((110,70),scene["kicker"],font=font(FB,34),fill=GOLD)
    y=130
    for ln in scene["title"].split("\n"):
        d.text((110,y),ln,font=font(FB,84),fill=TEXT); y+=100
    y+=30
    d.rounded_rectangle([100,y,1820,860],radius=18,fill=PANEL,outline=LINE,width=2)
    yy=y+36
    for ln in scene["lines"]:
        if ln=="": yy+=22; continue
        f=font(FM,36) if len(ln)>62 else font(FR,40)
        col=BLUE if ln.startswith("BLUE") else RED if ln.startswith("RED") else TEXT
        if "REFUSED" in ln: col=RED
        d.text((145,yy),ln,font=f,fill=col); yy+=54
    # caption bar
    d.rectangle([0,900,W,H],fill=(0,0,0))
    cf=font(FB,42)
    cl=wrap(d,caption,cf,1720)
    cy=990-(len(cl)*52)//2
    for ln in cl:
        tw=d.textlength(ln,font=cf)
        d.text(((W-tw)/2,cy),ln,font=cf,fill=(255,255,255)); cy+=52
    img.save(path)

def dur(path):
    r=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","json",path],capture_output=True,text=True)
    return float(json.loads(r.stdout)["format"]["duration"])

os.makedirs(ROOT+"/frames",exist_ok=True)
segments=[]
for i,sc in enumerate(SCENES):
    audio=f"{ROOT}/frames/scene{i}.mp3"
    if not os.path.exists(audio):
        r=subprocess.run(["/opt/hatch/bin/tts","speak","--output",audio,"--text-stdin","--language","en"],
                         input=sc["narration"],capture_output=True,text=True)
        print(i,r.stdout[-300:],r.stderr[-300:])
    d=dur(audio)+0.6
    # caption chunks by sentence
    sents=[s.strip()+"." for s in sc["narration"].split(". ") if s.strip()]
    sents=[s[:-1] if s.endswith("..") else s for s in sents]
    total=sum(len(s) for s in sents)
    for j,s in enumerate(sents):
        img=f"{ROOT}/frames/s{i}_{j}.png"; slide(sc,s,img)
        seg=f"{ROOT}/frames/seg{i}_{j}.mp4"; sd=d*len(s)/total
        subprocess.run(["ffmpeg","-y","-loop","1","-i",img,"-t",f"{sd:.3f}","-r","30",
          "-c:v","libx264","-pix_fmt","yuv420p","-vf","scale=1920:1080",seg],
          capture_output=True,check=True)
        segments.append((seg,audio if j==0 else None,sd))
    print(f"scene {i} audio {d:.1f}s captions {len(sents)}")

# concat video, concat audio with 0.6 pad per scene via apad segments
with open(ROOT+"/frames/list.txt","w") as f:
    for seg,_,_ in segments: f.write(f"file '{seg}'\n")
subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",ROOT+"/frames/list.txt",
  "-c","copy",ROOT+"/frames/video.mp4"],capture_output=True,check=True)
# audio: pad each scene mp3 to scene duration
audios=[]
for i,sc in enumerate(SCENES):
    a=f"{ROOT}/frames/scene{i}.mp3"; d=dur(a)+0.6
    o=f"{ROOT}/frames/aud{i}.wav"
    subprocess.run(["ffmpeg","-y","-i",a,"-af",f"apad,atrim=0:{d:.3f}","-ar","48000",o],capture_output=True,check=True)
    audios.append(o)
with open(ROOT+"/frames/alist.txt","w") as f:
    for a in audios: f.write(f"file '{a}'\n")
subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",ROOT+"/frames/alist.txt",
  "-c","copy",ROOT+"/frames/audio.wav"],capture_output=True,check=True)
subprocess.run(["ffmpeg","-y","-i",ROOT+"/frames/video.mp4","-i",ROOT+"/frames/audio.wav",
  "-c:v","copy","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",OUT],
  capture_output=True,check=True)
print("OUT",OUT,"duration",dur(OUT))
