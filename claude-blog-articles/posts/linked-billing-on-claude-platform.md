---
title: "Linked billing on the Claude Platform"
date: 2026-11-17
source: https://claude.com/resources/articles/linked-billing-on-claude-platform
crawled: 2026-12-22
---

Today we're introducing linked billing on the Claude Platform in beta. Third-party platforms, such as coding agents and workflow automation tools, can let their end customers pay for Claude API usage without sharing an API key. End customers keep their existing Anthropic billing and set their own spend limits, and platforms get a simpler, more secure way to offer Claude.

## A more secure alternative to sharing API keys

Paying for Claude API usage on a third-party platform usually means sharing an API key, which works like a password: anyone who has the key can make requests billed to the customer, so the platform has to keep it safe.

With linked billing, customers link their Claude Platform organization instead, and usage is billed directly to it. No API key changes hands, so platforms have no customer keys to store, encrypt or rotate, and customers’ API keys never leave their organization.

Platforms can see usage for each linked customer. Customers approve each linked platform, set a spend limit, and can unlink at any time.

![Linked billing on the Claude Platform](https://assets.claude.com/d5dce5584f3e356c5938201534cd671ac1c50687.png)

Linked billing on the Claude Platform

## Platforms can offer Claude to customers without building the billing

Linked billing gives platforms a new way to offer Claude to their customers. Platforms send requests, and Anthropic bills the end customers directly. With linked billing, platforms can:

- **Launch faster.** Anthropic hosts the approval flow and the billing, so there’s no metering or invoicing to build.
- **Understand usage by customer.** Get each linked customer’s request count, token usage and models used in Console, or programmatically with the [Usage and Cost Analytics API](https://platform.claude.com/docs/en/manage-claude/usage-cost-analytics-api) (beta).
- **Choose who pays.** Decide on each request whether the platform or the end customer pays, so platforms can pass Claude API costs to customers or cover some features themselves by product or instance.

## Customers get more visibility and control

Customers can easily link to platforms using Anthropic’s hosted flow. They can then draw down from their existing Anthropic commitment, or pay as they go. With linked billing, customers can also:

- **Link once for the whole organization.** A Console user with an Owner, Admin, or Billing role approves the link, so it works the same for individual developers and large teams.
- **Set limits for each platform.** Customers can set a monthly spend limit for each platform, or a default that applies to each one.
- **See where API spend goes.** Console shows spend for each linked platform.
- **Unlink at any time.** Customers can unlink directly from Console.

Requests run in the platform’s organization, so settings in the customer’s organization, such as IP allowlists, encryption keys, and data retention, don’t apply.

Platforms that support linked billing today include Asana, ClickHouse, Factory, Gumloop, Harness, Higgsfield AI, Kilo Code, Linear, Major, Mintlify, Omni, OpenArt, Niteshift, Railway, Ramp, Runlayer, Tessera, Tines, and Warp.

## Getting started

Linked billing is available today in beta on the Claude Platform. Third-party platforms can add support by creating an app in [Console](https://platform.claude.com/settings/oauth-apps) and following the steps in the [docs](https://platform.claude.com/docs/en/manage-claude/oauth-apps/organization-billing-connections). Claude Platform customers can link their organization from any supported platform, and find platforms that offer linked billing on [Claude Marketplace](https://claude.com/marketplace/agents-products?howYouPay=linkedBilling).
