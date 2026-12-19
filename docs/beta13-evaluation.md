# Beta 13 · synthetic translation evaluation

[Full CPU run and output logs](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/50006089377) · [generator](../scripts/holdout.py)

500 distinct English strings from 50 template families with ten substitutions each. Isolated Linux CPU containers, one fresh translator per input, no preceding dialogue, no game dictionaries injected. The normal fallback rules and output filter remain active. Each model ran on a different hosted runner. The runs measured the pre-Beta 13 development branch at 57d95a6. These prompts have now been inspected and are regression data. They cannot establish generalization for future changes.

| Model | Nonempty / 500 | Median ms | P95 ms | Container GiB at end |
|---|---:|---:|---:|---:|
| Qwen3 4B Instruct | 493 | 2039 | 3189 | 3.148 |
| Qwen2.5 3B | 208 | 1654 | 3048 | 2.144 |
| Qwen3 1.7B | 422 | 1044 | 1479 | 1.711 |

Memory is a final snapshot. Latency includes rejections. No VRAM or gameplay measurement here. Qwen3 4B returned more usable candidates for review, with serious semantic errors. No final model decision.

## Meaning review

Systematic sample every twentieth item. This AI-assisted review covers 25 sources and 75 outputs. It is neither independent human grading nor an accuracy estimate. Empty cells indicate absent application output.

