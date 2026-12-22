---
title: "Lyria 4: Evolving music generation into co-production"
source: https://blog.google/innovation-and-ai/models-and-research/google-deepmind/lyria-4/
site: deepmind
date: 2026-12-15
authors: The Lyria Team
crawled: 2026-12-22
---

Today, we're introducing Lyria 4, our newest music model, built to work like a collaborator in the studio.

A song rarely arrives in one take. It takes shape through a back-and-forth creative process: a hummed hook, a drum groove, a rewritten verse, an arrangement you adjust until it locks in. Early AI music models skipped all of that. You typed a prompt, got a clip, and started over if anything was off.

Lyria 4 changes that. It plans a song before it generates, builds around your own recordings, and lets you change a single section or instrument while keeping everything that already works.

Starting today, it's rolling out in [Google Flow Music](https://flowmusic.google/), the [Gemini API](http://ai.google.dev/gemini-api/docs/models/lyria-4), [Google AI Studio](http://aistudio.google.com/new_music?model=lyria-4), and the Gemini app for eligible Google AI Ultra subscribers (broader access and feature availability coming). It’s also in private preview in [Gemini for business](https://cloud.google.com/gemini) via the API.

## A song plan before the first note

To edit a song without breaking what already works, a model first needs to understand how music is put together.

We developed Lyria 4 with strong music understanding. When it analyzes audio, it breaks the track into timestamped sections and identifies the instruments, transitions, tempo (BPM), styling, and lyrics in each part.

Before creating a single note, Lyria 4 uses that understanding to help map out a structured song outline: sections from intro and build-up to verse, chorus, bridge, and outro, alongside BPM, instrumentation, styling, and lyrics for tracks from 45 seconds up to five minutes. Because that underlying plan stays structured and timestamped, you can steer the direction conversationally and revise specific sections, instruments, or lyrics after you listen.

Before generating audio, Lyria 4 maps out a structured, timestamped song plan — defining BPM, instrumentation, transitions, and lyrics for every section.

![Graphic of a Lyria 4 Song Plan for "Cool Right Down" (48 seconds, 92 BPM), showing global instrumentation cues alongside timestamped Verse 1, Pre-Chorus, and Chorus sections with sound cues and lyrics.](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/lyria_blog_song-plan.width-1200.format-webp.webp)

## Your own recordings as a starting point

Songs rarely start as a paragraph of text. They usually start with a sound: a drum pattern you programmed, a guitar riff recorded on your phone, or a melody stuck in your head.

