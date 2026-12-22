---
title: "MAI Transcribe in Dragon Copilot: Powering 10 million clinical conversations a month"
site: microsoft
date: 2026-12-14
source: https://microsoft.ai/news/mai-transcribe-in-dragon-copilot/
crawled: 2026-12-22
---

# MAI Transcribe in Dragon Copilot: Powering 10 million clinical conversations a month

![Abstract watercolor image with vertical blue and purple soundwave-like shapes against a soft, gradient background.](https://microsoft.ai/wp-content/uploads/2026/12/1MAI_Transcribe_in_Dragon_Copilot.jpg)

Clinicians spend a large part of their day on administrative tasks instead of directly with patients. Tools like Microsoft’s Dragon Copilot can now support much of that work, from dictating notes, referrals, and reports to capturing patient conversations in the clinic.

Many of these clinical workflows rely on accurate speech transcription. Last month, we rolled out a medical-domain-tuned version of MAI Transcribe to every clinician-patient conversation in Dragon Copilot worldwide. That’s more than **10 million clinical encounters** a month across 59 languages. It provided clear gains over the already strong production model and outperforms leading medical transcription models on three public benchmarks.

## What MAI Transcribe brings to Dragon Copilot

- **Now supporting 100% of clinician-patient encounters, worldwide:** Not a pilot but the model clinicians rely on every day.
- **20% higher medical terminology accuracy, aggregated across evaluated languages:** Medication names, diagnoses, and procedures are the words that are easiest to misinterpret and most costly to get wrong.
- **Less correction work for clinicians:** In US production A/B tests, better transcription led to less editing of clinical notes, which can free up time for higher-value care activities.
- **Multilingual error rates halved:** In multilingual clinical workflows, MAI Transcribe **cuts both word error rate and language detection errors by 50%** compared with Whisper models that previously handled the long tail of languages. Clinicians and patients can switch languages mid-visit, and the note stays accurate.
- **One model instead of many:** Dragon Copilot used to draw on several models across languages and use cases. Now a single model will do it all. The architecture is simpler, and it still handles difficult clinical conversations, including multilingual ones, projected to **reduce model serving cost by ~83%**.

These gains matter most on medication names and other challenging medical terms where errors in these words can be hard to spot. That’s why we measure accuracy on manually transcribed, real-world clinical audio across multiple languages, not just on small or synthetic benchmarks.

**MAI Transcribe for Dragon makes 20% fewer errors on medical terms**

Medical entity word error rate (WER) on an internal benchmark of manually transcribed clinical audio. Lower is better.

Measurement set covers English, French, German, Spanish and Dutch.

| Series | Value |
| --- | --- |
| MAI Transcribe for Dragon | 8.1 |
| Previous Dragon Copilot model | 10.1 |

*Medical entity word error rate on an internal clinical benchmark, by model. Lower is better.*

## Why healthcare is the hardest test

Clinicians speak a language of their own, from *thrombocytopenia* to *myocardial infarction*. Patients, on the other hand, describe their symptoms in everyday words, accents, and idioms, often while frightened, upset, or trying to take in difficult news. Conversations happen in busy, noisy rooms, sometimes through an interpreter, sometimes in more than one language.

A third of clinicians in the US count on Dragon Copilot to listen in the background and document each visit. That’s the bar MAI Transcribe has to clear, in every conversation.

## Ahead on external medical benchmarks

We tested MAI Transcribe for Dragon, the model behind Dragon Copilot, on three public medical speech benchmarks:

- **MedDictate:** 40 recordings of medical notes dictated in English, German and French. Scored on Word Error Rate (WER).
- **Eka:** 3,619 English recordings that cover medical terms and conversations full of drug names. Scored on semantic WER.
- **MedTerm:** 600 medical dictation recordings in English, German and French, with annotated medical terms. Scored using medical-term WER.

MAI Transcribe for Dragon has the lowest error rate on all three benchmarks, ahead of ElevenLabs’ Scribe v2 Medical, Gemini 3.5 Transcribe, Speechmatics Oak-1 Medical and Deepgram Nova-3 Medical multilingual. On Eka, a terminology-heavy benchmark rich in medical terms and drug names, it delivers about **10% lower semantic word error rate** than both Scribe v2 Medical and Gemini 3.5 Transcribe.

**Lowest error rate on all three public medical benchmarks**

| Chart | Series | Value |
| --- | --- | --- |
| WER (%) | MAI Transcribe for Dragon | 3.31 |
| WER (%) | Google Gemini 3.5 Transcribe | 3.71 |
| WER (%) | ElevenLabs Scribe v2 Medical | 3.78 |
| WER (%) | Speechmatics Oak-1 Medical | 8.43 |
| WER (%) | Deepgram Nova-3 Medical multilingual | 9.68 |
| Semantic WER (%) | MAI Transcribe for Dragon | 5.88 |
| Semantic WER (%) | ElevenLabs Scribe v2 Medical | 6.50 |
| Semantic WER (%) | Google Gemini 3.5 Transcribe | 6.51 |
| Semantic WER (%) | Deepgram Nova-3 Medical multilingual | 8.51 |
| Semantic WER (%) | Speechmatics Oak-1 Medical | 8.62 |
| Medical-term WER (%) | MAI Transcribe for Dragon | 10.33 |
| Medical-term WER (%) | ElevenLabs Scribe v2 Medical | 10.45 |
| Medical-term WER (%) | Google Gemini 3.5 Transcribe | 12.63 |
| Medical-term WER (%) | Speechmatics Oak-1 Medical | 13.03 |
| Medical-term WER (%) | Deepgram Nova-3 Medical multilingual | 17.45 |

*Error rates on three public medical speech benchmarks for MAI Transcribe for Dragon, ElevenLabs Scribe v2 Medical, Google Gemini 3.5 Transcribe, Speechmatics Oak-1 Medical and Deepgram Nova-3 Medical multilingual. Lower is better.*

## Bringing MAI Transcribe to clinical dictation

Clinicians don’t just talk with patients. They also dictate notes, referrals, and reports. We’re bringing the same MAI Transcribe model to dictation in Dragon Copilot, with rollout starting soon.

On Dragon’s internal clinical dictation test set, recorded on headset microphones, MAI Transcribe for Dragon makes about **18% fewer word errors** than Gemini 3.5 Transcribe, the next-best model. Its lead is even larger on medical terms: about **44% fewer medical-entity errors** than ElevenLabs’ Scribe v2 Medical, the strongest competitor on that measure.

**MAI Transcribe for Dragon makes 18% fewer dictation errors than the next-best model**

Word error rate (WER) and medical entity WER on a clinical dictation test set recorded on headset microphones. Lower is better.

| Chart | Series | Value |
| --- | --- | --- |
| WER (%) | MAI Transcribe for Dragon | 3.90 |
| WER (%) | Google Gemini 3.5 Transcribe | 4.78 |
| WER (%) | Deepgram Nova-3 Medical multilingual | 5.25 |
| WER (%) | ElevenLabs Scribe v2 Medical | 5.75 |
| WER (%) | Speechmatics Oak-1 Medical | 6.16 |
| Medical entity WER (%) | MAI Transcribe for Dragon | 1.31 |
| Medical entity WER (%) | ElevenLabs Scribe v2 Medical | 2.31 |
| Medical entity WER (%) | Google Gemini 3.5 Transcribe | 2.42 |
| Medical entity WER (%) | Deepgram Nova-3 Medical multilingual | 3.62 |
| Medical entity WER (%) | Speechmatics Oak-1 Medical | 4.10 |

*Word error rate and medical entity word error rate on a clinical dictation test set (headset microphones), by model. Lower is better.*

On internal evals, built from field data from over 23,000 sessions resulting in over 370 hours of audio, MAI Transcribe for Dragon makes 22% fewer word errors and 15% fewer errors on medical entities like symptoms, diagnoses, procedures, and anatomy.

**MAI Transcribe for Dragon makes 22% fewer word errors on field dictation data**

Word error rate (WER) and medical entity WER on Dragon’s internal doctor dictation benchmark, compared with the previous Dragon Copilot model. Lower is better.

| Chart | Series | Value |
| --- | --- | --- |
| WER (%) | MAI Transcribe for Dragon | 3.45 |
| WER (%) | Previous Dragon Copilot model | 4.45 |
| Medical entity WER (%) | MAI Transcribe for Dragon | 2.84 |
| Medical entity WER (%) | Previous Dragon Copilot model | 3.34 |

*Word error rate and medical entity word error rate on Dragon’s internal doctor dictation benchmark, MAI Transcribe for Dragon compared with the previous Dragon Copilot model. Lower is better.*

## What’s next

Our focus is getting this model into the hands of more clinicians through Dragon Copilot. It already powers every ambient conversation worldwide, and we are bringing it to dictation next, with rollout starting soon. Clinicians will then have one model behind their conversations, notes, referrals, and reports. As access widens, we will continue measuring accuracy on real-world clinical audio across different languages.
