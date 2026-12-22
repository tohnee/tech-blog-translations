---
title: "Gemini Robotics 2.5 加速现实世界的物理智能"
title_en: "Gemini Robotics 2.5 accelerates real-world general dexterity"
source: https://deepmind.google/blog/gemini-robotics-2-5-accelerates-real-world-physical-intelligence/
site: deepmind
date: 2026-11-10
authors: Carolina Parada
crawled: 2026-12-22
translated: 2026-12-22
---

# Gemini Robotics 2.5 加速现实世界的物理智能

> 原文：[Gemini Robotics 2.5 accelerates real-world general dexterity](https://deepmind.google/blog/gemini-robotics-2-5-accelerates-real-world-physical-intelligence/) · Google DeepMind

我们正在让机器人更快地学习面向现实世界的技能——从日常任务到工厂产线。

今天，我们发布 Gemini Robotics 2.5——我们迄今能力最强的视觉-语言-动作（VLA）模型。Gemini Robotics 2.5 同时提升了机器人可学习技能的广度和掌握技能的速度。它在灵巧性、可靠性和安全性上的增强，将帮助机器人走出实验室、进入更多非结构化的现实环境，在更广泛的任务中为人们提供协助。

今年早些时候，我们为多种类型的机器人（包括人形机器人）带来了[全身智能](https://deepmind.google/blog/gemini-robotics-2-brings-whole-body-intelligence-to-robots/)。如今，很大程度上得益于 Gemini 4 Argon 加速机器人学研究的能力，我们进一步推进了物理智能的前沿。我们在超过 200 个不同任务上检验了 Gemini Robotics 2.5 在任务广度、性能和复杂度方面的能力，而这一做法还可以扩展到更多任务上。

Gemini Robotics 2.5 在三个关键领域实现了跨越式进步：

- **灵巧性：** 我们的机器人能够以更高的性能和灵巧度完成显著更多的任务——从使用日常工具到处理精细、柔软的物体。
- **可靠性：** 在梅赛德斯-奔驰（Mercedes-Benz）产线上的真实世界概念验证中，我们的模型帮助 Apptronik 的 Apollo 2 人形机器人完成汽车零部件的拣选与装箱，成功率达到 96%。这让机器人得以承担单调重复的工作，让技术工人专注于复杂的装配任务。
- **安全性：** 随着机器人进入日常环境，我们改进了物理安全可控性（steerability），并推出了一个针对机器人特有对抗性越狱（jailbreak）攻击的全新基准测试。

Gemini Robotics 2.5 正在向[我们的机器人合作伙伴](https://deepmind.google/models/gemini-robotics/#partners)推出。

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

## 拓展任务广度、可靠性与灵巧性

现实环境是非结构化且不可预测的，因此机器人必须能够以精细的精度和高可靠性来处理日常物品。

在 Gemini Robotics 2.5 中，我们扩展了模型在任务广度、性能和复杂度方面的能力。我们在 200 个不同任务上对模型进行了评估——例如用夹子取食物、给礼盒打蝴蝶结、用移液管吸取液体。这些任务综合了多项技能——包括高级工具使用、对可变形物体的复杂操作，以及轻巧地处理易损物品——代表着向人类水平的灵巧性迈出的一步。

我们的评估显示，任务精度、稳健性和速度均有显著提升。与之前的基线相比，Gemini Robotics 2.5 的成功率视任务类型提升了 30% 到 100%，完成任务的速度加快了 20% 到 30%。

与我们之前的 Gemini Robotics 模型一样，它原生支持多种不同类型的机器人，包括 [Apptronik 的 Apollo 2](https://apptronik.com/apollo/apollo-2) 人形机器人（配备五指、22 自由度的 SharpaWave 手部）和采用双指平行夹爪的 [Franka Duo 平台](https://franka.de/fr3-duo)。

第 1 张，共 4 张

![一张柱状图，比较 Gemini Robotics 2.5 与 Gemini Robotics 2 在多种桌面抓放任务上的表现，显示成功率显著提升。](https://lh3.googleusercontent.com/CP4uDfdbBGrMgYKF7liCf3wGjiXiQSAngNtk4ZgHQePhs9t6KrkaEdS4wK2d2aWcVXJ52m-OfRYkl6Jz5SmTQw5QlnNRhVm7zk46vQnj6W_n_Ryj5g=w1440)![一张柱状图，比较 Gemini Robotics 2 与 Gemini Robotics 2.5 在多种桌面抓放任务上的成功率。Gemini Robotics 2.5 全面超越前代，在许多 Gemini Robotics 2 得分明显偏低甚至为 0% 的任务上取得了 100% 的成功率。](https://lh3.googleusercontent.com/bhy9vx9KuA27UVaF2ONYVc2TCY2aeY-zeyTZv5zUzSMihhV7uJHoggIrjCkk-XTPHUgrOPCKFtS2bRhV7tbU_dJRIEzPJYTI8S3GacvbbGPRnP86cg=w1440)

![一张题为「多步骤与富接触」的柱状图，比较 Gemini Robotics 2（蓝色斜纹柱）与 Gemini Robotics 2.5（蓝色实心柱）的任务成功率。Gemini Robotics 2.5 在所有任务上均有显著性能提升，亮点包括「关上黑色工具箱盖」（0% 升至 93%）、「把马克杯从挂钩取下放到桌上」（29% 升至 75%）、「用刷子把垃圾扫进簸箕」（0% 升至 52%）和「打包电饭煲」（0% 升至 40%）。](https://lh3.googleusercontent.com/o_xrhSzkhtpto9Bun9oZMa5KTe9CAOMU65rDHVqK4g6b_GkpGaFa1v7b4X1wC0pDy-rxWuSSduNiNNFLNtrpB5wPs3HHUB8wMXjp79xrAr2zZukP=w1440)![一张柱状图，比较 Gemini Robotics 2 与 Gemini Robotics 2.5 在多种多步骤、富接触任务上的成功率，展示 2.5 版本的显著性能提升。](https://lh3.googleusercontent.com/ratU0XiokAa_tbCjfZeKGvSpIPFBUpaPZc7vnLTH3f3LcIDvvpUu9YjCtRJNVJvhrUiCi3s9D2zYO6JcpajP9TP1OC82UQJzSuUHyKtngPLxLb-0Fg=w1440)

![一张题为「精密配套与插装」的柱状图，比较 Gemini Robotics 2（蓝色斜纹柱）与 Gemini Robotics 2.5（蓝色实心柱）的任务成功率，展示 2.5 版本的显著性能提升。](https://lh3.googleusercontent.com/SpGqi4K3yyVmMmlnrjG8j8Z7d937vGafwhgS1RdUoDhMT4cSLVvK0sphNVp8oVV9DLhYR0XneGhfbUKQKXnBnhec6wcWtReGIz48LQE8l9DUd1EyQw=w1440)![一张题为「精密配套与插装」的柱状图，比较 Gemini Robotics 2 与 Gemini Robotics 2.5 在多种任务上的成功率，突出 Gemini Robotics 2.5 的显著性能提升。](https://lh3.googleusercontent.com/gM5oBy3GgOIdbudgE9DqpKrReRhODYsb6BL0iZmUixv_lP0JCnHYw8MpeVbh8074517GUFaAqCIth8I-4NEM6U--4CU07jjAIJQfAcRhvqDkOuABpw=w1440)

![一张柱状图，比较 Gemini Robotics 2（斜纹柱）与 Gemini Robotics 2.5（蓝色实心柱）在多种灵巧操作任务上的成功率。图表显示 Gemini Robotics 2.5 成功率大幅提升，突出的具体任务包括：用夹子打包糕点（从 5% 升至 100%）、解开丝带蝴蝶结（0% 升至 70%）、挂开衫（0% 升至 62%）和叠裤子（0% 升至 40%）。](https://lh3.googleusercontent.com/oy3RMqjCZBxybQ-3nG3urnbeQozuF3SkZk7AfeZ7Hp3dA41RzGTjNbDmmAya2Ox8c3EAz1F_wXUbhNb6gP0Uyr2C9qCKpwMvLjCqrbzSqoeuu2oLOA=w1440)![一张柱状图，比较 Gemini Robotics 2（斜纹柱）与 Gemini Robotics 2.5（蓝色实心柱）在多种灵巧操作任务上的成功率。图表显示 Gemini Robotics 2.5 成功率大幅提升，突出的具体任务包括：用夹子打包糕点（从 5% 升至 100%）、解开丝带蝴蝶结（0% 升至 70%）、挂开衫（0% 升至 62%）和叠裤子（0% 升至 40%）。](https://lh3.googleusercontent.com/GALL2GpTVXX2K0AEGhHB7G7NsUrY1YOvjkfX852G1m5kUL7vHL6gM5bIyiJoMieKEWvUCwRTfGEJz8csaVCGB8QJPpm2XcF0IOuRyRGuslVQLfyNqA=w1440)

### 与 Apptronik 的 Apollo 和梅赛德斯-奔驰一起检验真实世界可靠性

衡量一个机器人模型的终极标准，是它能否在实际工作场所稳定可靠地执行任务。为了检验 Gemini Robotics 2.5，我们与 Apptronik 和梅赛德斯-奔驰合作，在匈牙利凯奇凯梅特和德国辛德芬根的活跃汽车产线上使用 Apollo 2 人形机器人。

机器人往往难以适应全新的不可预测环境，而我们的 Gemini Robotics 模型赋予 Apollo 思考、多步推理以及根据变化采取行动的能力。在这个概念验证中，Apollo 2 自主完成汽车零部件配套（kitting）：把散装料箱中的单个零件按照线上每辆车所需的确切顺序分拣到整齐的托盘中——这是一项重复且耗费体力的工作。把这种单调的准备工作交给机器人，有助于保持装配线持续运转，同时解放技术工人，让他们专注于复杂的装配任务。

机器人使用我们的具身推理模型（[Gemini Robotics ER](https://deepmind.google/models/gemini-robotics/embodied-reasoning/)）来跟踪工作流程，并用 [Gemini Robotics 2.5](https://deepmind.google/models/gemini-robotics/vla/) 动作模型控制自己的双手和手臂：它伸入供料箱、拿起金属汽车支架、将其放入排序料箱，并随时修正可能出现的遗漏。这次试点取得了 96% 的成功率，显示出向大规模真实世界工业应用迈进的可喜进展。

![两台人形机器人正在汽车工厂装配线的蓝色料箱中分拣零件。](https://lh3.googleusercontent.com/Ck7eWtIqJXRpaPHLsMP8ySYOYegBbVyXuiytZxzUZKz3H0iNiHXz0bIDTgY6FcyeZ5DbYrorliC8zIIN7T97hxX37x-1BXu3xK78bZ2XS9XKFSz-Gw=w1440-h810-n-nu)

> 这正是我们打造 Apollo 的初衷：在真实的工业环境中与人并肩从事有用的工作。将 Apollo 2 与 Gemini Robotics 结合后，我们看到模型仅经过几周的后训练就取得了显著进步，并且迁移到梅赛德斯-奔驰产线上几乎没有性能衰减。这正是在工业和商业环境中规模化部署人形机器人的基础。

Jeff Cardenas

Apptronik 联合创始人兼 CEO

![](https://lh3.googleusercontent.com/AMUoY5pUXGWaiz7pzJ7yx8RzIQBm1SgFqR6--53zVE0gPndp51zO9LcILayMGFZfH6r63UzZQ-AWVIXuQg43eElJnK7gTfqVNGMpI8uTjUXvdAj-lA=w1440-h810-n-nu)

![你的浏览器不支持 video 标签。](https://lh3.googleusercontent.com/AMUoY5pUXGWaiz7pzJ7yx8RzIQBm1SgFqR6--53zVE0gPndp51zO9LcILayMGFZfH6r63UzZQ-AWVIXuQg43eElJnK7gTfqVNGMpI8uTjUXvdAj-lA)

Apollo 2 使用 Gemini Robotics 2.5 在梅赛德斯-奔驰工厂自主完成汽车零部件配套。

## 推进机器人的可控性与智能体安全

当机器人在杂乱的日常空间中运行时，物理安全是重中之重。为此，我们大幅增强了 Gemini Robotics 2.5 的安全特性。

Gemini Robotics 2.5 利用推理时引导（inference-time reasoning guidance）来实时规避物理危险。就像安全分类器为 Gemini 的回答加上一层保护一样，这种引导让机器人能够在复杂环境中安全行动。在我们的评估中，该能力将障碍物周围的安全任务完成率提升了 33%，在附近有人的场景中提升了 43%。

我们还在推进长时程、智能体任务的安全性。Gemini 4 Argon 目前在我们的[智能体机器人评估](https://storage.googleapis.com/deepmind-media/gemini/gemini_4_safety_report.pdf#page=200)中，在拒绝不安全任务、化解不确定性和在人群附近工作等维度上均处于领先。为了检验抗越狱稳健性，我们发布了 [ASIMOV-Jailbreak](https://huggingface.co/datasets/google/asimov_agentic)——一个全新的开源基准测试，包含数百条在数十个场景中伪装不安全请求的提示词。Argon 达到了 99.5% 的抗越狱率——相比我们此前基线 Gemini Robotics ER 2 的 82% 有显著提升。

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

GR-2.5 可控性实现的安全的人机共存机器人动作

## 用 Gemini 4 Argon 加速机器人学

要教会机器人新技能，研究者需要海量物理数据和高效的建模算法。Gemini 4 Argon 的[机器人学研究能力](https://developers.googleblog.com/gemini-4-argon-for-robotics/)像一个模拟引擎一样解决了这些瓶颈，极大加速了 Gemini Robotics 2.5 的开发。

![](https://deepmind.google/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)![](https://deepmind.google/static/images/fallback/video_poster_fallback_dark.4d55bc99efa6.jpg)

![你的浏览器不支持 video 标签。](/static/images/fallback/video_poster_fallback_light.57b61d57842a.jpg)

Gemini 4 Argon 机器人学研究能力加速 Gemini Robotics 2.5 开发的示例

Argon 可以从一段真实的相机场景生成数千次多样化的模拟演练，并构建逼真的数字孪生。结合真实的训练演示，这使机器人能够更快地泛化到新场景和新物体。Argon 还能帮助研究者根据视频画面推测任务失败的原因，并在模拟环境中以及真实机器人上直接验证最优的改进方案。

在前沿智能模型（如 Gemini 4 Argon）的加速之下，Gemini Robotics 2.5 标志着通往物理 AGI 之路上的一个重要里程碑。通过在灵巧性、真实世界可靠性和严格安全性上的持续进步，我们正在构建机器人与人协作、解决现实世界挑战所需的物理智能。

## 致谢

这项工作由 Gemini Robotics 团队完成。感谢以下各位的领导与支持：Huizhong Chen、Radu Soricut、Jean-Baptiste Alayrac、Melvin Johnson、Edward Grefenstette、Claire Cui、Jon Shlens、David Thacker、Zoubin Ghahramani、Clement Farabet、Koray Kavukcuoglu 和 Demis Hassabis。我们还要感谢 Google 和 Google DeepMind 内部众多为此付出努力的团队，包括研究、法务、市场、传播、责任与安全委员会、负责任开发与创新、政策、战略与运营，以及业务与企业发展团队。最后，感谢我们的合作伙伴 Agile、Apptronik 和梅赛德斯-奔驰团队对本次发布的支持。
