---
title: "Now everyone can put data to work"
date: 2026-09-10
source: https://openai.com/index/put-data-to-work/
crawled: 2026-12-22
---

People across every business have questions that data can answer. Why did sales slow down? Where is spending rising? Which issues threaten renewals in our largest accounts, and what should we fix first? Getting those answers often means waiting for a report or asking someone else to run the analysis.

We’re introducing a new [Data agent in ChatGPT Work](https://chatgpt.com/plugins/Plugin_fc9843a6fb34819195d6c7802398a8a7?q=data) to help more people answer those questions themselves. It connects to your company data, investigates what changed, and builds interactive dashboards you can share. Direct and refine the analysis in one conversation, without writing queries or learning a new analytics tool.

## Connect to the company data and context your business trusts

The Data agent connects to approved data sources including Amazon Redshift, Datadog, Google BigQuery, ClickHouse, Databricks, MongoDB, Snowflake, and more. It can also bring files and documents from Google Drive and SharePoint into the analysis.

It uses your organization’s business terms, metric definitions, custom calculations, and data relationships to interpret the data. This context comes from semantic layers and trusted sources such as Databricks Genie Ontology, dbt, GitHub, Snowflake Horizon, and BI dashboards.

Platform partners

—Naresh Chainani, Director of Engineering, AWS

—Ryadh Dahimene, Director of Product Management, ClickHouse

—Ken Wong, Senior Director, Product Management, Databricks

—Umesh Unnikrishnan, Head of Developer Experiences, Snowflake

—Pablo Stern, Chief Product Officer, AI and Emerging Products, MongoDB

Rowan Trollope, CEO, Redis

—Godard Abel, CEO and co-founder, G2

- AWS
- ClickHouse
- Databricks
- Snowflake
- MongoDB
- Redis
- G2

Enterprise administrators choose which data connections are available and which roles can use them. Queries enforce the connected account’s existing permissions, including table, row, and column restrictions.

## Turn questions into analysis and action

Ask follow-up questions to investigate the results and review the evidence behind each finding.

Turn the analysis into an interactive dashboard with built-in visualizations. Your team can edit, share, and refresh it as needed. Share your brand guidelines to tailor outputs to your organization’s look and feel.

The Data agent can also build and interact with dashboards in Omni, Oracle BI, Power BI, Sigma, Tableau, and ThoughtSpot. Direct the work in plain language in the tools your team already uses.

BI tools

—Southard Jones, EVP & Chief Product Officer, Tableau

—Bogdan Crivat, Corporate Vice President, Microsoft Fabric

—[Hassen Karaa](https://www.linkedin.com/in/hkaraa/), SVP of Product, Sigma

—Bhargav Addala, SVP, Product Management, ThoughtSpot

- Tableau
- Microsoft Power BI
- Sigma
- ThoughtSpot

Ask ChatGPT Work to recommend next steps and identify who needs to be involved. It can share the findings through Slack or email and carry out the actions you approve through connected tools.

## Built from the tools we use to analyze data at OpenAI

We use the capabilities behind the Data agent broadly across OpenAI. Nearly all of our product team and over two-thirds of our GTM organization use data agents in ChatGPT Work to analyze company data themselves. Our data team made this possible by creating shared business definitions, setting access rules, and putting safeguards in place for sensitive data. Learn more by reading this [post](https://www.linkedin.com/pulse/inside-openai-how-our-data-team-uses-ai-move-faster-vijaye-raji-a0vcc/) and attending our [webinar](https://webinar.openai.com/chatgpt-work-series/data-analytics/).

NTT Data, Thermo Fisher, ServicePiston, and other organizations in our Alpha program are using the Data agent in ChatGPT Work to analyze sales and spending, catch reporting errors, and decide which opportunities to pursue and how to staff them.

Customer examples

—Yuji Shono, Head of Global AI Office, NTT DATA Group

—Bharadwaj Ramachandran, Senior Manager AI Solutions

—Ankur Bhatt, VP Engineering, Agent OS and Applied AI, ServiceTitan

—Ryan Oksenhorn, Co-founder, Zipline

—Tori Langlois, Innovation Lab Enablement Lead, Empower

—Shivam Shah, Co-founder and COO, Piston

—Paul Griz, Senior Manager, Information Technology, Doeren Mayhew

—Dave Senior, Head of Applied AI, CookUnity

—Usama Nadeem, Senior Data Scientist, Turing

—Carlos Arroyo, Strategic Project Lead at micro1

—Thanos Giannakopoulos, Tech Director AI&ML, Unit8

- NTT DATA
- Thermo Fisher Scientific
- ServiceTitan
- Zipline
- Empower
- Piston
- Doeren Mayhew
- CookUnity
- Turing
- micro1
- Unit8

## Get started with the Data agent

You’ll find the Data agent listed as [Data](https://chatgpt.com/plugins/Plugin_fc9843a6fb34819195d6c7802398a8a7?q=data) in the Plugins directory in ChatGPT Work. Administrators can make it available or install it for their teams through Workspace settings > Plugins. They can also enable and configure the relevant data-source plugins, such as Databricks and Snowflake, and manage who can use them.

If Data isn’t already installed, find it in the Plugins directory and select Install plugin, or go directly to the [Data listing](https://chatgpt.com/plugins/Plugin_fc9843a6fb34819195d6c7802398a8a7?q=data). Complete any required account-connection steps, then start a conversation with @Data and ask your business question.

## Try these prompts

Diagnose a metric change

@Data Diagnose why weekly active users changed last week. Identify likely drivers, compare against prior periods, and recommend the next checks.

Design KPI framework

@Data Design a KPI framework for this new product area with primary metrics, drivers, guardrails, targets, and data validation needs.

Create leadership readout

@Data Turn this month’s metrics into a leadership-ready update with actuals, comparisons, drivers, caveats, and recommended actions.
