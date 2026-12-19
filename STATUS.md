# حالة الموقع — ١٩ ديسمبر ٢٠٢٦، ١٢:٤٨ ص

## الأرقام
- لايف: **١٩٧ حدوتة**، كلها بصوت ملف واحد (`audio/<id>.mp3`)
- مبني ومستني صوت: **٠**
- إجمالي مكتوب: **١٩٧ حدوتة** (كلهم لايف)
- صور مستهلكة النهاردة: **٢٠٧** من ٢١٠ (الحصة خلصت؛ تفتح ١٢ بالليل)

## قواعد ثابتة
1. مفيش حدوتة تنشر من غير: ٥ صور كاملة + ملف صوت واحد. البوابة: `python3 .gen/gate.py`
2. `stories.js` بيتكتب من `gate.py` (بس اللي عنده صوت)، و`stories_full.json` هو الأصل الكامل.
3. الصوت من مين (mp3 لكل حدوتة بنفس اسم `audio-text/<id>.txt`). `speak` مش متاح للتاسك.
4. لو الملف WAV باسم mp3: حوّله بـffmpeg (libmp3lame 96k مونو 44100).
5. برومبت الصور ~٤٥٠ حرف وفيه: modern Egyptian characters, contemporary clothes, NOT ancient Egyptian, no pharaoh costume, no hieroglyphs, no text.
6. لو مشهد رفض «daemon response timed out» مرتين: **غيّر وصف المشهد** مش تعيد نفس البرومبت (ده اللي حل المشكلتين).
7. النشر: finish --no-push → gate.py → commit → rebase → push → تحقق ٢٠٠ + عدد stories.js اللايف.
8. بعد كل نشر: سطر واحد لمين (العدد اللايف + الصور المستهلكة).

## جاهز لليلة ٢٠ ديسمبر
b30 (call-grandma, litter-bin, wait-bus, water-animals, extra-change) · b31 (first-swim, sleep-alone, carry-books, invite-alone, no-waste-food) · b32 (knock-door, hold-door, bird-nest, cover-mouth, fruit-snack) · b33 (tap-water, homework-first, read-book, try-again, share-notes) · b34 (thank-driver, body-safety, meal-together, spend-wise, help-mother-shop) = **٢٥ حدوتة / ١٢٥ صورة** جاهزة للصور.

## الواك
- `wakeschedule-01MA5HTEGDDB3Q9FHK3ZW9SPZT` ١٢:٥٤ص: كمّل b28 وولّد صوره.

## ملفات مهمة
`.gen/b2N.json` (الحدوتات) · `.gen/stories_full.json` (كل الحدوتات) · `audio-text/` (نص الراوي) · `.gen/gate.py` (بوابة النشر) · `.gen/wave.sh` في صندوق الأدوات (توليد صور بدفعات).
