#!/usr/bin/env python3
"""تركيب أصوات راوي جديدة على الموقع.

  python3 .gen/install_voice.py <مجلد_المصدر>            # معاينة فقط
  python3 .gen/install_voice.py <مجلد_المصدر> --commit    # تركيب ورفع

المصدر: ملفات باسم <story-id>-<n>.mp3 أو .wav (n = 1..5)
كل ملف بيتحول لـ audio/<story-id>-<n>.mp3 بنفس سلسلة الصوت الحالية،
وبعدين ASSET_V والكاش بيزيدوا والريبو بيترفع.
"""
import base64, glob, json, os, re, subprocess, sys

BASE = "/downloads/mamlakat"
AUD = BASE + "/audio"
PAT = "/home/sandbox/.vault/github-pat-39b78a/password"
AF = "highpass=f=85,treble=g=2.5:f=3000,loudnorm=I=-16:TP=-1.5:LRA=9"


def dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", p], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except Exception:
        return 0.0


def main():
    src = sys.argv[1]
    commit = "--commit" in sys.argv
    files = sorted(glob.glob(src + "/*.mp3") + glob.glob(src + "/*.wav"))
    if not files:
        print("مفيش ملفات في", src)
        return
    done, bad = [], []
    for f in files:
        m = re.match(r"^(.+)-(\d+)\.(mp3|wav)$", os.path.basename(f))
        if not m:
            bad.append((f, "الاسم مش <sid>-<n>"))
            continue
        sid, n = m.group(1), m.group(2)
        if not os.path.exists(os.path.join(BASE, "img", sid)):
            bad.append((f, "حكاية مش موجودة: " + sid))
            continue
        d = dur(f)
        if d < 1.5 or d > 90:
            bad.append((f, "مدة غريبة %.1fs" % d))
            continue
        if commit:
            out = "%s/%s-%s.mp3" % (AUD, sid, n)
            tmp = out + ".tmp.mp3"
            r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", f, "-af", AF,
                                "-c:a", "libmp3lame", "-b:a", "64k", "-ar", "24000", "-ac", "1", tmp])
            if r.returncode != 0 or os.path.getsize(tmp) < 3000:
                bad.append((f, "فشل التحويل"))
                continue
            os.replace(tmp, out)
        done.append(("%s-%s" % (sid, n), round(d, 1)))

    print("جاهز للتركيب:", len(done))
    for x in done[:80]:
        print("  ", x)
    if bad:
        print("مرفوض:", len(bad))
        for f, why in bad[:20]:
            print("  ", os.path.basename(f), "-", why)

    live = json.loads(open(BASE + "/stories.js").read().split("var STORIES=")[1].rstrip().rstrip(";"))
    missing = []
    for s in live:
        for i in range(1, len(s["pages"]) + 1):
            p = "%s/%s-%d.mp3" % (AUD, s["id"], i)
            if not (os.path.exists(p) and os.path.getsize(p) > 3000):
                missing.append("%s-%d" % (s["id"], i))
    print("صفحات لسه من غير صوت:", len(missing), missing[:15])

    if commit and done:
        p = BASE + "/app.js"
        s = open(p).read()
        m = re.search(r'var ASSET_V = "\?v=(\d+)";', s)
        if m:
            n = int(m.group(1)) + 1
            open(p, "w").write(s.replace(m.group(0), 'var ASSET_V = "?v=%d";' % n))
            print("ASSET_V ->", n)
        p = BASE + "/sw.js"
        s = open(p).read()
        m = re.search(r'const CACHE = "mk-v(\d+)";', s)
        if m:
            n = int(m.group(1)) + 1
            open(p, "w").write(s.replace(m.group(0), 'const CACHE = "mk-v%d";' % n))
            print("CACHE ->", n)
        token = open(PAT).read().strip()
        auth = "Authorization: Basic " + base64.b64encode(("x-access-token:" + token).encode()).decode()
        subprocess.run(["git", "add", "-A"], cwd=BASE)
        subprocess.run(["git", "-c", "user.email=elsayed@example.com", "-c", "user.name=Elsayed",
                        "commit", "-q", "-m", "صوت راوي جديد: %d ملف" % len(done)], cwd=BASE)
        subprocess.run(["git", "-c", "http.extraheader=" + auth, "fetch", "-q", "origin", "main"], cwd=BASE)
        subprocess.run(["git", "-c", "user.email=elsayed@example.com", "-c", "user.name=Elsayed",
                        "rebase", "-q", "origin/main"], cwd=BASE)
        r = subprocess.run(["git", "-c", "http.extraheader=" + auth, "push", "-q", "origin", "main"],
                           cwd=BASE, capture_output=True, text=True)
        print("push rc=", r.returncode, r.stderr.strip()[:200])


if __name__ == "__main__":
    main()
