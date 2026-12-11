#!/usr/bin/env python3
"""Assemble the screen capture demo: frames from capture_demo.mjs,
per scene time fit to narration, burned captions, voiceover."""
import json, os, subprocess

BASE = "/tmp/skyvideo2"
OUT = os.path.expanduser("~/workspace/your_files/fearless-draft-planner-demo.mp4")
scenes = json.load(open(BASE + "/scenes.json"))
data = json.load(open(BASE + "/markers.json"))
markers = {m["scene"]: m["t"] for m in data["markers"]}
frame_times = data["frameTimes"]

def dur(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    return float(r.stdout.strip())

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(r.stderr[-2000:])

segments, audios, captions = [], [], []
clock = 0.0
for i, text in enumerate(scenes):
    start, end = markers[i], markers[i + 1] if i + 1 in markers else markers["end"]
    audio = f"{BASE}/scene{i}.mp3"
    target = dur(audio) + 0.7
    # frame list for this scene with real durations
    idx = [j for j, t in enumerate(frame_times) if start <= t < end]
    lst = f"{BASE}/seg{i}.txt"
    with open(lst, "w") as f:
        for k, j in enumerate(idx):
            nxt = frame_times[j + 1] if j + 1 < len(frame_times) else end
            f.write(f"file '{BASE}/frames/f{j:05d}.jpg'\n")
            f.write(f"duration {max(nxt - frame_times[j], 0.04):.3f}\n")
        f.write(f"file '{BASE}/frames/f{idx[-1]:05d}.jpg'\n")
    raw = end - start
    seg = f"{BASE}/seg{i}.mp4"
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst,
         "-vf", f"setpts=PTS*{target / raw:.4f},fps=30,scale=1920:1080",
         "-t", f"{target:.3f}", "-c:v", "libx264", "-pix_fmt", "yuv420p",
         "-preset", "medium", "-crf", "20", seg])
    segments.append(seg)
    aud = f"{BASE}/aud{i}.wav"
    run(["ffmpeg", "-y", "-i", audio, "-af", f"apad,atrim=0:{target:.3f}",
         "-ar", "48000", aud])
    audios.append(aud)
    sents = [s.strip() + "." for s in text.split(". ") if s.strip()]
    sents = [s[:-1] if s.endswith("..") else s for s in sents]
    total = sum(len(s) for s in sents)
    t = clock
    for s in sents:
        d = target * len(s) / total
        captions.append((t, t + d, s))
        t += d
    clock += target
    print(i, f"raw {raw:.1f}s target {target:.1f}s frames {len(idx)}")

def srt_time(t):
    h, m = int(t // 3600), int(t % 3600 // 60)
    s, ms = int(t % 60), int((t % 1) * 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

with open(BASE + "/captions.srt", "w") as f:
    for n, (a, b, s) in enumerate(captions, 1):
        f.write(f"{n}\n{srt_time(a)} --> {srt_time(b)}\n{s}\n\n")

for name, parts in (("vlist", segments), ("alist", audios)):
    with open(f"{BASE}/{name}.txt", "w") as f:
        for p in parts:
            f.write(f"file '{p}'\n")
run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", BASE + "/vlist.txt",
     "-c", "copy", BASE + "/video.mp4"])
run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", BASE + "/alist.txt",
     "-c", "copy", BASE + "/audio.wav"])
style = ("FontName=DejaVu Sans,FontSize=11,Bold=1,PrimaryColour=&HFFFFFF,"
         "BackColour=&H80000000,BorderStyle=4,Outline=1,Shadow=0,"
         "MarginV=28,Alignment=2")
run(["ffmpeg", "-y", "-i", BASE + "/video.mp4", "-i", BASE + "/audio.wav",
     "-vf", f"subtitles={BASE}/captions.srt:force_style='{style}'",
     "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium",
     "-crf", "20", "-c:a", "aac", "-b:a", "160k",
     "-movflags", "+faststart", OUT])
print("OUT", OUT, "duration", dur(OUT))
