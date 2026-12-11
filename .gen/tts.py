import asyncio, json, glob, os, edge_tts
VOICE="ar-EG-SalmaNeural"; RATE="-6%"
os.makedirs('/downloads/mamlakat/audio', exist_ok=True)
jobs=[]
for f in sorted(glob.glob('/downloads/mamlakat/.gen/s*.json')):
    for s in json.load(open(f)):
        for i,pg in enumerate(s['pages'],1):
            out=f"/downloads/mamlakat/audio/{s['id']}-{i}.mp3"
            if os.path.exists(out) and os.path.getsize(out)>4000: continue
            jobs.append((out, pg['t']))
sem=asyncio.Semaphore(6)
async def one(out,txt):
    async with sem:
        for a in range(3):
            try:
                await edge_tts.Communicate(txt, VOICE, rate=RATE).save(out); return True
            except Exception as e:
                await asyncio.sleep(2)
        print("FAIL",out); return False
async def main():
    r=await asyncio.gather(*[one(o,t) for o,t in jobs])
    print("done",sum(1 for x in r if x),"/",len(jobs))
asyncio.run(main())
