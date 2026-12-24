---
title: "GPT-6.3 Astra"
date: 2026-12-11
source: https://openai.com/index/introducing-gpt-6-3-astra/
crawled: 2026-12-22
---

We’re introducing GPT‑6.3 Astra, our new flagship model for your hardest work. It’s smarter, faster, and a better collaborator.

GPT‑6.3 Astra sets a new frontier across coding, visual design, and professional work. Together, these advances unlock the ability to build things end to end that no model could before. On Terminal-Bench 4.1, GPT‑6.3 Astra scores higher than both Gemini 4 Neon and Claude Fable 5.2, at one-tenth of Fable’s cost per task.

| Benchmark | GPT-6.3 Astra | Claude Opus 5.5 | Claude Fable 5.2 | Gemini 4 Neon |
|---|---|---|---|---|
| Vals Index v2.3<br>*Professional work* | **71.7%**<br>***$15.94*** | 68.6%<br>*$24.93* | 70.4%<br>*$17.93* | 69.8%<br>*$7.36* |
| AA Intelligence Index v5.0.2<br>*General capabilities* | 64.0<br>*$6.13* | 59.1<br>*$10.04* | **64.8**<br>***$26.54*** | 61.5<br>*$6.44* |
| Terminal-Bench 4.1<br>*Agentic coding* | **67.3%**<br>***$4.40*** | 65.8%<br>*$14.30* | 65.8%<br>*$49.98* | 61.2%<br>*$5.82* |
| FrontierCode-AA 2.0<br>*Agentic coding* | 48.4%<br>*$7.78* | 46.9%<br>*$13.46* | **48.8%**<br>***$43.37*** | 44.4%<br>*$8.65* |
| Vals Code Migration v1.1<br>*Agentic coding* | **89.6%**<br>***$46.77*** | 80.5%<br>*$72.30* | 85.8%<br>*$68.68* | 75.8%<br>*$18.09* |
| Terminal-Bench-Science 0.1<br>*Scientific research* | **78.9%**<br>***$10.28*** | 63.3%<br>*$23.21* | 74.6%<br>*—* | 70.5%<br>*—* |
| Harvey Legal Agent Benchmark-AA v1.1<br>*Multi-step legal tasks* | **17.5%**<br>***$13.22*** | 4.2%<br>*$17.93* | 7.2%<br>*$39.84* | 5.8%<br>*$7.57* |
| Julius DeepFinance<br>*Deal analysis* | **64.7%**<br>***$5.99*** | 54.8%<br>*$8.63* | 62.0%<br>*$37.77* | — |
| Data Science (internal)<br>*Business data analysis* | **51.0%**<br>***$13.83*** | 38.9%<br>*$15.74* | 43.5%<br>*$42.31* | 45.7%<br>*$5.24* |

At medium effort, a setting people more commonly use for day-to-day work, GPT‑6.3 Astra achieves the highest scores and the lowest cost per task across key benchmarks.

We’re increasing GPT-6.3 Astra usage by 3x compared to GPT-6.2 Astra for ChatGPT Plus, Pro, and Business users to put our frontier model within reach of more people, for more of their work. And in the API, we’re increasing the speeds at which we serve both standard and fast modes by 25%, making GPT-6.3 Astra our fastest frontier model to date.

GPT-6.3 Astra is also a better collaborator—it communicates clearly, uses your context effectively, and better gets what you mean. Early testers especially appreciated how approachable it felt, even when working through complex ideas.

And for the first time, Astra can perceive motion and sound directly. This allows it to understand how speech, audio, and action fit together, picking up on details that a transcript or still frames would miss.

## Software and hardware engineering

Internal designers and early testers found GPT-6.3 Astra’s frontend designs to be more stylistically creative and responsive. Across 855 website prompts, reviewers preferred the sites built by GPT‑6.3 Astra over those built by GPT‑6.2 Astra in nearly four out of five comparisons.

