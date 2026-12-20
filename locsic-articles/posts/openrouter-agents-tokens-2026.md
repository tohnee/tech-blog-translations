---
title: "Agents Are Now AI's Biggest Users: Three Changes in OpenRouter's Annual Report"
date: 2026-12-14
source: https://locsic.com/thinking/openrouter-agents-tokens-2026/
author: Phoenix Lee
license: CC BY-NC-ND 4.0
crawled: 2026-12-20
---

# Agents Are Now AI's Biggest Users: Three Changes in OpenRouter's Annual Report

> 原文：https://locsic.com/thinking/openrouter-agents-tokens-2026/ · Phoenix Lee / Locsic.com · [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/)

---
![Agents Are Now AI's Biggest Users: Three Changes in OpenRouter's Annual Report](https://locsic.com/media/articles/openrouter-agents-tokens-2026/en-cover-site.png)

On February 6, 2026, agentic keys on the model aggregation platform OpenRouter sent more tokens in a single day than human keys for the first time. The two labels come from the report's classification of API keys by how each key behaves. By November, agentic keys sent 79% of the tokens on the platform. OpenRouter published its annual report, State of AI 2026, in December. It covers 3.13 quadrillion tokens and 209 billion requests that passed through the platform from December 2025 to November 2026. This article draws on the report to look at three things: who is using the models, why the unit price fell, and how much spend kept up with usage.

## 1 What the report measures

OpenRouter is a gateway that developers use to call large language models. A developer connects a single API and can call models from dozens of labs. Several inference providers often compete to serve the same model, and the platform assigns each request to one of them. The report's author, Peter Walker, writes that the figures cover only traffic on OpenRouter itself, so they are not the whole market. He adds that the report does not list which usage is left out. It groups paid accounts into categories such as AI startups, enterprises, and developers. Enterprises are managed accounts and organizations with 500 or more employees; "managed account" is the report's own term, and it does not define it further. Developers are the other accounts that show coding signals: traffic from coding apps, heavy tool calling, or an engineering job title. Calls are billed by the token, and the report counts usage the same way.

The report classifies keys as agentic or human by how the key behaves, not by who is behind it. The platform gives each key a score from 0 to 1 based on a weighted combination of seven signals. Four of them are the rate of tool calls, the time gap between requests, the number of turns per request, and the average number of tools sent with a request. Keys that score 0.5 or higher are agentic; keys below 0.25 are human; the rest are mixed keys. The report cautions that a person may be closely supervising an agentic key.

Platform prices in this article are blended prices: total paid spend divided by paid tokens. It blends the prices of cached input, uncached input, and output. The blend also shifts as each model's share of traffic changes. It is not the list price of any single model.

## 2 Who is using the models: from chat windows to agent loops

In the week of December 1, 2025, the platform processed 5.4 trillion tokens. In the last full week of November 2026 it processed 250 trillion tokens. Total tokens over these 12 months were 25 times those of the previous 12 months, and nearly half of them came in the last eight full weeks.

![Agentic keys passed human keys in weekly tokens in February 2026: weekly tokens on OpenRouter in trillions, by API key behavior class (Figure 1; source: OpenRouter, State of AI 2026, Fig. III.1)](https://locsic.com/media/articles/openrouter-agents-tokens-2026/en-fig1-takeoff.png?locsic_rev=171997ea357ff089)

Agentic keys passed human keys in weekly tokens in February 2026: weekly tokens on OpenRouter in trillions, by API key behavior class (Figure 1; source: OpenRouter, State of AI 2026, Fig. III.1)

Agentic keys drove most of the growth. Their share of tokens rose from 19% in December 2025 to 79% in November 2026. After they passed human keys on February 6, the gap widened steadily through the spring, then sharply in the autumn. In the week of November 23, agentic keys sent 8.3 times as many tokens as human keys.

The gap comes from a difference in how the models are used. Human users mostly send one message and read one reply. An agent calls the model again and again to finish a task, and at every step it sends the earlier instructions, files, and tool results back to the model. The report's data for October 2026 shows the size of this difference.

- **Turns per conversation**. Agentic keys averaged 112 turns, human keys 6.
- **Requests with tool calls**. 80% of requests from agentic keys called a tool, against 1% from human keys.
- **Interval between requests**. The median gap between two requests from agentic keys was 8.5 seconds, against 47 seconds for human keys.
- **Length of a single request**. Agentic keys averaged 86,200 tokens per request and human keys about 3,500, about 24 times as many. In December 2025 the ratio was 11.
- **Share of input**. 99% of the tokens agentic keys used in October were input tokens.

The ratio of input to output changed as well. Agentic keys sent 61 input tokens for every output token in January and 94 in November. Human keys stayed at about 8 all year.

In November, agentic keys sent only 21% of requests, yet accounted for 79% of tokens and 54% of spend.

The agentic share of tokens began rising at different labs, several months apart. Anthropic released Claude Opus 4.5 in early December 2025, and within a week the agentic share of tokens on Anthropic models rose from 24% to 42%. At Anthropic and Moonshot AI, more than half of tokens came from agentic keys as early as January. At DeepSeek the share stayed in the single digits for the months after December 2025 and had risen only to 16% by April 2026. After DeepSeek released V4 Flash at the end of April, the share rose to 52% in May. Xiaomi went from 41% to 89% and NVIDIA from 46% to 88% between February and March, and OpenAI went from 44% to 71% between July and August. By November, Google was the only lab in the report still below half, although its newest models, such as Gemini 4 Argon, were already in the upper 80s. The report's explanation is that the agentic share rose fastest at labs whose traffic is mostly coding, and more slowly at labs where chat and data processing make up a larger share of tasks.

## 3 Why the unit price fell: mostly for reasons other than model price cuts

From the first full week of January 2026 to the week of November 23, the blended price per million paid tokens on the platform fell from $0.88 to $0.14, a drop of 84%. It stayed between $0.60 and $0.80 through the spring, turned clearly downward from mid-July, and reached $0.28 by early September.

![Blended price fell 84% in a year, mostly from caching and traffic mix: blended price per million paid tokens on the left, and the decomposition of the drop from January 5 to November 9 on the right, in percentage points of the log change (Figure 2; source: OpenRouter, State of AI 2026, Figs. V.1 and V.2)](https://locsic.com/media/articles/openrouter-agents-tokens-2026/en-fig2-price.png?locsic_rev=68bdd28d74eeb926)

Blended price fell 84% in a year, mostly from caching and traffic mix: blended price per million paid tokens on the left, and the decomposition of the drop from January 5 to November 9 on the right, in percentage points of the log change (Figure 2; source: OpenRouter, State of AI 2026, Figs. V.1 and V.2)

It is easy to attribute this drop to a price war among model vendors. The report's decomposition gives a different account. It takes the fall in price from $0.88 to $0.17 between January 5 and November 9, breaks it into parts, and calculates how much each part contributed. The decomposition uses data only through November 9, two weeks before the end of the 84% window, so its drop is 81% rather than 84%.

- **A higher cache hit rate contributed 33 percentage points**. The cache hit rate is the share of input tokens read from cache. Across all paid input, the cache hit rate rose from 28% to 85%.
- **A shift of traffic toward open-weight models contributed 28 percentage points**. The share of open-weight models in tokens rose from 34% to 75%. An open-weight model has public parameters, and any provider can download them and run the model.
- **A higher share of input contributed 16 percentage points**. Output tokens fell from 8.0% to 2.4% of all tokens, and input tokens rose from 92.0% to 97.6%.
- **Lower prices on successor models contributed 3 percentage points**. A successor model is the new model that replaces an older one in the same family.
- **List prices for the same model at the same provider moved slightly up overall**. They added 1 percentage point. The value comes from the report's chart data; the report's text describes this item as the same model getting cheaper at the same provider, which runs opposite to the chart data, and this article follows the chart data.
- **The difference between billed price and list price added half a percentage point to the drop**. Billed price is the price actually charged on the invoice. The gap comes from cache writes, long-context surcharge tiers, provider discounts, and fees.

The first three items (caching, open-weight models, and the input share) together account for 77 percentage points, and newer, cheaper models for only 3. Caching matters most among the three, and the reason is the relative prices of tokens. An agent resends the earlier context at every turn, and if that context can be read from cache, it is billed at the cache price.

For agentic keys' input tokens alone, the cache hit rate rose from 55% in December 2025 to 91% in the week of November 9, 2026. The 28% to 85% in the list above covers all paid input, while the 55% to 91% covers agentic keys only. The effect of this rise can be estimated with the platform's average prices. Set the price of a cached input token to 1. An input token not read from cache costs about eight times as much. Almost all of an agent's tokens are input, so the estimate covers input only. At a cache hit rate of 55%, the average price per input token is 0.55 × 1 + 0.45 × 8 = 4.15. At a hit rate of 91% it is 0.91 × 1 + 0.09 × 8 = 1.63. With no caching at all the average price is 8, so 4.15 and 1.63 are 52% and 20% of the no-caching price. The multiples differ by model, so the platform averages are used here only to show the order of magnitude.

OpenRouter says caching did more to lower agentic costs than any single price cut. Over the same period, the cache hit rate for human keys rose only from 20% to 27%. In January, only 14 providers serving open-weight models met the report's inclusion threshold: at least 5 billion agentic input tokens and a cache hit rate of at least 10%. Their median cache hit rate was 55%. Only DeepSeek itself was above 80%. By November there were 75 such providers; the median had risen to 91%, and 61 were above 80%. The report estimates that if the agentic cache hit rate had remained flat over the year, OpenRouter's users would have paid hundreds of millions of dollars more.

Model vendors' list prices changed as well, in inconsistent directions. The report compared the most-used January model in each of 11 model families with its November successor, pricing both at January's platform-wide mix of cached input, uncached input, and output tokens. Seven were cheaper. Claude Haiku 5.5 is 85% below Haiku 4.5, GPT-6 Luna is 68% below GPT-5 mini, and DeepSeek V4.1 Flash 1017 is 37% below V3.2. Some rose. Kimi K3.1 Pro is 175% above Kimi K2, and Gemini 3.8 Flash is 38% above Gemini 3 Flash.

By key type, agentic traffic went from the most expensive on the platform to the cheapest. In the week of January 5, agentic keys paid $1.00 per million tokens and human keys paid $0.82. By the week of November 9, agentic keys paid $0.12 per million tokens, down 88% and less than a third of the $0.41 paid by human keys. The report says that in the drop for agentic keys, the move to open-weight models and the rise in cache hit rates contributed about equally. The savings for human keys came mainly from switching to newer models.

## 4 How much spend kept up: paid tokens up 52-fold, paid spend 8.4-fold

Usage rose and the unit price fell. What happened to spend can be seen in how paid tokens and paid spend each grew. From the week of January 5 to the week of November 23, paid tokens grew to 52 times their starting level and paid spend grew to 8.4 times.

![Paid tokens grew 52× and paid spend 8.4×, and spend stalled for about six weeks after October: indexed to the week of January 5, 2026, on a log scale (Figure 3; source: OpenRouter, State of AI 2026, Fig. V.11)](https://locsic.com/media/articles/openrouter-agents-tokens-2026/en-fig3-spend.png?locsic_rev=8f5f1c6d5505ef76)

Paid tokens grew 52× and paid spend 8.4×, and spend stalled for about six weeks after October: indexed to the week of January 5, 2026, on a log scale (Figure 3; source: OpenRouter, State of AI 2026, Fig. V.11)

Spend did not keep pace with tokens throughout. In the week of October 5, weekly spend was 8.2 times its January level. It then stayed flat for about six weeks and was 7.6 times its January level in the week of November 16. Over the same stretch, paid tokens rose from 31 times to 44 times. Spend did not exceed its October level until the last week of November. Month over month, spend was growing by only a few percent at the end of November, tokens by 33%.

The report offers two possible explanations and does not choose between them. One is that developers and enterprises started managing budgets seriously after several months of rapid expansion. The other is that cheap models used by agents, such as DeepSeek V4.1 Flash 1017, temporarily absorbed demand that would otherwise have gone to higher-priced models. The report also cites two precedents. Weekly spend stalled for about six weeks in October and November 2025, and for about seven weeks at the end of 2024. Both times it roughly quadrupled over the next four months.

One enterprise sample shows how token growth and spend growth can fall out of step. The report tracked 2,734 enterprise accounts. To be counted, an account had to have spent at least $100 in June, still be paying in November, and show a change of at least 10% in daily paid token volume. Of these accounts, 57% used more tokens in November than in June. Among that 57%, 31% spent the same or less. The numbers for startups are close: 52% used more, and a third of those spent the same or less.

Open-weight models lead in usage; closed-weight models, whose weights are not public, lead in spend. In the week of November 23, open-weight models took 78% of tokens and only 29% of spend. Closed-weight models still took more than 70% of spend. Their spend also grew to nearly six times its January level by mid-November, but their share fell as overall spend grew faster. The change is clearest in coding. On a four-week rolling average, the three open-weight labs Moonshot AI, [Z.ai](http://Z.ai), and DeepSeek together took 34% of coding spend in the week of November 9, and Anthropic took 39%. In the week of December 1, 2025, the three together were at 4%.

Cheap models that are good enough took a large share of the usage. Of the ten highest-scoring models on the Artificial Analysis Intelligence Index, only Claude Opus 5.5 and Claude Sonnet 5.5 took more than 1% of OpenRouter tokens in November. Six of the ten launched during November, so their shares cover only part of the month. DeepSeek V4.1 Flash 1017 ranked 19th on the index, with about half the score of the first-place Claude Fable 5.2. Yet it and the original V4.1 Flash together handled more than a third of all tokens. Price explains a large part of the gap. V4.1 Flash 1017 costs $0.02 per million tokens and Opus 5.5 costs $0.59, about a 30-fold difference. Opus 5.5 still had the most spend of any model, at 14% of the total.

Using several models at the same time is now the norm. The number of models a paid account used each month rose from an average of 3.2 in January to 4.6 in November. Among startups, the 10% of accounts that used the most models used 19 models from 8 labs in November alone. Accounts spending at least $10,000 a month used an average of 44 models in October, up from 23 in June. Models also turn over quickly: 82% of tokens in October went to models released less than three months earlier. About 60% of organizations keep most of their usage on one model and send the rest of their traffic to models chosen for specific tasks. In this article's judgment, how traffic is split among models depends mainly on what users choose, and only partly on which models the labs release.

The way inference providers compete has changed too. In November, 50 providers served DeepSeek V4.1 Flash 1017 on OpenRouter. For the same weights, the effective price between October 31 and November 30 ranged from $0.0064 to $0.107 per million tokens, a ratio of about 17 to 1. In October the platform changed the algorithm that assigns traffic. It used to compare mainly the list price of input tokens. It now compares the overall cost of each endpoint, meaning one model served by one provider. That cost includes the effective price after cache hits, time to first token, throughput, reliability, rate limits, and output quality. The report says the new algorithm covered all traffic in mid-October and was extended to all models in early November. Under this algorithm, faster and more reliable providers can charge somewhat more and still gain traffic.

## 5 What the report can and cannot show

The report can show that the structure of usage, the price mechanism, and the competitive landscape for paid accounts on the platform all changed this year. It also shows market watchers that usage growth is real, while spend has grown far more slowly, because most of the drop in unit price comes from a change in how the models are used.

In this article's judgment, the decline will continue even if the labs stop cutting prices, because the cache hit rate and the open-weight share of tokens were both still rising in late November. For inference engineers, the priorities are cache hit rates and the speed of processing long inputs. Almost all of an agent's tokens are input, and much of that is earlier context sent again. The provider competition described in Section 4 is therefore a contest over effective price after cache hits, and over speed.

There are three things the data cannot show.

- **The data do not cover the whole market**. They cover only traffic on OpenRouter, so the report cannot tell whether the agentic share is higher or lower elsewhere.
- **Classification by behavior has errors**. The report itself notes that in October 2026, 25% of requests from human keys asked for structured output, meaning output in a fixed format that software can read, and some of these requests may also come from software. If they were counted as agentic, the agentic share would be higher.
- **Comparisons have two limits**. The 25-fold figure compares two 12-month windows, not calendar years; the data stop at November 30, so no calendar-year comparison is possible. The blended price is an average over many models and uses, not the price change of any single model.

Three indicators are worth watching from here.

- **Whether weekly spend starts growing with tokens again**. After the two earlier flat stretches, spend started rising again within a few months. If it does not this time, the replacement of higher-priced models by cheaper ones is continuing.
- **How much higher the cache hit rate can go**. The cache hit rate on agentic traffic was 91% in the week of November 9 and 93% in the week of November 23. That 7% to 9% of misses is what remains to be gained.
- **The share of open-weight models in spend**. It is 29% now. In coding spend, three open-weight labs are already close to Anthropic, and this is the share most likely to rise first.

## Conclusion

Over this year, model usage on OpenRouter shifted from people typing messages into a chat window to agents calling the model in loops. Agentic keys went from a fifth of tokens to nearly four fifths. The average agentic request carries over 80,000 tokens, nearly all of them input, and the largest single part of the fall in cost comes from caching. The blended price fell 84%, of which 77 percentage points came from caching and from shifts in traffic, on the decomposition of the 81% drop between January 5 and November 9. Paid tokens grew to 52 times and paid spend to 8.4 times, and spend stalled for about six weeks after October.

This article's view of what comes next: as long as agentic usage keeps growing, the downward movement of the unit price will depend mainly on how well API users engineer caching and routing, and list prices from model vendors will have limited effect. Spend is a separate question. Whether it starts following tokens again depends on whether the flat stretch after October was temporary. The previous two flat periods were each followed by a rise to about four times within four months. If spend still has not caught up with tokens by spring 2027, that would mean the replacement of higher-priced models by cheaper ones is long term, and the vendors and providers of high-priced models would be affected first.

## How the key figures are measured, and where they come from

| Figure | How it is measured | Source |
| --- | --- | --- |
| 3.13 quadrillion tokens and 209 billion requests for the year | All traffic that passed through OpenRouter from December 2025 to November 2026. It does not represent the whole market | Report introduction and Part VIII |
| Agentic keys at 79% of tokens, 54% of spend, and 21% of requests | November 2026. Agentic, human, and mixed keys are classified by a score on each key's behavior | Report Part III |
| $0.88 to $0.14 per million paid tokens | Blended price, paid traffic only. First full week of January 2026 to the week of November 23 | Report Part V, Fig. V.1 |
| Decomposition of the price drop: 33, 28, 16, and 3 percentage points | January 5 to November 9, 2026, with the price going from $0.88 to $0.17. Each contribution is a share of the log change, averaged over every order of applying the drivers | Report Part V, Fig. V.2 and its method note |
| Paid tokens 52 times, paid spend 8.4 times | Indexed to the week of January 5, 2026 as 1, through the week of November 23. Excludes free models, bring-your-own-key (BYOK) traffic, resale, and internal accounts | Report Part V, Fig. V.11 |
| Cache hit rate from 55% to 91% | Share of agentic keys' input tokens read from cache, from the week of December 1, 2025 to the week of November 9, 2026 | Report Part III, Fig. III.5 |
| Open-weight models at 78% of tokens and 29% of spend | Week of November 23, 2026, excluding stealth models | Report Part IV, Fig. IV.1 and its chart data |
| 57% and 31% in the enterprise sample | 2,734 enterprise accounts. Only accounts whose daily token volume moved by at least 10% were counted, and only spend growth of at least 10% counted as an increase | Report Part VII, Fig. VII.2 |

This article is based on State of AI 2026, published by OpenRouter in December 2026. Figures in the text run through November 30, 2026.

## Related reading

- [The Tyranny of Memory: How KV Cache Is Reshaping Every Layer of AI Inference](https://locsic.com/thinking/kv-cache-deep-dive/)
- [When SSD Becomes Memory: How AI Inference Is Rewriting the Storage Hierarchy](https://locsic.com/thinking/kv-cache-storage-tier-revolution/)
- [Putting Long-Context KV on SSD: How Much Waiting Can Prediction Save?](https://locsic.com/thinking/ssd-kv-cache-prefetch/)
