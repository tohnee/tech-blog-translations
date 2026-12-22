---
title: "Introducing Lyria 4 in Google Flow Music"
source: https://blog.google/innovation-and-ai/models-and-research/google-labs/introducing-lyria-4/
site: google-blog
date: 2026-12-15
authors: Myriam Hamed Torres
crawled: 2026-12-22
---

[Google Flow Music](https://flowmusic.google/) is our home for musicians. It’s a place where artists, producers, and hobbyists come to draft, edit, and share music using our latest AI models.

Today, we’re taking creative expression even further with the release of our newest music generation model, [Lyria 4](https://deepmind.google/models/lyria/): the Nano Banana for music. In Google Flow Music, Lyria 4 brings more control over your music, from initial creation to iterative editing. You can now upload a recording of yourself singing or playing an instrument to use as an audio reference, turn a hummed melody into an instrument, and make precise edits to specific sections, genres, or individual stems without starting over.

**New capabilities include:**

- **Audio inputs and references:** Upload vocal samples, instrument riffs, drum loops, or hummed melodies to guide your song’s melody, vocals and style
  [1](#footnote-1)
  while maintaining consistency across singers and instrumentation.
- **Stem generation and replacement:** Isolate or replace instruments or vocals with precision.
- **Targeted inpainting and lyrics:** Rework a single moment without starting over, and rewrite specific lines while keeping the melody intact.
- **Cross-genre and multilingual adaptations:** Translate lyrics into other languages, or shift the musical style while preserving the original melody, rhythm and lyrics.

![Isolated stems in Google Flow Music](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/Gemini_Generated_Image_9m6dgd9m6.width-1200.format-webp.webp)

## Behind the curtain

[Lyria 4](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/lyria-4/) is built to work like a collaborator in the studio. By combining deep music understanding, enhanced songwriting, and audio generation, Lyria 4 lets creators plan, build, and revise songs over multiple turns.

Before generating a single note, Lyria 4 maps out a structured outline — setting structure, tempo, instruments, style, and lyrics for tracks up to five minutes — so you can steer the direction conversationally and refine specific sections after you listen.

Lyria 4 focuses on expressive songwriting and vocal delivery. It generates vivid, nuanced lyrics designed to avoid predictable phrasing while staying locked to rhythm and meter.

Our goal across Google is to support the creative ecosystem and elevate great artistry, whether you record entirely with acoustic instruments or bring AI into your workflow. We’re building Lyria 4 responsibly from the ground up. Every generated or edited track carries an imperceptible [SynthID](https://deepmind.google/models/synthid/) audio watermark to support transparency, which anyone can check using audio verification in the Gemini app or at our [SynthID detection portal](https://synthid.com/), and we continue to support interoperable provenance standards across the ecosystem. Responsibility is foundational, and remains integral in the design and training of Lyria 4, using materials that YouTube and Google has a right to use under our terms of service, partner agreements, and applicable law.

To protect original expression, if a prompt names an artist, the model takes that as broad inspiration. Additionally, we employ filters to check outputs against existing content and users must adhere to the Terms of Service and Gen AI prohibited use policies, which prohibit violating others' intellectual property and privacy rights. We will continue to work closely with musicians, songwriters, and industry partners so our creative tools and policies evolve thoughtfully.

## How artists are using Lyria 4 in Google Flow Music

Over the past few weeks, we've partnered with Mathame, international DJs, electronic musicians and emotech pioneers, to see how Lyria 4 in Flow Music could fit into their music creation process and spark inspiration in the studio. They used it to sketch out rough ideas and push their sound in new directions. With audio references, they could take a melody from their heads and reshape it on the fly, a process they call "shapeshifting."

Producer and songwriter Patrick Jordan-Patrikios has used early access to Lyria 4 to develop a new album, *Hallucinations*, inspired by the feeling of hearing a song before it exists. Patrick used Flow Music’s conversational prompting and voice modes, as well as tapping into Drum Machine Pro and Flow Music Spaces, to construct rhythmic profiles, synth patches, and mirror tracks for his album.

Every track in Patrick’s album will come with the raw Lyria output, so you can hear the first stem Patrick created with Lyria along with his final finished song.

Try Lyria 4 today in [Google Flow Music](https://flowmusic.google/) and bring your next musical idea to life.
