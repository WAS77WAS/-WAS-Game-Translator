# Arabic meaning review – Beta 8 follow-up

[CPU experiment](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49770267669) at fe8bd33, before the new rules. Assistant linguistic review of all 96 full outputs against source and preceding turns. No keyword scoring. 2 = faithful, usable Arabic. 1 = recognizable core with limited loss or awkward phrasing. 0 = unusable, missing, or materially changed meaning. This small subjective sample needs independent native review. No GPU or game inference conclusions.

|Run|Model|Prompt|Points / 48|Median seconds including first request in sample|
|---|---|---|---:|---:|
|A|1.7B|baseline|6|1.0620|
|B|1.7B|subtitle|10|0.7645|
|C|4B Instruct|baseline|26|1.2580|
|D|4B Instruct|subtitle|23|2.3885|

Retain the production baseline for now. The faster small-model candidate still fails critical cases. The larger model also misses common idioms. Separate CPU runners and one pass per condition cannot establish a speed ranking. No final selection. Reserve new hidden examples for the next comparison because these examples informed changes.

|Case|A|B|C|D|Reason|
|---|---|---|---|---|---|
|1|1|1|1|1|Past belief shifts to present or loss verb is malformed.|
|2|0|0|1|2|Silence or talking instead of anger in A/B, wrong preposition in C.|
|3|0|0|1|2|Untranslated comparison in A/B, awkward noun phrase in C.|
|4|0|2|2|2|Mixed script in A. Other versions use a plausible masculine listener, unspecified.|
|5|0|1|0|0|B adds a hand and misses feminine agreement. C/D say separate.|
|6|0|0|1|0|C preserves pretending despite grammar. D turns it into hinting.|
|7|1|1|1|1|Literal praise leaves the sarcastic cue weak.|
|8|0|1|0|0|Only B conveys rain again with some sense of luck.|
|9|0|0|1|1|C/D preserve farewell with unnatural regret or quoting.|
|10|0|0|2|2|C/D preserve disbelief and return, A/B distort the beneficiary.|
|11|0|0|1|1|C/D preserve conditional crying with rough syntax.|
|12|1|1|2|2|All convey protest, A bureaucratic and B ungrammatical.|
|13|0|1|1|0|A/D refer to leaving her without her. B/C use awkward verbs.|
|14|0|0|0|0|All lose the idiomatic fright or invent intent.|
|15|0|0|2|2|Wrong language or direction in A/B.|
|16|0|0|1|1|A/B change obligation to readiness. C adds a building.|
|17|0|0|0|0|Wrong movement, time or actor despite some correct feminine pronouns.|
|18|0|0|2|1|C resolves the key, D suggests keeping rather than leaving.|
|19|1|1|2|1|Agreement lost in A/B, tense changes in D.|
|20|0|0|1|1|C vague, D conveys present lack of fear but weak change over time.|
|21|0|1|2|0|D changes the returning person. B is colloquial but understandable.|
|22|1|0|0|1|A/D retain direction with awkward verbs. B/C change the action.|
|23|1|0|2|2|A adds a status label, B empty.|
|24|0|0|0|0|All lose the blankets, even where the location is correct.|

## Evidence in A, B, C, D order

### 1. "Ellie: I thought I'd lost you.",

- A — إيلي: أعتقد أنني فقدتك.
- B — إيلي: أعتقدت أنني أفقدتك.
- C — إيلي: أعتقد أنني فقدتك.
- D — إيلي: أعتقد أنني فقدتك.

### 2. "Joel: I wasn't mad at you.",

- A — (empty)
- B — جويل: لا كنت مُتَكَلَّمًا عنك.
- C — جويل: لم أكن غاضبًا عنك.
- D — جويل: لم أكن غاضبًا منك.

### 3. "Dina: I'm more tired than angry.",

- A — دينا: أنا أشعر أكثر بالتعب من than بالغضب.
- B — دينا: أنا أشعر أكثر بالتعب من than بالغضب.
- C — دينا: أنا أكثر إرهاقًا من غضب.
- D — دينا: أنا أشعر بالتعب أكثر من الغضب.

### 4. "Abby: I'm glad you're safe.",

- A — آبي: أنا سعيدة أنك أ平安.
- B — آبي: أنا سعيدة أنك آمن.
- C — آبي: أنا سعيدة أنك آمن.
- D — آبي: أنا سعيدة أنك آمن.

### 5. "Ellie, don't let go!",

- A — إيلي، لا تسمح ب letting go!
- B — إيلي، لا تُطلق يدي!
- C — إيلي، لا تُفَرِّق!
- D — إيلي، لا تُفَرِّقْ!

