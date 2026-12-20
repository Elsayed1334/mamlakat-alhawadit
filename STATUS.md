# حالة الموقع — ٢٠ ديسمبر ٢٠٢٦، ١٢:٣٥ ص

## الأرقام
- لايف: **٢٣٧ حدوتة**، كلها بصوت ملف واحد (`audio/<id>.mp3`)
- مبني ومستني صوت: **٠**
- إجمالي مكتوب: **٢٣٧ حدوتة** · الفجوة للألف: **٧٦٣**
- صور مستهلكة النهاردة: **٢٠٠** من ٢١٠ (باقي ١٠ — وقفت)

## الدورة اللي شغالة
1. حدوتة جديدة → `.gen/bNN.json` (٥ صفحات: `t` نص، `b` سطر بارز اختياري، `p` وصف مشهد إنجليزي).
2. `python3 .gen/mkbatch.py prompts .gen/bNN.json` → /tmp/prompts.
3. الصور: من صندوق الأدوات بـ`tools image create` بدفعات ١٢–١٣، والصور بتنزل `/downloads/mk-<id>-<n>.png`.
4. `python3 .gen/mkbatch.py finish .gen/bNN.json --no-push` (محتاج `/tmp/fonts/*.ttf` من `fonts/`).
5. `python3 .gen/gate.py` — بينشر بس اللي عنده صوت.
6. نصوص الصوت: `audio-text/<id>.txt` (عنوان + ٥ صفحات) تتبعت لمين كـattachments.
7. mp3/WAV يرجع → `audio/<id>.mp3` (WAV يتحول ffmpeg libmp3lame 96k مونو) → gate → commit → rebase → push → تحقق ٢٠٠ + عدد stories.js اللايف.

## قواعد ثابتة
- مفيش حدوتة تنشر من غير ٥ صور كاملة + ملف صوت واحد.
- الصوت من مين فقط (`speak` main-only). Sadaltager بنبرة حكواتي مصري هادي.
- برومبت الصور ~٤٥٠ حرف وفيه modern Egyptian clothes / NOT ancient Egyptian / no text.
- مشهد بيرفض مرتين «daemon response timed out» → **غيّر وصف المشهد**، متعيد نفس البرومبت.
- الموقع اللايف بيتأخر ١–٤ دقايق بعد الـpush؛ اتأكد من GitHub raw قبل ما تقلق.
- سطر واحد لمين بعد كل نشر: العدد اللايف + الصور المستهلكة النهاردة.

## جاهز لليلة ٢١ ديسمبر (٣٠ حدوتة / ١٥٠ صورة)
b38 (share-toy, noise-neighbor, help-dad, polite-refuse, clean-shoes) — **صوتهم جاهز** · b39 (sleep-early-school, honest-grade, help-elder-street, keep-secret, wash-veg) — **صوتهم جاهز** · b40 (help-clean-yard, share-umbrella-2, ask-teacher, save-money-toy, help-dishes) · b41 (lost-money, no-phone-night, help-sick-friend, clean-bag, help-neighbor-key) · b42 (brave-doctor, help-old-book, polite-bus, no-argue-price, wash-after-toilet) · b43 (say-thanks-food, no-laugh-fall, use-tissue, help-carry-bags, no-litter-window).
كل النصوص اتبعتت لمين للصوت.

## الواك
- `wakeschedule-01MA5JKFW5NV2SBDDJCJ3GXBY6` قديم — بيتجدد كل يوم ١٢:١٠ص.
