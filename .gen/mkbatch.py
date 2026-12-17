#!/usr/bin/env python3
"""دفعة حواديت جديدة: prompts -> (صور) -> tts -> build -> commit -> push -> verify.

الاستخدام (من صندوق العمل، داخل /downloads/mamlakat):
  python3 .gen/mkbatch.py prompts .gen/b1.json    # يكتب /tmp/prompts/<sid>-<n>.txt ويطبع أوامر الصور
  (تشغيل أوامر الصور من صندوق الأدوات)
  python3 .gen/mkbatch.py finish .gen/b1.json     # صوت + بناء + stories.js + فيرجن + كوميت + رفع + تحقق

ملف الدفعة: JSON list من الحكايات، نفس شكل s*.json:
  id, title, cat, emoji, color, moral, chars, pages[{t, b?, p}]
"""
import json, glob, os, subprocess, sys, time

BASE = "/downloads/mamlakat"
GEN = BASE + "/.gen"
AUD = BASE + "/audio"
PAT = "/home/sandbox/.vault/github-pat-39b78a/password"
REMOTE = "https://github.com/Elsayed1334/mamlakat-alhawadit.git"
SITE = "https://hawadit.itqan-ifrs.com"

# برومبت قصير (~٢٠٠ حرف) — الطويل بيزوّد نسبة فشل مولد الصور
STYLE = ("Children's picture-book illustration, hand-painted gouache, thick clean ink outlines, "
         "warm earthy palette, soft warm light, Egyptian/Arab characters with dark hair and wheatish skin, "
         "modest Egyptian clothing, subject in the lower two-thirds, plain sky or wall at top. "
         "No text, no letters, no numbers, no captions anywhere.")


def load(batchfile):
    return json.load(open(batchfile))


def cmd_prompts(batchfile):
    stories = load(batchfile)
    os.makedirs("/tmp/prompts", exist_ok=True)
    n = 0
    for s in stories:
        for i, pg in enumerate(s["pages"], 1):
            txt = f"{STYLE} Characters: {s['chars']}. Scene: {pg['p']}."
            open(f"/tmp/prompts/{s['id']}-{i}.txt", "w").write(txt)
            n += 1
    print(f"prompts: {n} في /tmp/prompts — أرسل كل ملف لصندوق الأدوات قبل الاستخدام")
    print("أوامر الصور (صندوق الأدوات، ١٦ بالتوازي كحد أقصى، من غير &):")
    for s in stories:
        for i in range(1, len(s["pages"]) + 1):
            p = f"{s['id']}-{i}"
            print(f'''tools image create --aspect-ratio 3:4 --image-size 1K --model-mode fast '''
                  f'''--output-filename "mk-{p}.png" --prompt "$(cat /tmp/prompts/{p}.txt)" --json --async "img-{p}"''')


def src_for(sid, n):
    p = f"/downloads/mk-{sid}-{n}.png"
    if os.path.exists(p) and os.path.getsize(p) > 50000:
        return p
    c = sorted(glob.glob(f"/downloads/mk-{sid}-{n} (*).png"), key=os.path.getsize, reverse=True)
    return c[0] if c and os.path.getsize(c[0]) > 50000 else None


