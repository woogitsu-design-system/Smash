import subprocess, re, glob, os, sys
TRIM="silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-60dB,areverse"
for f in sorted(glob.glob("*.mp3")):
    n=f[:-4]
    if n.startswith("music_"): continue
    r=subprocess.run(["ffmpeg","-v","info","-i",f,"-af",TRIM+",volumedetect","-f","null","-"],capture_output=True,text=True).stderr
    m=re.search(r"max_volume: (-?[\d.]+) dB",r)
    if not m: print("NO PEAK",n); continue
    g=-1.5-float(m.group(1))
    subprocess.run(["ffmpeg","-v","error","-y","-i",f,"-af",f"{TRIM},volume={g:.2f}dB","-ar","44100","-ac","1","-c:a","libvorbis","-q:a","4",f"out/{n}.ogg"],check=True)
    d=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"out/{n}.ogg"],capture_output=True,text=True).stdout.strip()
    print(f"{n:20s} {float(d):5.2f}s gain {g:+.1f}dB")
