# حالة الإنتاج — آخر تحديث: ١٧ ديسمبر ٢٠٢٦، ١١:٣٠ +03

## لايف
- **٧٥ حدوتة / ٣٧٥ صفحة** على https://hawadit.itqan-ifrs.com — الصوت الجديد (Sadaltager) اتركّب على الـ٧٠ القديمة كلها (٣٥٠ mp3، كوميت 8fa9d1e، ASSET_V=17، sw mk-v19). اتأكد لايف: كل الـ٣٧٥ ملف بيرجعوا 200، و٩ ملفات sha256 مطابق.

## مبني محليًا ومش منشور (فرع `staging-voice-20261217`)
- **٧٩ حدوتة / ٣٩٥ صفحة** في `stories.js` المحلي: زيهم ٤ جديدة كاملة (five-senses, old-house, farm-day, big-bed, wait-for-mom من b6) + (water-cycle, turtle-house, monkey-laugh, sandstorm من b7).
- **صفحاتهم بدون صوت** (`"audio": ""`) — الصوت بييجي من main بصوت Sadaltager.
- ASSET_V محليًا = 20، sw CACHE = mk-v22 (مش منشورين).

## سبب عدم النشر
`tools speak` **main-only**، فالصوت مش من عندي. طلبت من main قرار: (أ) نشر بدون صوت مع إخفاء زرار التشغيل، أو (ب) استنى صوت كل دفعة. **مفيش رد لسه** (قناة agent_message بترجع `object not found` من ١١:١٩ص). لحد القرار مفيش نشر — قاعدة «متحطش حدوتة ناقصة على الموقع».

## تعديلات على السكربتات (اتعملت النهاردة)
- `.gen/mkbatch.py`: TTS بتاع edge-tts **متعطّل** (`if False and jobs`)، `"audio": ""`، و`--no-push` بيبني محليًا بس. `edge_tts` مش متسطّب في الصندوق أصلاً فكان finish هيفشل.
- ملاحظة: `src_for` بيدوّر على `/downloads/mk-<sid>-<n>.png`؛ لو الصورة المصدر اتمسحت والصفحة متبنية قبل كده، finish بيقول NO IMAGE — الحل: أعد توليد الـpng.

## الصور — الحالة بالظبط (٨٧ صورة متولدة النهاردة)
- b6: **كامل** (١٨ صورة + ٧ إعادة توليد لصفحات ١-٢ اللي مصدرها كان ضايع).
- b7: ناقص ٤ — `borrow-return-2`, `borrow-return-4`, `ask-permission-2`, `medicine-care-4`.
- b8: ناقص ٤ — `happy-for-friend-5`, `shapes-hunt-1`, `shapes-hunt-2`, `first-bike-1`.
- b8 باقي ٢٧ صورة موجودة (٣١ من ٣٥). b9/b10/b11 البرومبتات جاهزة في `/tmp/prompts` (٢٢٥ ملف) ومحتاجة توليد.
- **الـ٨ الناقصين فشلوا ٣ مرات كـasync** (status: failed / timed out reading response). جرّبهم foreground واحد واحد.

## الحصة
~٩٥ صورة اتستهلكت النهاردة من ٢١٠ (١٨+٧+٣٥+٣١+٤ محاولات). الباقي ~١١٥ → b9 (٣٥) + b10 (٣٥) + b11 (٣٥) = ١٠٥.

## خط النشر لما القرار يوصل
1. أعد توليد الـ٨ الناقصين → `python3 .gen/mkbatch.py finish .gen/b8.json --no-push` (بيضيف ٧ حواديت = ٨٦).
2. لو (ب): ابعت لـmain نصوص الدفعة، استقبل mp3، ركّبهم بـ`.gen/install_voice.py` + سكربت يحدّد `pages[i].audio`.
3. ارفع على main (توكن في `/home/sandbox/.vault/github-pat-39b78a/password`، وجرّبت push --dry-run بنجاح)، ثم تحقق لايف.

## درس مهم (١١:٣٣ص) — البرومبتات الطويلة بتفشل
الـ٨ اللي فشلوا ٣-٤ مرات كانوا **برومبتات طويلة** (~٦٠٠+ حرف) وكل مرة `daemon response timed out`. لما قصّرتهم لـ~٤٥٠ حرف (ستايل مختصر + Characters + Scene مختصر) نجحوا فورًا. النسخ المختصرة في `/tmp/pshort/<sid>-<n>.txt`.
- `borrow-return-2` و`shapes-hunt-1` اتولدوا بالنسخة المختصرة.
- ملاحظة جودة: `shapes-hunt-1` فيها ساعة بحروف وأرقام في الخلفية رغم «no text» — تراجع بالعين قبل النشر، ولو مش مقبولة أعد توليدها.
