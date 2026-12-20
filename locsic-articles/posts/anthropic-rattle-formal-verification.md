---
title: "Anthropic Releases Rattle, a New Programming Language: Machine-Checked Proofs No One Needs to Read"
date: 2026-12-19
source: https://locsic.com/thinking/anthropic-rattle-formal-verification/
author: Phoenix Lee
license: CC BY-NC-ND 4.0
crawled: 2026-12-20
---

# Anthropic Releases Rattle, a New Programming Language: Machine-Checked Proofs No One Needs to Read

> 原文：https://locsic.com/thinking/anthropic-rattle-formal-verification/ · Phoenix Lee / Locsic.com · [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/)

---
![Anthropic Releases Rattle, a New Programming Language: Machine-Checked Proofs No One Needs to Read](https://locsic.com/media/articles/anthropic-rattle-formal-verification/en-cover-site.png)

In the late evening of December 17, Beijing time, Anthropic released a new programming language called Rattle on GitHub under the Apache 2.0 license. Within two days the repository had more than 13,000 stars, its main Hacker News thread had over 600 upvotes and more than 360 comments, and Chinese tech media began covering it on the morning of the 19th.

Rattle's documentation argues that when LLMs write most code, formal verification is a critical technology for correct and secure software: if the trusted base is correct, a person can trust a program without reading its proofs, and people are left reviewing the contracts and specifications. The method is to state, for every function, what must hold before a call and what the function guarantees afterward, and to attach a proof that a machine can check. Once the check passes, the function meets the conditions it states, and the person reading the code does not need to read the proof.

The project reports several results. In a preliminary benchmark, a verified zlib implementation decompresses whole files at about 1.5 times the speed of libdeflate, the fastest unverified library. All but 88 of the more than 230,000 theorems of Mathlib, Lean's mathematics library, have been translated into AnTT's format, and AnTT's checker goes through them in about six minutes on 16 cores from a cold start, a figure the documentation also labels preliminary. Compilation speed is so far only a goal. The README says the compiler "aims for" incremental builds of under 100 ms from an edit to a binary, and gives no benchmark numbers.

Its own documentation makes clear that it is far from usable. The first line of the README says "Research preview. Not maintained and not accepting contributions", and the project has not been security audited. Proofs start at the compiler's intermediate representation, so the step from source code to that representation rests on trust, and the documentation admits that this step silently miscompiles some programs without reporting an error. The kernel that checks proofs, and the elaborator that translates what people write into a form the checker can check, were written by AI agents in December 2026, and the documentation states that no person has read the kernel line by line.

This article answers four questions: what Rattle is, why Anthropic built it, how far it has got, and whether it can succeed. It then compares Rattle with similar work across the industry.

## 1. Rattle consists of three parts

The Rattle repository has three main components: one for writing programs, one for writing proofs and one for simulating a processor.

- **The Rattle language**. Its syntax, type system and standard library follow Rust's design, and it targets low-level software such as operating-system kernels, drivers and language runtimes. Functions carry two kinds of contracts, `requires` and `ensures`. `requires` states what must hold before a call, and `ensures` states what holds after the call returns.
- **AnTT**. It is a proof assistant based on dependent type theory, in which contracts and proofs are written. In dependent type theory a type can depend on a value, so "an array of length n" is a type. In this system a proof is itself a program.
- **Formal models of the x86 processor and of Linux**. The repository holds a mathematical model of x86 processors and of Linux user space, written once in Lean and once in AnTT. On the model, Linux 7.0 boots from reset to a shell, and GCC, Python, nginx and the game Doom all run.

Here is an example from the README. It reads the element at a position in a dynamic array.

```
#[total]
pub fn at(&self, index: usize) -> &T
    requires { index < length self.now }
    ensures { specs.IsAt self.now index result.now }
{
    unsafe { &*self.buffer.as_ptr().add(index) }
}
```

Its `requires` clause obliges each caller to prove that the index is below the array's length. Its `ensures` clause promises that the returned reference points to the element at that position, and the `#[total]` attribute means the function is proved to terminate. Every caller supplies a proof that the index is in range, so the function needs no array bounds check at run time.

The compiler turns each function's contracts into proof obligations. The routine obligations are proved automatically from the borrow checker's results, and the rest go to automated proof tactics or to hand-written proofs. The proofs are about the compiler's intermediate representation, MIR. Rattle's MIR follows Rust's design. The back end then lowers MIR to an x86-64 Linux executable, and it must prove that it preserves the program's behavior. Inline AVX-512 assembly is proved as well.

![Rattle's verification chain: from source code to a real processor, with proofs from the intermediate representation down to machine code, while the front end and the processor model rest on trust (Figure 1; source: the README and the threat model of the Rattle repository)](https://locsic.com/media/articles/anthropic-rattle-formal-verification/en-fig1-trust-chain.png?locsic_rev=84d5c676113859fa)

Rattle's verification chain: from source code to a real processor, with proofs from the intermediate representation down to machine code, while the front end and the processor model rest on trust (Figure 1; source: the README and the threat model of the Rattle repository)

## 2. Why Anthropic built it

The README first makes two points. The first says Rattle was built "to enable the development of high-performance, general-purpose programs with strong correctness guarantees and a relatively small trusted codebase". The trusted base is the part of the software that has to be assumed correct, and the smaller it is, the less code people have to review. The second says the design is meant to scale as models get more capable, with smarter models helping to mechanize the proofs of increasingly complex implementations. The README also says: "We believe formal verification of programs is a critical technology for enabling the correct and secure development of software when LLMs write most code."

These statements and the design of the repository point to three motives.

- **People cannot read code as fast as AI writes it**. The more code AI generates, the more human review becomes the constraint. The threat model's argument is: if the trusted base is correct, you can trust a program without reading its proofs, even if the author of those proofs was careless or looking for a shortcut. Proofs are checked by a checker.
- **Training a model needs a notion of right and wrong that a machine can determine**. Hacker News readers inferred this motive, and the authors did not state it directly: a model's code and proofs can be scored automatically only if a machine can judge them correct or incorrect, and fast compilation, so far only a goal, would shorten the loop in which an agent revises and rechecks.
- **Rattle follows the pattern of AI-written mathematical proofs**. The mathematician Levent Alpöge recently produced a Lean proof of the generalized Riemann hypothesis with Claude, and that proof has not been peer reviewed. Rattle keeps the same division of labor, with AI writing the proof and the checker admitting or rejecting it. Its checker also handles mathematical proofs: the repository translates Lean's Mathlib into AnTT's format, leaving out only 88 of its 230,940 theorems (not counting those in tactic files or under deprecated names); nothing proves that the translated statements mean the same as Lean's.

The three motives above are this article's own reading. In the thread, the author Sujay Jayakar said only that Rattle was released early to share the ideas and gather feedback, and that the team will keep working on it.

One detail shows the repository was prepared for AI use. The [AGENTS.md](http://AGENTS.md) and [CLAUDE.md](http://CLAUDE.md) files in the root directory are working instructions for coding agents, and the skills directory holds two skill files in the Agent Skills format; both teach a model how to write Rattle programs and proofs. One of them says to run the checker after each edit, and to expect twenty or more checker runs per crate. It also forbids passing the check by weakening a contract or strengthening a `requires` clause.

## 3. What has been built

The following are results reported by the project. Several of them are labeled "preliminary" in the documentation.

- **A bootstrapped compiler**. Bootstrapping means that the compiler, which is written in Rattle, compiles its own source. The build runs in two stages. A small Rattle compiler written in AnTT first builds the Rattle compiler's source into an executable; that executable then rebuilds its own source several times. At the end, the last two O3 builds match byte for byte.
- **A verified zlib**. The specification is a slow reference decoder of about 500 lines that follows the RFCs. Three implementations have all been proved to meet it. The fastest is about 1.5 times as fast as libdeflate, the fastest unverified library, at decompressing whole files. Tuning used the Silesia and Canterbury corpora from lean-zip's benchmark set, and testing used 42 other public files that were not used for tuning. Tuning and testing used one processor model (an AMD Zen 5), and the fastest implementation lacks some features of a full zlib (streaming and preset dictionaries). One implementation adds inline assembly, and that assembly is proved as well.
- **A verified ray tracer**. Its specification starts from physics formulas over the real numbers, and the specification is proved to converge to the rendering equation. The proofs cover floating-point arithmetic, SIMD instructions and threads. As a preliminary result, the documentation says it is competitive with industrial renderers on scenes of millions of shapes.
- **A verified optimizing back end**. The back end is bootstrapped and carries O3 optimization. The documentation calls the back end competitive with LLVM O3 but publishes no comparison data.
- **An x86 model that boots Linux**. Linux 7.0 boots on the model from reset to a shell on four processors. The boot takes 52 million steps, about 9 minutes on a Sapphire Rapids server. Lean itself also runs on the model and, inside the model, checks a proof about that model. That takes 720 million steps, about 50 minutes.

There is one more example of how fast the AnTT checker runs on a large proof. Its checking is parallel and cached at the declaration level. The translated generalized Riemann hypothesis proof is 1.4 GB of proof terms and takes about 10 minutes on 16 cores and 26 GiB of memory to check. The check relies on two axioms, which the repository expects to be consistent with AnTT's rules; no published result shows that.

## 4. What the proofs do not cover

Verifying general-purpose programs "all the way down to their executable's bytes running on the target processor" is the first goal the README sets for Rattle, and it is a line that Chinese media keep repeating. The threat model shows that the source end and the processor end of this chain are outside the proofs and that several components in between are listed as trusted. The trusted base it lists falls into five groups.

- **AnTT itself**. This includes the kernel, the elaborator, the cache used while checking, and Rattle's interface to them. The documentation calls the cache AnTT's weakest part, and AnTT reports that more than half of the false statements it is known to have accepted came in through the cache.
- **The front end**. The proofs are about MIR. The surface language has no formal semantics yet, so the front end that lowers source code to MIR is outside the proofs. The documentation says outright that the front end "silently miscompiles some programs" and lists the known bugs.
- **The semantics and the statements of the theorems**. This covers MIR's semantics, the definitions of the program logic, the statements of the theorems (the back end's included), and the standard library's contracts. Those contracts are what rule out heap overflows, use after free and double frees.
- **The x86 and Linux models**. The proofs end at these models. Whether the Lean version of the models matches real hardware has only been tested, not proved, and the AnTT version is assumed to be equivalent to the Lean version. The documentation admits the models miss some rare executions.
- **The driver code that invokes the checker, the final compiler executable and the build system**. The driver code is the code that invokes AnTT, acts on its answer and writes the executable; the threat model lists it as trusted. The back end's source is proved, but the compiler that actually runs is not: its bootstrap and the AnTT and musl it statically links are trusted. For the build, the trusted parts are Bazel, the project's own build rules, their caches and SHA-256; if Bazel is told to take prechecked proofs, whatever produced them is trusted too. The README also notes that the Rust toolchain that builds AnTT is in the trusted base.

The parts of the trusted base that most deserve separate mention are AnTT's kernel and elaborator. The repository's testing record states that AI agents wrote them and that no person has read the kernel line by line. Ben Driscoll responded on Hacker News to the concern that the checker was written by AI. He said agents red-team the code repeatedly to look for errors. In the past few months, he said, agents found far more bugs in Lean's kernel than human reviewers alone had found. AnTT has a second, slow kernel. Its rules are translated into Lean by Charon and Aeneas, tools that extract Rust's MIR into Lean. The translation is proved sound in Lean. AnTT's own overview adds limits: the kernel was written from the main kernel's code, so where the theorem is silent it is no independent judge; the theorem gives no model under any axiom, so none for classical libraries or the Mathlib demo; and neither the proof nor the authors' patches to the translators are published, so the reader has the repository's word for it.

The testing record also shows where things stand. The front end was compared against an independently written compiler on about 26,000 generated programs and 14,000 type-inference tests, and the comparison found dozens of bugs, including miscompilations. In December 2026, AI agents read nearly the whole repository (though not AnTT or the x86 model). They found about 40 bugs in the front end, about 10 in the code that supports foreign function calls, and more than a dozen ways of writing a contract so that it reads differently from what it guarantees, some still open. That testing record ends: "Every search has found something, so expect more."

An example that appeared two days after the release shows the difference between "the code meets the specification" and "the specification matches what its authors meant". The developer Modestas Valauskas found three bugs in Rattle's parser. In one of them, an attribute such as `#[allow(unreachable_patterns)]` placed before a character literal in a match arm causes the program to be rejected, while an integer literal in the same position is accepted. By the proof, the parser agrees with its specification. The problem is that the specification differs from what its authors meant. Jayakar replied in the thread that "capturing the developer's intent (including what would surprise them) in a formal spec is still a big open design problem."

## 5. Gaps in features and engineering

Both the language and the standard library are incomplete. The table lists the gaps that the documentation itself names.

| Area | Current state |
| --- | --- |
| Platform | x86-64 Linux only, without glibc |
| Language features | No unions, `repr(packed)`, procedural macros or package manager |
| Standard library | Most modules are proved memory safe; most have no functional contracts |
| Calling C code | The callee's contract is taken as an axiom, and no theorem covers the executable |
| Debug information | Function names only, with no line tables or unwind tables |
| Build | Bootstrapping the toolchain takes 4 to 6 hours and 32 GiB of memory; the full test suite needs 100 GB of disk |

Two rows in the table matter most for adoption. The first covers calling C code. When a Rattle program calls a foreign function, the contract declared for the callee is taken as an axiom, that is, assumed without proof, and from then on no theorem covers the whole executable. A Rattle program therefore keeps its full verification results only if it calls no external library. The other is the absence of a package manager. Builds assume a single repository managed by Bazel; there is no package registry, and third-party libraries have to be brought in through one's own Bazel module.

## 6. Does formal verification need Turing completeness?

A language is Turing-complete if it can express every function a Turing machine can compute. The cost is that it can then also express a program that never halts. A verification system like Rattle has three layers, and the three differ in whether they may be Turing-complete.

- **The program being verified can be Turing-complete**. Rattle programs may contain loops that never terminate. What can be proved depends on what the specification says. When a function carries the `#[total]` marker, the verification system proves that it terminates and returns the right result; such programs perform no IO that could block. For a program without the marker, two things are proved: whenever it returns, the result meets its contract, and there is no undefined behavior for any input and any thread schedule.
- **The specification and the proofs cannot be Turing-complete**. A proof is itself a program in type theory, and the checker has to be able to decide in a finite number of steps whether it is right. A term is the basic unit of an expression in type theory; both programs and proofs are written as terms. Once general recursion is allowed, type checking becomes undecidable and every type can be inhabited by a non-terminating term, so "false" can be "proved". This is why Coq, Lean and Agda all require every definition used in a proof to terminate, with recursion shown to terminate. AnTT implements the same kind of theory, and its kernel rechecks each term that the elaborator hands it.
- **The checker and the automation can be Turing-complete, but they are not trusted**. Proof search and SMT solving may run for arbitrarily long and may not converge, but the proofs they produce must pass a small, decidable kernel. An SMT solver automatically tries to determine whether a logical formula is satisfiable. Rattle's threat model states that the borrow checker and the proof generator are outside the trusted base, because AnTT checks their output. Verus, Dafny and F* do not go through a kernel like Rattle's. They hand proof obligations to SMT solvers such as Z3, and the solver's verdict is either trusted directly or rechecked by a small kernel. Either way the rechecking covers only the proof the solver produced; it does not run from the intermediate representation down to machine code as Rattle's kernel does.

![The three layers of formal verification: the program being verified can be Turing-complete, the specification and proofs must terminate, and the checker can be Turing-complete but is not trusted (Figure 2; source: the threat model of the Rattle repository; the three-layer division is this article's own)](https://locsic.com/media/articles/anthropic-rattle-formal-verification/en-fig2-three-layers.png?locsic_rev=74298cc1746c0589)

The three layers of formal verification: the program being verified can be Turing-complete, the specification and proofs must terminate, and the checker can be Turing-complete but is not trusted (Figure 2; source: the threat model of the Rattle repository; the three-layer division is this article's own)

A type theory in which everything terminates can still describe a Turing-complete machine. The method is to write the computation as a relation from one step to the next, and the proof never has to run that computation. The x86 model is written this way in Lean and in AnTT, and the Linux boot described in Section 3 happens inside such a simulation. When Rattle defines the semantics of MIR, it cites two bodies of work, Interaction Trees and Choice Trees, which are methods for fitting possibly non-terminating computation inside a terminating type theory.

The cost of formal verification has the same root: whether a program meets an arbitrary specification is undecidable in general, as the halting problem implies. Any verification system can only prove properties for which someone can write a proof, and people or models have to supply loop invariants, lemmas and termination measures. Rattle's documentation admits that proofs cannot be generated for some memory-safe code, and that the proofs generated for some valid functions fail to check. This is why proofs have always been expensive, and Rattle wants AI to write the proofs so as to bring down the cost of supplying invariants and lemmas.

## 7. Can it succeed?

My judgment has three parts.

**Every component has an academic precedent, and Rattle's contribution is chaining them together**. The program logic builds on the RustBelt and RefinedRust lines of work on Rust's semantics, the back end's correctness proofs follow CompCert's approach, the type theory is an implementation of Cartesian cubical type theory, a kind of dependent type theory, and the processor model draws on the x86-TSO work on memory consistency. Jayakar says the work was deeply influenced by Verus and RefinedRust and that "at the end of the day it's all just hoare triples", the classical precondition, program, postcondition framework. I have not found a public precedent for a system that joins contracts and proofs, a verified O3 optimizing back end and a processor model that boots Linux. The code and proofs can be checked independently. Reproducing them takes a build of four to six hours, the performance numbers are self-reported preliminary results, and I have not found an independent reproduction.

**Machine-checked proofs are already in use in several components of a production service, and AI-written proofs have reached an official software release**. Two articles published by Amazon Science on December 10 and 16 provide evidence from outside Rattle, one claim for each article. The first concerns IAM, AWS's permissions service, which makes over a billion authorization decisions per second. AWS used Verus to write mathematical proofs for several components of the production permissions service. Verification runs faster than compilation, so it fits into the project's normal continuous-integration pipelines. That article does not say that AI wrote these proofs. Confident that verification would catch mistakes, the engineers aggressively optimized the verified code. The engine ran three times as efficiently as before, and the move from Java to Rust further doubled the efficiency. The code base has fewer than two lines of proof-related code for every line of executable code.

The second article concerns the post-quantum cryptography library mlkem-native and its sibling mldsa-native. Before 2026 the proofs were written by hand, and verifying the mlkem-native routines took over a year. This time Claude Opus 5.5 wrote the proofs, and each of the 11 complete binaries of the two libraries took no more than three days to verify. The model also wrote a version of ML-KEM directly in assembly and proved it correct against the FIPS 203 standard. The Arm version of the same assembly took three days from the first line of code to complete proofs, and the two x86-64 versions, AVX2 and AVX-512, took five more days. All three run about 1.2 to 1.6 times as fast as the already highly optimized baseline; the Arm and AVX-512 versions are part of the recent mlkem-native v2.1 and mldsa-native v2.1 releases.

Both articles also state the limits. AWS does not claim that all of IAM is formally verified. The proofs rest on assumptions about unverified code, and those assumptions are still supported by testing, differential comparison, and review by humans and AI. By that article's definition, correct means the engine allows exactly what the policy permits; whether the policies customers write match their intent is outside the scope of the proofs. The mlkem-native article says that verifying arbitrary programs brings challenges not met in cryptographic software. Unlike comparatively simple libraries such as this one, arbitrary programs bring complex data structures, file systems and system calls. Their machine code also depends on the architecture, the compiler and its configuration, so every build needs its own proof. To make the AI-written proofs trustworthy, that team replays them in two independent checkers, HOL Light and HolLean, which is based on Lean. On the specification side, a prototype compiler built on the Isabelle/HOL prover translated the pseudocode in the FIPS 203 and FIPS 204 standards into formal specifications. The team then proved these equivalent to the AI-written specifications. The instruction semantics used in the proofs were proved to agree with independently developed models of the Arm and x86 architectures written in Sail, a language designed for describing instruction sets.

**The specification decides the outcome, and the proofs come second**. Verification guarantees only that the code meets the specification. Whether the specification matches what people intended is a separate question. In the mlkem-native article, the AI-written specifications were checked against specifications derived from the FIPS standards. Rattle's workflow likewise has AI write the specification, the code and the proofs, and leaves people responsible for reviewing the specification. The README lists "contract legibility" as an open question: how can readers who do not know AnTT read the contracts? Driscoll compares this process to compilation: the specification is written in AnTT, and the agent acts as the compiler that "compiles" it into a Rattle implementation. Unlike a traditional compiler, the agent can swap out a data structure's whole implementation. The comparison holds only if the specification written in AnTT is right in the first place.

So adoption will come first in domains where the specification is already clear: compression, cryptography, codecs, protocol implementations, kernels and drivers. Business software will have to wait until specifications themselves become easy to write and to read.

## 8. Similar work across the industry

Rattle builds on existing work, and several kinds of work in the same direction are at different stages of maturity.

- **Verification for Rust**. Verus, from Microsoft Research, uses the same `requires` and `ensures` contracts as Rattle, automates its proofs with an SMT solver, and stops short of machine code. Creusot does deductive verification through Why3 and Prusti through Viper, and Kani is AWS's model checker, often used to check unsafe code and panics. Tools such as Charon and Aeneas extract Rust's MIR into Lean to build semantic models.
- **Verified compilers and end-to-end verification**. CompCert proves a C compiler correct, at the cost of weak optimization. CakeML proves a compiler for an ML language all the way from syntax to machine code, and the compiler it verifies runs slowly. VST verifies C programs on top of CompCert, and seL4 proves a microkernel from an abstract specification to its C implementation and on to the binary. The compilers are limited by the language subsets they support and by optimization and compilation speed, and proofs in all of these systems are expensive. Rattle's difference is that it puts "proofs down to machine code" and "O3-level optimization" in the same chain.
- **Dependent types and automated verification in industry**. The HACL* cryptography library, built on F* from Microsoft Research, verifies the memory safety, functional correctness and timing-side-channel resistance of algorithms such as Curve25519 and AES-GCM. The HACL* repository now states that it is in maintenance mode. Dafny, also from Microsoft Research, is highly automated. These projects have long been limited by one problem: proofs are expensive.
- **Verification at the assembly and machine-code level**. Vale verifies cryptographic primitives at the assembly level. AWS's s2n-bignum models Arm and x86-64 instructions and proves the cryptography library correct at the machine-code level. Rattle's approach is similar: it brings inline AVX-512 assembly into its proofs.
- **AI plus formal methods**. In mathematics there is the Lean proof assistant, and both DeepMind's AlphaProof and Harmonic's Aristotle are built on it. Rattle's zlib demo is modeled on Leonardo de Moura's lean-zip experiment. At re:Invent 2026, held from November 30 to December 4, AWS also announced Project Code Confidence, which combines large language models with formal verification. According to a December 1 report in Chinese media, it is in early access. In software, the industry's main tools for assuring the correctness of AI-generated code are still testing, property-based testing and fuzzing. They cover only the inputs that were run and prove nothing about semantics.

![How far each kind of system carries a correctness guarantee, and what each must trust (Figure 3; the grouping is this article's own)](https://locsic.com/media/articles/anthropic-rattle-formal-verification/en-fig3-coverage-ladder.png?locsic_rev=154eac86aea355ff)

How far each kind of system carries a correctness guarantee, and what each must trust (Figure 3; the grouping is this article's own)

## 9. Judgment and what to watch

Rattle today is a research preview, and the gaps listed earlier still separate it from a usable tool. Its value is that it makes one question testable: when most code is written by AI, can the guarantee of correctness move from "a person read it" to "a machine checked it"? Rattle's answer is that a chain of proofs from the intermediate representation to x86 machine code is technically feasible and comes with O3-level optimization. The price is a trusted base whose most important remaining parts are three: the whole compiler front end, the AnTT checker (its kernel and elaborator were written by AI), and a machine model that has only been tested. That answer is more modest than the claims in Chinese media reports of "10 times faster than Rust" and "mathematical-grade complete verification". But the proof chain, the compiler and the processor model are all built, so it is more than an experiment.

In putting independent constraints on AI-written proofs, AWS has gone one step further: in the cryptography library, where the specification has a standard to rely on, AI-written code and proofs have reached an official release, the AI-written proofs are replayed in independent checkers, and specifications derived from the standard and independently written architecture models constrain what the AI produces. The permissions-service article is a separate matter: it shows that machine-checked proofs are already used in several components of a production service, and that verification runs faster than compilation, so it can fit into normal continuous integration. By that measure, Rattle needs the same kind of constraints on its own trusted base more than it needs further demo programs: a formal semantics for the front end, a kernel verified independently, and a model compared against real processors.

Driscoll thinks the front end matters less: once the specification states everything one wants to be true, whether the front end lowers code to MIR correctly matters very little for security; it matters only while the specification is still incomplete. This article still puts the front end first among the parts of the trusted base, because most modules of the standard library have no functional contracts yet and incomplete specifications are the norm.

What follows is my forecast. The cost of formal verification will fall as models get better at writing proofs, and how far it will fall is not yet backed by data. Writing and reviewing specifications will become the new bottleneck. There is no public evidence on whether Anthropic is already using Rattle to rewrite its infrastructure.

Four signals will show where it goes.

- **Whether it is maintained**. The README says "not maintained", and the authors say they hope to have more to share soon. Watch for a second release within three months.
- **Whether the trusted base shrinks**. Watch whether the front end gains a formal semantics, whether AnTT's kernel is reviewed by people or verified independently, and whether the cache problem is fixed.
- **Whether the benchmarks are reproduced independently**. Watch for anyone re-running the zlib benchmark or measuring the real compile speed.
- **Whether a product uses it**. In the short run the individual parts are more likely to be adopted than the whole. In my view, the x86 model, the verified back end and AnTT can each stand alone.

## Sources

- The Rattle repository ([github.com/anthropics/rattle](http://github.com/anthropics/rattle)): its README, threat model, guide and the README of each example. Created December 17, 2026, and read for this article at 16:00 on December 19, when it had 13,194 stars.
- Comments by Sujay Jayakar and Ben Driscoll, two of Rattle's three creators, in the main Hacker News thread ([news.ycombinator.com/item?id=50953345](http://news.ycombinator.com/item?id=50953345)).
- Modestas Valauskas, "Three bugs in Anthropic's verified Rattle parser", December 19, 2026.
- Amazon Science, "Formally verifying authorization decisions with Verus", December 10, 2026, and "Trusting the bytes: Automated formal verification at the machine code level", December 16, 2026.
- For Project Code Confidence at re:Invent 2026, only reports in Chinese media were read, not AWS's own material.
- Chinese media coverage of Rattle was used only to compare headlines and not as a source of facts.

Information in this article is current as of 16:00 on December 19, 2026.
