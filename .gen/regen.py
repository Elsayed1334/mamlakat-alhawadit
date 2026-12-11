import asyncio, json, glob, os, re, subprocess, sys, edge_tts
ROOT="/downloads/mamlakat"; AUD=ROOT+"/audio"
DONE="/tmp/regen-done.txt"
live=set(re.findall(r'"id": "([^"]+)"', open(ROOT+"/stories.js").read()))
jobs=[]
for f in sorted(glob.glob(ROOT+"/.gen/s*.json")):
    for s in json.load(open(f)):
        if s["id"] not in live: continue
        for i,pg in enumerate(s["pages"],1):
            jobs.append((s["id"],i,pg["t"]))
done=set()
if os.path.exists(DONE): done=set(open(DONE).read().split())
jobs=[j for j in jobs if f"{j[0]}-{j[1]}" not in done]
lo=int(sys.argv[1]); hi=int(sys.argv[2]); chunk=jobs[lo:hi]
print("total_remaining",len(jobs),"chunk",len(chunk))
sem=asyncio.Semaphore(6)
def split(t):
    m=re.search(r'[.!؟…]\s',t)
    if m and 8<len(t[:m.end()])<len(t)-8: return [t[:m.end()].strip(), t[m.end():].strip()]
    return [t]
async def one(sid,n,txt):
    async with sem:
        parts=split(txt)
        paths=[]
        for k,seg in enumerate(parts):
            rate,pitch=("-6%","+2Hz") if k==0 else ("-10%","+1Hz")
            if len(parts)==1: rate,pitch="-8%","+2Hz"
            p=f"/tmp/rg-{sid}-{n}-{k}.mp3"
            ok=False
            for a in range(4):
                try:
                    await edge_tts.Communicate(seg,"ar-EG-SalmaNeural",rate=rate,pitch=pitch).save(p)
                    if os.path.getsize(p)>3000: ok=True; break
                except Exception: pass
                await asyncio.sleep(2)
            if not ok: print("FAIL",sid,n); return
            paths.append(p)
        out=f"{AUD}/{sid}-{n}.mp3"; tmp=out+".tmp.mp3"
        if len(paths)==2:
            fc="[0:a][1:a]concat=n=2:v=0:a=1[c];[c]highpass=f=85,treble=g=2.5:f=3000,loudnorm=I=-16:TP=-1.5:LRA=9[o]"
            cmd=["ffmpeg","-y","-loglevel","error","-i",paths[0],"-i",paths[1],"-filter_complex",fc,"-map","[o]"]
        else:
            cmd=["ffmpeg","-y","-loglevel","error","-i",paths[0],"-af","highpass=f=85,treble=g=2.5:f=3000,loudnorm=I=-16:TP=-1.5:LRA=9"]
        cmd+=["-c:a","libmp3lame","-b:a","64k","-ar","24000","-ac","1",tmp]
        r=subprocess.run(cmd)
        if r.returncode==0 and os.path.getsize(tmp)>3000:
            os.replace(tmp,out)
            with open(DONE,"a") as f: f.write(f"{sid}-{n}\n")
        else: print("ENCFAIL",sid,n)
async def main():
    await asyncio.gather(*[one(*j) for j in chunk])
asyncio.run(main())
print("chunk done")
