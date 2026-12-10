---
title: "Raising the bar on quality in Gemini Notebook"
source: https://blog.google/innovation-and-ai/products/gemini-notebook/better-quality-speed-gemini-notebook/
site: google-blog
date: 2026-12-09
authors: Anuja Agrawal
crawled: 2026-12-10
---

[Gemini Notebook](https://notebook.google.com/?e=0%3Fht%3Dpt) was designed to provide clear answers you can trust. Over the past few weeks, we’ve rolled out a wave of upgrades across Gemini Notebook chat to make complex research sharper, faster, and easier to control. These updates are led by our latest [Gemini 4](https://blog.google/innovation-and-ai/models-and-research/gemini-models/introducing-gemini-4-hydrogen/) reasoning models, which are now available to all Google AI subscribers. Here’s what’s new.

## Get more accurate answers you can verify

Real research rarely fits in a single prompt. Notebook now handles multi-document synthesis, complex data, and step-by-step reasoning much more reliably.

- **Improved reasoning and citations:** On NotebookBench, an evaluation framework covering everyday work and study scenarios, Gemini 4 outputs were preferred nearly 9 out of 10 times over Gemini 3 responses. At the same time, total hallucinations dropped by 93%, while improving overall citation accuracy and increasing citation frequency by 21%.
- **More capable information retrieval:** For complex questions, Notebook has improved how it breaks prompts into targeted queries across Notebooks with large source libraries (up to 600 sources), evaluates outputs and combines responses to create better answers. These updates reduce the rate of responses marked unhelpful by users by 33%.
- **Improved mathematical accuracy and data retrieval:** When working with spreadsheets, budgets, or calculations, Notebook now writes and runs custom code about two times more reliably to compute totals, averages, and trends directly from your sources. Additionally, tables, code blocks, math formulas, and right-to-left languages now render more cleanly in chat.
- **Longer sessions that stay on track:** Across extended back-and-forth chats, Notebook manages context more effectively. If your connection drops mid-answer, or if you close your browser, laptop, or app, your work finishes automatically in the background, with answers ready when you return.

![Chart showing Gemini 4 in Gemini Notebook is preferred 9 in 10 times across Study (92%), Work (89%), and Everyday (88%) tasks, cutting major factual errors by 100% and factual inaccuracies and misattributed citations by 93%.](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/02_Quality_Preference_and_Accura.width-1200.format-webp.webp)

## Spend less time waiting for answers

Deeper reasoning doesn’t have to mean slower replies. With Gemini 4, answers complete 13% faster than with previous versions, and complex queries finish more than 33% faster. Together, these improvements make chat in Notebook feel snappier and more responsive than ever.

In the coming weeks, we are also bringing [Gemini Decisions API](https://blog.google/innovation-and-ai/technology/developers-tools/gemini-decisions-api/) to Gemini Notebook chat. It automatically routes quick follow-up questions to faster paths while saving heavier reasoning for the most complex prompts. In internal testing, this approach starts delivering the initial answer for many queries up to 40% faster.

![Chart showing Gemini Notebook speed gains: Gemini 4 makes most common answers 13% faster and complex queries 33% faster now, with 40% faster first response latency coming soon.](https://storage.googleapis.com/gweb-uniblog-publish-prod/images/03_Speed_Stopwatch_Arcs_2400x135.width-1200.format-webp_ZHkiXXn.webp)

## Control how Notebook searches your sources

Different projects call for different boundaries. Alongside improved multi-step search across large notebooks, you now have more precise control over where Notebook looks for answers:

- **Keep chat focused on your notebook:** A new control now lets you fully disable web search in chat, allowing you more control when you prefer answers strictly grounded in the sources you provide. Even when you have Web search enabled, Notebook only searches the web when you explicitly direct it to do so.
- **Pair your files with trusted references:** When you’re looking for authoritative background information, you can now use [Expert Intelligence](https://blog.google/innovation-and-ai/products/gemini-notebook/new-access-textbooks/) to reference 300 open textbooks on topics ranging from Algebra to World History.

[Control](https://storage.googleapis.com/gweb-uniblog-publish-prod/original_videos/04_Source_Control_LaunchVideo_v8_1080p30_wMY07Ka.mp4)

These Gemini Notebook chat quality and speed upgrades are rolling out to Google AI subscribers now. The web search control is available to everyone and faster routing via Gemini Decisions API arriving in the coming weeks for everyone. Try them on your next project at [notebook.google](https://notebook.google/).