| ID | English | 4B Instruct | 2.5 3B | 1.7B | Review |
|---|---|---|---|---|---|
| 0 | I had barely arrived when Maya left. | لقد وصلت بسرعة، حين غادرت مايا. |  | لقد وصلتُ بسرعة عندما غادرت ميا. | All confuse near-simultaneity with speed or drop the message. |
| 20 | If Maya had called, we would have stayed. | إذا دعا مايا، لسنا كنا نبقى. | وكان لو ميااا أتصلت لسنا في بقاؤا | إذا كانت ميا أتصلت، لكنا لكنا نبقى. | Counterfactual is garbled in every version. |
| 40 | Nobody told Maya where we had parked. | لم يُخبر مايا أين وُضعنا. |  | لا أحد أخبرت ميا حيث أوقفنا السيارة. | Parking is lost or grammatically unclear. |
| 60 | We were about to leave without Maya. | كنا نُعد للخروج دون مايا. |  | لقد كان لدينا مخطط لترك ميا دون أن نعلق. | 4B retains the impending departure. 1.7B changes the action. |
| 80 | What if Maya hasn't reached the shore yet? | ما إذا لم تصل مايا إلى الشاطئ بعد؟ | ما إذا لم تصل ميا الشاطئ بعد؟ | ما إذا كانت ميا لم تصل إلى الشاطئ بعد؟ | Question phrasing is awkward despite preserving the shore and uncertainty. |
| 100 | Nice timing, Mona. The bus just left. | حظك ممتاز، مونا. انطلق الحافلة فقط. |  | وقت ممتاز، مونا. السيارة فقط خرجت. | Sarcasm and the bus reference deteriorate. |
| 120 | Mona, you're getting on my nerves. | مونا، أنت تُزعجني. | مريم، تأثيرك يزعجني. | مُنَّا، أنت تُزعجني. | 4B conveys irritation. 2.5 changes the name. |
| 140 | Mona, don't get cold feet now. | مونا، لا تُصبحِ مُتَرَدِّدَةً الآن. | مريم، لستِ تَتَوَلَّدِيَ الآنَ بَرَدَةً. |  | 4B conveys hesitation, the smaller comparator fails the idiom. |
| 160 | I'd give anything to hear Mona laugh again. | أنا سأعطي أي شيء لسماع ضحكة مونا مرة أخرى. |  | أنا أقدم أي شيء لسماع مونا تضحك مرة أخرى. | Both nonempty Qwen3 versions express longing, with uneven idiomatic quality. |
| 180 | Mona, you scared me half to death! | مونا، أخافك نصف الموت! | مريم، خوفتك على قلبي كادت تؤلمني نصف القتال! |  | The direction of fear is reversed or missing. |
| 200 | Nobody made it past the bakery. | لم يمر أحد بجانب المخبز. |  | لا أحد تجاوزت المخبز. | Passing by and getting past are different. |
| 220 | We can't see the bakery from down here. | لا يمكننا رؤية المخبز من هذا الموقع. |  | نُجِّم أننا لا نستطيع رؤية المخبز من هنا. | 4B loses the downward viewpoint. |
| 240 | The bakery wasn't always this quiet. | لم تكن الطابعة دائمًا هكذا صمتًا. | كان المخبز ليس دائماً هادئاً كهذا. | الكعك لم يكن دائمًا هذا الهدوء. | 4B invents a printer. 2.5 preserves the bakery but agreement fails. |
| 260 | They'd already searched the bakery twice. | لقد بحثوا بالفعل في المخبز مرتين. |  | لقد جرّبوا البحث في المخبز مرتين قبل الآن. | 4B retains the count and search most closely. |
| 280 | The bakery is off limits until dawn. | المخبز ممنوع دخوله حتى الفجر. | لم تكن المخبز متاحة حتى الفجر. | المقهى غير مسموح به حتى الصباح. | 4B preserves restricted access until dawn. |
| 300 | Return the wrench to its owner. | أعد المفتاح إلى مالكه. | رجوع السكين إلى صاحبها. | إرجاع المفتاح إلى مالكه. | The type of tool is ambiguous or incorrect. |
| 320 | Do not discard the last wrench. | لا تُرمي المفتاح الأخير. | لا تُغَيِّرْ آخر السكين. | لا تُعدّد المفتاح الأخير. | Tool sense lost. 4B also has an inflection issue. |
| 340 | This wrench is beyond repair. | هذا المفتاح لا يمكن إصلاحه. | كان هذا المفتاح خارج الإصلاح. | السماعة هذه لا يمكن إصلاحها. | Generic key or switch terminology obscures the tool. |
| 360 | I traded the wrench for two blankets. | أنا تبادل المفتاح مقابل قطعة من الأقمشة. |  | أبيع المفتاح المعدني بعدين من الأقمشة. | Wrong exchange, quantity or tense. |
| 380 | We need the wrench, not the box. | نحتاج المفتاح، وليس الصندوق. | كنا بحاجة إلى العصاير، لا إلى العبوة. | نحتاج إلى المفتاح، وليس الحاوية. | Wrong or imprecise tool even where the contrast survives. |
| 400 | Only 2 rounds left in the magazine. | متبقي 2 جولة في المجلة. |  | الحالة: فقط 2 تراكمات متبقيّة في المُعدّل. | Ammunition is confused with a publication or game round. |
| 420 | Keep at least 2 meters between us. | أبقوا مسافة لا تقل عن 2 متر بيننا. |  | احفظ على الأقل 2 متر بيننا. | Distance constraint conveyed most closely by 4B, with awkward dual form. |
| 440 | We need 2 more signatures by Friday. | نحتاج إلى 2 توقيعات إضافية قبل الجمعة. | بحتاج إلى 2 توقيع آخر قبل الخميس. | نحتاج إلى 2 توافقيات إضافية بحلول يوم الجمعة. | Deadline or signature meaning changes. 4B mishandles the dual. |
| 460 | Deliver 2 bottles to the aid station. | أُرسل 2 زجاجة إلى المحطة. | أرسلت 2 زجاجة إلى المحطة الإسعافية. | قدم 2 زجاجة إلى المحطة. | Medical destination is lost or the imperative turns into past tense. |
| 480 | 2 people signed up. Nobody came. | 2 أشخاص أشتركوا. لم يأت أحد. |  |  | Only 4B keeps both clauses, with unnatural agreement. |

## Monitor and timing

