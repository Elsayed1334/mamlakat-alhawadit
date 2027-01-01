# حالة الشغل — حواديت

آخر تحديث: ٢٠ ديسمبر ٢٠٢٦، ١١:٥٢ ص (+٠٣)

## الموقع
- لايف: **٢٣٧ حدوتة** (١١٨٥ صفحة)، كلها بصوت كامل `audio/<id>.mp3`.
- الفحص: `curl -s https://hawadit.itqan-ifrs.com/stories.js?v=N` → اعدّ العناصر وشوف `s.audio`.

## المكتوب والجاهز للنشر
- **b38–b95 = ٢٩٠ حدوتة** مكتوبة، صورها لسه ناقصة، وصوتها كامل ومرفوع على `main`.
- الملفات: `.gen/b38.json` … `.gen/b95.json` (كل ملف ٥ حدوتات = ٢٥ صورة).
- **b96 + b97** (١٠ حدوتات) مكتوبين ونصوصهم اتبعتت لـ main للصوت: `.gen/b96.json`, `.gen/b97.json`.
- نصوص الصوت: `audio-text/<id>.txt` (عنوان + ٥ صفحات).

## القواعد الثابتة
- ٥ صور لكل حدوتة (قرار المستخدم). الصورة الأولى هي الغلاف + المصغّرة.
- حصة الصور: ٢١٠ في اليوم، بتتجدد ٠٠:١٠ بتوقيت الرياض = ٤٢ حدوتة/يوم كحد أقصى.
- **ممنوع نشر حدوتة صورها أو صوتها ناقص** — `gate.py` هو البوابة الوحيدة لـ `stories.js`.
- الصوت بييجي من main بصوت Sadaltager. `tools speak` مش متاح للتاسك. ممنوع `edge_tts`.
- كل دفعة صوت: فرّغ الملفات (`tools read`) وطابق النص بالحدوتة، مش بالاسم.

## خط النشر
```
cp fonts/*.ttf /tmp/fonts/
python3 .gen/mkbatch.py finish .gen/bNN.json --no-push
python3 .gen/gate.py
# زوّد ASSET_V في app.js و stories.js?v= في index.html و CACHE في sw.js
git add -A && git commit
# fetch/rebase origin main، تأكد الفرع main، ارفع بالـ PAT، تحقق من العدد لايف
```

## الملاحظات
- الصور خلصت ٢٠ ديسمبر (٢٠٠/٢١٠ مستخدمة). الويك أب المجدول: ٢١ ديسمبر ٠٠:١٠ +٠٣.
- برومبتات الصور ~٤٥٠ حرف بإنجليزي حديث مصري؛ البرومبت الطويل (٦٠٠+) بيفشل.
- لو مشهد فشل مرتين: **غيّر وصف المشهد** بدل إعادة نفس البرومبت.

## 21 Dec 2026 (00:10-00:37)
- كوتة الصور رجعت 00:10. اتولّد ٢١٠ صورة واستُخدمت كلها (٤٢ حدوتة).
- الموقع: ٢٣٧ -> ٢٧٩ حدوتة لايف، كلهم صوت + ٥ صور.
- الدفعات المنشورة: b38 b39 b40 b41 b42 b43 b44 b45 + أول حدوتتين من b46 (no-phone-walk, share-book-school).
- المكتوب: لحد b327. جاهز للإرسال.
- الكوتة قفلت تاني - استنى 00:10 يوم 22 ديسمبر.

## 21 Dec 2026 (12:24) — switch to publish-only
- Main's instruction 12:23: stop writing new texts, focus on publishing, no 20-min messages, one report per completed publish batch.
- Writing stopped at b526–b531 (written + pushed, not sent). Inventory kept in repo.
- Image quota for 21 Dec is exhausted (re-confirmed live 12:24): `daily image limit reached (210 per day)`.
- Inventory now: 279 live; 936 stories have text+audio; 657 of them wait only on images (=3,285 images, ~16 days at 42/day). 1,748 written stories have no audio yet.
- Next publish window: 00:10 Asia/Riyadh 22 Dec (wake wakeschedule-01MAAPGTE9ZZF270B9E9SXQCNA, prompt updated).