def cmd_finish(batchfile):
    sys.path.insert(0, GEN)
    from overlay import build_page, build_cover
    from PIL import Image
    stories = load(batchfile)
    os.makedirs(AUD, exist_ok=True)

    # ١) الصوت
    import asyncio, re
    edge_tts = None  # TTS متعطّل: الصوت بييجي من main بصوت Sadaltager
    jobs = []
    for s in stories:
        for i, pg in enumerate(s["pages"], 1):
            out = f"{AUD}/{s['id']}-{i}.mp3"
            if not (os.path.exists(out) and os.path.getsize(out) > 4000):
                jobs.append((s["id"], i, pg["t"]))
    sem = asyncio.Semaphore(6)

    def split(t):
        m = re.search(r"[.!؟…]\s", t)
        if m and 8 < len(t[:m.end()]) < len(t) - 8:
            return [t[:m.end()].strip(), t[m.end():].strip()]
        return [t]

    async def one(sid, n, txt):
        async with sem:
            parts = split(txt)
            paths = []
            for k, seg in enumerate(parts):
                rate, pitch = ("-6%", "+2Hz") if k == 0 else ("-10%", "+1Hz")
                if len(parts) == 1:
                    rate, pitch = "-8%", "+2Hz"
                p = f"/tmp/rg-{sid}-{n}-{k}.mp3"
                ok = False
                for _ in range(4):
                    try:
                        await edge_tts.Communicate(seg, "ar-EG-SalmaNeural", rate=rate, pitch=pitch).save(p)
                        if os.path.getsize(p) > 3000:
                            ok = True
                            break
                    except Exception:
                        pass
                    await asyncio.sleep(2)
                if not ok:
                    print("TTS FAIL", sid, n)
                    return
                paths.append(p)
            out = f"{AUD}/{sid}-{n}.mp3"
            tmp = out + ".tmp.mp3"
            if len(paths) == 2:
                fc = ("[0:a][1:a]concat=n=2:v=0:a=1[c];[c]highpass=f=85,treble=g=2.5:f=3000,"
                      "loudnorm=I=-16:TP=-1.5:LRA=9[o]")
                cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", paths[0], "-i", paths[1],
                       "-filter_complex", fc, "-map", "[o]"]
            else:
                cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", paths[0],
                       "-af", "highpass=f=85,treble=g=2.5:f=3000,loudnorm=I=-16:TP=-1.5:LRA=9"]
            cmd += ["-c:a", "libmp3lame", "-b:a", "64k", "-ar", "24000", "-ac", "1", tmp]
            r = subprocess.run(cmd)
            if r.returncode == 0 and os.path.getsize(tmp) > 3000:
                os.replace(tmp, out)
            else:
                print("ENC FAIL", sid, n)

    if False and jobs:
        asyncio.run(_gather(jobs, one))
    print("audio SKIPPED (Sadaltager comes from main):", len(jobs), "pages pending")

    # ٢) الصور المطبوعة + stories.js
    js = open(BASE + "/stories.js").read()
    live = json.loads(js[js.index("["):js.rindex("]") + 1])
    ids = {s["id"] for s in live}
    added = 0
    for s in stories:
        if s["id"] in ids:
            print("skip existing", s["id"])
            continue
        d = os.path.join(BASE, "img", s["id"])
        os.makedirs(d, exist_ok=True)
        ok = True
        for i, pg in enumerate(s["pages"], 1):
            src = src_for(s["id"], i)
            if not src:
                print("NO IMAGE", s["id"], i, "— أعد توليدها قبل finish")
                ok = False
                break
            build_page(src, pg["t"], pg.get("b"), s["color"], os.path.join(d, f"{i}.webp"))
        if not ok:
            continue
        cover = os.path.join(d, "cover.webp")
        build_cover(src_for(s["id"], 1), s["title"], s["cat"], s["color"], cover)
        im = Image.open(cover)
        im.resize((330, int(im.height * 330 / im.width)), Image.LANCZOS).save(
            os.path.join(d, "thumb.webp"), "WEBP", quality=72, method=6)
        pages = [{"t": pg["t"], "b": pg.get("b"), "img": f"img/{s['id']}/{i}.webp",
                  "audio": ""} for i, pg in enumerate(s["pages"], 1)]
        live.append({"id": s["id"], "title": s["title"], "cat": s["cat"], "emoji": s["emoji"],
                     "color": s["color"], "moral": s["moral"],
                     "cover": f"img/{s['id']}/cover.webp", "thumb": f"img/{s['id']}/thumb.webp",
                     "pages": pages})
        added += 1
        print("added", s["id"])
    out = "/* auto-generated by build.py — do not edit */\nvar STORIES=" + \
          json.dumps(live, ensure_ascii=False, indent=1) + ";\n"
    open(BASE + "/stories.js", "w").write(out)
    print("stories", len(live), "pages", sum(len(s["pages"]) for s in live), "added", added)
    if not added:
        print("مفيش حكاية جديدة — وقفت قبل الكوميت")
        return

    # ٣) فيرجن الكاش
    bump_version()

    # ٤) كوميت + رفع (rebase أول لو حد تاني رفع)
    if "--no-push" in sys.argv:
        print("no-push: بنيت محليًا بس")
        return
    if not os.path.exists(PAT):
        print("مفيش توكن — شغّل: tools vault write-file --name 'GitHub PAT' --key password --return-channel whatsapp")
        return
    token = open(PAT).read().strip()
    import base64
    auth = "Authorization: Basic " + base64.b64encode(f"x-access-token:{token}".encode()).decode()
    git = lambda *a: subprocess.run(["git", "-c", f"http.extraheader={auth}", *a],
                                    cwd=BASE, capture_output=True, text=True)
    subprocess.run(["git", "add", "-A"], cwd=BASE)
    subprocess.run(["git", "-c", "user.email=elsayed@example.com", "-c", "user.name=Elsayed",
                    "commit", "-q", "-m",
                    f"دفعة حواديت جديدة: {added} حكاية ({len(live)} حكاية / "
                    f"{sum(len(s['pages']) for s in live)} صفحة)"], cwd=BASE)
    git("fetch", "-q", "origin", "main")
    subprocess.run(["git", "-c", "user.email=elsayed@example.com", "-c", "user.name=Elsayed",
                    "rebase", "origin/main"], cwd=BASE, capture_output=True, text=True)
    r = git("push", "-q", "origin", "main")
    print("push", r.returncode, r.stderr.strip()[:200])

    # ٥) تحقق لايف
    print("استنى ~٦٠ ثانية ثم تحقق: curl -s " + SITE + "/stories.js | grep -c '\"id\":'")


def _gather(jobs, one):
    import asyncio

    async def runner():
        await asyncio.gather(*[one(*j) for j in jobs])
    return runner()


def bump_version():
    import re
    p = BASE + "/app.js"
    src = open(p).read()
    m = re.search(r'var ASSET_V = "\?v=(\d+)";', src)
    if m:
        n = int(m.group(1)) + 1
        open(p, "w").write(src.replace(m.group(0), f'var ASSET_V = "?v={n}";'))
        print("ASSET_V ->", n)
    # stories.js في index.html: لازم يتغير عشان الكاش بتاع الـCDN
    ip = BASE + "/index.html"
    isrc = open(ip).read()
    m2 = re.search(r'stories\.js\?v=(\d+)', isrc)
    if m2:
        isrc = isrc.replace(m2.group(0), 'stories.js?v=%d' % (int(m2.group(1)) + 1))
        open(ip, "w").write(isrc)
        print("stories.js?v ->", int(m2.group(1)) + 1)
    p = BASE + "/sw.js"
    src = open(p).read()
    m = re.search(r'const CACHE = "mk-v(\d+)";', src)
    if m:
        n = int(m.group(1)) + 1
        open(p, "w").write(src.replace(m.group(0), f'const CACHE = "mk-v{n}";'))
        print("CACHE ->", n)


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)
    {"prompts": cmd_prompts, "finish": cmd_finish}[sys.argv[1]](sys.argv[2])
