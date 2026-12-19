# Fresh English to Arabic evaluation

[Offline CPU run 49793309225](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/49793309225), d66a4ae. Eighteen inputs frozen before the new rules, four independent CPU jobs. Model responses bypass the application glossary, cleanup and cache. Same scoring rubric as [the prior review](meaning-review.md). Assistant review, no independent native rating. A score of 2 requires natural meaning in context, 1 denotes partial preservation, 0 marks a material error or unusable output.

|Column|Model and condition|Points / 36|Median seconds excluding first request|
|---|---|---:|---:|
|T|TranslateGemma 4B direct|25|2.147|
|C|Qwen3 4B Instruct compact|13|1.791|
|G|Gemma 3 4B compact|0|3.389|
|B|Qwen3 4B Instruct original|17|1.844|

One pass per runner cannot establish speed differences or GPU performance. TranslateGemma does not see prior dialogue. Gemma 3 results apply only to this prompt and generation budget. Expose TranslateGemma as an experiment, retain the default. No weights redistributed. Never tune on this set and reuse it as independent evidence.

|ID|T|C|G|B|Reason|
|---|---|---|---|---|---|
|1|2|0|0|0|Snow preserved only by T.|
|2|2|2|0|2|G adds shame.|
|3|2|1|0|2|C softens disposal to distancing. G changes actor and action.|
|4|1|0|0|1|T has redundant wish markers. C invents preparedness. B loses regret.|
|5|2|1|0|0|Only T delivers sarcasm naturally. C awkward. B says triangles.|
|6|1|0|0|0|T conveys anxiety but loses the sudden jolt. C invents a pocket.|
|7|1|1|0|1|Emotional inability weakened. G changes person.|
|8|1|1|0|1|T/C/B resolve ambiguity to departure and lose some tense or naturalness.|
|9|1|2|0|2|T lacks gender context. C/B match the letter. G reverses polarity.|
|10|1|0|0|0|T generic. C adds content. G negates. B misses book gender.|
|11|2|0|0|1|T idiomatic refusal. C mixed script. G adds drama. B literal.|
|12|1|1|0|1|Wish preserved awkwardly or with added explanation. G loses wish.|
|13|2|1|0|1|T preserves worry intensity. C/B express tension. G switches subject.|
|14|1|0|0|0|T changes displaced anger to blame. Others lose intended warning.|
|15|1|1|0|1|Time versus food recognizable but unnatural. G adds romanization.|
|16|2|1|0|1|T clear instruction. C/B dual agreement errors. G changes action.|
|17|0|1|0|2|T invents PM. C changes tense. G swaps direction. B correct.|
|18|2|0|0|1|T preserves indebtedness. B ungrammatical.|

### 1. She used to sing whenever it snowed.

- T — كانت تغني كلما هطل الثلج.
- C — كانت تُغني كلما سَكَنَتِ الأَرض.
- G — لم تغنّ أبدًا حين تساقط الثلج، يا للّحسرة.
- B — كانت تُغني كلما سَكَنَتِ الأَرض

### 2. He hadn't told anyone yet.

- T — لم يخبر أحدًا بذلك بعد.
- C — لم يخبر أحدًا بعد.
- G — لم يخبر أحداً بعد، يا للعار!
- B — لم يخبر أحدًا بعد.

### 3. I wasn't trying to get rid of you.

- T — لم أكن أحاول التخلص منك.
- C — لم أكن أحاول إبعادك.
- G — لم يحاول إخباركِ بالوداع، يا عزيزتي. (Lam yuhawil ikhawaaki bil-wadaa', ya 'azeezati.)
- B — لم أكن أحاول أن أتخلص منك.

### 4. If only we'd taken the other road.

- T — يا ليت لو اتخذنا الطريق الآخر.
- C — إذا كان نحن أخذنا الطريق الآخر، فكنا نكون مُستَعدين.
- G — "لم يفلح الأمر، يا للهول." (Lam yafleh al-amr, ya Allahul.)
- B — إذا كان فقط أننا اخترنا الطريق الآخر.

### 5. Nice going. Now we're stuck.

- T — عمل رائع. الآن نحن في ورطة.
- C — أحسنت، الآن اتضحنا عالقين.
- G — (empty)
- B — ممتاز، الآن نحن مُثَلَّثين.

### 6. My stomach dropped when I heard that noise.

- T — شعرت بقلق شديد عندما سمعت ذلك الصوت.
- C — انهار جيبي عندما سمعت ذلك الصوت.
- G — (empty)
- B — انهار جسدي عندما سمعت ذلك صوت.

### 7. I couldn't bring myself to read it.

- T — لم أتمكن من قراءتها.
- C — لم أتمكن من قراءته.
- G — لم يستطع أن يقرأ ذلك، يا له من أمر مُحزن!
- B — لم أتمكن من أن أقرأه.

### 8. For a second there, I thought you were gone.