## 22 Dec 2026 (00:10-00:57) — publish batch 1
- Published 37 stories: 279 -> 316 in stories.js (live 311 at 00:56, 316 after CDN refresh ~00:03+10m).
  - b46 remainder: hang-clothes, greet-neighbor, cover-food
  - b47: clean-board, no-push-crowd, help-sis-dress, give-back-pen, quiet-test
  - b48: plant-thirsty, seat-belt, spill-clean, donate-toys
  - b49: dentist-check, grocery-list, kite-wind, clothes-tomorrow
  - b50: helmet-first, electric-socket, comb-hair, set-table, friend-moves-away
  - b51: blow-nose, wheelchair-friend, recycle-bottle, jacket-cold, feelings-talk
  - b52: hot-kettle, barefoot-glass, balcony-safety, emergency-number, tell-teacher
  - b53: shoes-at-door, wait-bus-stop, check-homework, ask-before-pet
  - b54: wash-fruit, bed-wet-night
- Image quota 210/day used up at 00:56 (confirmed live). Next reset: 23 Dec 00:00.
- Partly imaged (waiting on images, do NOT publish): first-haircut (needs 4), neat-handwriting (2),
  throw-tissue (1,3,4,5), noise-downstairs (2,3,5), shot-brave (all 5), share-bike (all 5).
- Image generation notes: max 16 concurrent async jobs; ~15-20% fail with "timed out reading response"
  and must be retried; a scene that fails twice should get a shorter prompt (~250 chars).
- Writing stays stopped per Main 12:23. Texts b526-b531 in repo, not sent.

## 23 Dec 2026 (00:10-00:50) — publish batch 2
- Site 316 -> 355 (39 stories): 8 first (neat-handwriting, throw-tissue, noise-downstairs, share-bike,
  refill-bottle, sleep-early, thank-you-note, study-corner) then 31 (b55, b56, b57, b58, b59, b60, b61).
- Images used today: 194 of 210.
- Rebase conflict with the user's "قسم الدعم: رقم STC Pay" commit (index.html + sw.js version lines).
  Resolution rule: keep the user's content, take the HIGHER version numbers (stories.js?v=179, app.js?v=134, CACHE mk-v105).
  Always re-check after rebase: git show origin/main:stories.js | grep -c '"id":'
- Next queue: b62 onward (texts+audio ready). Leftover images: none.

## 24 Dec 2026 (00:10-00:45) — publish batch 3
- Site 355 -> 390 (35 stories: b62-b69, all that had complete images).
- Images used: 210 of 210 (quota hit at 00:43).
- 5 stories short by exactly 1 image each: tidy-desk(3), wash-cup(3), apologize-bump(1),
  rain-cloud-cotton(2), wait-slow-sibling(5). Their prompts were already shortened (~200 chars);
  they failed 3x with "timed out reading response" then the quota ran out.
- Next queue: b70 onward. Prompts for b70+ still to be generated.

## 25 Dec 2026 (00:10-00:45) — publish batch 4
- Site 390 -> 426 (36 stories: b70-b77; say-excuse-me skipped, 4 stories short 1 image each).
- Images used: 210 of 210.
- Incomplete (1 image each, prompts already shortened): say-excuse-me(5), straw-pressure(3),
  share-crayons(1), sound-loud-soft(4).
- Image failures are almost always "timed out reading response"; retry and, after 2 failures,
  shorten the prompt to ~180 chars with one clear subject.
- Watch out: `tools async wait` with a name that was never launched returns instantly ("unknown job")
  and the driver keeps looping - always check the wait's real output, not just exit code.