With audio references, you can bring those recordings directly into Lyria 4. Upload a single stem — like a drum beat, guitar loop, synth line, or vocal take
[1](#footnote-1)
— and layer new instruments or vocals around it one by one, or generate a full track anchored to that clip. You can also use a hummed melody
[2](#footnote-2)
or 5-to-20-second style clip as an anchor, transform a hummed melody or vocal riff into an instrument, or start from a voice recording to generate an original song in that vocal style
[3](#footnote-3)
.

Reference to audio: Start with your own recording — like a vocal riff, drum pattern, or loop — and let Lyria 4 build a full arrangement anchored to it.

## Section editing, stem editing, and genre swap

By working closely with musicians, we gained a deeper understanding of what they want when iterating on a song. Lyria 4 makes editing native to the model itself, tying generation to a timestamped outline so you can rework specific moments instead of regenerating from scratch.

When a track is close to what you want, you can rework a specific window — rewriting a section's lyrics or reshaping an instrumental passage — while keeping the rest of the song unchanged. With prompt-controlled stem editing, you can extract, swap, or re-orchestrate instruments around vocals or melodies, or create covers that preserve the vocals
[1](#footnote-1)
while replacing the backing arrangement. You can also flip an entire track into a new genre, moving an Island Pop groove into R&B, or turning an acoustic ballad into an electronic club mix.

Genre flips: Reimagine an entire track in a new style, moving seamlessly from Island Pop to R&B, while keeping the original melody and vocals intact.

In-painting: Select a specific window in a track to rework lyrics or reshape an instrumental passage without regenerating the rest of the song.

Stem swaps: Isolate, replace, or re-orchestrate individual instrument layers around a vocal or melody while keeping the rest of the track locked in.

## Expressive lyrics, global vocals, and longer compositions

Lyria 4 focuses on expressive songwriting and vocal delivery. It generates vivid, nuanced lyrics designed to avoid predictable phrasing while helping to stay locked to rhythm and meter.

With lyric translation, you can translate a chorus or full song across languages, including English, Spanish, French, Italian, Portuguese, and Japanese, while keeping the singer's vocal timbre, melody, and rhythmic cadence intact. Tracks render in 48kHz audio with richer musicality and vocals across lengths up to five minutes, so you can extend a 15-second synth motif or hummed hook into a complete arrangement with a natural intro, build-up, bridge, and outro.

## Availability across Google products

We built Lyria 4 to give experienced musicians deeper studio control while keeping the workflow approachable for anyone playing with an idea:

- [**Google Flow Music**](https://flowmusic.google/)**:** A collaborative studio environment (available today) where musicians and artists can bring in their own recordings, guide song structure conversationally, edit stems and sections, and export into a DAW workflow.
- [**Gemini API**](https://aistudio.google.com/docs/music-generation)**,** [**Google AI Studio**](https://aistudio.google.com/new_music?model=lyria-4)**, and** [**Gemini for business**](https://cloud.google.com/gemini)**:** Access generation and editing capabilities, including instrumental uploads (vocal uploads coming soon), via the Gemini API and the Music Playground in Google AI Studio, alongside private preview in Gemini for business via the API, with broader availability in the coming months.
- [**Gemini app**](http://gemini.google/)**:** Rolling out today as an early preview for eligible Google AI Ultra subscribers, with Lyria 4's upgraded musicality and audio uploads (editing capabilities and broader access will be available in the coming months).
- **YouTube:** Use Lyria 4 in Dream Track to create custom soundtracks across short-form and long-form content, rolling out now in Shorts and soon in Studio.

## A responsible approach to music generation

Since launching [Magenta](https://magenta.withgoogle.com/) a decade ago, and engaging with musicians and artists through YouTube's Music AI Incubator and [Music AI Sandbox](https://deepmind.google/blog/music-ai-sandbox-now-with-new-features-and-broader-access/?googsrc=ai-uk), we've focused on developing technology that supports their creativity.

Here is what musicians, producers, and music-tech builders are saying after testing Lyria 4:

We’re building Lyria 4 responsibly from the ground up. Every generated or edited track carries an imperceptible [SynthID](https://deepmind.google/models/synthid/) audio watermark to support transparency, which anyone can check using audio verification in the Gemini app or at our [SynthID detection portal](https://synthid.com/), and we continue to support interoperable provenance standards across the ecosystem. Responsibility is foundational, and remains integral in the design and training of Lyria 4, using materials that YouTube and Google has a right to use under our terms of service, partner agreements, and applicable law.

To protect original expression, if a prompt names an artist, the model takes that as broad inspiration
[4](#footnote-4)
. Additionally, we employ filters to check outputs against existing content and users must adhere to the Terms of Service and Gen AI prohibited use policies, which prohibit violating others' intellectual property and privacy rights. We will continue to work closely with musicians, songwriters, and industry partners so our creative tools and policies evolve thoughtfully.

While Lyria 4 is our newest music model yet, some limitations remain active areas of research. While section editing, stem edits, genre swaps, covers, and audio references deliver strong results, very short local tweaks inside a dense mix, fine-grained mixing adjustments, complex time-signature shifts, and lyric pronunciation across certain languages are still improving.

We’re excited to see what musicians, storytellers, and developers create with Lyria 4. Explore the model on [deepmind.google](https://deepmind.google/models/lyria/), try it in [Google Flow Music](https://flowmusic.google/), start building in [Google AI Studio](https://aistudio.google.com/), or explore prompting tips in the [Lyria 4 Prompt Guide](https://deepmind.google/models/lyria/prompt-guide/).