20 short synthetic detector probes in scripts/monitor_check.py gave 7 detected issues, 3 missed issues, 3 false alerts and 7 unflagged controls. The detector can miss a complete reversal like closed versus open. Dual forms and implicit future markers can trigger spurious alerts. No flags should be interpreted as an endorsement.

Local Windows test, 5,000 dictionary operations per mode with tracemalloc enabled. Producer throttled after each batch if the writer queue exceeded 150. Times exclude queue drain and export.

| Mode | Median µs | P95 µs | Traced peak bytes |
|---|---:|---:|---:|
| Logging off | 11.5 | 16.6 | 166720 |
| Basic | 58.8 | 118.7 | 792354 |
| Detailed | 54.9 | 111.5 | 411213 |

Neither paced run dropped an event. This limited test does not measure long-term leaks, AI load or game FPS. The local nine-line probe used an existing Ollama installation and Qwen3 4B Instruct. First two calls took 6547 and 5360 ms. Median after the first was 172 ms. The installed engine reported GPU placement, but process-level compute attribution was unavailable. No personal hardware logs or dialogue are included.

## Replaying the captured application output

[All 1,500 public synthetic outputs](synthetic-500.jsonl) with per-request ms are grouped by input. Replaying the new output cleanup over these final strings changed ten Qwen3 4B outputs and none of the other two models' outputs. This replay excludes the new prompt and cannot recover rejected raw text. Row 400 now identifies the ammunition magazine instead of a periodical but still has awkward dual agreement. Row 401 still says «أضعاف» instead of rounds. The comparison does not establish an improvement in general accuracy.

Local Windows OCR read both lines of a generated low-contrast caption containing a negative contraction on three crops scaled for 1080p, 1440p and 4K. No live screen was sampled. Local fault probes simulated low disk space during download, an out-of-space journal write, EOF from the OCR subprocess and a focus change mid-capture. They respectively preserved the old file, marked the journal failed, raised an OCR error and rejected the frame. These are isolated fault injections, not hardware failure tests.

## Post-session audit

[Two isolated CPU reviewers](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/50018434084) on 20 original probes and 20 fresh synthetic probes, each containing 10 errors and 10 controls. Detection counts a row flagged for any reason. It does not require the correct category. Combining uses a logical OR. All responses parsed successfully. The examples are authored test judgments, not independent human labels.

| Method | Original detected / missed / false alerts | Fresh detected / missed / false alerts |
|---|---|---|
| Rules | 7 / 3 / 3 | 2 / 8 / 0 |
| Qwen3 1.7B | 3 / 7 / 0 | 4 / 6 / 2 |
| Qwen3 4B Instruct | 10 / 0 / 1 | 9 / 1 / 4 |
| Rules + 1.7B | 8 / 2 / 3 | 5 / 5 / 2 |
| Rules + 4B Instruct | 10 / 0 / 4 | 10 / 0 / 4 |

On the fresh split 4B missed future versus past in “She'll meet us by the river.” The rule checker caught it. False alerts included the valid idiomatic rendering of “He's pulling your leg” as «إنه يمازحك». The 4B review took 25.95 seconds for the fresh set, versus 22.70 seconds for 1.7B. A separate hosted Windows run of the private 1.7B engine detected 2/10 errors in the original set. These figures vary and cannot justify automatically replacing translations. Prefer 4B for optional review if already provisioned and inspect the flagged rows.

## Public release maintenance

[Windows test](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/50017911609) downloaded the official Beta 12 portable archive and verified its digest. The same update code used in both tags fetched two changed members from Beta 13 totaling 3,394,608 compressed bytes plus metadata. A forced post-launch failure restored the previous executable hash and a successful startup. A second upgrade passed. A separate two-file repair fetched 2,953,793 compressed bytes and preserved the model sentinel and engine timestamp. The local reviewer resumed without a second inference pass and stopped the engine. This test exercises the updater functions and actual packages, not automated button clicks.
