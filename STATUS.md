# حالة موقع مملكة الحواديت — ١٨ ديسمبر ٢٠٢٦، ٦:٠٧ص

## الأرقام دلوقتي
- **١٥٣ حدوتة لايف** على https://hawadit.itqan-ifrs.com (٧٠ كانوا الصبح ١٧ ديسمبر).
- **٩٤ حدوتة بصوت Sadaltager كامل**، **٥٩ بدون صوت = ٢٩٥ صفحة**.
- **قايمة الصفحات الناقصة صوت:** `.gen/audio-needed.csv` (story_id, title, page, text).
  رابط مباشر: https://raw.githubusercontent.com/Elsayed1334/mamlakat-alhawadit/main/.gen/audio-needed.csv

## اللي متبقّي
- صور: b21 ناقصها ١٢ صورة، وb22 (٥ حدوتات) وb23 (٥ حدوتات) مكتوبين ومستنيين صور — إجمالي ٦٢ صورة.
- الحصة: ٢١٠ صورة/يوم، بتتجدد نص الليل بتوقيت الرياض (خلصت ٤:٠٧ص).
- بعد كده: كتابة دفعات جديدة لحد ١٠٠٠ (المكتوب الحالي ١٦٨ حدوتة).

## قواعد لازم تتنفّذ
- `tools speak` **main-only** — أي صوت جديد لازم يجي من main.
- البرومبت الطويل بيرجع timeout: قصّره لـ~٤٥٠ حرف، **ولازم** يفضل فيه
  `Modern-day Egyptian characters ... CONTEMPORARY modern Egyptian clothes ... NOT ancient Egyptian, no hieroglyphs`
  وإلا الصورة تطلع فرعونية (حصلت واترفضت).
- مفيش حدوتة تتنشر بدون ٧ صور (٥ صفحات + cover + thumb). الصوت بيتحدد بـ`.gen/set_audio.py` من وجود الملف.
- بعد كل نشر: `mkbatch.py finish .gen/bN.json --no-push` ثم `set_audio.py` ثم commit + push على main، وتحقق لايف.

## مشكلة القناة
`tools agent_message send` لـmain بيرجع `object not found` من ١٧ ديسمبر ٢:٠٥م (~٥٠ محاولة، بمرفق وبدون).
رسايل main بتوصل للوكيل عادي. القايمة محفوظة في الريبو عشان تفضل متاحة.

## تفاصيل التشغيل الكاملة
`.gen/STATE.md` (سجل كل جولة + دروس + أرقام).