### 6. "Joel, you don't have to pretend.",

- A — جويل، لا تحتاج إلى تجاهل.
- B — جويل، لا تُظهر أي تجربة.
- C — جويل، لا تُحتاج إلى التظاهر.
- D — جويل، لا داعي للإيحاء.

### 7. "Right, because that worked so well last time.",

- A — حقا، لأن ذلك عمل بشكل رائع في السابق.
- B — نعم، لأن ذلك عمل بشكل رائع في المرة السابقة.
- C — نعم، لأن ذلك عمل بشكل ممتاز في المرة السابقة.
- D — نعم، لأن ذلك عمل بشكل ممتاز في المرة السابقة.

### 8. "Just my luck. It's raining again.",

- A — إذن حظي. إنه رعد جديد.
- B — إذن حظي. يتساقط الأمطار مرة أخرى.
- C — فخّري بحظي. يُرَى مجددًا.
- D — بلا أمل، يُسقط المطر مجددًا.

### 9. "I wish I'd said goodbye.",

- A — أنا أرغب في أن أخبرت بصلواتي.
- B — أنا أ wish لو قلت إنتظارًا.
- C — أنا أتمنى أنني قلت "الوداع".
- D — أنا أتمنى أنني قلت "الوداع

### 10. "I can't believe you came back for me.",

- A — أنا لا أصدق أنك عادت لعيوني.
- B — أنا لا أصدق أنك عادت لي لمني.
- C — لا أستطيع أن أصدق أنك عدت لي.
- D — لا يمكنني أن أصدق أنك عدت لي.

### 11. "If I stop talking, I'll start crying.",

- A — إذا قمت بوقف الحديث، فإنك ستبدأ في التعبير عن المشاعر.
- B — إذا لم أتحدث، سأبدأ في التوقف.
- C — إذا توقفت عن الكلام، سأبدأ أبكي.
- D — إذا توقفت عن الكلام، سأبدأ أبكي.

### 12. "Don't tell me to calm down!",

- A — لا تخبرني بضرورة التهدئة!
- B — لا تقول لي أن أهدأ!
- C — لا تخبرني أن أهدأ!
- D — لا تخبرني أن أهدأ!

### 13. "I'm not leaving without her.",

- A — أنا لا أتركها بدونها.
- B — أنا لا أُخرج بدونها.
- C — أنا لا أترك دونها.
- D — لا أتركها دونها.

### 14. "You nearly gave me a heart attack!",

- A — كنت تقترب من أن أضرب قلبي لك!
- B — كنت تقترب من أن أضرب قلبي!
- C — أنت قرّرت أن تُعطيني صدمة قلبية!
- D — أنت تقريبًا أعطاني قلبًا يُهزم!

### 15. "We can't go back yet.",

- A — نحن لا نستطيع أن نعود назад الآن.
- B — لا نستطيع أن نعود إلى الأمام الآن.
- C — لا يمكننا العودة بعد.
- D — لا يمكننا العودة بعد.

### 16. "You were supposed to wait outside.",

- A — كنت مُستعدًا للانتظار خارجًا.
- B — كنت مُستعدًا لانتظارك خارجًا.
- C — كنت مفترض أن تنتظر خارج المبنى.
- D — كنت مفترض أن تنتظر خارجًا.

### 17. "I left it by the stairs.", "Where's the bag?", "أين الحقيبة؟"

- A — أنا ذهبت بها بالدرجات.
- B — لقد أتانيها بالجدران.
- C — أتركها بجانب السلالم.
- D — أبقتها بجانب السلالم.

### 18. "I left it by the stairs.", "Where's the key?", "أين المفتاح؟"

- A — أنا ذهبت إليه عند النطاق.
- B — لقد اخترسته عند المصعد.
- C — أنا تركته بجانب السلالم.
- D — أبقيته بجانب السلالم.

### 19. "Neither did I.", "I didn't hear anything.", "لم أسمع شيئًا."

- A — كلا، لم أسمع شيئًا.
- B — لم أسمع شيئًا.
- C — لم أسمع شيئًا أيضًا.
- D — لا أسمع شيئًا أيضًا.

### 20. "Not anymore.", "Are you afraid of the dark?", "هل تخاف الظلام؟"

- A — لم يعد.
- B — لا الآن.
- C — ليس كذلك الآن.
- D — لا أخافه الآن.

### 21. "Keep the lights off until I get back.",

- A — احفظ الإضاءة حتى أعود.
- B — لا تفتح الإضاءة حتى أعود.
- C — أبقِ الأضواء مطفأة حتى أعود.
- D — أبقوا الأضواء مطفأة حتى يعود.