- T — في لحظة، ظننت أنك قد غادرت.
- C — لحظة، فكرت أنك مغادرت.
- G — "والله ما كانش يفتكرش إنه راح!" (Wallah ma kanish yiftikrish innahu rah!)
- B — لحظة، أعتقد أنك غادرت.

### 9. She handed it to me. / Who had the letter? / من كانت معه الرسالة؟

- T — أعطتني ذلك.
- C — أعطتها لي.
- G — لم تعطِ الرسالة لي، يا خسارة. (Lam ta'ti al-risala li, ya khasara.)
- B — أعطتها لي

### 10. She handed it to me. / Who had the book? / من كان معه الكتاب؟

- T — أعطتني ذلك.
- C — أعطتهُها قبل أن يُستَحَقَّ.
- G — لم تمنحْهُ لِي، يا للأسف.
- B — أعطتها لي

### 11. Not a chance. / Will you leave me here? / هل ستتركني هنا؟

- T — بالتأكيد لا.
- C — لا شанс.
- G — لا، يا للهول، لا شيء من هذا.
- B — لا فرصة.

### 12. I wish I could. / Can you stay? / هل يمكنك البقاء؟

- T — أتمنى لو أستطيع.
- C — أنا أتمنى أن أستطيع، لكنني لا أستطيع.
- G — لا أستطيع، يا للأسف.
- B — أنا أتمنى أن أستطيع

### 13. I was worried sick.

- T — كنت قلقًا للغاية.
- C — كنت متوترًا بشدة.
- G — لم يطمئنّ، بل كان قلقًا.
- B — كنت متوترًا بشدة.

### 14. Don't take it out on me.

- T — لا تلومني.
- C — لم يُوجه الأمر عليّ.
- G — "ما كان لازم يضايقك، يا خسارة." (Maa kaan laazim yudayyiqak, ya khasaara.)
- B — لا تُوجهه علىّ.

### 15. We ran out of time, not food.

- T — انتهى وقتنا، وليس الطعام.
- C — لقد انتهى الوقت، وليس الطعام.
- G — لم ينفد الطعام، بل ضاعت الساعات (Lam yinfad al-ta'am, bal da'at al-sa'at)
- B — كنا قد انتهينا من الوقت، وليس الطعام.

### 16. Wait until both lights turn green.

- T — انتظر حتى يتحول كلا الضوءين إلى اللون الأخضر.
- C — انتظر حتى تصبح الضوءان أخضرًا.
- G — "ما كادوا يدركون إلا أنَّهما لم يضيئان معًا." (Mā kādū yadrakūna illā annahumā lam yudī'ān ma'an.)
- B — انتظر حتى تصبح الضوءان أخضرًا.

### 17. The west entrance closes at 6.

- T — يغلق مدخل الغرب في الساعة 6 مساءً.
- C — الباب الغربي أغلق عند 6.
- G — لم يغلق الشرق، يا للعار!
- B — يُغلق مدخل الغرب عند الساعة 6.

### 18. I owe you one.

- T — أنا مدين لك.
- C — أنا أُعَدّ لك، لكنه لم يُسَلَّم.
- G — "لم يَدِينْكَ، يا لَهث!"
- B — أنا أُدينك شيءًا.

## Development regression replay

Ran scripts/meaning.py fixtures through the actual application translator with inference disabled on both 174e36a and 3b566cb. Rules alone produced 13/40 and 23/40 nonempty outputs respectively. This measures reviewed coverage. For the ten newly covered cases, below is a separate assistant judgement using the earlier C column as a historical 4B reference. The previous outputs are archived in meaning-review.md. We did not rerun the old model for this comparison.

|Set and case|Prior C|Current rule|Output|Observation|
|---|---:|---:|---|---|
|24 × 7|1|2|أجل، وكأنّ الأمر نجح في المرة الماضية!|Explicit irony in response to exaggerated praise|
|24 × 8|0|2|يا لسوء حظي! ها هو المطر يعود.|Rain and exasperation restored|
|24 × 9|1|1|ليتني ودّعت.|Clear regret, farewell still elliptical|
|24 × 10|2|2|لا أصدّق أنك عدت من أجلي.|Disbelief and beneficiary|
|24 × 11|1|2|إن توقفت عن الكلام فسأبكي.|Natural conditional, same speaker|
|24 × 12|2|2|لا تقل لي أن أهدأ!|Protest preserved|
|24 × 15|2|2|لا يمكننا العودة بعد.|Group and time preserved|
|24 × 19|2|2|وأنا أيضًا لم أسمع شيئًا.|Agreement and prior action|
|24 × 20|1|2|لم أعد أخاف.|Change over time resolved|
|16 × 4|1|2|آبي: أكره أن أبقى وحدي.|Idiomatic solitude with label|

These ten tuned cases score 13/20 versus 19/20 on that rubric. Selection by rule coverage favors this build. Do not extrapolate to arbitrary dialogue. New probes above remain separate. Human review with game footage is pending.
