---
title: "Pushing the frontier of natural conversations with Gemini Live 1 and Gemini Live Duplex 1"
source: https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-live-duplex-1/
site: gemini
date: 2026-12-16
authors: Slav Petrov
crawled: 2026-12-22
---

Today, we’re introducing [Gemini Live 1](http://ai.studio/live-1) and [Gemini Live Duplex 1](http://ai.studio/live-duplex), pushing the frontier of natural, real-time audio and video conversation.

Both models share an upgraded foundation from our [Gemini 4 Live model](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-4-live-gemini-4-live-translate/) — with warmer, more natural, expressive voices and real-time video and screen understanding. They also adopt the new naming system introduced in our [Gemini Transcribe 1 release](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-transcribe-1/) to mark a new era of audio models. Each model is designed for a distinct role:

- **Gemini Live 1:** The next generation of our production-grade real-time dialogue model to power voice agents at global scale across 70+ languages and 2000+ voices, upgraded with stronger multilingual task completion and smoother narration while thinking and executing multi-step tool calls.
- **Gemini Live Duplex 1:** Our first full-duplex model that can see, listen, and talk at the same time — built as a real-time collaborator that actively listens, chimes in, and reacts live to what you show it. Primarily optimized for English, it also supports 2000+ voices.

Starting today, you can try Gemini Live 1 and Gemini Live Duplex 1 in [Google AI Studio](http://ai.studio/) and build with them via the [Live Interactions API](https://aistudio.google.com/docs/live-api/live-interactions). Gemini Live 1 is available today across Gemini Live on mobile in the Gemini app.

## Frontier-level real-time conversation models

On the [Artificial Analysis Speech-to-Speech Index](https://artificialanalysis.ai/speech-to-speech#sts-quality-index), which measures audio dialogue models across task completion, reasoning, and human preference, Gemini Live Duplex 1 debuts at #1 overall while Gemini Live 1 climbs to #3. Gemini Live Duplex 1 also sets a new bar on the Pareto frontier of conversational quality and task completion, pairing top human preference with strong task accuracy. Both models also lead on Hume’s overall [Real World VoiceEQ leaderboard](https://www.hume.ai/benchmark?tab=sts), which measures a model's ability to maintain naturalness of voice and conversation quality under challenging and adversarial conditions.

Implicit context caching is now supported on both models with a 95% discount on cached input tokens, helping lower costs for long, multi-turn voice agent sessions.

![An evaluation table chart for Artificial Analysis Speech-to-Speech Index](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-live-duplex-1-gemini-live.height-605.format-webp.webp)

Artificial Analysis Speech-to-Speech Index measures reasoning, task completion, and user preference for audio conversation models

![an evaluation chart showing Tau 2.0 (EN) vs. Arena Elo Pareto Scatter Plot](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-live-duplex-1-gemini-live.height-605.format-webp_D9mrKWu.webp)

Tau 2.0 (EN) task accuracy vs. Arena Elo human preference (top-right is better)

![an evaluation chart showing Hume Real World VoiceEQ](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-live-duplex-1-gemini-live.height-605.format-webp_TY0l2wN.webp)

Human evaluation on Hume Real World VoiceEQ benchmark (overall mean on a 1 to 5 scale across five conversational factors: voice naturalness, expressive robustness, problem redirecting, emotion understanding, and emotion alignment).

## Powering natural, real-time audio-visual conversations with Gemini Live Duplex 1

Moving beyond turn-taking changes how you work with AI. You can think out loud, show what you're looking at, and riff on ideas in real time instead of waiting your turn to speak.

### Sharing the conversational floor

Real human collaboration can be messy, half-formed, and overlapping. Even fast voice AI still relies on rigid turn-taking: you finish a request, wait for a reply, and if you drop in a quick "yeah" or "got it" while the model is talking, it abruptly cuts off and forces a pause.

Gemini Live Duplex 1 takes a different approach, acting as a real-time collaborator that shares the conversational floor with you:

- **Natural conversational flow:** You can think out loud, pause mid-sentence, or drop in quick acknowledgements without halting Gemini’s train of thought, and still redirect the conversation quickly whenever you want to steer.
- **Active listening:** Gemini stays engaged while you speak, offering brief cues like "mm-hmm," "right," or a quick laugh so you know it’s following along, and chiming in naturally when there’s an opening.
- **Proactive, bidirectional interruption:** Gemini Live Duplex 1 can also interject mid-thought to catch a mistake, push back in a live debate, or react in the moment while you brainstorm and critique ideas together.

Critique: Gemini Live Duplex 1 follows along with brief listening cues as the user speaks, then jumps in with live critique and pushback on the fly.

Debate: Gemini Live Duplex 1 keeps up with rapid turn-taking, offers brief listening cues while the user argues, and stays in flow through their quick reactions.

This fluidity also shows up in the benchmarks: Gemini Live Duplex 1 leads [Full-Duplex-Bench v1.5](https://arxiv.org/abs/2507.23159) — which measures how models handle interruptions, listening cues, and background chatter—with an 88.4% average.

Full-Duplex-Bench v1.5 four-task average (user interruption, listener cues, background speech, and side conversations.

![A chart showing Full Duplex Bench v1.5 Interactivity](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-live-duplex-1__benchmark_.width-1200.format-webp.webp)

### Seeing, listening, and talking all at once

While both Gemini Live models can see your camera and screen when granted access, Gemini Live Duplex 1 keeps watching even while it speaks, so you can share what’s in front of you and react together in real time. Turning the video on keeps the conversation fast and fluid with sharp real-time visual understanding.

Gemini Live Duplex 1 plays a live guessing game, watching a pirate ship sketch take shape while it speaks and updating its guesses in real time.

Gemini Live Duplex 1 watches a sketch of a person under an apple tree unfold while speaking, connecting the clues in real time to guess Isaac Newton.

Under the hood, Gemini Live Duplex 1 weaves incoming audio, live video, and its own speech into a single continuous stream, so it keeps watching while it speaks without slowing down.

What full-duplex with video looks like: three continuous tracks—your video, your audio, and Gemini’s audio—running in parallel rather than taking turns. Because none of the streams have to pause, Gemini Live Duplex 1 keeps watching and listening even while it speaks—catching a visual mistake, offering cues, and yielding the moment you redirect.

### Introducing LiveAV-Bench: A new way to benchmark real-time audio-visual models

Most existing full-duplex benchmarks test audio in isolation, leaving live video largely unmeasured. To test Gemini Live Duplex 1's real-time audio-visual capabilities, we're also introducing LiveAV-Bench, a new benchmark built to evaluate real-time audio and video conversation together.

LiveAV-Bench tests whether spoken turn-taking and interruption handling hold up while live video is streaming. It also measures real-time visual Q&A, screen understanding, and how well models avoid visual hallucinations as scenes change. By sharing this work, we want to give researchers and developers a shared standard for measuring and advancing full-duplex audio-visual AI. Read the [research paper](https://storage.googleapis.com/gweb-uniblog-publish-prod/documents/liveav-bench__evaluating_real-time_audio-visual_full-duplex_assistants.pdf) for the full methodology and results.

LiveAV-Bench results measuring conversational naturalness, response speed, and visual intelligence while live video is streaming.

![Evaluation chart showing LiveAV-Bench performance](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-live-duplex-1-gemini-live.width-1200.format-webp.webp)

## Scaling voice agents with Gemini Live 1

Beyond Gemini Live Duplex 1, we’re also introducing Gemini Live 1, built for voice agents running in production at global scale. The model addresses the most pressing developer feedback: better voice quality, caching for more scalable pricing, and stronger task completion across languages.

- **Higher voice quality:** Similar to Gemini Live Duplex 1, Gemini Live 1 brings real-time dialogue voice quality comparable to our text-to-speech models, delivering warmer, clearer, and more consistent speech through long conversations. The model is also able to maintain naturalness of voice and conversational fluency as seen in Hume’s Real-World VoiceEQ eval**.**
- **Smoother narration while reasoning:** Gemini Live 1 speaks more naturally and keeps the conversation moving forward while executing multi-step function calls, avoiding repetitive phrases like “Let me look that up for you.”
- **Stronger multilingual task completion:** Gemini Live 1 lifts [Tau-Bench 3.0 Voice](https://taubench.com/leaderboard?benchmark=voice) task completion rate to 88.0% (up from 79.2% for our previous model).

Multilingual task completion on Sierra Tau-Bench 3.0 Voice, where Gemini Live 1 leads frontier voice models with a major jump over our previous release

![An evaluation chart showing Sierra Tau Voice 3.0](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-live-1__benchmark__sierra.width-1200.format-webp.webp)

## Getting more done with Gemini Live in the Gemini app

Gemini Live 1 also powers a major update to Gemini Live in the Gemini app
[1](#footnote-1)
, helping to enable Gemini Live to have more fluid conversations while handling tasks asynchronously, like acting on what you show it, finishing a job after you hang up, and offloading a few to-dos at once.

## Building safely

Full-duplex audio and live video introduce new safety considerations, from helping to ensure brief active-listening cues don't inadvertently affirm harmful content to monitoring continuous audio-visual streams in real time. We’ve adapted our safety evaluations and guardrails for these continuous interactions. Every audio stream from Gemini Live Duplex 1 and Gemini Live 1 carries an imperceptible [SynthID](https://deepmind.google/models/synthid/) watermark so AI-generated speech stays detectable. For more details on evaluations, safeguards, and safety testing, review the [Gemini Live Duplex 1](https://deepmind.google/models/model-cards/gemini-live-duplex-1) and [Gemini Live 1](https://deepmind.google/models/model-cards/gemini-live-1) model cards.

## Getting started

- **Try and build with Gemini Live Duplex 1:** Pressure-test a rough pitch, debate an idea out loud, or share your screen for live feedback in [Google AI Studio](http://ai.studio/live-duplex), or build over WebRTC and WebSocket via the [Live Interactions API](https://aistudio.google.com/docs/live-api/live-interactions) (gemini-live-duplex-1) with async tool calling and Google Search grounding.
- **Ship globally with Gemini Live 1:** Upgrade production voice agents in [Google AI Studio](http://ai.studio/live-1) and the [Gemini API](https://aistudio.google.com/docs/models/gemini-live-1) (gemini-live-1). View the [developer docs](https://aistudio.google.com/docs/live-api), [full model comparison guide](https://aistudio.google.com/docs/live-api#choose-a-model), and [pricing](https://aistudio.google.com/docs/pricing).
- **Try Gemini Live 1 in the Gemini app:** Experience the updated Gemini Live on mobile in the Gemini app, rolling out now.
  [1](#footnote-1)
- **Deploy with developer platforms:** Build and ship voice agents faster using [Agora](https://docs.agora.io/en/ai/models/mllm/gemini), [Fishjam](https://docs.fishjam.io/tutorials/gemini-live-integration), [LiveKit](https://docs.livekit.io/agents/models/realtime/plugins/gemini/), [Pipecat](https://docs.pipecat.ai/pipecat/features/gemini-live), [Stream Agents](https://getstream.io/agents/with/gemini/), and [Vercel](https://vercel.com/docs/ai-gateway/modalities/realtime), which integrate the Gemini Live API and handle real-time media streaming infrastructure out of the box.
