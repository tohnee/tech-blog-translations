---
title: "Claude Managed Agents for Amazon Bedrock"
date: 2026-12-02
source: https://claude.com/resources/articles/claude-managed-agents-for-amazon-bedrock
crawled: 2026-12-22
---

Claude Managed Agents for Amazon Bedrock is now available in public preview. Bedrock customers can build autonomous agents with the infrastructure and data processing managed by AWS.

This release gives AWS customers another way to build with Claude Managed Agents, alongside [Claude Platform on AWS (opens in new tab)](https://platform.claude.com/docs/en/build-with-claude/claude-platform-on-aws).

## Building agents with Claude on Amazon Bedrock

[Claude Managed Agents (opens in new tab)](https://claude.com/resources/articles/claude-managed-agents) is a suite of composable APIs for building and deploying agents at scale, with the harness, security controls, and infrastructure to get long-running agents into production. The harness is tuned to Claude, so tool calls, context handling, and retries match how the model behaves. Teams on Amazon Bedrock can now build with Claude Managed Agents under the governance and infrastructure they already use.

### Bedrock governance

AWS operates Claude Managed Agents for Amazon Bedrock. Your prompts, outputs, agent memory, and session history stay within AWS, and the tools and environment your agents use to run code stay in your own AWS account. Security and compliance teams can govern agents through their usual Bedrock reviews and policies. Encryption at rest, IAM policies, and CloudTrail are included.

### AWS infrastructure

Claude Managed Agents for Amazon Bedrock inherits the same AWS primitives your teams build on today, enabling them to add agents to existing workflows:

- Agent tools run in AgentCore Runtime sandboxes in your own AWS account, with one container per session.
- Agents can use files mounted from your Amazon S3 bucket, and reach MCP tools and internal systems through AgentCore Gateway, which holds credentials and applies the IAM roles you define.

## Ways to use Claude Managed Agents for Amazon Bedrock

Claude Managed Agents is ideal for long-running, complex work that spans many systems.

Developers can build agents to:

- Rewrite codebases in a new language, refactor logic, or replace outdated APIs to modernize legacy systems.
- Manage incidents, patch vulnerabilities, and write detection rules to protect against threats.
- Run experiments, analyze the results, and iterate until they reach the target to speed up research.
- Gather evidence, test controls, and report what needs to be fixed when running audits.

While Claude Managed Agents for Amazon Bedrock can serve any industry, public sector teams in particular will find it effective at putting agents to work on tasks like preparing benefits cases for staff review, document processing, or IT modernization, all under the AWS security controls they already run.

Early access customers include Above Security, Ripple, Nomura Research Institute, and KnowBe4, and they have been building and testing agents for complex, long-running work, including tasks with approval steps.