### 22. "Take the second door on your left.",

- A — الرجاء اتخاذ الباب الثاني على يسارك.
- B — انزلّ الباب الثاني على يسارك.
- C — أخرج الباب الثاني إلى يسارك.
- D — أخذ الباب الثاني على يسارك.

### 23. "Only 3 batteries remain.",

- A — الحالة الحالية: فقط 3 بطاريات متبقية.
- B — (empty)
- C — تبقى 3 بطاريات فقط.
- D — تبقى 3 بطاريات فقط.

### 24. "The spare blankets are upstairs, next to the blue box.",

- A — البدلة المخصصة هي upstairs، بجانب الحقيبة الصفراء.
- B — المناشف المُستعملة هي upstairs، بجانب الحقيبة الأزرق.
- C — المنسوبات المُستَعَدّة تقع في الطابق العلوي، بجانب الصندوق الأزرق.
- D — السَّمَكَات المُتَرَكِّية في الطابق العلوي، بجانب الصندوق الأزرق.

## Independent second pass

[Holdout run](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49772050730) at 8bdc524. Same rubric and column order. Each run made 16 model requests with outbound networking disabled. The first suite's Docker memory snapshots A–D were 1.665, 1.663, 2.799 and 2.796 GiB. These are end samples, not peaks.

|Run|Points / 32|Median seconds|Container GiB after run|
|---|---:|---:|---:|
|A|8|1.373|1.665|
|B|11|1.033|1.676|
|C|20|2.448|2.799|
|D|18|1.862|3.139|

Do not compare these totals as before/after improvement. Different examples, different runners. All four conditions still miss distinctions in meaning. In case 2, أخيفك means making the listener afraid, while أخافك makes the speaker afraid of the listener. Cases 9 and 10 test the Arabic noun in the supplied preceding turn. Subsequent rule changes mean this set is now regression material, not fresh validation.

|Case|A|B|C|D|Reason|
|---|---|---|---|---|---|
|1|0|0|1|1|C/D hear her rather than heed her advice.|
|2|1|1|2|0|A/B soften fear to annoyance. D reverses who fears whom.|
|3|0|2|2|2|A empty. Other outputs preserve insistence.|
|4|0|1|1|1|A substitutes poverty for solitude. Other Arabic is malformed but understandable.|
|5|0|0|1|1|A/B lose the door, C/D lose the locked versus closed distinction.|
|6|0|1|1|1|A substitutes guessing. Others preserve pretending with uneven phrasing.|
|7|0|0|2|2|Only C/D preserve the fear versus anger contrast.|
|8|0|0|1|1|C/D literal but understandable. B switches to jumping.|
|9|0|1|1|1|B/C/D plausible masculine form but incomplete phrasing.|
|10|1|1|1|1|A has agreement errors. B is feminine but closer to matching than fitting. C repeats the masculine verb. D uses feminine with awkward phrasing.|
|11|1|1|2|2|C/D resolve the earlier question, A/B give generic replies.|
|12|0|0|2|2|Only C/D preserve the warning.|
|13|1|0|1|0|A/C preserve the action but miss dual grammar. B empty. D invents opening.|
|14|1|1|1|1|All convey reset with limited terminology or phrasing.|
|15|2|2|1|1|A/B accurate. C/D use a transitive verb instead of the imperative of return.|
|16|1|0|0|1|A/D roughly convey the seat and plea. B changes location. C changes lateness to postponing.|

### 1. "Joel: I should've listened to her.",

- A — جويل: أنا يجب أن أسمعتها.
- B — جويل: أنا يجب أن أسمعتها.
- C — جويل: كان يجب أن أسمعها.
- D — جويل: كان يجب أن أسمعها.

### 2. "Ellie: I didn't mean to scare you.",

- A — إيلي: أنا لم أقصد أن أزعجك.
- B — إيلي: لا أقصد أن أزعجك.
- C — إيلي: لم أقصد أن أخيفك.
- D — إيلي: لم أقصد أن أخافك.

### 3. "Dina: I'm fine. Really.",

- A — (empty)
- B — دينا: أنا بخير. حقًا.
- C — دينا: أنا بخير. حقًا.
- D — دينا: أنا بخير. حقًا.

### 4. "Abby: I hate being alone.",

- A — آبي: أنا أكره أن أكون فقيرة.
- B — آبي: أنا أكره أن أكون بمفرديّة.
- C — آبي: أنا أكره أن أكون وحدتي.
- D — آبي: أنا أكره أن أكون وحدتي.

### 5. "Oh, great. Another locked door.",

