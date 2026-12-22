---
title: "Grok Build 新增 Mac 虚拟机与 Android 模拟器支持"
title_en: "Grok Build adds Mac VMs and Android emulator support"
date: 2026-12-17
source: https://grok.com/news/grok-build-adds-mac-vms
crawled: 2026-12-22
translated: 2026-12-22
---

# Grok Build 新增 Mac 虚拟机与 Android 模拟器支持

> 原文：[Grok Build adds Mac VMs and Android emulator support](https://grok.com/news/grok-build-adds-mac-vms) · xAI

**用云智能体（Cloud Agents）为任何移动平台构建应用。**

Grok Build 中的云智能体（Cloud Agents）刚刚迎来两项重大升级。在 macOS 上（现处于测试版），智能体拥有了自己的虚拟机，可以端到端处理 iOS 开发。在 Linux 上，云智能体现在获得了嵌套虚拟化能力，可以运行 Android 模拟器和其他虚拟化环境。

对移动开发者来说，这意味着向一个 Grok Build Project 发出一条提示词，就能启动一支遍布 macOS、Linux 和 [Windows 机器](https://docs.grok.com/build/agents-window/cloud-agent/windows)的云智能体队伍，全部并行工作。你的 [iOS 与 Android 开发工作](https://docs.grok.com/build/agents-window/cloud-agent/mobile-development)回来时已经完成构建、测试，可以随时评审。

### 云智能体现在登陆 macOS

我们新增了 [macOS 虚拟机](https://docs.grok.com/build/agents-window/cloud-agent/macos#feature-support)（测试版），云智能体因此可以构建 iOS 应用并承担原生 Mac 开发。每台虚拟机都预装了 Xcode 和 iOS 模拟器，运行模拟器无需 Apple 账户或签名。智能体构建你的应用，在模拟器中测试它的改动，并带回截图和录屏，让拉取请求（pull request）能够快速评审和合并。

[▶ 视频：一个 Grok Build 云智能体在自己的 macOS 虚拟机上构建并测试 iOS 应用](https://media.x.ai/v1/custom/grok-marketing-site/grokbuild-macos-vm-03-sfx-v01-27c20bb8.mp4)

同一套环境也能处理 Apple 的其他平台，因此你的 iPadOS 和 watchOS 应用可以与 iOS 工作一起交付。

### 用 Linux 云智能体进行 Android 开发

从今天起，你可以直接在 Linux 云环境中运行完整的 Android 模拟器。这项新的产品能力让你可以构建 Android 应用，通过计算机操作（computer use）在模拟器中复现 bug，并在发起拉取请求之前验证修复。现在，你可以给 Android 应用的每个拉取请求都附上截图和视频。

[![▶ 视频：在 Linux 云智能体虚拟机内运行的 Android 模拟器](https://grok.com/grok-marketing-site/images/news/grok-build-adds-mac-vms/android-emulator-linux-vm-v2.png)](https://grok.com/grok-marketing-site/images/news/grok-build-adds-mac-vms/android-ecommerce-demo-v2.mp4)

这项产品能力得益于在 Linux 机器上支持[嵌套虚拟化](https://docs.grok.com/build/agents-window/cloud-agent/nested-virtualization)，它让 Android 模拟器能够以完整的硬件加速运行。

嵌套虚拟化同样适用于其他需要独立虚拟机的工具，例如 QEMU、Firecracker microVM 和 Kata Containers。

### 一条提示词，交付到所有设备

有了运行在所有主流操作系统上的云智能体，你的手机或一段 Slack 对话就能启动过去需要好几台机器才能完成的工作。从你的[手机](https://docs.grok.com/build/agents-window/cloud-agent/mobile)发起一个 [Project](https://docs.grok.com/build/agents-window/agent/projects)，它的协调智能体会规划工作，并把工作分发给 macOS、Linux 和 Windows 上的[云智能体](https://docs.grok.com/build/agents-window/cloud-agent)。等你回到笔记本电脑前，已经有待评审的拉取请求了，每项改动在模拟器中运行的截图和录屏都附在上面。

*插图：一条提示词——「在 iOS、Android 和 Windows 上构建快速结账功能」——被发送给云智能体：配备 Xcode 和模拟器的 macOS、配备 Android 模拟器的 Linux，以及运行 Windows 应用的 Windows。*

工作也可以通过在 [Slack 对话](https://docs.grok.com/build/agents-window/integrations/slack)或 [Linear 议题](https://docs.grok.com/build/agents-window/integrations/linear)中提及 @Build 来启动，或者从 [GitHub 议题](https://docs.grok.com/build/agents-window/integrations/github)发起。

过去，要把一个功能同时交付到网页端和移动端，需要多台机器和多名工程师。现在，一台设备加上一支云智能体队伍就能完成。

### 开始使用

Grok Build 中的移动开发功能今天起向所有用户开放（测试版）。若要开发 iOS，请在智能体窗口中选择 macOS；若要开发 Android，请在你的 Linux 环境中开启嵌套虚拟化。[移动开发指南](https://docs.grok.com/build/agents-window/cloud-agent/mobile-development)介绍了设置方法和测试版的限制。
