#!/usr/bin/env python3
# يركّب ملف صوت واحد لكل حدوتة: s.audio = "audio/<id>.mp3" لو الملف موجود في الريبو
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(ROOT, "stories.js")
raw = open(p).read()
d = json.loads(raw.split("var STORIES=")[1].rstrip().rstrip(";"))
on = []
for s in d:
    rel = "audio/%s.mp3" % s["id"]
    if os.path.exists(os.path.join(ROOT, rel)):
        s["audio"] = rel
        on.append(s["id"])
    elif "audio" in s:
        del s["audio"]
open(p, "w").write("var STORIES=" + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + ";")
print("stories:", len(d), "| ملف واحد:", len(on), "| بصوت صفحات:", sum(1 for s in d if all(pg.get("audio") for pg in s["pages"])))
