---
title: Benchmarking Frontier Models on Space Environments
summary: Building on Brown University's Spacewalk-18 video benchmark with new models. Can the best models tell what is happening on an astronaut's spacewalk?
date: 2026-11-19
status: building
---

## Why start here

Everything big that has been put together in orbit so far was put together by people. The space station took about forty launches and well over a hundred spacewalks to bolt together. Hubble was fixed by hand five times. You launch the pieces, and someone in a suit assembles them.

That won't carry over to what's coming: habitats for more than a handful of crew, solar farms measured in square kilometers, data centers in orbit, telescopes too large to launch in one piece. A spacewalk is a six-hour shift in a suit older than I am, it can kill you, and every hour outside costs a fortune. If we want the sci-fi version of space, robots have to do most of the building.

Nobody has done that yet, and it's hard in ways Earth robotics isn't. Today's orbital robots are driven by human operators. That works in low orbit; at the Moon the signal takes two and a half seconds to go round, at Mars minutes, so farther out a robot has to decide things on its own. There's almost no data, because almost nothing has happened out there. And the physics is different: reach for something and the body you're bolted to drifts the other way. I built a small [simulator of exactly this](https://nabramoff.github.io/orbital-assembly-sim/), and it's strange how fast your intuitions fall apart.

So where do you start? The first job of any robot is knowing what it's looking at: which step of the procedure is this, is that a handrail or a foot restraint. If a model can't tell what's happening in footage of a spacewalk, nothing built on top of it will work. Hundreds of hours of that footage exist, because NASA broadcasts every spacewalk, helmet cameras included. Eventually it might help teach robots the work. The first question is simpler: do today's models even understand it?

