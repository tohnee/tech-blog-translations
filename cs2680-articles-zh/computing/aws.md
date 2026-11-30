---
title: "AWS"
title_en: "AWS"
source: https://cs2680.seas.harvard.edu/computing/aws.html
crawled: 2026-12-01
translated: 2026-12-01
---

# AWS

**每位学生都要在第一周注册 AWS 账户。** 表格在第一周末关闭，因为账户是批量审批的，晚注册无法处理。之后如何使用账户由你决定。没有任何作业强迫你使用 AWS；这个页面是为你需要一台笔记本之外的机器而准备的：最常见的情况是，你在作业 1 中构建的 Web UI 希望跑在一个真实环境里，或者你想要一台在会话之间保持运行的主机。小型 EC2 实例是预期路径。

**账单由你承担。** AWS 会从你注册时用的银行卡扣费，课程不会报销超额部分。忘记停止的实例会按小时持续计费，其背后的磁盘以及你分配的弹性 IP 即使在你停止实例后也继续计费。启动任何东西之前先读[费用说明](#cost)，并先设置[预算警报](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-create.html)。

# 注册账户，然后上传账户 ID

两个步骤都必须在**第一周**完成。截止日期之后我们无法处理请求。

1. 如果还没有 AWS 账户，在 [aws.amazon.com](https://aws.amazon.com/) **创建账户**。新账户从 AWS 免费计划开始，它提供的是会过期的抵扣额度，而非老账户获得的十二个月免费实例时长；额度用完后 `t3.small` 不再免费。启动任何东西之前先读[费用说明](#cost)。
2. **将你的姓名、邮箱和 AWS 账户 ID 提供给[谷歌表单](https://forms.gle/CVPgwhgeZB8JnjF56)**。

账户 ID 是控制台账户菜单中的 12 位数字，或者：

aws sts get-caller-identity --query Account --output text

# 费用是多少，忘记停止实例又要花多少

下面所有费率均为 `us-east-1` 的按需 Linux 价格，取自 2026 年 8 月 27 日的 [EC2](https://aws.amazon.com/ec2/pricing/on-demand/)、[EBS](https://aws.amazon.com/ebs/pricing/) 和 [VPC](https://aws.amazon.com/vpc/pricing/) 价目表。其他区域更贵。AWS 会调整这些价格，因此请把它们当作数量级参考而非报价，并以 [Cost Explorer](https://console.aws.amazon.com/costmanagement/) 中的实际账单为准。

| 计费项 | 费率 | 折算 |
| --- | --- | --- |
| `t3.small`，2 vCPU、2 GiB，运行期间。小型 Web UI 想要的规格。 | 每小时 $0.0208 | 忘记一周（168 小时）$3.49，整月（730 小时）$15.18。 |
| `g7e.2xlarge`，一块 96 GB 的 GPU，运行期间。部署模型想要的规格。 | 每小时 $3.3631 | 忘记一个周末（周五 18:00 至周一 9:00，63 小时）$211.88，整月（730 小时）$2,455.06。 |
| 30 GB gp3 根卷，运行*或停止*时都计费。 | 每 GB-月 $0.08 | 每月 $2.40，且不会随实例停止而停止。 |
| 一个公网 IPv4 地址，附着于运行中的实例*或空闲*时都计费。 | 每小时 $0.005 | 每个地址每月 $3.65，无论是否有人使用。 |
| 出站到互联网的流量，超过整个账户每月 100 GB 免费额度之后。 | 每月前 10 TB 每 GB $0.09 | 将 14 GB 的检查点下载 20 次（发送 280 GB，计费 180 GB）为 $16.20；一个月发送 1 TB（计费 924 GB）为 $83.16。 |

**不用时停止实例。** AWS 上没有任何东西会自动关闭。一台 `g7e.2xlarge` 闲置一个周末花费 $211.88 却毫无产出，同样一台实例闲置一个月花费 $2,455.06，比这门课其余全部费用还高出好几倍。停止是日常操作：它结束实例小时计费并保留磁盘，你可以从上次中断处继续。

aws ec2 stop-instances --instance-ids i-0123456789abcdef0

合上笔记本之前，检查是否还有东西在运行。以下命令列出当前区域所有运行中的实例，应当不输出任何内容：

aws ec2 describe-instances --filters Name=instance-state-name,Values=running --query "Reservations[].Instances[].InstanceId" --output text

**停止不等于免费，停止也不等于终止。** 停止的实例保留其 EBS 卷和你分配的弹性 IP，两者即使无任何运行也会按小时计费。因此一台停止的 `t3.small` 加 30 GB 根卷和一个地址，什么都不做每月也要约 $6.05：卷 $2.40 加地址 $3.65。当你还在做项目时，这是正确的取舍。项目结束后，终止实例、删除卷、释放地址，费用归零。删除卷会销毁其中的数据，所以先把工作拷出来。

**出站流量是人们意料之外的收费项。** 进入 AWS 的字节免费，出去的字节收费。你的账户每月有前 100 GB 出站到互联网的免费额度，按所有 AWS 服务和区域聚合计算，而非按实例；超出部分每 GB $0.09。一个提供页面的 Web UI 永远不会触及它。搬运模型权重或数据集则会：一个 14 GB 的检查点下载 20 次就是 280 GB，超出额度 180 GB，费用 $16.20。同样的陷阱会在后台发生，因此要特别注意三件事。第一，从该区域流出的日志或指标采集器。第二，你设为公开并在某处链接的 S3 桶。第三，在每次迭代中重新下载同一产物的智能体循环，它会把一次不小心的 `curl` 变成随重试次数增长的账单。大文件只下载到实例一次，并保存在其磁盘上。

**在启动任何东西之前设置预算警报，而不是之后。** [零支出或低金额预算](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-create.html)会在账户越过你设定的阈值时发邮件。它不会停止扣费，所以它是烟雾报警器而不是灭火喷淋，但它决定了你是在第二天发现还是在账单上发现。第一周就设置，金额小到足以让你觉得烦。

# 相关

- [计算环境设置](index.html)。本课程使用的其他环境。
- [作业 1](../to_release.html)。这个账户可以托管的 Web UI。
- [Claude Code](claude-code.html)。账户、安装、登录、会话文件。
- [EC2 入门指南](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/EC2_GetStarted.html) 和
  [创建预算警报](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-create.html)。权威版本。