- A — أه، رائع. وسطاً مغلقة أخرى.
- B — أه، ممتاز. مفتاح آخر مغلق.
- C — أوه، رائع. باب مغلق مرة أخرى.
- D — أوه، رائع. باب مغلق مرة أخرى.

### 6. "You can stop pretending now.",

- A — يمكنك أن توقف عن التخمين الآن.
- B — لا تستمر في التظاهر الآن.
- C — يمكنك أن تنتهي من التظاهر الآن.
- D — يمكنك أن تنتهي من التظاهر الآن.

### 7. "She didn't leave because she was angry. She was scared.",

- A — الذين لم يخرجوا لأنهم حزينون. كانوا مخاوف.
- B — لم تغادر لأنها حبّت. كانت مخاوف.
- C — لم تغادر لأنها كانت غاضبة. كانت تشعر بالخوف.
- D — لم تغادر لأنها كانت غاضبة، بل كانت تشعر بالخوف.

### 8. "I've been holding my breath this whole time.",

- A — أنا أتملّت طوال الوقت.
- B — أنا أقفز في نفس الوقت.
- C — كنت أُمسك أنفاسي طوال الوقت.
- D — كنت أُمسك أنفاسي طوال الوقت.

### 9. "It won't fit.", "Try this coat.", "جرّب هذا المعطف."

- A — سيعاني مناسبة.
- B — لا يناسب.
- C — لن يناسب.
- D — لن يناسب.

### 10. "It won't fit.", "Try this jacket.", "جرّب هذه السترة."

- A — سيعُدّ هذا السترة غير متناسب.
- B — لا تتناسب.
- C — لن يناسب.
- D — لن تتناسب.

### 11. "I did.", "Did you tell them the truth?", "هل أخبرتهم بالحقيقة؟"

- A — أنا فعلت.
- B — فعلت.
- C — لقد أخبرتُهم.
- D — نعم، أخبرتهم.

### 12. "Don't you dare.", "Maybe I should go alone.", "ربما عليّ أن أذهب وحدي."

- A — يجب أن توقفوا من التهديد.
- B — لا تدعوني أذهب وحدي.
- C — لا تجرؤ.
- D — لا تجرؤ على ذلك.

### 13. "Hold for 2 seconds to confirm.",

- A — اضغط باستمرار لتأكيد لمدة 2 ثانية.
- B — (empty)
- C — اضغط باستمرار لمدة 2 ثانية لتأكيد.
- D — أبقِها مفتوحة لمدة 2 ثانية لتأكيد.

### 14. "Restore default controls",

- A — استعادة التحكم القياسي
- B — إعادة تعيين التحكمات الافتراضية
- C — إعادة تعيين الأزرار الافتراضية
- D — أعد التحكم الافتراضي

### 15. "Return to the shelter before sunset.",

- A — العودة إلى الملجأ قبل غروب الشمس.
- B — العودة إلى الملجأ قبل غروب الشمس.
- C — أعد إلى الملجأ قبل غروب الشمس.
- D — أعد إلى الملجأ قبل غروب الشمس.

### 16. "I saved you a seat by the window. Don't be late.",

- A — أنا حفظت لك مقعد أمام النافذة. لا تتأخر.
- B — لقد حفظت لك مقعد بالجناح. لا تتأخر.
- C — أنا حفظت لك مقعدًا بجانب النافذة. لا تؤجل.
- D — أنا حفظت لك مقعدًا بجانب النافذة. لا تؤخر.

## Error analysis for the next comparison

Numbers refer to each table in order. Errors in raw model samples can coexist with reviewed fixes in the application.

|Failure family|First set|Second set|Action|
|---|---|---|---|
|Time, modality, purpose, negation and agency|1, 2, 6, 10, 11, 13, 15, 16, 21|1, 2, 6, 7|Keep tense, actor and obligation explicit. Do not infer an extra actor.|
|Names, agreement and discourse references|4, 5, 17–20|9–12|Bound prior turns to the scene and avoid fabricated referents.|
|Emotional force, idiom and irony|7–9, 12, 14|4, 5, 8|Evaluate intent and register, not literal lexical overlap.|
|Foreign text, empty outputs, grammar and fidelity to UI facts|3, 22–24|3, 13–16|Check writing systems and numbers. Review actions, time limits and locations manually.|

The separate blind.py suite bypasses reviewed phrases and filtering. No previous example, answer or score is supplied. Freeze the inputs before development. TranslateGemma receives only the source because the translation interface is single-turn. Report its context limitations separately. These are authored probes, not hidden gameplay or unseen training data guarantees.
