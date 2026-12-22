---
title: "Accurate, robust transcription for real-world audio"
source: https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-transcribe-1/
site: gemini
date: 2026-12-10
authors: Parisa Haghani
crawled: 2026-12-22
---

Today we're announcing Gemini Transcribe Live 1 and Gemini Transcribe 1, building on our previously released [transcription models.](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-3-5-transcribe/) These are our first [Gemini Audio](https://deepmind.google/models/gemini-audio/) models to use a new naming system, marking a new era of audio models as our research in this area continues to accelerate. Both models deliver higher accuracy and let you add up to 1,000 custom terms to improve recognition, tailored for two core transcription workflows:

- **Gemini Transcribe Live 1**: Built for real-time streaming cascaded voice agents and live phone calls (8kHz telephony), and stronger recognition for short, noisy spoken replies and alphanumerics.
- **Gemini Transcribe 1**: Built for batch transcription on audio up to 8 hours long, offering word-level timestamps and recognition of up to 8 speakers on recordings under 15 minutes.

## Higher precision across real-world audio

Transcription quality shows up in the details: a pharmaceutical drug name spelled correctly, an account number captured in the right order, or a reply understood through background noise. Across external benchmarks, both Gemini Transcribe Live 1 and Gemini Transcribe 1 deliver clear accuracy gains over our [previous transcription models](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-3-5-transcribe/), in both streaming and on pre-recorded audio use-cases.

On [Voice Arena](https://voicearena.com/entity-bench), Gemini Transcribe Live 1 ranks #1 for streaming on both word error rate (WER) and entity accuracy, staying accurate even through background chatter, and #3 for pre-recorded audio. Both models also deliver major accuracy gains on Artificial Analysis over their predecessors, Gemini 3.5 Transcribe Live and Gemini 3.5 Transcribe. On [Artificial Analysis](https://artificialanalysis.ai/speech-to-text/streaming), Gemini Transcribe Live 1 reaches a 2.6% streaming WER (#3 overall) and Gemini Transcribe 1 achieves 2.2% on non-streaming WER, down from 2.6%.

![a benchmark chart showing Voice Arena Streaming for Gemini Transcribe Live 1](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-transcribe__benchmark__Vo.height-605.format-webp.webp)

![a benchmark chart for Artificial Analysis Streaming Accuracy](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-transcribe__benchmark__Ar.height-605.format-webp.webp)

![a benchmark chart showing Artificial Analysis Batch Accuracy](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-transcribe__benchmark__Ar.height-605.format-webp_yEuWKU3.webp)

Gemini Transcribe Live 1 also holds up under everyday background noise. On the Simple Voice Queries ([SVQ](https://huggingface.co/datasets/google/mseb_svq)) streaming benchmark across 12 locales, it leads across competitors and outperforms our previous transcription model, Gemini 3.5 Transcribe Live, across real-world audio conditions, staying close to its clean-speech accuracy.

![an evaluation chart showing noise robustness of Gemini Transcribe Live 1](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-transcribe__benchmark__No.width-1200.format-webp.webp)

## Consistent accuracy across languages and accents

Gemini Transcribe Live 1 supports 88 languages and Gemini Transcribe 1 supports 93 languages. On Voice Arena, Gemini Transcribe Live 1 achieves top performance in WER and entity accuracy across all seven evaluated accents. On FLEURS, both models deliver consistently low word error rates across 25 major languages, with 19 below 5% WER/CER.

They also automatically identify and return the language tags of the spoken audio so that downstream applications can skip manual language selection, automatically route calls, pick regional formatting, and trigger regional compliance workflows.

![an evaluation chart showing Voice Arena Accents WER](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-transcribe__benchmark__Vo.height-605.format-webp_Pj1iQP2.webp)

![an evaluation chart showing FLEURS](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/gemini-transcribe__benchmark__FL.height-605.format-webp.webp)

## Real-time voice agents on noisy phone lines

Contact and live support centers are where live speech-to-text gets put to the test: compressed 8kHz phone audio, background chatter, and callers who answer with a quick "yes" or few words. Gemini Transcribe Live 1 can keep up with rapid voice-agent turn-taking on noisy phone lines without cutting speakers off early. It also accurately captures alphanumeric account codes as they are spoken out.

Watch Gemini Transcribe Live 1 handle noisy 8kHz phone audio, background chatter, and rapid voice-agent turn-taking.

## Up to 8-hour transcription with word-level timestamps

Meetings, earnings calls, and podcasts often run for hours. Gemini Transcribe 1 can handle continuous audio up to 8 hours long without losing track of the recording, processing pre-recorded audio ~30% faster than Gemini 3.5 Transcribe. Word-level timestamps let teams build synced captions, subtitle alignment, and compliance review tools out of the box.

Transcribe a 6 hour 37 minute recording in one request, with word-level timestamps and accurate entities. Gemini Transcribe 1 supports recordings up to 8 hours long.

## Custom vocabulary for contextual biasing for up to 1,000 terms

In domains like finance, legal, and customer support, one misspelled term can change the meaning of a record, whether it's a medication name, a ticker symbol, or a legal citation. With custom vocabulary biasing, teams can pass up to 1,000 domain-specific terms in a single request, so both Gemini Transcribe Live 1 and Gemini Transcribe 1 spell them correctly when they're spoken and leave them out when they're not.

Spell complex pharmaceutical drug names accurately using a custom medical glossary (up to 1,000 terms supported) in Gemini Transcribe 1.

## Upgraded multi-speaker recognition for up to 8 speakers

Accurately separating different speakers is essential for transcribing videos. For recordings under 15 minutes, Gemini Transcribe 1 can separate up to 8 speakers cleanly in a single request.

Cleanly attribute turns across up to 8 speakers with word-level timestamps.

## Early results from partners, developers, and enterprises

Whether you are building a new cascaded voice agent or scaling high-volume contact center and media transcription pipelines, Gemini Transcribe 1 and Gemini Transcribe Live 1 fit directly into existing production stacks on [Google AI Studio](https://aistudio.google.com/) and [Gemini for business](https://cloud.google.com/ai). Real-time voice platforms like Pipecat, Agora, LiveKit, and Stream are already integrating Gemini Transcribe Live 1, so teams can drop streaming transcription directly into voice agents, telephony pipelines, and web apps:

Early access teams are already putting Gemini Transcribe 1 and Gemini Transcribe Live 1 to work across multilingual speech therapy, audiobook quality control, contact centers, and real-time voice-agent captions:

### Start using our latest transcription models

Gemini Transcribe Live 1 and Gemini Transcribe 1 are rolling out starting today:

- **For Developers:** Available today via the [Gemini API](https://ai.google.dev/gemini-api/docs/audio) and [Google AI Studio](https://aistudio.google.com/).
- **For Enterprises:** Generally available in [Gemini for business](https://cloud.google.com/ai) via [API](https://docs.cloud.google.com/gemini/platform/models/gemini/transcribe-1) and the [console](https://console.cloud.google.com/agent-platform/studio/multimodal-live?model=gemini-transcribe-live-1).
- **For Consumers:** Available today in the [Gemini app](https://gemini.google/about/) and on [YouTube](https://www.youtube.com/) for automatic captions on all videos, including Shorts, and rolling out on [Chrome](https://www.google.com/chrome/) and [Google Antigravity](https://antigravity.google/).
