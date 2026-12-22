---
title: "Qwen-SVG: Unified Vision-Language-Audio Generation via Pure Code Representation"
date: 2026-12-10
source: https://qwen.ai/blog?id=qwen-svg
crawled: 2026-12-22
author: QwenTeam
tags: ["Research"]
---

# Qwen-SVG: Unified Vision-Language-Audio Generation via Pure Code Representation

[GITHUB](https://github.com/QwenLM/Qwen-SVG)

**Technical report:** [Read on GitHub](https://github.com/QwenLM/Qwen-SVG/blob/main/Qwen-SVG-tech-report.pdf) · [Download PDF](https://ofasys-vgen-shanghai.oss-cn-shanghai.aliyuncs.com/qwen-svg/blog/github-fda6b51-20261210T065428Z/Qwen-SVG-tech-report.pdf?OSSAccessKeyId=LTAI5t8TikiJXmb33ncSnHJz&Expires=1828421668&Signature=sIN56qYhGKypOZCq6Jb4%2BCLrk9s%3D)

## Overview

**A central challenge in multimodal intelligence is semantic alignment across modalities.** Language conveys explicit meaning through symbols, vision records changes in space and time as pixels, and audio captures acoustic dynamics as waveforms. Visual and audio signals are typically mapped into latent spaces to extract meaning, but these representations often remain implicit and difficult to interpret.
To bridge this semantic gap at its root, we need an explicit, unified, and interpretable representation. This motivates our proposal:

**Qwen-SVG generates vision, language, and audio using a shared representation written entirely in code.**

- **Vision | Drawing with code 🎨** — Images and videos use `<path>` to draw shapes, `<linearGradient>` to depict light and shadow, and `<animateTransform>` to set objects in motion.
- **Language | Writing with code ✍️** — `<text>` lays out multilingual text, while `<path>` traces letterforms and calligraphic strokes.
- **Audio | Synthesizing sound with code 🎵** — `<cosine>` stores quantized cosine coefficients, and `<band>` represents low-level noise. A JavaScript decoder uses both to reconstruct speech, sound effects, and music.

## One code file for visuals, text, and sound

![The generated code appears on the left. On the right, three panels show the character’s movements, the Chinese subtitles, and the reconstructed speech waveform.](https://ofasys-vgen-shanghai.oss-cn-shanghai.aliyuncs.com/qwen-svg/blog/ae59879-20261208T181805Z/assets/tea-scene.gif?OSSAccessKeyId=LTAI5t8TikiJXmb33ncSnHJz&Expires=1828296566&Signature=B0vbPNUceazZ80IEqkWoKvRKPpU%3D)

The tea scene uses **CodeImage for appearance, CodeVideo for motion, CodeLanguage for subtitles, and CodeAudio for sound**.
CodeImage draws Doraemon and his teacup. CodeVideo animates him lifting the cup, CodeLanguage displays his dialogue as subtitles, and CodeAudio encodes his voice.
All four appear in a single SVG file. The browser renders the scene, and JavaScript decodes the audio.

[Watch the rendered video with sound (MP4)](https://ofasys-vgen-shanghai.oss-cn-shanghai.aliyuncs.com/qwen-svg/blog/f135dd4-20261208T200926Z/assets/01doreamen.mp4?OSSAccessKeyId=LTAI5t8TikiJXmb33ncSnHJz&Expires=1828296566&Signature=cZPKzmzi%2BRc0NqBwjSSzSNcO9KQ%3D) or download the [source file (SVG)](https://ofasys-vgen-shanghai.oss-cn-shanghai.aliyuncs.com/qwen-svg/blog/f135dd4-20261208T200926Z/assets/01doreameng.svg?OSSAccessKeyId=LTAI5t8TikiJXmb33ncSnHJz&Expires=1828296566&Signature=d5SljOvfBzN6by9ySs77MP4iNKM%3D) and open it in your browser. (If your browser blocks audio autoplay, click the scene to hear the sound.)

[![Video](https://ofasys-vgen-shanghai.oss-cn-shanghai.aliyuncs.com/qwen-svg/blog/f135dd4-20261208T200926Z/posters/01doreamen.jpg?OSSAccessKeyId=LTAI5t8TikiJXmb33ncSnHJz&Expires=1828296566&Signature=UXTju1cBjfvWc%2BbaLZKsr7Sr6NI%3D)](https://ofasys-vgen-shanghai.oss-cn-shanghai.aliyuncs.com/qwen-svg/blog/f135dd4-20261208T200926Z/assets/01doreamen.mp4?OSSAccessKeyId=LTAI5t8TikiJXmb33ncSnHJz&Expires=1828296566&Signature=cZPKzmzi%2BRc0NqBwjSSzSNcO9KQ%3D)

Play the tea scene: motion, subtitles, and sound generated from one SVG file.

## Vision | Drawing with code

### CodeImage · Paths for shape and gradients for color

CodeImage builds objects from `<path>` elements and basic shapes. Gradients such as `<linearGradient>` depict lighting and materials, while `<g>` groups elements by object or part. This structure makes it easy to find and edit individual parts of a rendered image.
The photograph of lilacs and a teacup shows how a photo translates into code. Paths trace the outlines, gradients capture variations in the color of the petals and the tea, and opacity gives the glass its translucent appearance.

View the [rendered image (PNG)](https://ofasys-vgen-shanghai.oss-cn-shanghai.aliyuncs.com/qwen-svg/blog/f135dd4-20261208T200926Z/assets/02lilac.png?OSSAccessKeyId=LTAI5t8TikiJXmb33ncSnHJz&Expires=1828296566&Signature=WIbHJGIgiS4dp%2BHa2wvnfvgk0NE%3D) or download the [image source (SVG)](https://ofasys-vgen-shanghai.oss-cn-shanghai.aliyuncs.com/qwen-svg/blog/f135dd4-20261208T200926Z/assets/02lilac.svg?OSSAccessKeyId=LTAI5t8TikiJXmb33ncSnHJz&Expires=1828296566&Signature=cRWOPNjwVfNGCb9G0pqI2UqNLpQ%3D) and open it in your browser.

![A reference photo of lilacs and a teacup appears alongside the vector image drawn layer by layer. The corresponding SVG code is highlighted as each layer appears.](https://ofasys-vgen-shanghai.oss-cn-shanghai.aliyuncs.com/qwen-svg/blog/b164b2e-20261208T191826Z/assets/PixelImage-CodeImage.gif?OSSAccessKeyId=LTAI5t8TikiJXmb33ncSnHJz&Expires=1828296566&Signature=dl7%2FQQkW%2BrkUz%2B2kM5hdulmdnUg%3D)

### CodeVideo · Animating objects with timed transforms

CodeVideo adds motion and timing to an image. It uses `<animateTransform>` or CSS `@keyframes` to move, rotate, and scale objects in a static scene. Parameters and keyframes specify how each object moves and when.
Separate keyframe rules control the butterfly's wingbeats, its body posture, and its drift across the flowers.

Watch the [rendered video (MP4)](https://ofasys-vgen-shanghai.oss-cn-shanghai.aliyuncs.com/qwen-svg/master/2b21ec2-20261209T183415Z/assets/03butterfly.mp4?OSSAccessKeyId=LTAI5t8TikiJXmb33ncSnHJz&Expires=1828377255&Signature=o%2FeM3t00emeu9j6%2BOZbBrISf4dY%3D) or download the [video source (SVG)](https://ofasys-vgen-shanghai.oss-cn-shanghai.aliyuncs.com/qwen-svg/master/2b21ec2-20261209T183415Z/assets/03butterfly.svg?OSSAccessKeyId=LTAI5t8TikiJXmb33ncSnHJz&Expires=1828377255&Signature=qHHVNVwdIcbkHFNaRsVI1IWa1Eg%3D) and open it in your browser.

![The butterfly’s keyframes, motion path, and corresponding CSS show how the code controls its movements and position.](https://ofasys-vgen-shanghai.oss-cn-shanghai.aliyuncs.com/qwen-svg/master/2b21ec2-20261209T183415Z/assets/Qwen-SVG-p14-keyframe-corridor-EN.webp?OSSAccessKeyId=LTAI5t8TikiJXmb33ncSnHJz&Expires=1828377255&Signature=sSFwaDzYk1ylAQvQYDn1mVNFGLw%3D)

[![Video](https://ofasys-vgen-shanghai.oss-cn-shanghai.aliyuncs.com/qwen-svg/master/2b21ec2-20261209T183415Z/posters/03butterfly.jpg?OSSAccessKeyId=LTAI5t8TikiJXmb33ncSnHJz&Expires=1828377255&Signature=C1Jz3aN8dH%2B2MpHjffaClCqPeVo%3D)](https://ofasys-vgen-shanghai.oss-cn-shanghai.aliyuncs.com/qwen-svg/master/2b21ec2-20261209T183415Z/assets/03butterfly.mp4?OSSAccessKeyId=LTAI5t8TikiJXmb33ncSnHJz&Expires=1828377255&Signature=o%2FeM3t00emeu9j6%2BOZbBrISf4dY%3D)

Play the butterfly animation generated with CodeVideo.

## Language | Writing with code

CodeLanguage encodes both the text and the shapes of its characters. It supports editable multilingual typesetting and calligraphy drawn with vector paths. Text can take two forms.

- **Typesetting with `<text>`** preserves the characters and uses fonts, coordinates, and spacing to control the layout. Each line of the English poem *Hope is the thing with feathers* is a separate text element, so both the words and the layout can be edited directly.
- **Writing with `<path>`** captures character outlines and the paths of individual strokes. In “Spring Dawn,” each character has its own `<g>` group. The `ink` paths define its outline, and the `median` paths trace its strokes in writing order. The result is a poem written in vertical calligraphy.

View the [rendered stroke paths (PNG)](https://ofasys-vgen-shanghai.oss-cn-shanghai.aliyuncs.com/qwen-svg/blog/f135dd4-20261208T200926Z/assets/04spring.png?OSSAccessKeyId=LTAI5t8TikiJXmb33ncSnHJz&Expires=1828296566&Signature=6FXsV8s6vEXRBk8Go0%2FY%2FkFn7G0%3D) or download the [image source (SVG)](https://ofasys-vgen-shanghai.oss-cn-shanghai.aliyuncs.com/qwen-svg/blog/f135dd4-20261208T200926Z/assets/04spring.svg?OSSAccessKeyId=LTAI5t8TikiJXmb33ncSnHJz&Expires=1828296566&Signature=WaTzQS%2B95wQaBzr%2FWJc%2BLVILzxQ%3D) and open it in your browser.

![Text elements form the lines of English verse, and glyph paths form the Chinese calligraphy. The corresponding SVG code appears beside each example.](https://ofasys-vgen-shanghai.oss-cn-shanghai.aliyuncs.com/qwen-svg/blog/b164b2e-20261208T191826Z/assets/hope-and-spring-dawn.gif?OSSAccessKeyId=LTAI5t8TikiJXmb33ncSnHJz&Expires=1828296566&Signature=sbivjIfcpMfCcWRR5JKGEsv%2BMjg%3D)

## Audio | Synthesizing sound with code

CodeAudio represents speech, sound effects, and music through frequency components, energy values, and gain. Each `<cosine>` element stores quantized cosine coefficients for one window. The `<band>` elements describe the background energy envelope of low-level noise.
The JavaScript decoder reads these parameters, synthesizes a waveform for each window, and adds the waveforms where adjacent windows overlap. The figure labels the resulting waveform WaveAudio. In this example, 107 lines of code reconstruct 73,168 audio samples.

![The JavaScript decoder reads the audio code and synthesizes the frequency components step by step to reconstruct the speech waveform.](https://ofasys-vgen-shanghai.oss-cn-shanghai.aliyuncs.com/qwen-svg/blog/b164b2e-20261208T191826Z/assets/codeaudio-reconstruction.gif?OSSAccessKeyId=LTAI5t8TikiJXmb33ncSnHJz&Expires=1828296566&Signature=CoWm1yvIVX3cIGwz95tLklNuS4w%3D)

[Download the decoded MP3](https://ofasys-vgen-shanghai.oss-cn-shanghai.aliyuncs.com/qwen-svg/tmp/shinchan-20261210T080258Z/%E8%9C%A1%E7%AC%94%E5%B0%8F%E6%96%B0.mp3?OSSAccessKeyId=LTAI5t9A9sgMbfwc31wizxYZ&Expires=1828425779&Signature=Jtdjvecn7KtlwJEdgrn%2B3JcicWY%3D), or [download the SVG source](https://ofasys-vgen-shanghai.oss-cn-shanghai.aliyuncs.com/qwen-svg/tmp/shinchan-20261210T080258Z/%E8%9C%A1%E7%AC%94%E5%B0%8F%E6%96%B0.svg?OSSAccessKeyId=LTAI5t9A9sgMbfwc31wizxYZ&Expires=1828425778&Signature=HG9Ke4drNmB0MXMUgFrHx368WFI%3D).

<details>

<summary>Technical details on reconstructing waveforms from cosine components</summary>

### From curves to waveforms

![On the left, moving a control point changes a Bézier curve. On the right, changing a cosine coefficient reshapes the synthesized waveform.](https://ofasys-vgen-shanghai.oss-cn-shanghai.aliyuncs.com/qwen-svg/blog/b164b2e-20261208T191826Z/assets/bezier-and-cosine.gif?OSSAccessKeyId=LTAI5t8TikiJXmb33ncSnHJz&Expires=1828296566&Signature=esPd787QM2GXfqe48XO%2FPFJKxck%3D)

CodeImage draws a curve from a weighted combination of control points. CodeAudio reconstructs sound from a weighted combination of windowed cosine components. Adjusting a control point changes a shape in space, while adjusting a coefficient changes an oscillation over time. Both representations make those parameters explicit.

### Windowing and encoding

![The audio waveform is divided into overlapping windows, each paired with the code for its cosine coefficients.](https://ofasys-vgen-shanghai.oss-cn-shanghai.aliyuncs.com/qwen-svg/blog/b164b2e-20261208T191826Z/assets/codeaudio-windowing.gif?OSSAccessKeyId=LTAI5t8TikiJXmb33ncSnHJz&Expires=1828296566&Signature=QIcrMa3WrsOYz5%2FytM4R8MdCHgE%3D)

[View the waveform detail (JPG)](https://ofasys-vgen-shanghai.oss-cn-shanghai.aliyuncs.com/qwen-svg/blog/7e374b8-20261208T180556Z/assets/audio-windows.jpg?OSSAccessKeyId=LTAI5t8TikiJXmb33ncSnHJz&Expires=1828296566&Signature=YadeUI9P7QFL1nmWQLfBlTatoC8%3D)

CodeAudio divides the waveform into short, overlapping windows. It encodes their cosine coefficients using C-DCT, a transform based on the modified discrete cosine transform (MDCT). The Mandarin speech sample shown here uses a 16 kHz sampling rate, a 64 ms window, and a 32 ms hop. Each `<cosine>` element records the selected frequency-bin indices and their quantized coefficients for one window.

### Coefficients and gain

![Windowed cosine components are weighted by their signed coefficients and summed to form the waveform for one window.](https://ofasys-vgen-shanghai.oss-cn-shanghai.aliyuncs.com/qwen-svg/blog/b164b2e-20261208T191826Z/assets/codeaudio-cosines.gif?OSSAccessKeyId=LTAI5t8TikiJXmb33ncSnHJz&Expires=1828296566&Signature=VM3TkpaLS17fup4WaOP9bncXaQI%3D)

`bins` stores frequency-bin indices and their signed coefficients. `gainOffsetDb` sets the gain offset of a window relative to its block. In this line from the clarinet waltz, the window at 9.536 seconds has a gain offset of −20 dB, and bin 50 has a quantized coefficient of −9.

`<cosine at="9.536s" gainOffsetDb="-20" bins="50:-9"/>`

</details>

## Conclusion

Qwen-SVG goes beyond an attempt to unify vision, language, and audio generation through pure code. It explores a new paradigm for general intelligence: **transforming the multimodal world from implicit, continuous signals into structured code that can be read, edited, composed, and executed.**
In this framework, the model does more than generate pixels and waveforms: it builds descriptions of the world that can be understood, modified, and executed. By releasing Qwen-SVG, we hope to help multimodal generation progress from **“perceptual realism”** to **“semantic unity”**, and from **“black-box sampling”** to **“controllable creation”**, while further connecting it with reasoning, tool use, and interaction with the environment.

The expressive limits of SVG mean that Qwen-SVG cannot yet capture the full complexity of the real world; it is an initial exploration. Code, however, extends far beyond SVG and can serve as a unified medium connecting perception, reasoning, and action. We see this as a starting point toward a broader goal: **the future of intelligence lies not only in generating the world's appearances, but also in understanding, writing, and running its underlying structures.**

## Citation

```bibtex
@misc{QwenSVG,
  title  = {{Qwen-SVG}: Unified Vision-Language-Audio Generation via Pure Code Representation},
  author = {Zhang, Zekai and Zhang, Yanran and Yin, Shengming and Yan, Kun and Xu, Xiao and Liu, Dayiheng and Zheng, Bo and Wu, Chenfei},
  year   = {2026},
  month  = dec
}
```
