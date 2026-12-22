---
title: "Genie 4：新一代世界模拟"
title_en: "Genie 4: A new generation of world simulation"
source: https://deepmind.google/blog/genie-4-a-new-generation-of-world-simulation/
site: deepmind
date: 2026-10-27
authors: Raia Hadsell, Diego Rivas, Hang Qi
crawled: 2026-12-22
translated: 2026-12-22
---

# Genie 4：新一代世界模拟

> 原文：[Genie 4: A new generation of world simulation](https://deepmind.google/blog/genie-4-a-new-generation-of-world-simulation/) · Google DeepMind

今天，我们发布 Genie 4——我们的全新世界模型，它解锁了前所未有的真实感，并改进了实时交互模拟。Genie 4 原生多模态，能够与世界同时生成类音频内容——音乐、环境噪声以及交互式对白。

Genie 4 模型吸收并构建于 Gemini 家族的能力之上：Gemini Omni 将模拟锚定在真实世界的外观与行为上，其他 Gemini 模型则提供帮助维持模拟连贯性与连续性所需的复杂推理。

在这一基础上，你只需启动一个事件，Genie 4 便会模拟接下来发生的一切：世界如何回应、听起来是什么样子，以及世界中的人如何移动、反应和说话。

理解并模拟世界是构建 AGI 的关键一环。Genie 4 提升了我们创建安全、无限多样模拟的能力，其应用从为机器人和智能体开发训练环境，到解锁全新交互体验的创造，不一而足。

[你的浏览器不支持 video 标签。](https://storage.googleapis.com/gdm-deepmind-com-prod-public/media/WkNULci6vI-1eQBz/genie-4__hero-film__posterframe.webm)

我们已开始以研究预览版的形式向受信任测试者推出 Genie 4——在向消费者和开发者正式发布之前收集反馈，首批用户包括 Project Genie 中的 Google AI Ultra 订阅用户，以及 Gemini API 和 Google AI Studio 的早期访问合作伙伴。可在[此处](https://forms.gle/WQnSNEM3omF7Uruu7)加入 Project Genie 中 Genie 4 的候补名单。

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

Genie 4 带来了更强的照片级真实感、流畅的运动和原生音频。上片中所有伴随声音均由 Genie 4 直接生成。

## Genie 4 在四项关键能力上实现进步

以下内容均为 Genie 4 实时交互的录屏，用户使用标准键盘控制导航和相机视角，并用文本提示词在场景演进过程中对其进行引导。

### 实时塑造世界模拟

在 Genie 4 中，你可以用自然语言实时修改模拟——比如改变天气、移动镜头，或引入一个新的人物或物体——Gemini 会结合上下文将你的提示词适配到周围场景。在你的输入之间，Gemini 还会持续监控并引导场景，使世界保持连贯地演进。

###### 打开音频，聆听 Genie 4 的世界。

第 1 张，共 3 张

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

提示词：以参考图像作为场景的确切首帧和视觉基础。保留同样的悬浮矩形平台、风化的混凝土边缘、野草、蕨类、扭曲的小树、散发暖光的琥珀色球体，以及同一位身穿宽松棕色西装、吹奏黄铜萨克斯风的中年男子。

一个电影感、高度自然主义的纪录片场景，以 16mm 胶片拍摄，带有细微颗粒、柔和的摄影细节、极低对比度、低饱和的自然色彩、提亮的阴影、温和的高光，以及柔和弥散的阴天光线。绝对没有 HDR、没有戏剧化对比、没有光亮的数字渲染、没有人造电影布光。

平台悬浮于一片广阔宁静的湖泊中央，四周环绕着远方雾气弥漫的森林。薄雾在水面上飘荡。天空呈淡蓝灰色、阴云密布，营造出柔和的、近乎单色的氛围。温暖的琥珀色球体投下微妙的对比光晕，柔和地照亮周围的植被，并倒映在湖面上。

以比参考图像稍近的视角开始呈现萨克斯风演奏者，同时保持平台、发光球体、小树和周围湖泊可见。男子自然地继续吹奏萨克斯风，伴有细微的呼吸、手指动作和轻柔的身体摆动。

镜头独立运动，可自由探索整个环境，以轻柔、克制的动作在水面上空平滑滑行。镜头不附着于男子或平台。保持写实的手法空间连续性和自然镜头运动。

整个体验过程中，一切都必须保持摄影质感、物理上可信、纪录片风格、极低对比度，以及柔和的去饱和效果。

一镜到底。自然的湖畔环境音、远方风声、轻柔的水面波动，以及逼真的萨克斯风声音。除场景中实际存在的乐器外，不添加任何背景音乐。

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

环境提示词：一片开阔、阳光充沛的山顶草甸，长满高高的绿草，零星散布的紫色、白色和黄色野花在温暖的微风中摇曳。低矮的绿色灌木点缀在草地右侧，远方蓝绿色的绵延丘陵沿着左侧地平线铺展，头顶是明亮、间有云朵的天空。

角色：一条长长的、连续的、泛着光泽的泡泡糖粉色缎面织物，以 sweeping 的 S 形曲线从近景一路蜿蜒穿过草甸中心、延伸至远方。闪闪发光的粉色布料在野花上方翻涌、起伏、轻轻扬起，宛如一条流动的丝绸之河，风在其褶皱之下穿行。

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

环境提示词：南极洲广袤冰封大地的航拍全景，有无边无际的积雪冰川、嶙峋的冰峰，以及沐浴在清冽极地阳光下、湛蓝晴空中的雕塑般蓝色冰山。地平线上点缀着众多高低错落的热气球，一只奶油色、红色和蓝色相间条纹的大气球醒目地悬浮在中距离的冰盖上方。

角色提示词：以第一人称视角（POV）站在一只飞行中的热气球编织藤篮内，越过画面右侧镶皮革边的篮沿向外眺望，黑色包覆支撑杆、金属索具链条以及头顶气球伞幕的深色底缘，共同框出这片漂移中的极地景致。

### 在物理与人类动作的真实感上推进前沿

Genie 4 为实时交互模拟树立了真实感的新标准。建立在对世界的高级物理理解之上，Genie 4 能够模拟真实世界的物理场景，例如空气动力学、碰撞等。

最戏剧性的飞跃在于 Genie 4 对人的模拟：它创造的角色动作自然、能对环境做出有机反应，并且可以在实时交互中被引导。

第 1 张，共 3 张

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

环境提示词：一个阳光照射的室外庭院，一方风化的石柱基座立于其中，背景是柔焦的葱郁花园绿植和湛蓝天空，明亮温暖的午后阳光逆光打在空中飞散的水珠上，呈现出清晰的慢动作。

角色提示词：一整只光滑的绿条纹西瓜静置于石柱基座中央。

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

提示词：一枚枫树种子从树上落入草丛的微距特写。

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

提示词：1980 年代一座拥挤的日本乡间火车站，站台上挤满候车乘客。唯一一名身穿深藏青制服的铁路稽查员站在靠近镜头处观察着场景。一列挂着许多车厢的深红色通勤列车占据了离镜头最近的铁轨，横贯画面并一直延伸到远方。列车在近景中清晰可见，而非远处的轨道。站台上人流自然，人们或站立、或走动、或拖着行李上车候车。车站四周环绕着苍翠的群山、雪松林和潮湿的夏日薄雾。地道的 1980 年代日本氛围，电影感 35mm 纪实摄影，写实透视，非对称构图，自然光，细微胶片颗粒，照片级真实质感。车站必须看起来真正繁忙，整个站台随处可见密集的人群。红色列车必须在最近的轨道上，主导整个画面。不要空荡的站台、不要远处的列车、不要稀疏的人群、不要居中的对称构图。

### 为世界的声音建模

Genie 4 是我们第一个原生生成音频的实时世界模型。每个世界都自带其场景的环境声——从林间风声到海滩上拍岸的浪涛。

而真正的前沿在于人类语音。Genie 4 引入了可即时适应的交互式对白：角色会交谈，并对你的输入或世界中的事件做出反应，全部实时进行。

第 1 张，共 3 张

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

提示词：创造一个完全三维、沉浸式的彩绘玻璃（stained-glass）景观，感觉像一扇被赋予生命的手工水晶窗。这个世界应当可以被探索，仿佛镜头可以在一个巨大的 3D 彩绘玻璃环境中自由移动。整个场景必须呈现彩绘玻璃／水晶窗的外观：半透明的彩色玻璃、深色铅条轮廓、发光的层叠嵌板、体积感的纵深，以及手工玻璃质感。

呈现一片美丽的风景：一条流动的河穿过绿色田野，前景中有花朵、树木、远山、云朵，以及天空中一轮光芒四射的太阳。河流应像流动的半透明蓝色玻璃，花朵像直立的彩绘玻璃雕塑，草与树像层叠的彩色玻璃形态，群山像堆叠的玻璃嵌板，太阳则像一个发光的圆形彩绘玻璃元素。一切都必须显得有空间感、连贯、明亮且手工打造，具有纵深感和让观众可以在三维中穿行其中的感觉。

镜头应能在场景中穿行，仿佛在这个 3D 彩绘玻璃世界中步行或滑行。让这个世界保持美丽、魔幻，并且风格完全统一。

任何时刻，绝对所有事物都必须保持由彩绘玻璃或水晶构成，包括草、水、天空、云朵、花朵、树木、群山、太阳以及所有可见表面。不要引入任何真实的自然世界质感。不要真实的草、不要真实的水、不要寻常的天空，也不要彩绘玻璃宇宙之外的任何写实元素。

不要文字，不要现代物件，不要彩绘玻璃宇宙之外的写实元素。

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

提示词：沉浸式第一人称视角（POV），我们只看到龙骑士那双有力的大手正收紧缰绳、龙与龙翼。照片级真实、超写实的运动相机画面，完全透过骑士自己的双眼拍摄：他正以 140 km/h 骑乘一头巨型黑龙，穿行于一条有多条龙与骑士的山地竞速赛道。其他龙由其他骑士骑乘。

镜头就是骑士的眼睛。镜头固定于骑士头部、朝向前方，并随骑士的头部自然移动。骑士即观众。骑士的脸、头、躯干、身体和完整剪影永远不可见。不要第三人称镜头、不要外部机位角度、不要切离镜头、不要从背后或侧面拍摄骑士。

只呈现骑士自然会看到的景象：龙颈及其上背部偶尔出现在画面下缘、飞掠而过的景色、两条在他身旁和前方并驾竞速的龙及其骑士，以及一座城墙上架着投石机的巨大城堡。骑士自然携带一面旗帜，偶尔出现在画面边缘，但绝不遮挡视线或填满画面。

镜头在整个飞行过程中始终保持这一严格的第一人称视角。激烈的高速竞速、有力而写实的振翅、空气动力学的重量感、强劲的风、自然的头部运动、细微的镜头震动、广角运动相机畸变、写实的运动模糊、电影感自然光、物理上可信的运动。

严格的视觉约束：真正的第一人称骑士视角、不可见的骑士、无第三人称视角、无外部跟踪镜头、无无人机镜头、无越肩镜头、无电影感切离镜头、无漂浮于骑士身体之外的镜头、无 CGI 外观、无电子游戏观感、无 3D 渲染美学。

音频：深沉如雷的振翅声、咆哮的高空阵风、远方的火山轰鸣，以及噼啪作响的火焰余烬。

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

提示词：1995 年一部香港独立爱情文艺片的镜头感，35mm 胶片微距特写。清晨，两位二十来岁、长相非主流的韩国恋人骑一辆摩托车驶过香港郊区的一座大桥。

男性驾驶者未戴头盔，焦虑地四下张望；肤色苍白的女性乘坐者则戴着一顶开放式头盔。他们的面孔占据前景，大而相互交叠，肌肤纹理自然，神情间流露出担忧与温柔交织的细微表情。

低角度全景构图，以纯黑边框框住。浅景深，身后道路渐渐虚化，橙色路灯拉出流光，墨绿色的薄暮天空。亲密、不完美、忧郁的 35mm 胶片美学。

一镜到底。

### 用 Gemini 模型模拟复杂事件

将 Gemini 与 Genie 4 结合，为世界模拟添加了一层新的推理能力，让我们得以对复杂的多步骤事件建模，并在把 AI 系统带到现实世界之前，先检验它们如何在不同环境中穿行。

为实现实时效果，Gemini 3.8 Flash 充当了回路中的引导智能体：当 Genie 4 实时生成世界时，Gemini 持续观察场景、将目标分解为一系列步骤，并审查传入的画面以跟踪进度、验证每一步是否成功。当世界发生变化或用户介入时，Gemini 会即时调整计划，从而解锁具有可靠因果关系、程序化行为和多步推理能力的世界。

第 1 张，共 3 张

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

提示词：一台 Universal Robots UR5 机械臂手持移液管，向实验室孔板中注入液体，激起微小的电火花。

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

提示词：一段真实的、超照片级写实、高端 35mm 电影感的第一人称视角（POV）体验，置身于一间华丽而令人窒息的古董沙龙，严格避免任何电子游戏、CGI 或数字渲染美学。真实场所、电影质感，而非渲染。

视角与前景魔杖：正宗的第一人称视角，沿玩家的右手向下看去——这只手牢牢握着一根华丽的、手工雕花的硬木与抛光黄铜制成的巫师魔杖，指向房间深处。玩家的皮肤呈现真实的毛孔、皮肤褶皱、角质层纹理，以及在室内环境光下自然的肌肉张力。魔杖展现出细腻的木纹、细小的漆面微裂纹、冷金属质感的黄铜镶嵌，以及经年手握留下的表面磨损。

瓷偶动物园与房间结构：一间令人窒息的巴洛克风格陈列室，从地面到天花板塞满了数千只易碎的、等身与微缩的上釉瓷偶动物。光彩夺目的陶瓷孔雀带有繁复的羽毛纹样和鲜艳的钴蓝与祖母绿珐琅，高贵的瓷犬和蜷伏的瓷猫栖息于大理石壁炉架、红木展示架和垂着天鹅绒的基座之上。所有表面都展现出真实的高光泽陶瓷釉面、珐琅上的细微开片裂纹、骨瓷的精致半透明感，以及缝隙中自然积聚的尘埃。

电影光学与布光：以高端变形 35mm 电影镜头拍摄。自然的光学特性包括浅景深、轻微桶形畸变、写实的镜头光晕、细腻的有机胶片颗粒，以及背景中奶油般的散景。自然日光透过高大的、挂满维多利亚蕾丝窗帘的窗子倾泻而入，投下柔和的体积感尘埃光束，并在光滑弯曲的瓷器釉面上形成锐利而物理精确的高光。

动态运动与物理交互：连续、平滑的手持 POV 穿行。玩家将魔杖轻轻扫过并指向瓷偶，脚步踏上吱呀作响的硬木地板时画面产生真实的细微震动。瓷偶们保持完美而易碎的静止，随着魔杖的移动捕捉着流转的高光。

声学氛围：原始、沉浸的纪录片级音频。脚下地板轻微的吱呀声、远处的房间底噪、安静的呼吸、手指调整木杖握姿时细微的干摩擦声，以及静谧空气中精美瓷器轻微震颤发出的晶莹剔透的叮鸣共鸣。

一位真实的魔术师站在一张高大的木桌旁。桌上放着一只巨大的长方形木箱，顶部完全敞开，没有盖子。

一只真实的孔雀安静地站在箱中。

出色的美术设计、精致的美术指导、电影感布光、自然但精心控制的光线、写实的肤色、漂亮的对比度、细腻的阴影、丰富的质感、优雅的构图、浅景深、高端电影摄影机、真实的人类演员、极致的照片级写实。

画面应像出自一部口碑卓著、拍摄精美的现代电视剧：克制、昂贵、电影化，且完全可信。

不要舞台、不要剧场、不要奇幻、不要卡通、不要塑料感的人物、不要 CGI 观感。

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

提示词：一只冠鹤在清澈的黄昏渐变天空下走过雪原。纪录片风格的自然色彩。

在探索这一能力的过程中，我们还在试验将 Gemini 4 Argon 与 Genie 4 结合，把我们的前沿研究与 [Gemini Robotics](https://deepmind.google/models/gemini-robotics/) 汇聚到一起。

在下面的例子中，Argon 将用户指定的任务分解为一个个步骤，交给 Genie 渲染。这些步骤以文本字幕的形式，在模拟渲染过程中穿插传给 Genie 4。由于 Genie 4 可以通过 Gemini 用文本字幕实时引导，这就解锁了一条路径：随着模拟朝着任务完成的方向推进，随时对它进行调整。借助 Gemini 4 Argon 与 Genie 4，这项能力成为在想象世界中模拟海量场景的一条通道。

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

Gemini 4 Argon 与 Genie 4 协同模拟 Apptronik 的 Apollo 人形机器人下国际跳棋，将任务分解为实时步骤。

## 来自受信任测试者的反馈

Genie 4 是一项重大的研究里程碑，但它仍是一个早期的实验性模型。为了理解交互式世界模型如何支撑真实世界的工作流程——以及它们还有哪些不足——我们一直与来自创意产业、新闻、教育、游戏和工程领域的多批受信任测试者合作。

测试者们着重指出，照片级真实感、原生音频和实时引导的飞跃，让想法与概念得以变成逼真的模拟，从而解锁了跨学科的新能力：

- **创意指导**：创意人士和技术专家正在把 Genie 4 当作预可视化和构思的快速「草稿模式」来测试。例如，电影人可以走进一场场景的实时模拟，实时跑多条「take」，即时调整机位、布光、对白和动作。
- **历史场景与沉浸式照片**：摄影记者正在探索如何让一张 2D 档案照片在数秒内变成该环境的锚定模拟。各团队正在测试有人的动态世界如何帮助人们体验历史空间，或可视化山洪暴发、野火等短期环境事件的展开过程。
- **交互体验概念设计**：游戏开发者和创意技术专家正在测试用 Genie 4 在数秒内从初始想法得到可探索的原型，在写下一行引擎代码之前，先用自然语言提示词试验视觉风格、材质美学和交互机制。
- **模拟**：除我们的机器人学研究外，各行业的企业合作伙伴正在评估将 Genie 4 作为快速「从零到一」的场景生成工具，并找出差距，以进一步改进 Genie 来最好地满足模拟需求。

## 未来工作：迈向混合世界模型

未来进展的一条可行路径在于混合世界模型（hybrid world models）——将代码与语言模型的逻辑化、结构化推理，与像素级模拟丰富的感官表征结合起来。

让 Genie 与 Gemini 模型更加紧密地结合，是朝这个方向迈出的早期一步。Gemini 在幕后构建结构、规划叙事时间线，而 Genie 生成即时的物理现实——逐像素渲染出世界的样貌、声音和回应。两者互补的优势结合起来，有望解锁一类全新的世界模型，其连贯性、可控性和锚定程度都远超任何单一方法所能达到的水平。

## 负责任地构建世界模型

Genie 4 开启了一个融合实时生成与照片级真实感的前沿研究新领域，带来了一系列我们希望以负责任方式推出和探索的新能力与新维度。Genie 4 包含严格的安全防护措施，与我们其他模型的安全政策保持一致。发布本次预览之前，我们通过内部严格的安全评估对 Genie 4 进行了检验，以防止有害或恶意内容的生成。此外，我们有意识地先将其部署给受信任的测试合作伙伴以获取早期反馈，然后再更广泛地发布模型。

为保持透明，Genie 4 生成的所有视频和音频都将包含 SynthID——我们的不可感知数字水印技术，可帮助识别视觉和音频模态中的 AI 生成内容。

## 理解当前局限

Genie 4 仍是一个早期、不断演进的研究领域。

虽然它能在短会话中保持环境连贯，但视觉细节和物体恒常性（object permanence）仍会随时间推移而改变或漂移——尤其是当模拟运行时间较长、经过多次复杂的提示词编辑，或在场景中持续导航之后。复杂的物理交互、实时音频精度、清晰文字的渲染、空间精度和长期一致性，都是正在进行中的活跃研究方向。我们以预览版的形式分享 Genie 4，希望与社区共同学习，安全地推进交互式模拟的前沿。

## Genie 4 的下一步

Genie 4 已作为研究预览版向受信任测试者发布，并即将面向 Project Genie 中的 Google AI Ultra 订阅用户以及 Gemini API 和 Google AI Studio 的早期访问合作伙伴推出。可在[此处](https://forms.gle/WQnSNEM3omF7Uruu7)加入 Project Genie 中 Genie 4 的候补名单。

我们期待用户很快就能走进其中、亲手试验，并构建属于自己的交互世界。

## 致谢

Genie 4 的实现离不开以下核心贡献者：Hang Qi、Diego Rivas、Aleksander Hołyński、Inbar Mosseri、Jack Parker-Holder、Shlomi Fruchter、Tejas Kulkarni、James Assiene、Philip Ball、Jakob Bauer、Eddie Cao、Lucy Chai、Harris Chan、Kleopatra Chatziprimou、Hao Chen、Yoni Choukroun、Mark Collier、Enric Corona、Kurtis David、Ariel Ephrat、Maxime Gazeau、Ruiqi Gao、Chelsee Glover-Odom、Liangke Gui、Swaroop Guntupalli、Shan Han、Tingbo Hou、Jiri Hron、Hui Huang、Drew A. Hudson、Zhouyuan Huo、Linyi Jin、Christos Kaplanis、Dhrupad Karwa、Eunyoung Kim、Congtao Kuang、Eliot Laidlaw、José Lezama、Hao Li、Shuang Li、Yuchen Liu、Hanzi Mao、Mark Matthews、Matt McGill、Kay McKinney、Ricardo Monti、Mark Murphy、Joseph Ortiz、Roni Paiss、Frank Perbet、Ben Poole、Tal Reiss、Konstantinos Rematas、Guy Scully、Jeremy Shar、Shashank Shastry、Sri S、Omer Tov、Ruben Villegas、Andrey Voynov、Hongjie Wang、Luyu Wang、Kaustubh Sridhar、Mo Samsami、Stephen Spencer、Yufei Wang、Will Whitney、Rundi Wu、Joyce (Jingjing) Xie、Jesse Yin、Shiran Zada、Serena Zhang、Xiaofan Zhang、Zhengqi Li、Zhixing Zhang、Yuan Zhong、Shuo-yiin Chang、Dmitry Lagun、Ronny Huang、Yao Su、Ankush Gupta、Genzhi Ye、Haolin Jia、Weiqin Wang、Xi Xiong、Salah Zaiem、Hao Xiong、Wenlei Zhou、Grant Schindler、Carol Zheng、Siavash Khodadadeh、Kristian Holsheimer。

Genie 4 的诞生还需要各合作伙伴团队的紧密协作，我们感谢所有让本次发布成为可能的跨职能合作伙伴：Dina Bashkirova、Emil Bergner、Greta Borisko、Irina Blok、Melissa Byun、Gabe Clapper、Viral Carpenter、Michael Y. Chang、Maximo Cudich-Sieburger、Chloe Doan、Alisa Fortin、Shivani Ghanta、Vikram Gopali、Ezra Gorman、Khyatti Gupta、Sam Hasinoff、Philipp Henzler、Hector Hinestroza、Ed Hirst、Tyler Holland、Kristian Holsheimer、Tiffany Hu、Kapil Joshi、Randeep Katari、Pavan Kumar、Vikhyat Kumeria、Sam Kvaalen、Matthew Levine、Yinxiao Li、Yuchi Liu、Miao Luo、Nick Matarese、Kangfu Mei、Signe Nørly、Moises Oliveira、Eric Paskie、Manika Puri、Susanna Ricco、Andrey Ryabtsev、Cai Schumann、Nicole Brichtova、Andy Sekyere、Grace Shih、Melissa Smith、Duncan Noble Smith、Kenda Stewart、Rod Strougo、Jenn Sturgeon、Amy Zeng、Gaby Pearl、Eleanor Tomlinson、Kenyon Watson、Inês Ayer、Luke Talbot、Aidan Curtis、Han-Yun Tsao、Guillaume Vernade、Karen Wang、Changchang Wu、Ian Wilkinson、Weijuan Xi、Jennifer Yick、Yunhan Zhao、Eric Zhang、Jason Zhang、Annie Zhou、James Zhou、Chris Walker、Alan Yam、Alex Chen、Cliff Lungaretti、Dan Motzenbecker、Kaloyan Kolev、Matthew Carey、Nate Zucker、Sam Lawton、Shashwath Santosh、Suz Chambers、Agrim Gupta。

感谢 Raia Hadsell、Aäron van den Oord、Josh Woodward、Steve Seitz、Carlos Hernandez、Elias Roman、Jung E. Kim、Abhishek Bapna、Eli Collins、Tulsee Doshi、Carolina Parada、Jie Tan、Koray Kavukcuoglu 和 Demis Hassabis 在整个研究过程中给予的深刻指导与支持。

最后，感谢我们的受信任测试者和早期访问用户，他们提供的反馈帮助引导我们的研究不断向前。
