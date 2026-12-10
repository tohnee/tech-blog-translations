---
title: "Nano Banana 3 brings precise creative control to your images"
source: https://blog.google/innovation-and-ai/models-and-research/gemini-models/nano-banana-3/
site: gemini
date: 2026-12-08
authors: Bea Alessio
crawled: 2026-12-10
---

*Last updated on December 9, 2026*

Today we’re introducing [Nano Banana 3](http://deepmind.google/models/nano-banana/nano-banana-3) — our best image model yet, built to give people more precision and control over their creations. It directly addresses top user feedback from the past year, introducing more granular controls, transparent backgrounds, reliable character consistency, and high-quality multi-turn edits.

Nano Banana 3 lets you tweak, build, and polish your work step by step. Swap a poster headline without breaking the layout, move a product while the lighting adjusts automatically, recolor an asset with exact hex codes, or export clean logos on transparent backgrounds.

Here are all the new capabilities that are available within the model. Try Nano Banana 3 today in the [Gemini app](http://gemini.google.com/images), [Google AI Studio / the Gemini API](https://ai.studio/nanobanana3), [Gemini for business](https://cloud.google.com/blog/topics/developers-practitioners/devs-guide-to-nano-banana-3), [Google Flow](http://flow.google.com/), and more. Availability and specific features will vary by product.

[a YouTube video showing Nano Banana 3](https://www.youtube.com/watch?v=Np09kWcQXzU)

## What’s new in Nano Banana 3?

Nano Banana 3 has a better understanding of what's in an image. It recognizes the individual objects, subjects and details, and can separate them into distinct pieces. That means you can change one piece at a time, instead of starting over every time you want something different.

- **Isolate anything with a tap or prompt:** Nano Banana 3 uses spatial understanding to identify and isolate the pixel boundaries of objects from a simple tap, doodle, or prompt description. This lets users target and edit a single object while keeping the rest of the scene completely untouched.

[Click to change the material of a frog, and drag a trio of mushrooms from one spot to another in the image.](https://storage.googleapis.com/deepmind-media/DeepMind.com/Models/nano-banana/drag/index.html)

**Split any image into layers:** Prompt a flat image into separate layers: the background, the objects, and the text. Nano Banana 3 fills in what was hidden behind each piece, so you can work on one layer without disturbing the others.

[Click to expand the picture into different layers: cowboy hat, wildflowers, human figure, left boulders, saddle and boulder, mossy foreground, rolling hills, mountain ridge, and sky backdrop. Click again to collapse it into a single image.](https://storage.googleapis.com/deepmind-media/DeepMind.com/Models/nano-banana/layers/index.html)

**Color and font control:** Recolor an object with a specific hex code, or restyle text by naming a font.

[A hand holding a record. Click to change the font or the color on the record cover.](https://storage.googleapis.com/deepmind-media/DeepMind.com/Models/nano-banana/brand/index.html)

**Make any background transparent:** Create stickers, icons, and assets on transparent backgrounds, or pull subjects out of existing images.

![Stickers with transparent backgrounds](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/04_-_Transparent_stickers.width-1200.format-webp.webp)

- **Live editable text and scene-aware effects:** Request SVG outputs in the API or Google Flow to upgrade from static layers into live editable text and scene-aware effects, giving you layered, customizable files instead of flat images.
  - **Fully editable text:** Rewrite, restyle, or reposition copy directly inside the vector file.
  - **Adaptive scene effects:** Shadows shift dynamically, labels conform to curved surfaces, and reflections react to background elements like water.

[Text editing](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_videos/nano-banana____live-text-editing__silver-soda-can-text-3840x2160_1.mp4)

[adaptive lighting](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_videos/nano-banana__demo-svg-light__16-9__under-32mb_1.mp4)

[Reflection](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_videos/nano-banana__demo-svg-reflection__16-9_cHjct1d.mp4)

[wrapping](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_videos/nano-banana__demo-svg-wrapping__16-9_EeppKSS.mp4)

[Shadow](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_videos/nano-banana__demo-svg-shadow__16-9.mp4)

## What’s improved in Nano Banana 3?

We also worked on the things you rely on most, wherever you use Nano Banana 3.

- **Multi-turn consistency:** Refine your scene step by step. The model follows evolving requests more closely while the rest of the composition stays the same.

[Precision editing](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_videos/nano-banana____precision-editing__fashion-shoot-image-comparison-3840x21_L3H1Cr5.mp4)

- **Subject consistency:** Keep characters and products recognizable from scene to scene.
- **Text rendering and localization:** Render crisp, legible text, or translate copy inside existing visuals.
- **Visual quality and upscaling:** Experience richer lighting, finer textures, and improved instruction following across native 1K and 2K outputs, with options to upscale up to 4K and 8K.

![a pair of glasses shown across multiple images](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/Consistency.height-605.format-webp.webp)

![Original language text](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/nano-banana-text-rendering-09-wm.height-605.format-webp.webp)

![Localized text](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/Translation.height-605.format-webp.webp)

![High quality visual](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/nano-banana-visual-quality-03-wm.height-605.format-webp.webp)

- **Brand and style control:** Keep a style consistent across images using multiple reference images, so a set of visuals follows the same design system.
- **Real-world knowledge:** Grounded in the Gemini model’s real-world knowledge and web search, Nano Banana 3 more accurately renders specific subjects and real-world concepts.
- **Aspect ratios:** Adapt images to different aspect ratios.

![a collage of pictures showing boxes, a book and a room with similar script reading "trace"](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/BrandControl.height-605.format-webp.webp)

![A magnet attracting small particles of metal](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/nano-banana-world-knowledge-02-w.height-605.format-webp.webp)

![A vase at different aspect ratios](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/nano-banana-aspect-ratios-03-wm.height-605.format-webp.webp)

## Building with and for creatives

Nano Banana 3 was built to push the boundaries of design and creative development, amplifying human craft and serving as a tool for creators. We’ve listened to what creatives, builders, and designers need to help shape this model, and we’re excited to bring these capabilities directly into the products where they already live and work. We’re starting with integrations rolling out in platforms like Adobe, Figma Weave, Comfy, and Unreal Engine, so users can explore even more freely within their existing workflows.

With spatial intelligence, native layering, and precise brand control, the model opens up new creative avenues across disciplines — from architecture and fashion to game design, typography, and beyond.

We’re collaborating closely with leading creatives across some of these domains, like [ZHA](https://www.zha.com/) and [Temi Coker](https://temicoker.co/), to build with Nano Banana 3 in real-world creative workflows. We look forward to sharing more of what they create in the coming months.

[architecture](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_videos/nano-banana__architecture_16.9.mp4)

[nano banana game](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_videos/nano-banana__game_16.9_MOxwbU4.mp4)

[Nano Banana Environment](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_videos/nano-banana__environment_16.9_7LNh1dr.mp4)

[stickers NB](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_videos/nano-banana__stickers_16.9_tepKU3v.mp4)

[NB Lamp](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_videos/nano-banana_lamp-print-3D-demo_1.mp4)

## What partners are saying

We’re already seeing developers, creative platforms, and enterprise teams integrate Nano Banana 3 into their products. Here’s what early partners are saying:

> Adobe Firefly, our AI creative studio, gives creatives choice of leading industry AI models directly in the tools they trust to do their most important work, and Gemini Nano Banana 3 extends that, giving creatives even more accuracy and consistency across iterative image edits.
>
> — Forest Key, Vice President, Adobe Firefly & Agentic AI, Adobe

> Our users direct their images, so they need a model that understands exactly what they mean. Nano Banana 3 stands out for its intelligence. It’s one of the most precise models we’ve evaluated, with an exceptional grasp of creative intent, detailed instructions, and spatial relationships. It gets what users want to create and how to shape it.
>
> — Mor Lifshits, Head of Product, Artlist

> Most image models are judged on a single pretty picture. ComfyUI judges them on whether a team can build a pipeline around them. Google’s new image model delivers both: true 8K images in about a minute, edits that stay inside the mask, and cutouts with real transparency.
>
> — Yannik Marek, Co-founder, Comfy

> Gemini Nano Banana 3 raises the bar for creative work, with a big leap in consistency and spatial understanding. In Figma Weave, creators can turn images and references into a full photoshoot or campaign, breaking scenes into separate layers to edit individual elements while preserving key details across changing viewpoints and compositions. As AI models improve, workflows in Weave become even more powerful.
>
> — Itay Schiff, Creative Director, Figma Weave

> We’ve been testing the latest image model across the kinds of jobs our customers run every day: product shots, packaging, branded campaigns. It’s fantastic at holding onto the details that brand work depends on, and it’s fast. We’re excited to bring it to the FLORA canvas and see what creative teams make with it!
>
> — Alex Li, Founder, Flora AI

> More creative direction now happens in chat. Teams on Magnific brief agents the way they’d brief a designer, so the image has to match the brief. Google’s new image model lets us deliver that: the exact text you asked for, and the same character from one image to the next. That’s what makes agents ready for client work.
>
> — Omar Pera, Chief Product Officer, Magnific (Freepik)

> Nano Banana 3 is a big step forward for image editing. It changes exactly what you ask for and leaves the rest of the photo alone. It supports output up to 8K, and creators can edit the same image again and again without losing quality. For Picsart's creators, that means professional results with no compromise.
>
> — Irina Ter-Simonyan, Sr Director of Product, Picsart

> At Pixelcut, sellers rely on fast, accurate product visuals at scale. Nano Banana 3 cuts 4K render times by 30% while delivering crisp packaging typography, aligned foreground-and-background layers, and alpha-preserving edits that let merchants drop any cutout straight into a finished scene.
>
> — Dominique Yahyavi, Co-founder & CEO, Pixelcut

> For KLIPY, generating expressive, high-quality stickers with native alpha transparency is particularly valuable. Nano Banana 3 enables richer character expressions, dynamic poses, and clean transparent edges while reducing the need for additional post-processing, making it easier to create content for messaging and social platforms at scale.
>
> — Givi Beridze, CEO & Co-Founder, Klipy

## Providing clear ways to verify content

As image models become more capable, we believe it’s critical to give people the tools they need to verify whether an image was created or edited with AI. Every image generated or edited with Nano Banana 3 carries our imperceptible [SynthID watermark](https://deepmind.google/models/synthid/) and [C2PA Content Credentials](https://blog.google/technology/ai/google-gen-ai-content-transparency-c2pa/), making it possible to see a visual’s origin and edit history. You can check image origin directly in the Gemini app, Google Search, and Gemini in Chrome, or upload media to [SynthID Detector.](https://synthid.com/)

## Try Nano Banana 3

Starting today, Nano Banana 3 is rolling out globally:

- **For everyone**
  [1](#footnote-1)
  **:** Try it in the [Gemini app](https://blog.google/innovation-and-ai/products/gemini-app/nano-banana-3-gemini-app/), [Google Search](https://blog.google/products-and-platforms/products/search/nano-banana-3-search/), and [Gemini Notebook](https://blog.google/innovation-and-ai/products/gemini-notebook/comic). If you’re a Google AI Pro, Ultra, or AI Pro for Education subscriber, try it in the [Google Pics](https://blog.google/products-and-platforms/products/workspace/nano-banana-google-pics/) app and inside Google Docs, Slides, and Drive.
- **For creatives and designers:** Try it in [Google Flow](https://blog.google/innovation-and-ai/models-and-research/google-labs/google-flow-nano-banana-3/) with access to additional tools for [Google AI Pro and Ultra subscribers,](https://one.google.com/about/google-ai-plans/#creativity) or try it in the creative tools you already use like Adobe, Comfy, Figma Weave, and many more.
- **For builders:** Try it in [Google Antigravity](https://antigravity.google/blog/nano-banana-3/), build with the Gemini API paid tier, and try it in [Google AI Studio](https://ai.studio/nanobanana3) with a paid API key or if you’re a Google AI Pro or Ultra subscriber.
- **For enterprises:** Try it in [Gemini for business](https://cloud.google.com/blog/products/ai-machine-learning/announcing-nano-banana-3) via the API and rolling out to the agent, in the [Google Pics](https://blog.google/products-and-platforms/products/workspace/nano-banana-google-pics/) app and inside Google Docs, Slides, and Drive for select Google Workspace Business and Enterprise subscriptions, and in [Google Ads](https://ads.google.com/aw/assetstudio).

Nano Banana 3 turns image generation into a true editing workflow. We look forward to seeing how users push the boundaries of what’s possible.