GPT‑6.3 Astra is better at learning from how a team has built and tested similar features and following the project’s conventions. It’s also better at judging when to involve a developer. If a test won’t run, Astra is more likely to investigate and resolve the issue on its own.

GPT‑6.3 Astra sets a new high of 89.6% on the Vals AI [Code Migration](https://www.vals.ai/benchmarks/code-migration-v1-1) benchmark, which measures how well models can rewrite programs in another language without changing how they work. With a single prompt, an early tester used Astra to build a tool for bringing games to Apple devices. It translates shaders—the code behind visual effects like reflections on water—from DirectX and Vulkan to Metal, Apple’s graphics API.

Alex Starr, AMD Corporate Fellow of Applied AI

Matt Lee, Sr. Staff Engineer, Datadog

### Physical engineering

GPT-6.3 Astra sets a new standard for professional engineering capabilities across mechanical engineering, electrical engineering, and simulation. Astra can take on more complex engineering tasks and is better at seeing them through. Improvements in 3D visual understanding and engineering knowledge help Astra take on time-intensive tasks like converting 3D models into 2D technical drawings, laying out complex circuit boards, and working with dense assemblies. It’s also better at working across multiple stages of an engineering project, including running simulations and using the results to refine a design for greater efficiency and performance, as we recently highlighted in our work with [Mazda](https://openai.com/index/mazda-openai-automotive-design-astra/).

## Visual and audio intelligence

Until now, our models have relied on tools to analyze recordings, for example by transcribing speech or extracting individual frames from a video. GPT‑6.3 Astra can process sound directly as tokens, much as it does text and images, allowing it to pick up on changes in a speaker’s tone and background sounds a transcript might miss. In video, Astra can pick up on movements too subtle to notice in still frames and understand how sounds line up with the action on screen.

GPT‑6.3 Astra can also encode video frames together, a form of compression that uses fewer tokens than processing each frame individually. This makes video analysis faster and less expensive. To catch details it might otherwise miss, Astra can also decide when to revisit a few seconds of an hour-long video at a higher frame rate or listen again to a short exchange.

*LVBench tests how well models answer questions about hour-long videos.*

We gave GPT‑6.3 Astra an AI-generated video of a tennis rally from a single camera angle behind the server. By listening for each racket hit and watching the movements of the players and the ball, Astra reconstructed the ball’s path in three dimensions, including a perspective view showing how high the ball cleared the net, and an overhead view showing where it bounced.

Hannah Elsakr, Global VP, GenAI New Business, Adobe

Agustin Rodríguez, Head of AI Tools, Magnific

Toktar Akhmetov, Head of Agentic Products, Higgsfield

David Wardrope, Staff Machine Learning Scientist, Fin

David Zhao, Co-Founder and CTO, LiveKit

- Adobe
- Magnific
- Higgsfield
- Fin
- LiveKit

### Creating and communicating with video

![](https://cdn.openai.com/mdx-assets/53ee3208-92f2-4220-bf6a-045fcc4ed950/aa1b62eb-52d1-49a4-b9d2-b2fff24cc72c.586f05b4.jpg)

GPT‑6.3 Astra is our best model yet for accelerating creative work, with higher-quality outputs in domains like marketing, design, gaming, and entertainment. This model is substantially better at creating and editing videos and animations—improvements in visual reasoning and coding help it follow a storyboard more closely, create more natural movement, and make precise changes to a scene according to your vision. It’s able to create vivid worlds with a cohesive story, pacing, and dialogue, enabling more people to bring their vision to life.

At OpenAI, our product teams have been using 6.3 Astra to take ideas end-to-end from message to functional prototypes to narrated walkthroughs, while marketing teams have used it to bring storyboards to life.

## Professional work

GPT‑6.3 Astra can solve more difficult problems across disciplines and complete assignments to a higher degree of polish. It’s better at keeping track of important details over the course of a long project and connecting information across documents, images, video, and apps like Slack.

GPT‑6.3 Astra handles complex investment banking and financial modeling work more reliably. It shows stronger judgment in identifying what drives a company’s performance, spotting subtle patterns across financial documents, and explaining what they mean for investors.

It will also power [Astra for Law](https://openai.com/index/astra-law-6-2/), which pairs the model with specialized instructions and search tools to help legal professionals find relevant case law, draft briefs, and conduct legal research.

Anton Biryukov, Director, Applied AI

Daniel Vogel, Chief Operating Officer at Epic Games

Dan Shipper, Co-founder and CEO, Every

Adithya Ramanathan, Head of Applied AI, Hebbia

- Ramp
- Epic Games
- Every
- Hebbia

## Persistent mode

With GPT‑6.3 Astra, we’re introducing persistent mode in Codex and the Responses API. Persistent mode gives Astra more time to work on a single request than it would typically spend, even at max effort. It can work independently for hours, sometimes for more than a day, questioning its assumptions and using what it learns from each attempt to improve the next.

For an animation, Astra can build a custom renderer and fine-tune the lighting until it looks perfect. For a game, it can simulate thousands of playthroughs to find and resolve sudden spikes in difficulty.

We see the benefits of that extra time on two of our hardest internal evaluations. Given up to 24 hours per problem, GPT‑6.3 Astra in persistent mode scored 78.5% on a set of difficult mathematical research problems that were open when first posed, up from 67.3% at max effort. On our KernelGen 1P benchmark, which tests the ability to write correct, high-performance kernels for custom AI hardware, it scored 76.5%, up from 60.8% at max effort.

## Safety and alignment

We’ve expanded our safety evaluations and updated our safeguards to deploy GPT-6.3 Astra and its new capabilities.

Since GPT-6.3 Astra can natively understand audio and video, we’ve adapted how we evaluate and safeguard these inputs. Our safety checks review transcripts of audio and video uploads, and selected video frames for biological and cyber-specific risks.

GPT-6.3 Astra meets the same thresholds as GPT-6.2 Astra under our [Preparedness Framework](https://openai.com/index/updating-our-preparedness-framework/): Critical for cybersecurity and High for both biological and chemical capabilities and AI self-improvement.

GPT-6.3 Astra performed similarly to GPT-6.2 Astra on most of our alignment evaluations. We trained GPT-6.3 Astra to be more helpful and better at working through obstacles. In testing, it completed more tasks when alternative approaches were permitted. However, in some evaluations, it was also more likely to continue past warnings or take actions beyond what the user had asked it to do. These regressions were primarily in lower-severity behaviors.

We’ve also improved GPT-6.3 Astra’s ability to distinguish between disallowed and allowed requests. In our evaluations of challenging prompts, it achieved a lower rate of unnecessary refusals while handling requests for disallowed content safely at a similar rate to GPT‑6.2 Astra.

For cybersecurity requests, our safeguards may still block legitimate work more often than we intend. We’ll continue to calibrate these safeguards to minimize unnecessary disruptions. Individual security researchers can [express interest in joining the Daybreak Blue alpha for GPT‑6 Astra](https://docs.google.com/forms/d/e/1FAIpQLSdQu8mNYXDpUW_0kRS6JBWBPMWfUjjxi6xLi8AkFPObLupkpg/viewform) as we prepare to bring more capable models to more of the security community.

More information can be found in our [system card](https://deploymentsafety.openai.com/gpt-6-3-astra).

## Pricing and availability

GPT‑6.3 Astra is rolling out starting today in ChatGPT and Codex for all Plus, Pro, Business, Edu, and Enterprise users, as well as in the API as `gpt-6.3-astra`. In the API, prices per million tokens are unchanged from GPT-6.2 Astra ($8 for input, $0.40 for cached input, and $40 for output, all per million tokens).

We’re rolling out audio and video understanding with GPT‑6.3 Astra in ChatGPT and Codex. To get started, simply drop in a video or audio recording and ask Astra a question about it. Developers can also access audio and video understanding capabilities through the Responses API and the Agents API.

You can enable persistent mode in your Codex settings.
