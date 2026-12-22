---
title: "用 Codex Security 将安全审查融入你的 SDLC"
title_en: "Building security review into your SDLC with Codex Security"
date: 2026-11-23
source: https://developers.openai.com/blog/building-security-review-into-your-sdlc-with-codex-security/
crawled: 2026-12-22
translated: 2026-12-22
---

# 用 Codex Security 将安全审查融入你的 SDLC

> 原文：[Building security review into your SDLC with Codex Security](https://developers.openai.com/blog/building-security-review-into-your-sdlc-with-codex-security/) · OpenAI 开发者博客

随着 AI 不断加速软件开发生命周期（SDLC），安全工作流正承受越来越大的压力。安全团队需要在不安全代码被提交之前就将其拦下，但针对 PR 的人工安全审查无法跟上智能体产出和修改代码的速度。

应用安全项目一直跟随人类开发的节奏：实现之前做设计评审、对风险最高的 Pull Request 做人工把关、定期分诊漏洞积压工作。**要跟上节奏，我们现在必须部署与智能体化 SDLC 速度相匹配的智能体安全工作流。**

本文提出智能体安全工作流的四条原则，随后介绍如何通过 Codex Security 和我们的 CLI 构建并运行这些工作流。

## 智能体安全工作流的四条原则

扩展安全审查能力，需要一个评估变更的清晰依据，以及一套让团队检视结果的清晰方式。我们推荐将安全智能体融入开发的四条原则：

1. 给智能体提供系统特定的上下文
   智能体需要理解应用的资产、信任边界和安全需求，才能评估一项变更。威胁模型、仓库安全策略和架构文档让这些知识可用。定期检视这些产物并保持更新，能为智能体的调查提供可靠的基础。
2. 将审查融入开发过程
   安全反馈应该在变更仍在进行时就到达开发者手中。将审查连接到本地工作、Pull Request 和 CI 工作流，并为它们何时运行设置清晰的触发条件。这使安全审查成为开发流程中稳定的一环。
3. 审慎设定审查范围与报告阈值
   审查范围应反映变更本身及其可能影响的组件。diff 扫描、组件评估和全仓库扫描各有不同用途。报告阈值也应反映风险，对认证、计费等敏感区域给予应有的关注。
4. 让发现结果可检视
   审阅者需要足够的信息来评估一个发现并决定采取什么行动。报告应解释相关的代码位置、推理过程、严重程度、置信度和修复指引。报告还应说明哪些内容被审查、被排除或被推迟，让团队了解这次调查的边界。

### 给智能体提供系统特定的上下文

### 将审查融入开发过程

### 审慎设定审查范围与报告阈值

### 让发现结果可检视

## 为安全审查准备上下文

### 威胁模型、`AGENTS.md`、`SECURITY.md` 与知识库之间的差异

[`AGENTS.md`](https://developers.openai.com/codex/agent-configuration/agents-md) 保存共享的工程指令，确立一致的预期。`SECURITY.md` 告诉 Codex 你的组织希望如何评估和报告这一安全现实。威胁模型描述系统的安全现实。三者互有重叠，但威胁模型通常是更广泛策略的一部分。

例如，威胁模型会包含资产、入口点、攻击者可控的输入、信任边界、认证假设、特权操作和高风险组件等细节。将它作为独立文件 `docs/security/threat-model.md` 提交，Codex Security 便可在 Pull Request 审查和安全扫描中引用它。

```
<!-- docs/security/threat-model.md -->

# Threat Model

The public API accepts untrusted JSON and file uploads.
Requests cross from the internet-facing API into internal billing and
identity services. Attackers are unauthenticated users or compromised
tenant accounts. Protect tenant data, billing mutations, and service credentials.
```

`SECURITY.md` 文件告诉 Codex 你的组织希望如何评估和报告这一现实。

```
<!-- SECURITY.md -->

# Security Policy

## Security Invariants

- Every billing mutation must be authorized for the active tenant.
- Uploaded content must be parsed within explicit size and resource limits.
- Service credentials must never be returned to clients.

## Reportable Findings

Report realistic violations of tenant isolation, authentication bypass,
unsafe parsing, secret exposure, or unauthorized billing mutations.

## Severity Context

Cross-tenant access is Critical.
Single-tenant unauthorized mutation is High.

## Out of Scope

Development-only tools that cannot be included in production builds.
```

最后，知识库为特定扫描提供支撑文档。它可以包含架构文档、策略、补充威胁模型，或 CLI 扫描器应当考虑的运维上下文。下面是一份 Markdown 架构文档示例，你可以在对代码库运行安全扫描时将其传给 CLI。

```
<!-- docs/security/payment-service-context.md -->

# Payment Service Security Context

## Purpose

The payment service creates charges, issues refunds, and stores references
to payment-provider customers. It does not store full card numbers or CVVs.

## Deployment and Exposure

- `POST /api/payments` is internet-facing through the API gateway.
- `POST /internal/refunds` is reachable only from the support service.
- Background workers consume messages from the `payment-events` queue.
- The service runs with access to the payment-provider API and billing database.

## Authentication and Authorization

- Public endpoints use JWTs issued by the identity service.
- The API gateway validates signatures, issuer, and expiration.
- This service remains responsible for tenant authorization.
- Internal requests use workload identity; network location alone is not trusted.
- Refunds above £1,000 require a previously recorded approval.

## Trust Boundaries

1. Internet client → API gateway
2. API gateway → payment service
3. Payment service → payment provider
4. Payment service → billing database
5. Message producers → `payment-events` consumer

Inputs crossing any of these boundaries must be treated as untrusted unless
the receiving component performs the documented validation.

## Sensitive Assets and Operations

- Payment-provider API credentials
- Customer-to-provider identifier mappings
- Charge creation
- Refund issuance
- Webhook signature secrets
- Tenant billing history

## Important Data Flows

### Creating a charge

1. The API receives an authenticated request containing an order identifier.
2. The service retrieves the order using both tenant ID and order ID.
3. The service calculates the amount from server-side order data.
4. The service creates the provider charge with an idempotency key.
5. The resulting provider identifier is stored in the billing database.

Client-supplied amounts must never be passed directly to the provider.

### Processing a webhook

1. The raw request body is retained.
2. The provider signature is verified over the raw bytes.
3. The event timestamp must be within five minutes.
4. Duplicate event IDs are ignored.
5. State changes occur only after all validation succeeds.

## Relevant Code

- `src/http/payments.ts`: public payment endpoints
- `src/http/refunds.ts`: refund endpoints
- `src/webhooks/provider.ts`: webhook validation
- `src/workers/payment-events.ts`: asynchronous event processing
- `src/auth/tenant.ts`: tenant authorization
- `src/provider/client.ts`: provider API wrapper

## Security Assumptions

- The identity service is trusted to authenticate users, but not to authorize
  access to payment records.
- Queue publishers may be compromised; consumers must validate message content.
- API-gateway authentication does not replace service-level tenant checks.
- Provider webhook payloads are attacker-controlled until signature validation
  completes.

## Known Limitations

- Legacy refunds created before 2025 do not have idempotency keys.
- Webhook replay protection is local to one region.
- The development payment-provider emulator does not validate signatures.
```

可以用以下命令将其提供给扫描：

```
npx @openai/codex-security scan . \
  --knowledge-base docs/security/payment-service-context.md
```

把这些组合起来，一种实用的组织方式如下所示：

```
SECURITY.md
docs/security/
├── threat-model.md
├── architecture.md
├── payment-service-context.md
├── authentication.md
└── deployment-boundaries.md
```

### 初始化威胁模型

提交一份威胁模型，是告知 Codex 应如何开展安全审查的核心一环。你可以通过在 Codex 中调用 threat model skill 来初始化威胁模型，然后将其提交。

只需输入 `$threat-model` 即可在 Codex 中调用 threat model skill。威胁模型创建之后，将其提交到仓库的 `/docs/security` 目录下，然后在 Codex Cloud 设置中为选定仓库链接到该威胁模型。如果未指定威胁模型，Codex 会在每次安全审查时重新生成一份。

在生成威胁模型时，要特别留意那些仅凭代码无法确立的假设，例如补偿性控制措施（compensating controls）以及与其他服务共担的职责。

想要更好的例子？可以看看 [Backstage](https://github.com/backstage/backstage/blob/943687f3db8caebe2a2ec062f0a06b2e5ec531d8/docs/overview/threat-model.md)（一个构建内部开发者门户的开源框架）的信任模型。自动生成的模型可能会认为其认证插件和目录插件相互隔离，因为它们运行在不同主机上。但 [Backstage 的威胁模型](https://github.com/backstage/backstage/blob/943687f3db8caebe2a2ec062f0a06b2e5ec531d8/docs/overview/threat-model.md#common-backend-configuration)指出，如果目录插件仍然能够访问认证插件的数据库，这种隔离并不构成安全边界。

修正模型之后，审查便可以检查部署配置和访问授权，判断其他插件能否读取或修改认证数据。这将一个架构假设变成了一项要求。数据库访问、共享缓存或插件部署位置的变更，都应触发对该边界的再次审查。

最后，当入口点、信任边界或特权操作发生变化时，别忘了重新检视威胁模型。这些是让审查上下文与应用保持一致的有用触发点。

### 初始化 `SECURITY.md`

你可以使用 `$define-security-policy` skill 在仓库中生成一份初始安全策略。

一份强健的安全策略应包含应用运行方式的详尽细节。下面是一个示例，说明可以要求 Codex 在 `SECURITY.md` 中包含哪些内容：

```
<!-- SECURITY.md -->

### Authentication and Authorization

- Every non-public endpoint must authenticate the caller.
- Sessions and tokens must be validated for issuer, audience, signature, expiry, revocation, and intended authentication context.
- Authentication failures must fail closed.
- Sensitive operations must require recent or stronger authentication where appropriate.
- Password-reset, account-recovery, MFA, and identity-linking flows must not permit account takeover.
- Authentication secrets and tokens must never appear in logs, URLs, analytics, or error responses.
- Authorization must occur before every read, mutation, transaction, export, or administrative action.
- Possession of a valid account or resource identifier never proves authorization.
- Customer, account, and tenant isolation must hold across list, detail, search, bulk, export, and indirect-reference endpoints.
- Server-side authorization must not rely on client-supplied roles, ownership fields, prices, balances, or approval state.
- Administrative and service-to-service permissions must use least privilege.
- Failures allowing cross-customer access are reportable even when only one endpoint is affected.

### Transaction and ledger integrity

- Transactions must be authorized against the authenticated customer and eligible source account.
- Amounts, currencies, destinations, fees, limits, and approval state must be validated server-side.
- Transaction requests must be protected against replay, duplication, race conditions, and idempotency-key confusion.
- Balance checks and ledger updates must be atomic.
- Posted ledger entries must be immutable or corrected through auditable compensating entries.
- High-risk transactions must enforce applicable limits, step-up authentication, approval, or fraud controls.
- No failure path may produce an ambiguous transaction state without reconciliation.

### Data protection

- Sensitive data must be encrypted in transit and at rest using approved controls.
- Secret material must come from an approved secret-management system rather than source code or ordinary configuration files.
- Logs, traces, metrics, support tooling, and security artifacts must exclude credentials and minimize personal and financial data.
- Data exports and backups must receive equivalent authorization and protection to primary data.
- Error responses must not expose internals, sensitive records, credentials, or authorization details.
- Retention and deletion behavior must follow the system’s approved data-governance requirements.

### Input and output handling

- Treat headers, paths, query parameters, bodies, uploaded files, webhook payloads, third-party responses, and stored customer content as untrusted.
- Apply schema, type, range, length, and format validation before security-sensitive use.
- Database access must use parameterized queries.
- Outbound requests must restrict destinations, protocols, redirects, DNS behavior, and response sizes.
- Parsers, uploads, decompression, and serialization must be bounded against resource exhaustion.
- Customer-controlled content must be safely encoded for its output context.
```

我们以 [Apache Superset（一个开源商业智能 Web 应用）](https://github.com/apache/superset/blob/master/SECURITY.md#async-execution-and-realtime-notifications)为例。该应用连接数据库，让用户探索数据、在 SQL Lab 中运行 SQL，并构建和分享图表与仪表盘。其开源仓库中的安全策略确立了关于角色与能力的详尽上下文，也说明了异步执行和实时通知的运作方式。例如，该策略定义了：

> 异步执行路径不会创建独立的数据访问能力。后台任务是某个已授权动作的延续，例如读取图表数据或通过 SQL Lab 执行 SQL。发起任务的路由、命令或调度器在创建任务之前，必须执行与同步路径相同的路由级和对象级检查；而当行级安全、身份模拟、嵌入式访客令牌 scope 或类似控制会影响结果时，worker 必须以发起主体的有效身份执行。

这让漏洞报告更加精确，因为它定义了**当执行从请求转移到后台 worker 时，哪些事实必须始终成立**。审阅者可以追溯发起用户、被请求的资源、任务创建前的授权检查，以及执行期间使用的身份。因此，无论是安全研究人员还是智能体的报告，都可以检验策略要求、可能违反该要求的代码路径、攻击者的初始权限，以及最终获得的越权能力。

## Codex Security

上下文确立之后，你应当选择一种能与团队现有开发流程配合的审查工作流。本地审查让开发者在 PR 创建之前就得到反馈。自动 PR 审查提供一致的门禁。CLI 则支持需要显式目标、保存产物或自定义 CI 集成的工作流。

你也可以同时使用多种工作流。不过建议从一种工作流开始，在团队熟悉的一项变更上检视其结果，等审查产出大家能用的证据之后再扩展。

### GitHub Cloud 中的 Codex Security Review

在 GitHub Cloud 中自动化安全审查的最快方式，是使用 ChatGPT 中的 [Security Review](https://developers.openai.com/codex/security/security-review) 功能。它与 Codex Code Review 位于同一产品界面，可在组织内通过 [[https://chatgpt.com/codex/cloud/settings/code-review](https://chatgpt.com/codex/cloud/settings/code-review)](https://chatgpt.com/codex/cloud/settings/code-review) 访问。

Codex Security Review 通过分析 Pull Request diff、支撑性的仓库上下文以及配置好的威胁模型或安全指引，在安全专项风险上比 Code Review 做得更深入。

#### Code Review 与 Security Review 的区别

Code Review 是一种宽泛的工程评审，评估代码质量。例如，Code Review 会问：“这个变更会不会破坏产品，或引入严重的工程问题？”它审查的问题包括错误的控制流、数据损坏或丢失、兼容性回归、API 行为不正确等。Code Review 的目标用户是组织内部的软件开发者。

Codex Security 则是针对同一份 PR 变更中安全风险的专项深度评估。Security Review 既服务于负责修复漏洞的软件开发者，也服务于负责保障 CI/CD 流水线和源代码安全的应用安全工程师。它评估的问题包括认证与授权绕过、跨租户访问、注入与不安全的解析、敏感数据暴露等。

#### 配置安全审查

配置安全审查有两个选项。自动审查报告决定 Security Review 自动运行时 Codex 向 PR 发布哪些发现。其默认值为 High，因此只有 High 和 Critical 级别的发现会被发布。

手动审查选项控制有人显式请求 Security Review 之后 Codex 发布哪些发现。其默认值为 Medium，因此 Medium、High 和 Critical 级别的发现会被发布。

配置完成后，被发布的漏洞会显示在 PR 中。

最好根据团队能持续投入调查的程度来选择自动报告阈值。若要做针对性调查，可使用手动审查设置来呈现与该问题相关的额外细节。

#### 设置路径级覆盖

基于路径的报告可以覆盖发布到 GitHub PR 的最低严重程度。鉴于仓库的风险很少是均匀的，该功能可以为更关键的路径定制风险阈值，例如：

- 为认证、授权、支付、密码学、CI 工作流或基础设施降低阈值。
- 为低风险或噪音特别多的区域维持较高的阈值。

你可以在 Codex Cloud 设置中为选定仓库修改路径覆盖。在下面的示例中，我们设定 `src/**` 的自动审查覆盖 Low 及以上级别的漏洞。GitHub 工作流或依赖的变更则强制报告 Medium 及以上级别的漏洞。

一个实用的起点是识别应用的敏感操作，并将它们映射到路径及其所有者。对于本文开头的支付服务示例，这包括租户授权和计费变更。我会与负责这些路径的团队一起检视，并选择一个能反映“漏报一个问题的后果”的报告阈值。

回到我们的 [Apache Superset](https://github.com/apache/superset) 例子，我会保持全仓库 **High** 的报告阈值，但对以下路径降低阈值：

| 仓库相对路径前缀 | 最低报告严重程度 | 为何值得额外关注 |
| `superset/security/` | Low | 该路径包含中央授权、访客令牌、密码恢复和会话失效的代码 |
| `superset/row_level_security/` | Low | 该路径控制决定用户能访问哪些数据行的策略 |
| `superset/sqllab/` 和 `superset/commands/sql_lab/` | Medium | 该路径聚焦 SQL 执行、查询授权、结果检索和导出 |
| `superset/embedded/` | Medium | 该路径聚焦嵌入其他应用的仪表盘的边界 |

如果应用这些设置，Codex Security Review 将只对上述路径以外的所有路径报告 **High** 级漏洞。对这些路径，鉴于代码的额外敏感性，**Low** 和 **Medium** 级别也会被报告。

### Codex Desktop 中的 Codex Security Review

如果想要更具交互性的体验来审查 PR 或未提交的变更，也可以通过 Codex 内的 security 标签页执行审查。

或者，你也可以在 Codex 的仓库项目中通过调用该 skill 向 Codex 发出提示词。

当实现细节在你脑中还很新鲜、能够立即着手调查某个发现时，这条工作流最有用。如果审查指向一个授权假设，你可以在变更进入独立的审查队列之前，先检查调用方和受影响的操作。

### CLI 中的 Codex Security Review

#### 审查未提交的本地工作

你可以使用 CLI，在关于仓库和安全策略的既有上下文支持下审查未提交的本地工作。

在你的 Git 检出目录下的同一个 shell 中运行这些示例。它们假设你的安全策略位于 `SECURITY.md`，支撑文档位于 `docs/security/`。这段准备代码会为扫描结果创建一个临时目录。

```
northstar_repo="$(git rev-parse --show-toplevel)"
northstar_kb="$northstar_repo/docs/security"
northstar_results="$(mktemp -d)"
```

```
npx @openai/codex-security scan "$northstar_repo" \
  --working-tree \
  --base HEAD \
  --knowledge-base "$northstar_repo/SECURITY.md" \
  --knowledge-base "$northstar_kb" \
  --output-dir "$northstar_results/working-tree"
```

这会审查相对于 `HEAD` 的已暂存和未暂存变更。

开始之前，务必确认工作树中包含你想评估的变更。无关的编辑会扩大调查范围，让发现结果更难与发起审查的问题关联起来。

#### 审查 PR 或分支提交

另一种选择是审查 PR 或分支的安全问题。检出要审查的分支，并拉取其目标分支。本例使用 `origin/main`。

```
northstar_pr_base="$(git -C "$northstar_repo" merge-base origin/main HEAD)"

npx @openai/codex-security scan "$northstar_repo" \
  --diff "$northstar_pr_base" \
  --head HEAD \
  --knowledge-base "$northstar_repo/SECURITY.md" \
  --knowledge-base "$northstar_kb" \
  --output-dir "$northstar_results/branch"
```

注意，diff 扫描评估的是提议的变更，不会扫描整个仓库。完成后，输出目录将包含以下文件：

- `report.md`：可读的审查报告
- `scan-manifest.json`：确认确切的 base、head、目标和产物
- `findings.json`：呈现严重程度、置信度、位置和修复建议
- `coverage.json`：标识已审查面、排除项、推迟的工作和完整性

#### 扫描 monorepo

在 monorepo 中，对共享库的一次变更可能影响多个服务。Codex 应获得足够的上下文来审查这些交互，同时由 CI 决定需要哪些组件和检查。

将共享的工程指令放在 `AGENTS.md`，安全期望放在 `SECURITY.md`。一个典型的仓库可能像这样：

```
monorepo/
├── AGENTS.md
├── SECURITY.md
├── docs/security/
│   ├── architecture.md
│   └── threat-model.md
├── packages/auth/
└── services/
    ├── billing/
    └── reporting/
```

利用既有的所有权和构建元数据，把每个组件与其依赖、使用方和测试关联起来。例如，对 `packages/auth` 的变更可能要求审查两个服务，即使这些服务的文件并未改动。这种范围映射由你的组织维护；添加 Codex 并不会自动配置它。

大型仓库未必需要为每个 PR 扫描整个代码库。一种选择是在 monorepo 包含独立服务或包时使用路径扫描。重复使用 `--path` 可以将共享库及其使用方放在一起评估。

```
npx @openai/codex-security scan "$northstar_repo" \
  --path packages/auth \
  --path services/billing \
  --path services/reporting \
  --knowledge-base "$northstar_repo/SECURITY.md" \
  --knowledge-base "$northstar_kb" \
  --output-dir "$northstar_results/paths"
```

这只扫描选中的路径，而不是整个仓库。

对于 PR，使用经认证的 GitHub 元数据中确切的 base 和 head 提交哈希。两个修订及其历史都必须在检出中可用。下面的示例复用上面的变量，并将 diff 结果单独保存：

```
BASE_SHA="<full PR base commit SHA>"
HEAD_SHA="<full PR head commit SHA>"

BASE_REVISION="$(
  git -C "$northstar_repo" merge-base "$BASE_SHA" "$HEAD_SHA"
)" || exit

npx @openai/codex-security scan "$northstar_repo" \
  --diff "$BASE_REVISION" \
  --head "$HEAD_SHA" \
  --knowledge-base "$northstar_kb" \
  --auth chatgpt \
  --output-dir "$northstar_results/pr"
```

diff 扫描聚焦于提议的变更。如果共享库的变更需要更广泛的使用方审查，还要针对该 PR head 修订的干净检出运行组件评估。将结果分开保存：`--diff` 和 `--path` 是两种独立的扫描模式，不能组合使用。

#### 扫描来自 GitHub 的告警

你还可以使用 Codex Security CLI 评估来自默认分支的 code scanning 告警。

```
northstar_github_repository="example/northstar"
northstar_github_alerts="$northstar_results/github-alerts.json"

# Import all open alerts as complete JSON.
npx @openai/codex-security import github "$northstar_github_repository" \
  --format json \
  > "$northstar_github_alerts"

# Or import a selected subset.
npx @openai/codex-security import github "$northstar_github_repository" \
  --github-alert 12 \
  --github-alert 18 \
  --format json \
  > "$northstar_github_alerts"

# Run from the corresponding local repository; imported contents are data.
cd "$northstar_repo"
npx @openai/codex-security validate "$northstar_github_alerts"
```

### GitHub Actions 工作流

除了通过 Codex 执行安全审查，也可以创建运行 Codex Security CLI 的自定义工作流。我们已将这条工作流打包，方便作为 GitHub Action 使用。

```
# .github/workflows/codex-security-repository.yml
name: Codex Security review
on:
  workflow_dispatch:
  schedule:
    - cron: "23 7 * * 1" # Mondays at 07:23 UTC

permissions:
  contents: read

jobs:
  security:
    runs-on: ubuntu-24.04
    steps:
      - name: Set up the Ubuntu sandbox
        run: |
          sudo apt-get update
          sudo apt-get install --yes bubblewrap apparmor-profiles
          sudo apparmor_parser -r /usr/share/apparmor/extra-profiles/bwrap-userns-restrict

      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - uses: openai/codex-security@3f61e5150981a5087c32e4395bbaa8ce5ce0c3e3 # action-v0.3.0
        with:
          model: gpt-5.6-sol
          effort: high
        env:
          OPENAI_API_KEY: ${{ secrets.CODEX_SECURITY_API_KEY }}
```

这些工作流同样适用于 GitLab、BitBucket 或 Jenkins 等其他源代码管理工具。详情请参阅我们的文档页面：[Run Codex Security in CI](https://developers.openai.com/codex/security/cli/ci)。

## 在 CI/CD 中管理供应链风险

你还可以利用 Codex Security CLI 评估代码库中的依赖，例如引入新依赖或升级版本的时候。

这对防止带漏洞的包构成供应链风险极为有用——你可以把 Codex Security CLI 作为自定义工作流中的命令部署来实现这一点。

### 验证 Dependabot 告警

Codex Security 提供了一个用于验证既有第三方漏洞（包括 Dependabot）可达性与可利用性的 skill。你可以直接在 UI 中或通过 CLI 调用该 skill。

Codex 会对每条 Dependabot 告警进行分诊，随后给出一份清单，列出每项风险以及该告警是否通过验证及原因。

再看 Apache Superset，我们可以取它的[文档工具链](https://github.com/apache/superset/blob/master/superset-embedded-sdk/package.json)，找到与之相关的一条安全通告（例如 [webpack-dev-server 通告](https://github.com/webpack/webpack-dev-server/security/advisories/GHSA-f5vj-f2hx-8m93)）。

借助 Codex，我们可以沿着 Docusaurus 追溯该依赖，检查解析出的版本，并跟踪开发、构建和部署路径，确定受影响的功能可能在哪里运行。[经审查的 lockfile](https://github.com/apache/superset/blob/2c275ed0a5b5878a1473408e5479b96adcccb6a8/docs/yarn.lock#L15019-L15021) 选择了 5.2.6 版本，该通告将其识别为已修复版本。

因此，Codex 的分析支持了一个具体结论：该通告不影响该文档修订所选的版本。在关闭相应的 Dependabot 告警之前，我们会将其报告的版本和修订与这一证据核对，并验证实际安装的依赖。

### 在包版本变更时运行扫描

当依赖版本发生变化时，也可以针对该依赖的最新版本运行安全扫描。

```
# .github/workflows/codex-security-dependency.yml
name: Codex Security dependency scan

on:
  pull_request:
    paths:
      - package.json
      - package-lock.json

permissions:
  contents: read

jobs:
  scan:
    name: Scan dependency changes
    if: github.event.pull_request.head.repo.full_name == github.repository
    runs-on: ubuntu-24.04
    timeout-minutes: 45
    steps:
      - name: Set up the Ubuntu sandbox
        run: |
          sudo apt-get update
          sudo apt-get install --yes bubblewrap apparmor-profiles
          sudo apparmor_parser -r /usr/share/apparmor/extra-profiles/bwrap-userns-restrict

      - name: Set up Node.js
        uses: actions/setup-node@820762786026740c76f36085b0efc47a31fe5020 # v7
        with:
          node-version: "26"

      - name: Set up Python
        uses: actions/setup-python@5fda3b95a4ea91299a34e894583c3862153e4b97 # v7
        with:
          python-version: "3.14"

      - name: Install Codex Security
        run: |
          set -euo pipefail
          npm install \
            --prefix "$RUNNER_TEMP/codex-security" \
            --ignore-scripts \
            --no-audit \
            --no-fund \
            @openai/codex-security

      - name: Verify Codex Security
        env:
          CODEX_SECURITY_BIN: ${{ runner.temp }}/codex-security/node_modules/.bin/codex-security
        run: |
          set -euo pipefail
          test -x "$CODEX_SECURITY_BIN"
          "$CODEX_SECURITY_BIN" --version

      - name: Check out the pull request
        uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7
        with:
          ref: ${{ github.event.pull_request.head.sha }}
          fetch-depth: 0
          persist-credentials: false

      - name: Install project dependencies
        run: |
          set -euo pipefail
          npm ci --ignore-scripts --no-audit --no-fund

      - name: Run full repository scan
        env:
          OPENAI_API_KEY: ${{ secrets.CODEX_SECURITY_API_KEY }}
          CODEX_SECURITY_BIN: ${{ runner.temp }}/codex-security/node_modules/.bin/codex-security
          CODEX_SECURITY_STATE_DIR: ${{ runner.temp }}/codex-security-state
          SCAN_DIR: ${{ runner.temp }}/codex-security-results
        run: |
          set -euo pipefail
          "$CODEX_SECURITY_BIN" scan . \
            --auth api-key \
            --output-dir "$SCAN_DIR" \
            --fail-on-severity high \
            --json > "$RUNNER_TEMP/codex-security.json"

      - name: Preserve scan results
        if: always()
        uses: actions/upload-artifact@043fb46d1a93c77aae656e7c1c64a875d1fc6a0a # v7
        with:
          name: codex-security-dependency-results
          path: |
            ${{ runner.temp }}/codex-security-results
            ${{ runner.temp }}/codex-security.json
          if-no-files-found: warn
          retention-days: 7
```

## 结语

随着智能体贡献的代码越来越多，安全团队必须为智能体系统搭建合适的脚手架，使其能在代码库上进行应用安全审查推理，并在不安全代码可能被提交时执行门禁。

从几个关键仓库入手，提交你的威胁模型和安全策略，然后审查 Pull Request，评估智能体结合企业上下文和代码库进行推理的准确程度。当你开始对结果质量有信心后，再逐步扩展到更多仓库或流水线，扩大 SDLC 中的智能体安全覆盖面。

想深入学习或不知道接下来该做什么？请查阅开发者文档中的[安全用例合集](https://learn.chatgpt.com/use-cases/collections/security)，或了解 [Daybreak Defense Factory](https://learn.chatgpt.com/docs/security/setup) 的详细信息，获取持续安全审查能力。
