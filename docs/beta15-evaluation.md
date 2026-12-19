# Beta 15 · dialogue audit

[First run](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/50479209642) · [Repeat and new pairs](https://github.com/WAS77WAS/WAS-Game-Translator/actions/runs/50481132194)

Both runs used the private engine and Qwen3 1.7B on hosted Windows CPU. The inputs were original scripted lines with speaker labels. No player data, screen recognition or game rendering was involved. Each scene starts with fresh history. The eight original pairs are development regressions. All 16 turns used the rule path in Beta 15. The two previous copied replies now convey risk and narrow escape. This does not establish model improvement on unfamiliar lines.

## Four new pairs

The new sample used the Part II profile. These were held out from the rule changes. The eight AI calls took 1,359–4,421 ms, including first use. The middle two times were 1,484 and 1,547 ms. No measurement applies to GPU speed.

| Input | Review | Suggested meaning |
|---|---|---|
| Keep an eye on the gate. | Literal and unnatural | راقبي البوابة. |
| I never took my eyes off it. | Reversed the intended meaning | لم أغفل عنها لحظة. |
| That was supposed to be a secret. | Recognizable intent, awkward grammar | كان من المفترض أن يبقى الأمر سرًا. |
| I hardly said a word. | Overstated the denial | بالكاد نطقت بكلمة. |
| We are not out of the woods yet. | Replaced danger with an unrelated reference | لم نتجاوز الخطر بعد. |
| I know. I can still hear them. | Lost the sense of continuity | أعرف. ما زلت أسمعهم. |
| I was afraid you might be hurt. | Malformed fear expression and tense | خشيت أن تكوني قد أُصبتِ. |
| Just a scratch, I promise. | Appended part of the previous speaker's line | أؤكد لكِ أنه مجرد خدش. |

The literal repetition filter does not block all partial copies. No general accuracy percentage follows from this sample. The separate AI reviewer found 2 of 10 planted mistakes and flagged none of 10 controls. Future comparisons should include fresh speakers, negation and elliptical replies, a larger local model under measured memory limits, and independent human review.
