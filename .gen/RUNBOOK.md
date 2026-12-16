# تشغيل دفعة حواديت جديدة (runbook)

الهدف: زيادة الحكايات على hawadit.itqan-ifrs.com لحد ١٠٠٠ بدون كسر أي حكاية قديمة.

## إعداد صندوق جديد (كل جولة بتبدأ من صفر)
```
cd /downloads && git clone -q --depth 1 https://github.com/Elsayed1334/mamlakat-alhawadit.git mamlakat
mkdir -p /tmp/fonts && cp /downloads/mamlakat/fonts/*.ttf /tmp/fonts/
pip install -q edge-tts
# من صندوق الأدوات: tools vault write-file --name 'GitHub PAT' --key password --return-channel whatsapp
```
التوكن بيظهر في صندوق العمل على `/home/sandbox/.vault/github-pat-39b78a/password`.

## الخطوات
1. اكتب ملف الدفعة `.gen/bN.json` (٥ حكايات): id, title, cat, emoji, color, moral, chars, pages[{t,b?,p}].
   - `cat` من: قيم وأخلاق / تعليمي / مغامرات / حيوانات / قصص قبل النوم.
   - ٥ صفحات، نص عربي بسيط بالعامية المصرية، فقاعة `b` قصيرة اختيارية، وصف مشهد `p` بالإنجليزي بدون أي نص في الصورة.
   - افحص مفيش تكرار في العنوان أو المعنى مع الحكايات الموجودة.
2. `python3 .gen/mkbatch.py prompts .gen/bN.json` → يكتب البرومبتات في /tmp/prompts ويطبع أوامر الصور.
3. من صندوق الأدوات: شغّل أوامر الصور. **بحد أقصى ١٦ مهمة متوازية**، وأطلقها في المقدمة (من غير `&`) لأن المهام اللي بتتبعت في الخلفية بتضيع.
4. اللي فشل (دايمن timeout) بيتعاد؛ لو نسبة الفشل عالية في الجولة، وقّف الجولة.
5. `python3 .gen/mkbatch.py finish .gen/bN.json` → صوت + طبع النص + stories.js + فيرجن الكاش + كوميت + rebase + رفع.
6. تحقق لايف بعد ~٦٠ ثانية: عدد الحكايات في `stories.js` + أحجام الأصول + `ASSET_V`.
7. شوف ٢-٣ صفحات بالعين قبل ما تعتبر الدفعة خلصت.

## قواعد الجودة (من المستخدم)
- الجودة أهم من السرعة. حكاية ضعيفة أو مكررة = متتنشرش.
- أي خطأ عربي أو صورة مش مفهومة = متتنشرش.
- مفيش أي كود إعلانات.
- بلاغ للمستخدم كل ٢٥ حدوتة.

## ملاحظات تقنية
- مولد الصور: ٢٠-٢٥ ثانية للصورة، ونسبة فشل ~٥٠٪ تحت التوازي الكامل — البرومبت القصير (~٥٠٠ حرف) بينجح أكتر.
- الصوت: edge-tts بصوت ar-EG-SalmaNeural + loudnorm. ٢٥ صفحة في ~١٥ ثانية.
- الصور المصدر بتتولد في `/downloads/mk-<sid>-<n>.png` وبتتحول لـ webp في `img/<sid>/`.
- القياس الحالي: ~١.٦٤ ميجا للحكاية → ١٠٠٠ حكاية ≈ ١.٦ جيجا. حد GitHub Pages المنشور ١ جيجا، فالخطة نقل `img/` و`audio/` لريبو `hawadit-media` + jsDelivr عند ~٥٠٠ حكاية.

## نقل البرومبتات بين الصندوقين
صندوق الأدوات هو اللي بيشغّل `tools image create`، والملفات بتتنقل من صندوق الأدوات لصندوق العمل بس (مش العكس). فالطريقة الأسرع:
1. اكتب ملف الدفعة في صندوق الأدوات (`/tmp/bN.json`) وولّد منه البرومبتات هناك بنفس STYLE اللي في `mkbatch.py`.
2. `tools workspace put --path /tmp/bN.json` ثم انسخه في `.gen/bN.json` عند البناء.
3. أو: `python3 .gen/mkbatch.py prompts .gen/bN.json` في صندوق العمل، وابعت كل ملف برومبت لصندوق الأدوات.

## أسرع طريقة للصور (مجرّبة)
`tools image create` بيقبل `--prompt-file` بمسار في **صندوق العمل** كمان، مش بس صندوق الأدوات:
```
python3 .gen/mkbatch.py prompts .gen/bN.json      # يكتب /downloads/prompts/*.txt في صندوق العمل
# من صندوق الأدوات، من غير أي نقل ملفات:
tools image create --aspect-ratio 3:4 --image-size 1K --model-mode fast \
  --output-filename mk-<sid>-<n>.png --prompt-file /downloads/prompts/<sid>-<n>.txt --json --async img-<sid>-<n>
```
كده مفيش داعي لنقل البرومبتات بين الصندوقين.
