---
title: "用 Claude 3D Builds 把想法变成实物"
title_en: "Turn ideas into physical objects with Claude 3D Builds"
date: 2026-12-21
source: https://claude.com/resources/articles/claude-3d-builds
crawled: 2026-12-23
translated: 2026-12-23
---

# 用 Claude 3D Builds 把想法变成实物

> 原文：[Turn ideas into physical objects with Claude 3D Builds](https://claude.com/resources/articles/claude-3d-builds) · Claude 博客

今天，我们推出 [Claude 3D Builds](https://claude.ai/new/3d-builds)，一种用 Claude 设计 3D 物体的全新产物（artifact）类型。描述你想做的东西，比如定制收纳件或能自己动的玩具，Claude 就会构建出一个 3D 模型。你可以与 Claude 一起完善模型，然后将其导出用于 3D 打印，或者自己动手制作。上手不需要任何计算机辅助设计（CAD）经验。

这次发布让我们得以提前一窥 Claude 能如何帮助你打造实体物品，也体现了 Claude Opus 5.6 和 Sonnet 5.6 在视觉推理和空间感知能力上的提升。

Claude 3D Builds 今天起以测试版形式面向 Claude Pro、Max 和 Ultra 套餐开放。

![Claude 3D Builds 中一个壁挂式 LED 显示屏外壳的三个视图：显示时间、天气和下一班列车的成品标牌，拆解成各个部件的设计，以及对中段进行的应力测试](https://assets.claude.com/5f8e43799282d455ccef48b076d757967e30734d.png)

一个用于 LED 显示屏的壁挂式外壳，由 Claude 3D Builds 和 Opus 5.6 设计。把设计拆开可以查看各部件如何拼合，再运行应力测试来估算它可能在何处弯曲。

## 设计、试用、制作

每一次构建都从一段对话开始，最终产出的文件可用于制作真实的实体物品——用你的 3D 打印机，或者只用剪刀和硬纸板。具体流程如下：

**设计：**描述你想做的东西，比如一个长得像你家房子的鸟屋，或者分享一张照片、草图或 CAD 文件。写明关键尺寸以及你打算如何制作。Claude 会构建出第一版，接下来你可以在对话中提出修改、直接在设计上添加批注以标记要改的地方，或者调整尺寸和规格。设计很容易反复调整，而且随时可以回退到更早的版本。

**试用：**在动手制作之前，先看看设计用起来怎么样。在具有真实物理效果的仿真中，拽一拽挂在兔子形衣架上的外套来测试它，或者推一推带轮子的玩具，看看它如何移动。你还可以运行应力测试，初步估算某个部件可能在哪里弯曲或断裂。凡是承重或涉及安全的部件，请在现实生活中也加以测试。

**制作：**Claude 会列出你需要的部件、每个部件的制作方法，以及它们如何组装到一起。下载文件，在你的 3D 打印软件中打开，或者导入其他 CAD 程序继续处理。不做 3D 打印也没关系，Claude 还能用其他方式帮你完成制作，包括提供可打印的模板。

一个由 Claude 3D Builds 和 Fable 5.2 设计的有翼独角兽玩具。往前推它，齿轮会带动它的双腿小跑、双翼扇动。

## 开始使用

首先，打开一个对话，让 Claude 使用 3D Builds，并描述你想做的东西。Claude 会在你的对话中直接打开这个新 artifact 并开始设计。你也可以从 artifacts 菜单发起[一个新的 3D Build](https://claude.ai/new/3d-builds)。

下面是两个可以试试的提示词：

```
Use 3D Builds to design a low bookshelf with two shelves that fits under my window, 48 inches wide and 28 inches tall. I have a saw and a drill, and I want to use wood from the hardware store. Include a shopping list and assembly steps.
```

```
Use 3D Builds to make a winged unicorn that walks and flaps its wings when I push it. Show off the gears, skip the motors, and make sure I can print it on a home 3D printer.
```

3D Builds 的设计会计入你套餐的用量额度，而且每次设计的消耗比一次普通对话更高。我们的使用政策不允许制作武器或受版权保护的角色，Claude 也被设计为会拒绝这类请求。关于套餐用量、文件格式以及当前支持范围的更多信息，请阅读我们的[帮助中心文章](https://support.claude.com/en/articles/19151300)。