[Spacewalk-18](https://brown-palm.github.io/Spacewalk-18/) was built for exactly that question by Zitian Tang, Rohan Myer Krishnan, Zhiqiu Yu and Chen Sun at Brown University ([paper](https://arxiv.org/abs/2311.18773), WACV 2026): 18 NASA spacewalk broadcasts, annotated step by step, with a public scoring script. The benchmark, the questions and the answer key are all theirs. Their paper tested GPT-5; I ran the same test on six newer models, a higher-priced and a lower-priced one from each of Anthropic, OpenAI and Google.

## The test

376 multiple-choice questions, drawn from six of the broadcasts. Each question covers a one-hour stretch of a spacewalk. The model sees 32 still frames spaced evenly across that hour, the question and four choices, and answers with a single letter. No audio, no transcript, no tools.

A typical question: *"Which of the following tasks happens while the astronaut is at the P6?"* The four choices are steps from the procedure, like repositioning a foot restraint or moving back inboard.

<figure>
  <img src="images/frames-question-0.jpg" alt="A grid of 32 frames from a February 2021 spacewalk broadcast: helmet-camera views of the station's truss, astronauts in white suits, the robotic arm, and Mission Control." />
  <figcaption>Fig. 1 - Everything a model gets for one question: 32 frames from one hour of the February 28, 2021 spacewalk, read left to right, top to bottom.</figcaption>
</figure>

It's harder than it looks. Helmet cameras swing around, the station spends a big part of every 90-minute orbit in darkness, and the broadcast cuts to Mission Control without warning. Seven of the 32 frames in Fig. 1 show either Mission Control or almost nothing.

## Results

| Model | Correct | Accuracy | Cost of the run |
|---|---|---|---|
| Gemini 4 Neon | 254 / 376 | 67.6% | $29 |
| GPT-6.1 Sol, max reasoning | 237 / 376 | 63.0% | $19 |
| Gemini 4 Hydrogen | 221 / 376 | 58.8% | $14 |
| GPT-6.1 Terra | 203 / 376 | 54.0% | $7 |
| Claude Opus 5.5 | 200 / 376 | 53.2% | $30 |
| GPT-6.1 Sol | 187 / 376 | 49.7% | $14 |
| Claude Sonnet 5.5 | 154 / 376 | 41.0% | $15 |
| GPT-5 (from the paper) | | 46.5% | |
| Random guessing | | 25% | |

All six ran with medium reasoning effort, the same 16,000-token output budget, and the same 32 JPEG frames per question at 1280×720, extracted once and shared byte for byte. The paper used smaller 640×360 frames, which made little difference for most models ([below](#matching-the-papers-setup)). None refused a question or gave an answer that couldn't be read. The extra Sol row is a rerun at its highest reasoning setting, explained [below](#does-thinking-longer-help).

At medium reasoning, Gemini 4 Neon is the clear leader, about 14 points ahead of the best model from the other two companies. The other surprise is GPT-6.1 Terra, the cheapest model I tested, which tied Claude Opus 5.5, the most expensive, for about a quarter of the price.

A few points' lead doesn't mean much on its own, so for each pair I looked only at the questions where exactly one of the two models was right. If two models were equally good, those should split roughly evenly.

| Pair | Only the first right | Only the second right | Chance of a split this lopsided if equal |
|---|---|---|---|
| Neon vs Opus | 82 | 28 | under 0.1% |
| Neon vs Terra | 87 | 36 | under 0.1% |
| Neon vs Hydrogen | 57 | 24 | under 0.1% |
| Hydrogen vs Opus | 68 | 47 | 6% |
| Hydrogen vs Terra | 58 | 40 | 9% |
| Opus vs Terra | 50 | 53 | 84% |
| Sol vs Terra | 38 | 54 | 12% |
| Opus vs Sonnet | 87 | 41 | under 0.1% |

So at medium, Neon really is ahead. Hydrogen is probably next, though its lead over Opus and Terra could still be luck. Opus, Terra and Sol are bunched together, and Sonnet is clearly last.

Across the six medium runs, 69 questions were answered correctly by every model and 54 by none.

| Question type | Qs | Neon | Hyd. | Terra | Opus | Sol | Son. |
|---|---|---|---|---|---|---|---|
| Before or after another task | 120 | 82% | 71% | 59% | 63% | 53% | 41% |
| At a given location | 105 | 58% | 48% | 50% | 46% | 47% | 45% |
| When a task happened | 67 | 64% | 66% | 63% | 46% | 52% | 43% |
| Order of tasks | 57 | 54% | 42% | 42% | 47% | 44% | 35% |
| Other | 27 | 78% | 67% | 48% | 67% | 52% | 33% |

Among the medium runs, Neon's lead is widest on relating one task to another: 82%, against 63% for the best non-Google model. It is the only one above 50% on the order of steps. Every model finds "where did this happen" hard. Neon also did best on every one of the six spacewalks, from 61% on the hardest to 81% on the easiest.

## Does thinking longer help?

"Medium" doesn't mean the same thing at each company. At medium, the Gemini models thought for about 2,700 to 3,100 tokens per question, Opus for about 300 and the GPT models for about 100. To see how much that matters, I reran GPT-6.1 Sol at max, OpenAI's highest reasoning setting. It then thought for about 3,000 tokens per question, roughly as much as Gemini, with everything else unchanged.

| Pair | Only the first right | Only the second right | Chance of a split this lopsided if equal |
|---|---|---|---|
| Sol max vs Sol medium | 79 | 29 | under 0.1% |
| Sol max vs Opus | 73 | 36 | under 0.1% |
| Sol max vs Hydrogen | 60 | 44 | 14% |
| Neon vs Sol max | 54 | 37 | 9% |

Sol jumped from 49.7% to 63.0%, from the middle of the pack to second place, for about $5 more. The biggest gains were on relating one task to another (53% to 72%) and the order of tasks (44% to 56%, the best of any run). At max it's clearly ahead of Opus and Terra, and close enough to Neon that the remaining gap could be luck.

So a large part of Gemini's lead at medium was thinking time, not better eyesight. I haven't rerun Opus or Terra at their highest settings yet, so they may move up too.

## Matching the paper's setup

After the first results went up, the paper's authors kindly shared exactly how they ran GPT-5: the dated gpt-5-2025-08-07 model, its default (medium) reasoning, temperature 1, a 10,000-token output limit, and 32 evenly spaced frames at 640×360. My runs used 1280×720 frames, with four times as many pixels. So I reran GPT-5 with their settings, and three of the newer models with the smaller frames.

| Model | Frames at 1280×720 | Frames at 640×360 |
|---|---|---|
| Gemini 4 Hydrogen | 58.8% | 58.2% |
| GPT-6.1 Terra | 54.0% | 49.5% |
| Claude Sonnet 5.5 | 41.0% | 40.4% |
| GPT-5, my rerun | | 43.9% |
| GPT-5, from the paper | | 46.5% |

My GPT-5 run came in 2.6 points below the paper's. That's within the normal wobble for a 376-question test, so my setup reproduces theirs closely, and the newer models' lead over GPT-5 isn't an artifact of how I ran them.

Frame size mostly didn't matter, with one exception. Hydrogen and Sonnet each moved by under a point, but Terra dropped 4.5 points. It got 42 questions right only with the bigger frames and 25 only with the smaller ones, a split that would happen by chance about 5% of the time. So Terra may do better with sharper images, though it would take another run to be sure. Even at the paper's frame size, Terra still beat GPT-5.

One possible reason only Terra cared: Gemini turns every frame into the same number of tokens whatever its size, so Hydrogen took in about as much either way. Claude and GPT read the smaller frames with about a quarter as many tokens. Sonnet didn't seem to mind, but Terra did.

The reruns also give a first look at run-to-run noise. Each model changed its answer on about one question in six. For Hydrogen and Sonnet, the gains and losses nearly cancelled out.

## Fine-tuning a small model

Everything above is a big commercial model reached over the internet. I also wanted to see what a small open model could do, and whether it could learn the task. I used Qwen3-VL 8B, Alibaba's open vision model, compressed to 4-bit so it runs for free on my laptop, a Mac with 24 GB of memory. Out of the box, with the paper's 640×360 frames, it scored 34.0%. That's above guessing but well below every model in the table.

The benchmark comes with an official split of its 18 broadcasts: 10 for training, 2 for checking and 6 for the test. Test questions only come from the test broadcasts, and the step-by-step labels for the other 12 are public. So I wrote a script that turns those labels into new practice questions, worded exactly like the test's, and checks every answer a second way. That gave 2,371 training questions from 9 of the 10 training broadcasts (YouTube's bot check blocked the last one) and 300 checking questions. They cover three of the five question types. "At a given location" needs place names that aren't in the public labels, so the model never practiced those.

I trained a LoRA, a small add-on that changes how the model answers without retraining the whole thing. Each attempt took about a night on the laptop. The first one learned too fast and collapsed into answering "A" to almost everything. It scored 29.3% on the checking questions, worse than not training at all. To make sure the setup itself wasn't broken, I had it memorize 16 questions, and it got 13 of them back. The second attempt learned ten times more gently and scored 46.3% on the checking questions, against 41.3% untrained. I picked which version to test using only the checking questions, then ran the test once.

| Question type | Qs | Untrained | Fine-tuned |
|---|---|---|---|
| Before or after another task | 120 | 41% | 33% |
| At a given location (never practiced) | 105 | 30% | 32% |
| When a task happened | 67 | 42% | 57% |
| Order of tasks | 57 | 25% | 32% |
| Other | 27 | 22% | 26% |
| All questions | 376 | 34.0% | 36.4% |

Overall it went from 34.0% to 36.4%. It got 39 questions right that the untrained model missed, and missed 30 that the untrained model got right. A split like that happens by chance about a third of the time, so this isn't a clear improvement. The breakdown is more interesting. The biggest gain was on when a task happened, up 15 points. Location questions barely moved, which makes sense since it never practiced them. And before-or-after questions got worse, from 41% to 33%, even though they hadn't moved on the checking questions.

That drop comes down to which letters it picks. The right answers are spread evenly across A to D, but the untrained model hardly ever says D: 9 times in the 120 before-or-after questions, when D was right 33 times. Training made this worse. The fine-tuned model also mostly stopped saying B, 12 times instead of 32. On questions where B was right, its score fell from 63% to 30%, which on its own is more than the whole drop. The same thing happened on the checking questions, but gains on A and C happened to cancel it out there. My practice questions had their answers spread evenly across the four letters, so training seems to have amplified a habit the model already had.

Looking closer also showed my practice questions were easier than the real ones. In about two-thirds of my training questions, all three wrong choices are tasks that never appear in that hour, so a model can rule them out just by noticing they're missing. In the test that's true of only a quarter of the questions. In 51 of the 120, all three wrong choices do happen in that hour, and you have to actually get the order right. The letter habit is enough to explain this drop on its own, but it means the practice taught an easier version of the question than the test asks.

So a night of practice on a laptop nudged a small model up a couple of points, with real gains on some question types and a real loss on another. It's one run, and the training was interrupted once and restarted from its halfway point. The next attempt should show each practice question with its choices shuffled into several orders, so the model can't lean on letters, and draw the wrong choices from tasks in the same hour.

## What this does and doesn't show

Medium isn't medium everywhere. As the Sol rerun shows, how long a model thinks matters a lot, and each company's medium allows a very different amount, so the medium comparison favors Gemini. Two of Neon's answers ran out of the 16,000-token budget while still thinking, and count as wrong.

My setup is close to the paper's, not identical. With the authors' settings, my GPT-5 run scored 43.9% to their 46.5%. The main results use larger frames than the paper did. That made little difference for Hydrogen and Sonnet but may have helped Terra ([above](#matching-the-papers-setup)).

376 questions sounds like a lot, but they all come from six spacewalks, and many of the hour-long windows overlap. Small gaps between models could easily be noise.

The answers are public. The benchmark has been online since 2023 and the broadcasts are on YouTube, so a newer model may have seen them in training. A score can't rule that out.

And it's mostly one run per model. The frame-size reruns moved Hydrogen and Sonnet by under a point, which is encouraging, but they changed the input too, so they aren't clean repeats. I can't yet say exactly how much a score moves from run to run.

## How it was run

Each provider's batch API, at half the normal price. The six medium runs cost about $108 together, the Sol rerun at max about $19, and the four reruns at the paper's settings about $26. Answers like "(B)" or "The answer is B" count as B, a rule I fixed before seeing any results.

That rule mattered for one model. Every model except Sonnet only ever answered with a bare letter. Sonnet usually explained its reasoning first and put the letter on the last line, 270 times out of 376. Counting only bare-letter answers, it would have scored 10.6%. I checked every one of its answers against the letter it actually wrote, and they all matched, so the 41.0% is its real score.

Google's API also has an image-detail setting. I set it to high, about 1,100 tokens per frame, close to what the other models received.

## Next

Rerunning Opus and Terra at their highest reasoning settings, to match the Sol rerun. Claude Fable 5.2, GPT-6.2 Astra and Gemini 4 Carbon, the top-priced models from each company. Repeat runs to measure the noise, starting with Terra at both frame sizes. More frames per question. Adding the audio transcript. Then the benchmark's harder task: naming the exact procedure step at a given moment in the video.

For the small model: a second round of fine-tuning with shuffled choices and harder wrong answers, and a repeat test run to see how much its score moves on its own.

## Credit

The benchmark is from Zitian Tang, Rohan Myer Krishnan, Zhiqiu Yu and Chen Sun, "[Spacewalk-18: A Benchmark for Multimodal and Long-form Procedural Video Understanding in Novel Domains](https://arxiv.org/abs/2311.18773)," WACV 2026. More on the [project page](https://brown-palm.github.io/Spacewalk-18/); the questions and code are on [GitHub](https://github.com/brown-palm/Spacewalk-18-benchmark) under an MIT license. This is an independent rerun, not affiliated with or reviewed by the authors. The footage is NASA's public spacewalk coverage.