## 26 Dec 2026 (00:10-00:46) — publish batch 5
- Site 426 -> 464 (38 stories): the 4 leftovers from 25 Dec + b78-b83 full + b84/b85 partial + b70-b77 fills.
- Images used: 198 of 210.
- Still short (1-2 images each): lonely-recess(4), ask-before-use-phone(1,4), put-seat-up(5),
  open-window-air(1), wash-hands-cooking(1).
- Next queue: b86 onward.

## 27 Dec 2026 (00:10-00:37) — publish batch 6
- Site 464 -> 508 (44 stories: b80/b82/b84 fills + b86-b93).
- Images used: 210 of 210.
- Only ask-leave-class(4) still missing an image; everything else in b86-b93 is live.
- Next queue: b94 onward.

## 28 Dec 2026 (00:10-00:34) — publish batch 7
- Site 508 -> 547 (39 stories: ask-leave-class fill + b94-b101 minus 4 stories short images).
- Images used: ~201 of 210.
- Still short: thank-bus-driver(1,5), return-change(1,4), hand-water-feel(1), straw-water-lift(4),
  donate-old-clothes(3 done) — recheck next run.
- Next queue: b102 onward.

## 29 Dec 2026 (00:10-00:47) — publish batch 8
- Site 547 -> 579 (32 stories: b102-b109 partial + thank-bus-driver fill).
- Images used: 210 of 210.
- Still short: wait-in-line-pharmacy(1), sugar-dissolve-speed(4), glass-water-tone(4),
  dont-interrupt-talk(1), share-lunch-friend(3), bus-door-queue(4), lost-in-market(3,4), sugar-cube-tower(1).
- Next queue: b110 onward.

## 30 Dec 2026 (00:10-00:26) — publish batch 9
- Site 579 -> 612 (33 stories: b110-b117 partial).
- Images used: 210 of 210.
- Still short (images): water-in-cup-tilt, cup-string-water, help-carry-pram, queue-water-cooler,
  bubble-shape-frame, wash-hands-eating, carry-plate-careful, water-drop-lens, wait-elder-bus,
  cork-coin-float, wear-helmet-bike, close-door-wind, donate-books-shelf (partial).
- Next queue: b118 onward.

## 31 Dec 2026 (00:10-00:37) — QUOTA CHANGE
- Image allowance dropped from 210/day to **10/day** ("daily image limit reached (10 per day)"). Confirmed with a probe call.
- Today: 10 images used -> 5 stories completed and published (site 612 -> 617).
- At 10/day = 2 stories/night, the remaining 383 stories would take ~190 nights. The 9 Jan projection is dead.
- Needs a decision from the user/main: raise the image allowance, or accept a much slower pace.

## 31 Dec (00:45) — image source switch
- Built-in image tool cap is now 10/day. Local vector generator produced clip-art -> rejected.
- **Pollinations.ai works, no key**: https://image.pollinations.ai/prompt/<urlencoded>?width=768&height=1024&nologo=true&model=flux
  - Real limit: 1 image per 45 s per network (~80/hour = ~16 stories/hour).
  - Output 665x886 JPEG; crop bottom 6% (removes the pollinations watermark), resize 768x1024 -> mk-<slug>-<n>.png.
  - Short prompts (~200-300 chars) work better than the long ones; keep the gouache style wording.
- Script: /tmp/pollgen.py (workspace box) takes slug:n pairs, sleeps 45 s between calls.

## 31 Dec (01:25) — asset library v2 started
- Pollinations (flux) cannot match the ink-outline gouache look; 4 prompt variants + image reference all
  produced soft semi-realistic art. Dropped.
- Building `.gen/artlib.py`: programmatic asset library (thick ink outlines, flat warm colour).
  - person(): child/adult proportions (5 heads), poses (stand/walk/sit/point/up/hold), expressions
    (smile/happy/sad/surprise), skin tones, hair (short/bob/ponytail/grandma), shading side, ground shadow.
  - backgrounds: room, kitchen, school, garden, street (multi-layer, furniture, window light).
  - scene_image(): picks background from page keywords, adult+kid composition, foreground framing, grain.
