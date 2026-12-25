---
title: "inclusionAI/Ling-Harness — Terminal coding agent for long-horizon work"
source: https://github.com/inclusionAI/Ling-Harness
crawled: 2026-12-25
---

# Ling-Harness

[English](https://github.com/inclusionAI/Ling-Harness/blob/main/README.md) | [简体中文](https://github.com/inclusionAI/Ling-Harness/blob/main/README.zh-CN.md)

[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](https://github.com/inclusionAI/Ling-Harness/blob/main/LICENSE)

Ling-Harness is a terminal coding agent for long-horizon work: an interactive CLI that reads, edits,
runs commands, and manages sessions on your behalf. Where most coding agents are built around
interactive chat, Ling-Harness is built around jobs that run for hours — many tool calls across many
files, crossing several context compactions — and its guiding principle is that the discipline such
runs need belongs in the harness's deterministic logic, not in prompts that rely on the model to
comply.

## Quick start

Download the archive for your platform from the [latest release](https://github.com/inclusionAI/ling-harness/releases/latest), unpack it, and put the binary on your `PATH`:

```bash
mkdir -p ~/apps
tar -xzf lingcode-<platform>.tar.gz -C ~/apps
export PATH="$HOME/apps/lingcode:$PATH"   # add this line to your shell profile
```

The `tar.gz` archives are for macOS and Linux and unpack into a `lingcode/` directory. Windows ships `.zip` archives whose contents sit at the top level — unzip one into its own folder (for example `%USERPROFILE%\apps\lingcode`) and add that folder to `PATH`.

Archives cover macOS, Linux, and Windows on both x64 and arm64; each bundles its own runtime, so
Node.js is not required. There is no npm package and no installer script, and this build has no
self-update — upgrading means downloading a newer release. Each release publishes a `SHA256SUMS`
file alongside the archives, if you want to verify a download first.

Start it in the project you want it to work on and just talk to it:

```bash
cd /path/to/project
lingcode
```

```
> find out why the login test is flaky and fix it
```

Ling-Harness ships with tools for reading, writing, editing, and running commands, and the model uses
them to carry out your request. `lingcode --help` lists the CLI flags; the
[CLI reference](https://github.com/inclusionAI/Ling-Harness/blob/main/packages/coding-agent/README.md) documents the in-session commands and the rest.

**Authentication.** To use a model, sign in with `/login` — a subscription or an API-key provider —
or export the provider's standard environment variable before starting; built-in providers pick
those up with no config. `/logout` clears stored credentials.

Beyond the interactive terminal UI, Ling-Harness also runs headless, as an RPC server for process
integration, and as an SDK for embedding it in your own applications.

## What you can do

Ling-Harness keeps pi's agent loop and adds harness-level mechanisms aimed at long runs. They ship as
built-in plugins that are on by default and individually switchable
(`--disable-extensions <names>`); the verification loop is opt-in.

- **Recovering from degenerate output** — detects and repairs it instead of accepting it: sanitises
  it, deterministically rebuilds literal tool-call frames before retrying, grades partial recovery,
  and as a last resort blocks a command whose output keeps repeating identically — or trips a
  breaker that ends the run.
- **Guided workflow and verification** — turns "explore → reproduce → fix → verify" into context
  facts and a contract, rather than relying on the model to follow a prompt.
- **Faithful compaction** — the goal is not "shorter" but "does not lose the task": the task
  statement stays anchored, summaries keep verbatim sections, tool output keeps both ends, and the
  compaction threshold is coupled to the output budget.
- **Deterministic tool semantics** — makes the points where long tasks hang deterministic —
  command timeout, working-directory persistence, and exit codes — plus edit tolerance and miss
  diagnostics.
- **Sub-agents** — the primary agent can delegate to sub-agents that work in parallel and report
  back through the session. The optional verification loop runs a review in an independent read-only
  context whose conclusions are mechanically checkable.

## Documentation

- **[docs/lingcode.md](https://github.com/inclusionAI/Ling-Harness/blob/main/docs/lingcode.md)** *(in Chinese)* — the mechanisms above in detail: plugin
  mechanics, extension load/disable semantics, and the implementation hooks they use.
- **[docs/lingcode-logging.md](https://github.com/inclusionAI/Ling-Harness/blob/main/docs/lingcode-logging.md)** *(in Chinese)* — log reference.
- **[docs/lingcode-upstream.md](https://github.com/inclusionAI/Ling-Harness/blob/main/docs/lingcode-upstream.md)** — the upstream points this fork was
  taken from, and how it tracks them.
- **[docs/lingcode-divergence.md](https://github.com/inclusionAI/Ling-Harness/blob/main/docs/lingcode-divergence.md)** — what each package changes
  relative to those upstream points.

General usage documentation is inherited from upstream and lives in
[`packages/coding-agent/docs/`](https://github.com/inclusionAI/Ling-Harness/blob/main/packages/coding-agent/docs) — quickstart, providers and models,
sessions, settings, extensions, SDK, RPC, themes. It describes behavior Ling-Harness shares with its
upstream, so where the two disagree, the Ling-Harness-specific pages above take precedence.

You can also just ask the agent to explain itself.

## Build from source

Requires **Node.js 22.19 or newer** (see `engines` in `package.json`).
[ripgrep](https://github.com/BurntSushi/ripgrep) and [fd](https://github.com/sharkdp/fd) on `PATH`
are recommended for the test suite: tests run offline, so the grep and find tools cannot fetch
them on demand as they do in a normal session, and the corresponding tests are skipped when a
binary is missing.

```bash
npm install --ignore-scripts  # Install all dependencies without running lifecycle scripts
npm run build                 # Build all packages
npm run check                 # Lint, format, and type check
./test.sh                     # Run tests (skips LLM-dependent tests without API keys)
./lingcode-test.sh            # Run from sources (can be run from any directory)
```

Neither the build nor the tests need network access: the model catalog the AI package compiles
against is committed under `packages/ai/src/providers/data/`. Regenerating it
(`npm run generate-models`) is a deliberate step that does fetch from its upstream sources, and its
output is reviewed like any other change.

## Permissions and network access

Ling-Harness does not include a built-in permission system for restricting filesystem, process, network,
or credential access. By default, it runs with the permissions of the user and process that launched
it; if you need stronger boundaries, run it inside a container or sandbox of your choosing.

Its own network access comes down to the model providers you configure and the downloads you
trigger — a missing helper tool (fetched from GitHub) or a ling-harness package (installed with npm or
git). Neither happens behind your back.

There is no telemetry endpoint and no hosted service of its own. Version checks and the built-in
self-update are inert in this build, because no release endpoint is configured. Outbound provider
requests carry a standard `User-Agent` naming `lingcode`; additional attribution headers are off
unless you opt in (`enableInstallTelemetry`).

Setting `PI_OFFLINE=1` disables those downloads. It does not affect requests to the providers you
configured.

## Supply-chain hardening

We treat npm dependency changes as reviewed code changes.

- Direct external dependencies are pinned to exact versions, and npm resolution refuses versions published within the last two days (`min-release-age`).
- The committed lockfile is the dependency ground truth. `npm run check` verifies pinned direct deps, native TypeScript import compatibility, and the generated shrinkwrap together with its lifecycle-script allowlist.
- CI audits the production dependency tree and runs secret scanning over both the tracked tree and the full history.

## Contributing

Bug reports, questions, and feature requests are welcome on the issue tracker. See
[CONTRIBUTING.md](https://github.com/inclusionAI/Ling-Harness/blob/main/CONTRIBUTING.md) for contribution guidelines and [AGENTS.md](https://github.com/inclusionAI/Ling-Harness/blob/main/AGENTS.md) for
project-specific rules (for both humans and agents). Contributions are accepted under the Ant Group
Individual Contributor License Agreement (CLA), signed once through the project's CLA assistant on
your first pull request.

Security issues should not be filed publicly — see [SECURITY.md](https://github.com/inclusionAI/Ling-Harness/blob/main/SECURITY.md).

## Acknowledgements

Ling-Harness is a derivative work of [pi](https://github.com/earendil-works/pi) by **Mario Zechner**, and
we thank him and the pi contributors for the foundation this project is built on. It is not
affiliated with, endorsed by, or maintained by the pi project; pi is used under the MIT License and
its copyright and permission notice are retained in full and unmodified — see [LICENSE](https://github.com/inclusionAI/Ling-Harness/blob/main/LICENSE)
and [NOTICE](https://github.com/inclusionAI/Ling-Harness/blob/main/NOTICE). The sub-packages keep their upstream names and are bundled into the released
artifacts rather than resolved from a registry. We also thank the maintainers of the third-party
open-source components bundled with this product — see [THIRD_PARTY_NOTICES.md](https://github.com/inclusionAI/Ling-Harness/blob/main/THIRD_PARTY_NOTICES.md).

## License

MIT — see [LICENSE](https://github.com/inclusionAI/Ling-Harness/blob/main/LICENSE).