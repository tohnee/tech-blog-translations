---
title: "针对语言与地区口音为 GPT-Live 编写提示词"
title_en: "Prompting GPT-Live for languages and regional accents"
date: 2026-11-19
source: https://developers.openai.com/blog/prompting-multilingual-voice-agents/
crawled: 2026-12-22
translated: 2026-12-22
---

# 针对语言与地区口音为 GPT-Live 编写提示词

> 原文：[Prompting GPT-Live for languages and regional accents](https://developers.openai.com/blog/prompting-multilingual-voice-agents/) · OpenAI 开发者博客

即使一个语音智能体会说西班牙语，它在你目标听众耳中仍可能「不对味」。它可能带着另一个地区的口音，用词过于正式，或者用本地人不习惯的方式念价格。

虽然 GPT-Live 的默认选项已经能覆盖很多场景，但在面向跨语言、跨地区的受众构建语音应用时，还有更多需要考量的因素。让我们借助印度英语、西班牙的西班牙语、阿联酋阿拉伯语等地区变体，从音色选择和会话指令两方面入手，获得更好的结果。

## 从合适的音色开始

首先，看看 GPT-Live 的[内置音色](https://developers.openai.com/api/docs/guides/live-conversations#voice-options)。有些音色可能已经带有接近你所需的语言或地区色彩：例如 Bossa 和 Tempo 带有巴西葡萄牙语风情，而 Nira 是一个印地语音色。内置音色开箱即有很高的自然度，请先用你自己的对话测试它们，再考虑另行设计。

| 语言 / 地区影响 | 女声 | 男声 |
| 埃及阿拉伯语 | Yomna（自然来源） | Nader（自然来源） |
| 澳大利亚英语 | Pearl（自然来源）Quartz（生成来源） | Ripple（自然来源） |
| 英国英语 | Halo（自然来源） | Vesper（自然来源） |
| 印度英语 | Aabha（自然来源） | — |
| 爱尔兰英语 | Willow（自然来源） | Stone（自然来源） |
| 北美英语 | Gleam（自然来源） | Meridian（自然来源） |
| 菲律宾英语 | — | Beacon（生成来源） |
| 美国南方英语 | Delta（生成来源） | Cinder（生成来源） |
| 巴西葡萄牙语 | Bossa（自然来源） | Tempo（自然来源） |
| 阿根廷西班牙语 | Calandria（自然来源） | Compás（自然来源）Hornero（自然来源） |
| 墨西哥西班牙语 | Luciérnaga（自然来源） | Destello（自然来源） |
| 西班牙西班牙语 | Senda（自然来源） | Lino（自然来源） |
| 德语 | Nuri（自然来源）Juni（自然来源） | Flitz（自然来源） |
| 法语 | Brise（自然来源） | Sillage（自然来源） |
| 印地语 | Nira（自然来源） | — |
| 日语 | Harema（自然来源） | Shida（自然来源） |
| 韩语 | Noeul（自然来源） | Sandeul（自然来源） |
| 汉语普通话 | Bailin（自然来源） | Tanyang（自然来源） |
| 土耳其语 | Yaz（自然来源） | Orkun（自然来源） |

选择内置音色时请使用小写的 API 名称（例如 `nira`）。完整的现役目录见[音色选项指南](https://developers.openai.com/api/docs/guides/live-conversations#voice-options)。

如果需要更精确的地区声音，你可以用 [prompt-to-voice](https://developers.openai.com/api/docs/guides/custom-voices#create-a-voice-from-a-description) 从一段文字描述生成合成音色。尽可能精确地描述地区，以及你想要的音高、语速和声音特质。生成音色时，可以用 `script_hint` 字段加入目标语言的代表性语音；如果是双语音色，请在示例文本中同时包含两种语言，并分别描述每种语言想要的声音。请使用原创的成年人音色，不要模仿真实人物。参见[负责任使用指南](https://developers.openai.com/api/docs/guides/custom-voices#responsible-use)。

符合条件的客户还可以基于一位知情同意说话人的[录音创建自定义音色](https://developers.openai.com/api/docs/guides/custom-voices#create-a-voice-from-a-recording)。选择基于录音的音色之前，请查看[支持的模型和口音](https://developers.openai.com/api/docs/guides/custom-voices#select-the-voice-at-session-creation)。上传前，必须取得说话人的明确同意，并确保你拥有在你的应用中使用这些录音及由此产生的音色所需的权利。同意录音和参考样本必须来自同一位说话人。对任何生成的音色，都要向听者明确说明他们听到的是 AI 生成的语音。

音色创建不符合 Zero Data Retention（零数据保留）的条件。适用于 GPT-Live 会话的各项设置请参见[数据控制指南](https://developers.openai.com/api/docs/guides/your-data)。

### 示例：带印地语风情的英语（Nira）

对于一个服务印度用户的英语智能体，在创建会话时把 `session.audio.output.voice` 设为 `"nira"`，然后在会话指令中加入这段提示词：

```
You are in a natural, clean English voice conversation. Speak fluent English in your natural Hindi-influenced Indian English accent. Keep that familiar rhythm throughout.
```

### 示例：西班牙中部和北部的西班牙语

假设你在为西班牙的顾客构建一个购物助手。与其要求一个泛泛的西班牙口音，不如打开[音色 Playground](https://platform.openai.com/audio/voices/edit)，在它的 prompt-to-voice 流程里尝试下面这段描述：

```
An original adult feminine voice, clear and lightly bright, with a medium pitch and gentle warmth. Speak Spanish with a natural standard Peninsular Castilian accent of central/northern Spain, with native Spanish vowels, consonants, stress, and sentence melody. Naturally distinguish s from z and c before e or i, without exaggeration. Use a moderately lively conversational pace, natural pauses, and varied intonation.
```

再配上一段西班牙语的 `script_hint`，给音色一些普通的连贯语流作为素材：

```
Hola, ¿qué tal? Estoy aquí para ayudarte. Podemos revisar las opciones con calma y elegir la que mejor encaje contigo. ¿Prefieres empezar por los colores o por las tallas? Esta chaqueta azul combina bien con unos zapatos cómodos. Acércate a la ventana para ver el color con luz natural.
```

采用西班牙语示例的 Voice Playground 编辑器复刻界面。

这段描述针对的是西班牙语的某个特定变体；提示词中描述的区分在整个西班牙乃至西语世界并不通用。用这段提示词可以生成几个候选，保留你满意并保存的那个音色，再用一句创建脚本里没出现过的新句子测试它，直到满意为止。

### 示例：迪拜的阿联酋阿拉伯语

阿拉伯语是另一个只报语言名称会遗留大量未指定信息的例子。要一个迪拜口语化的声音，阿拉伯语音色设计描述可以是这样：

```
صوت رجالي خيالي أصلي لرجل بالغ، بلهجة أهل دبي الإماراتية الحضرية المعاصرة. نطق الحروف وحركة الكلام وإيقاعه محليّان ومتناسقان، وتبقى الكلمات واضحة داخل الكلام اليومي المتصل. طبقة متوسطة تميل للانخفاض، ورنين دافي وصافي. يتكلم على مهله، والجملة تمشي كفكرة وحدة بنبر متنوع حسب المعنى.
```

这段描述要求一个原创的成年男声，带当代迪拜城市口音、温暖的共鸣、略低的音高，以及连贯从容的语流。同样配上一段口语化的阿拉伯语 `script_hint`：

```
هيه، شفت رسالتك. أنا هني صوب الحديقة، لا، أقصد صوب المواقف عند الباب الثاني. زين؟ المكان أهدى من اللي كنا فيه أمس. خذ راحتك، أنا توني واصل وما عندي شي مستعيل عليه. تبانا نتمشى شوي ولا نقعد؟ عادي، اللي يريحك.
```

总体而言，音色设计应聚焦于声音本身。诸如智能体应该用阿联酋阿拉伯语回应埃及来电者、切换进英语、还是确认订单这类细节的管理，属于会话指令的职责，我们稍后介绍。

## 用应用实际会说的话来测试音色

不过，有了一个好音色只是起点。有了音色之后，你可以构建一个小型试听集——包含新鲜的句子、真实的对话，以及你的应用最常处理的词汇或数值——来对音色做压力测试。

有几类边界情况尤其值得测试：

- **上下文中的发音：**包含人名、地名、产品名和专业词汇。以日语为例，可以给智能体一个读音标注如 `承る（うけたまわる）`，并放进完整的客服句子里测试。如果你的智能体把 Lakshmi 读成了「my」结尾而不是预期的「mee」，可以在会话指令中加入指导：`लक्ष्मी — अंत में ‘क्ष्मी’, ‘क्ष्माई’ नहीं`。对声调语言，要在多个句子语境中听重要词汇。
- **地区数字习惯：**印度计数体系使用 lakh 和 crore。一个 lakh 是 `1,00,000`（100,000），一个 crore 是 `1,00,00,000`（10,000,000）。对服务印度的英语智能体，测试 `₹1,25,000` 在预期习惯下是否被读作 "one lakh twenty-five thousand rupees"。
- **标识符与更正：**让来电者拼写一个虚构的预订编号，停顿一下，再更正其中一个字符。检查智能体是否等待更正，并准确复述最终编号。测试邮箱地址和你的产品接受的其他字母数字输入。
- **混合语言语音：**试一句包含英文产品名和价格的阿拉伯语，下一轮再切换语言。把念出的金额、货币和产品名与口音分开检查。

对日期、金额和标识符，既要验证应用实际发送给后端的内容，也要验证来电者听到的内容。在许多地区，`04/05` 可能代表两个不同的日期，因此值得主动请求澄清，并用月份名称复述日期。

## 为对话给智能体编写提示词

选定音色后，在创建 GPT-Live 会话时选中它。对保存的生成音色，把 `session.audio.output.voice.id` 设为返回的音色 ID。把智能体的角色、语言策略、表达方式和对话行为写进 `instructions`，并在那里强化原始的音色描述。

对单语言应用，用你希望智能体使用的语言来书写指令和示例。下面是西班牙语购物助手的一个起点：

```
Eres un asistente de compras. Habla en español de España, con acento castellano del centro y norte de la península, un ritmo conversacional y una entonación natural. Usa un tono cercano y respetuoso, sin sonar como un anuncio.

Responde en español salvo que el cliente pida cambiar de idioma. Haz una pregunta cada vez. Si un nombre o una talla no están claros, pide que los repita. No confirmes precios, disponibilidad ni cambios en un pedido hasta que el sistema los haya verificado.
```

对多语种应用，需要决定什么触发语言切换，以及底层的地区说话风格是否保持固定。这是两个独立的选择。对一个阿联酋阿拉伯语加英语的助手，先在之前的音色描述中扩展英语表达指导，例如「In English, speak naturally with a light Emirati influence while keeping the same warmth and lower pitch.」。在生成双语音色之前，在 `script_hint` 中把代表性的英语语音与阿拉伯语并列，例如「I can check the available sizes for you」。然后使用类似这样的会话策略：

```
Answer in the language of the caller's latest clear utterance. Switch between Arabic and English when the caller clearly switches. A short “OK,” number, name, or English product name inside an Arabic sentence does not by itself change the conversation language.

When speaking Arabic, use conversational urban Emirati Arabic from Dubai, even when the caller speaks another Arabic variety. Prefer natural local wording where appropriate: شو for “what,” الحين for “now,” وين for “where,” and مب for negation. Keep the dialect coherent without exaggeration. In English, keep the same speaker identity.

Use these as phrasing examples, not fixed answers:
- Clarification: «تقصد العلبة الصغيرة ولا الكبيرة؟ وكم وحدة تبا؟»
- Unclear name: «الاسم مب واضح عندي، ممكن تعيده أو تتهجّاه لي؟»

Say amounts in the current conversation language and preserve their exact value and currency. Only confirm a lookup, price, or completed action when the backend supports that statement.
```

这个示例刻意让助手的阿拉伯语方言保持固定，同时允许英语语言切换。如果你的产品应该顺应来电者要求的方言，请显式写出并测试该策略。虽然音色描述和会话提示词可以引导口音，但不能保证每条回复都保持它，所以要双向测试切换，包括会话重连之后。

### 给出你想要的语域示例

语言和口音之外，正式程度也留有开放空间。在印地语中，礼貌的客服智能体可能使用 `आप` 和尊敬的动词形式。你可以在会话提示词里把这种偏好具体化：

```
ग्राहक से "आप" कहकर बात करें। सम्मानजनक भाषा और क्रिया रूपों का उपयोग करें। "हाँ, बताओ" की जगह "जी, बताइए" कहें। "तुम कैसे हो?" की जगह "आप कैसे हैं?" कहें।
```

这些示例把随意的「yes, tell me」与更礼貌的等价说法区分开来。相比笼统地要求「听起来专业」，这给了模型更明确的目标。请使用本地客服代表真正会说的话，并结合语境测试，而不是把英文脚本逐字翻译过来。

关于发音提示、个性、问候语和打断行为的更多内容，参见 [GPT-Live 提示词指南](https://developers.openai.com/api/docs/guides/live-prompting)。[语音智能体评估指南](https://developers.openai.com/api/docs/guides/voice-agents#evaluate-your-voice-agent) 讲解了如何在你更换音色、提示词或模型时，把试听用例变成可重复的评估。