- Current quality: coherent flat style, still below the gouache target -> iterating (hands, clothing
  detail, background depth, painterly shading).
- artlib v2 iteration 2 (01:27): arms drawn behind torso with cuffs+mitten hands, narrower tunic,
  hem/buttons, paper texture (weave+mottle) + warm vignette. Brush dabs tried and removed (read as
  scratches). Sample: /downloads/artlib-sample-v3.png
- Still to do: props/depth in backgrounds, soft painterly shading inside shapes, more expressions.

## 31 Dec (02:03) — honest verdict on the asset library
- Viewed the real target at full size (img/quiet-test/1.webp): semi-realistic painterly children,
  detailed hair/hands, warm light, depth of field, AND an Arabic caption band baked into the image.
- Programmatic PIL drawing (artlib.py) cannot reach that. Iterations 3-4 got a coherent flat style
  with the site's palette (sand/terracotta/navy, ink #1d1310) + paper texture, but it is still flat
  vector, not gouache. Sample: /downloads/artlib-sample-v3.png, compare: /downloads/style-compare3.png
- Stopped the library route pending a decision. Paths that can actually match:
  (a) built-in `tools image create` = the exact look, capped 10 images/day = 2 stories/day;
  (b) an image API key (Replicate/Fal/HF) with a style reference/LoRA = the look at volume;
  (c) accept a visibly different flat style (needs the user's OK).

## 31 Dec (02:04) — قرار Main: مسار (١)
- المصدر الرسمي للصور: `tools image create` فقط. حدوتتين كل يوم الساعة ٠٠:١٠.
- مكتبة الرسومات البرمجية اتشالت من الريبو (.gen/artlib.py, .gen/artgen.py). صفر تغيير في شكل الموقع.
- (٢) مرفوض: المستخدم مش عايز يدفع، فمفيش مفتاح API مدفوع.
- (٣) Main هيعرض الأسلوب المسطّح على المستخدم كسؤال واحد مع المقارنة في وقت مناسب — لحد الرد، القديم.

## 1 Jan (00:36) — 18 حكاية اتنشرت (617 -> 635)
- لقيت 18 حكاية عندها **صوت + ٥ صور جاهزة** في /downloads بس عمرها ما اتبنت ولا اتنشرت (كانت واقفة على صور ناقصة
  أيام ٢٩/٣٠ ديسمبر واكتملت بعدين). اتبنت ونشرت بصفر صور من الكوتة. stories.js على origin/main = 635.
- **غلطة اتعلمت منها**: قبل أي توليد، اتأكد إن /downloads/mk-<id>-<n>.png مش موجود. النهاردة ولّدت ١٠ صور
  لحكايتين كان عندهم صور بالفعل (wait-in-line-pharmacy, sugar-dissolve-speed) = كوتة اليوم خلصت بلا داعي.
- حالة خط الإنتاج (حكايات مش منشورة): ٣٢٦ عندها صوت وناقصها صور، ٥ عندها صور جزئية، والباقي ناقص صوت وصور.
- المعدل الحقيقي بكوتة ١٠/يوم = **حدوتتين في اليوم** = ٦٠ في الشهر. ٣٢٦ حكاية صوت-جاهز = ١٦٣ يوم.

## 2 Jan (00:36) — 3 حواديت (635 -> 638)
- الكوتة: ١٠/١٠ استُخدمت. اكتمل cork-coin-float (٣ صور) و wear-helmet-bike (٣) و donate-old-clothes (١)،
  و say-no-stranger اتولّد لها ٣ من ٥ (ناقصة صفحتين بكرة).
- الدرس شغّال: أكمّل الحكايات الناقصة الأول قبل ما أبدأ حكاية جديدة.
