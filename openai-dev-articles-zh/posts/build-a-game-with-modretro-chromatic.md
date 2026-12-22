---
title: "用 Codex 和 ModRetro Chromatic 构建复古掌机游戏"
title_en: "Building a retro handheld game with Codex and ModRetro Chromatic"
date: 2026-11-09
source: https://developers.openai.com/blog/build-a-game-with-modretro-chromatic/
crawled: 2026-12-22
translated: 2026-12-22
---

# 用 Codex 和 ModRetro Chromatic 构建复古掌机游戏

> 原文：[Building a retro handheld game with Codex and ModRetro Chromatic](https://developers.openai.com/blog/build-a-game-with-modretro-chromatic/) · OpenAI 开发者博客

尽管对 iPhone 深怀敬意，但 Game Boy 也许才是史上最具标志性的掌上设备。一整代孩子在公交车上踩扁库巴（Koopa）、用连接线和朋友对战宝可梦，而这一切都发生在一台能塞进口袋的设备上——至少是塞进背包的口袋里。

有了如今强大的编程模型和 Codex 这样的工具，构建属于自己的游戏从未如此容易（在我看来也从未如此好玩）。但在 Game Boy Color 这类专用硬件上运行的游戏，总有一种难以替代的独特魅力。正因如此，我才能*无比兴奋*地宣布：[Codex 的 ModRetro 插件](https://developers.openai.com/modretro)让你可以构建 Game Boy Color 游戏并在 Chromatic 上游玩。

[订购特别版 ModRetro Chromatic](https://openai.com/supply/shop/)。

让我们直接进入正题，讲讲它是如何工作的。

## 安装插件

1. 在 ChatGPT 桌面应用中，从 **ChatGPT** 下拉菜单里选择 **Codex**。
2. 打开 **Plugins**，搜索 **ModRetro Chromatic**。选择 ModRetro 出品的 **ModRetro Chromatic Plugin**，然后点击 **Install**。
3. 打开一个本地项目文件夹并开始聊天。输入 **@** 并选中该插件，让 Codex 知道该使用哪些工具。
4. 让 Codex 完成插件设置，并检查有没有缺失的构建工具。你可以先在电脑上构建并游玩你的第一个游戏。

## 用提示词做出你的第一个游戏

在 Codex 聊天中选中插件后，描述你想构建的游戏。要跟着视频同步操作，可以使用下面这个示例提示词。

> 构建一款名为 Lodge Podge 的俯视角冒险游戏：一只像素河狸必须啃倒小树来收集树枝，并在关卡中央搭建一座河狸巢。

接下来，让 Codex 构建游戏并打开预览。你也可以让它把下面这些文件指给你看，它们都在你的 GB Studio 项目文件夹里。

- 在 GB Studio 中打开 `.gbsproj` 文件，编辑场景、角色和事件。
- 在 `assets/` 里查看项目用到的精灵图、背景和音频。
- 在模拟器中运行编译出的 `.gbc` 文件，或者把它安装到卡带上。

然后玩上几轮，告诉 Codex 怎样能让游戏更有趣。在 Lodge Podge 里，我让 Codex 把河狸画得更圆滚滚（为了极致可爱），还要求搭建巢穴时除了树枝之外还要收集泥土和树叶。

## 插件里有什么

ModRetro Chromatic 插件内置了一批模型可以代你使用的开发者工具。

### 让角色动起来

让 Codex 创建一张精灵图，并把各帧并排展示给你。要修改动画，先指出你想改变的姿势或方向，再让 Codex 重新生成预览。

### 构建玩家可以行走的地图

让 Codex 把某个场景的背景图和碰撞图并排展示给你。碰撞图标出了哪些图块会阻挡移动。用背景图说明你指的是哪块区域，然后告诉 Codex 把哪些图块标记为阻挡或可通行。

### 在 Codex 里玩 ROM

让 Codex 在它内置的浏览器中打开游戏预览。用方向键充当 Game Boy 的十字键（D-pad），**Z** 对应 **A**，**X** 对应 **B**，**Enter** 对应 **Start**。用模拟器上方的工具栏暂停或继续。

### 指向你想修改的部分

在预览工具栏中选择 **Annotate game**，然后点击游戏画面冻结当前帧。选中你想修改的精灵、图块或区域，并描述要做的编辑。选择 **Resume game** 回到模拟器。Codex 完成修改后，让它重新构建 ROM 并重新打开预览。

### 让 Codex 测试一串按键操作

你也可以直接在聊天里控制模拟器。让 Codex 运行 ROM、发送一连串按键，并在每一步之后截取一帧画面。让它把这些帧并排展示，方便你一起检查。

## 在 GB Studio 中编辑

GB Studio 是一个构建 Game Boy 游戏的可视化编辑器。打开项目的 `.gbsproj` 文件并选择 **Game World**。在导航器里选中一个场景，就能在侧边栏看到它的属性。你可以把一个角色拖到新的图块上，或直接在场景上编辑碰撞。保存项目后，回到 Codex 聊天让它重新构建并打开预览。[GB Studio 场景指南](https://www.gbstudio.dev/docs/project-editor/scenes/)讲解了背景、角色和触发器是如何组合起来的。

### 其他开发选项

- **扩展 GB Studio 游戏。**如果内置事件覆盖不了某个机制，你可以用 GBVM（GB Studio 的虚拟机语言）添加自定义事件，或者用 C 扩展引擎。参见 [GB Studio 插件指南](https://www.gbstudio.dev/docs/extending-gbstudio/plugins/)。
- **用 GBDK-2020 以 C 语言编写游戏。**ModRetro 插件可以用 GBDK 的 `lcc` 编译器编译独立的 C 代码。GBDK 的 [Game Boy API](https://gbdk.org/docs/api/) 让你能访问按键、精灵、图块和调色板。可以让 Codex 从一个读取十字键并移动单个精灵的游戏循环写起。
- **编写你自己的引擎。**你也可以让 Codex 从零实现游戏循环、滚动和碰撞。如果是汇编项目，就用单独安装的工具链（例如 [RGBDS](https://rgbds.gbdev.io/)）来构建 ROM，然后把得到的 `.gb` 或 `.gbc` 文件交给插件去检查和试玩。

## 部署到设备

你需要一台 Chromatic、一张兼容的可重写 homebrew 卡带，以及一根 USB 数据线。按照 [ModRetro 快速入门指南](https://support.modretro.com/en_us/chromatic-devday-edition-quickstart-guid-By1iOlcMg)，用你准备连接掌机的那台电脑更新固件并激活开发者模式。

1. 插入卡带，把 Chromatic 连接到电脑，并在本地 Codex 聊天中打开游戏预览。
2. 选择 **Install on Chromatic**，选中已连接的设备，然后点击 **Install**。请仔细阅读确认信息：写入新 ROM 会擦除该卡带上现有的游戏，还可能擦除它的存档。安装器不会备份卡带。
3. 准备就绪后选择 **Confirm Install**。保持线缆连接直到插件报告成功，然后在 Chromatic 上启动游戏。

## 「科学的力量势不可挡！」

有了 Codex 的 ModRetro 插件，你可以一路用提示词做出原创的 Game Boy Color 游戏，并用上蓬勃发展的 GBC homebrew 开发生态里的全部工具。这将会非常、非常好玩。你可以[订购你自己的 ModRetro Chromatic](https://openai.com/supply/shop/)，也可以[探索 ModRetro 的其他项目](https://modretro.com/)。祝 Game Boy 折腾愉快！
