---
title: "MiniMax Forms Strategic Partnerships with Four Leading EDA Companies to Advance AI-Powered Chip Design"
date: 2026-12-22
source: https://www.minimax.io/blog/eda-chip-design
crawled: 2026-12-23
---

# MiniMax Forms Strategic Partnerships with Four Leading EDA Companies to Advance AI-Powered Chip Design

2026-12-22

Chip Design, EDA

Since the beginning of the year, agents have been making steady inroads into specialized industrial applications. Chip design is among the most technically complex and knowledge-intensive engineering disciplines. From architectural exploration and circuit and logic design to multi-objective verification and physical implementation, frontier models have the potential to transform the efficiency, methodology, and even the fundamental paradigms of chip development.

Chip development is highly dependent on the industrial software ecosystem and subject to stringent physical constraints. For frontier models to perform reliably in real-world development workflows, three critical elements need to come together: establishing benchmarks that closely reflect engineering constraints, integrating deterministic industrial software into reinforcement learning environments, and conducting end-to-end validation against real-world computing requirements.

Over the past few months, our 10x Team has worked with leading chip design experts, university research teams, and Chinese EDA companies to systematically put this approach into practice. We helped build a rigorous evaluation framework for measuring models’ chip design capabilities and used it to guide continuous model improvement. Within a closed-loop industrial software environment, we established an automated workflow connecting analog circuit design with commercial EDA tools. Together with our partners, we also used M4 and Chinese-developed EDA tools to complete the entire design flow of a million-gate digital accelerator, from RTL to physical layout, and successfully validated the hardware on two FPGA platforms.

## **Building Benchmarks and Closing the Reinforcement Learning Loop**

The first challenge we encountered when we began working on chip design was the lack of effective benchmarks. General-purpose coding leaderboards are poor predictors of chip design performance. Our experiments showed that models with identical scores on software engineering benchmarks such as DeepSWE could differ by nearly 30 percentage points in their pass rates on analog circuit design tasks.

General-purpose software may only need to pass unit tests, whereas chip designs must simultaneously satisfy requirements imposed by device physics models, process, voltage, and temperature variations, and multiple competing electrical specifications. Public RTL benchmarks for digital design also suffer from incomplete specifications, insufficiently rigorous tests, and data contamination. When the benchmark itself is flawed, high scores lose their significance.

To address this, the MiniMax 10x Team collaborated with leading researchers from 12 academic institutions in China and abroad to develop **Analog Design Bench**, a benchmark for long-horizon analog and mixed-signal circuit design. The associated paper has been accepted at ICLR 2027.

The benchmark comprises 50 original problems spanning six major circuit families: power management, operational amplifiers and operational transconductance amplifiers (OTAs), signal chains, data conversion, RF and high-speed circuits, and interface drivers. The problems range from a five-transistor OTA to a 6-bit 100 MS/s asynchronous SAR ADC, a 28 Gb/s CML driver, and a 2.4 GHz LNA. The most demanding individual problems involve more than 2,000 electrical checks across multiple process, voltage, and temperature (PVT) corners and Monte Carlo mismatch simulations.

**Benchmark details:** <https://chipfirstexam.ai/>

The evaluation uses the open-source SKY130 process design kit and the ngspice simulator, with a dual-sandbox isolation mechanism. Agents are given several hours to iterate autonomously within the design environment. At submission, they can provide only a plain SPICE netlist, which is automatically graded by a fully isolated, hidden verifier. Shortcuts involving idealized devices are prohibited, and full credit is awarded only when every required check passes.

For AI model developers, the benchmark can diagnose capability gaps, distinguishing between shortcomings in device physics intuition and long-horizon planning. It can also directly provide the verifiable rewards required for reinforcement learning.

For chip design companies, it tracks pass rates, execution time, and API costs together, helping teams determine which modules are ready to be delegated to agents for productivity gains.

For academia and the open-source community, its fully open-source toolchain and isolated verification environment provide a common, publicly accessible, and reproducible benchmark.

The benchmark has also provided a clear picture of how rapidly model capabilities are advancing. These 50 problems were developed between June and August of this year. At the time, even the world's best-performing model achieved a pass rate of just 78.0%, while many models scored between 10% and 30%. In just four months, frontier models have already achieved a perfect score of 100% on the benchmark.

As performance on the existing problems approaches saturation, we plan to release a new version of the benchmark in the near future, increasing circuit scale and engineering complexity to preserve its ability to differentiate between models.

More importantly, this work has demonstrated a scalable methodology: once we clearly define the criteria engineers use to accept a design and automate verification through specialized tools, we can bring a broader range of real-world engineering tasks into model evaluation.

Following this methodology, internal teams at MiniMax have expanded the evaluation framework to cover digital front-end design, digital verification, digital mid-end and back-end design, and packaging and testing. Metrics such as functional correctness, synthesizability, power, performance, and area (PPA), and verification coverage continue to guide model development.

Once the benchmark was established, we evaluated MiniMax models. In June, MiniMax M3 achieved a single-attempt pass rate of just 6.0%. By October, M3.1-Flash had improved to 24.0%. In December, **MiniMax M4 surged to 88.7%, ranking first among both Chinese-developed models and open-weight models.**

High-quality training data for chip design is difficult to obtain from public sources. We built a large-scale pipeline for automatically generating reinforcement learning data. Domain experts and algorithm researchers jointly analyze weaknesses revealed by model simulations and generate entirely new tasks targeting those weaknesses, while maintaining strict separation from benchmark problems. Models then iterate within a sandbox using feedback from actual simulations and error messages.

To date, the team has generated tens of thousands of long-horizon design tasks and established closed-loop reinforcement learning workflows for both digital and analog front-end design.

After analyzing more than 3,600 hour-scale simulation runs, we arrived at three new findings:

**1. The vast majority of failures stem from the difficulty of achieving electrical convergence under multiple constraints.**

Syntax errors and prohibited tool calls accounted for less than 1% of all failed trajectories. More than 98% of failures resulted from interactions between multiple performance metrics and the difficulty of achieving convergence across all PVT corners.

After introducing reinforcement learning with verifiable electrical rewards, we increased the pass rate by more than 30 percentage points over the supervised fine-tuning stage. At the same time, the average time per problem fell by approximately one-third, from 97 minutes to around 66 minutes. This indicates that the model learned more efficient simulation and diagnostic strategies, reducing unproductive trial and error.

**2. Written design manuals offer limited gains. Base model capabilities and circuit IP reuse determine the performance ceiling.**

Controlled experiments showed that providing models with supplementary written design manuals or decision trees changed six-hour pass rates by only a few percentage points and could even interfere with their judgment. Providing reference circuit topologies with parameter values removed, a form of circuit IP reuse, increased pass rates by nearly 20 percentage points.

Similarly, when the same model was tested across five different agent frameworks, the performance gap after two hours was approximately 16 percentage points. With the time budget extended to six hours, the gap narrowed to less than six percentage points.

Agent scaffolding improves short-term efficiency, while long-horizon convergence ultimately depends on the underlying model’s ability to reason about physical systems.

**3. Standalone, small domain-specific models struggle to support the entire chip design workflow.**

Circuit design simultaneously demands expertise in device physics, mathematical derivation, programming, and long-horizon planning. A strong general-purpose foundation model is essential.

Even within the same model generation, there is a substantial capability gap between flagship models and their smaller counterparts. The more viable approach today is to first develop a strong frontier general-purpose model, then have domain experts build verifiable environments for specialized reinforcement learning.

## **M4 Completes End-to-End Validation Using Domestic EDA Tools**

Open-source sandboxes are well suited to public benchmarking and algorithm validation. Whether a model can enter production workflows, however, ultimately depends on its ability to operate commercial EDA tools.

With support from Empyrean Technology, MiniMax integrated more than ten Chinese-developed EDA tools covering analog design and the entire digital design flow into its training environment. This allows models to learn directly from actual execution logs, simulation results, and verification reports.

In analog chip design, technical communities and academic literature contain a wealth of classic circuit topologies. However, interpreting circuit diagrams visually and reproducing them through graphical interfaces is prone to errors. Transferring these designs into commercial EDA platforms has largely required engineers to redraw them manually.

Our approach reads structured circuit descriptions directly. After mapping device symbols and process libraries, M4 calls low-level PyAether APIs to automatically create libraries, place components, reproduce their orientations, and establish connections.

Once a schematic is generated, mandatory database readback verification checks each device, its orientation, pin-to-net connectivity, and wiring geometry. Any discrepancy immediately blocks the design from proceeding. The workflow then connects to ALPS to run DC, AC, and transient simulations.

Using this workflow, we have batch-converted 200 open-source analog circuit topologies across nine categories, including operational amplifiers, current mirrors, LDOs, StrongARM comparators, LC oscillators, DACs, filters, and SRAM, into readable, automatically verifiable engineering schematics in Aether.

The process takes an average of just 8.5 seconds per circuit, transforming topologies scattered across the technical community into engineering assets that can be directly reused and used for training within a commercial platform.

![Batch conversion of structured circuit topologies into Aether engineering schematics via PyAether](https://file.cdn.minimax.io/public/eda-chip-design-aether-01-1797921441538.png?x-oss-process=image/format,webp)

Batch conversion of structured circuit topologies into Aether engineering schematics via PyAether

For the considerably longer digital chip design workflow, we used our own long-context inference computing requirements as the design target.

MSA, a sparse attention algorithm developed in-house by MiniMax, can reduce attention computation by a factor of 28.4 on a 109B-parameter model with a 1M-token context. However, scattered memory accesses and block-selection scheduling are poorly suited to general-purpose GPUs. Dedicated hardware is needed to translate the algorithm’s computational savings into tangible improvements in energy efficiency.

To enable M4 to complete a digital circuit design task independently, we collaborated with Empyrean Technology and the ChipGPT team at the Institute of Computing Technology, Chinese Academy of Sciences (ICT, CAS), to integrate seven Chinese-developed EDA tools into the training environment. These tools cover simulation, logic synthesis, placement and routing, timing analysis, and physical verification.

Training began with individual tools. We then progressively increased the number of tools the model needed to coordinate, ultimately requiring it to independently complete the entire design flow from RTL to physical layout.

For the MSA accelerator, the ChipGPT team at ICT, CAS conducted architectural exploration, performance evaluation, and the translation of the algorithm into a hardware design. We provided M4 with the MSA research paper and a hardware architecture specification.

M4 used MiniMax Code to write RTL code and test programs, autonomously invoke the EDA tools described above, and repeatedly refine the design based on verification and timing analysis reports. It ultimately completed the entire design flow for a million-gate accelerator, from RTL to physical layout, using ICsprout’s 55 nm CMOS process ePDK and an open-source standard cell library.

The resulting design achieved the following specifications:

- **Logic gates:** Approximately 4.275 million
- **Standard cells:** 2.127 million
- **Memory macros:** 184
- **Total equivalent gate count, including memory macros:** 7.406 million
- **Chip layout area:** 12.05 mm²
- **Utilization:** 72.35%
- **Power consumption:** 308 mW at 1.2 V and 100 MHz

[![Your browser does not support video playback.](https://file.cdn.minimax.io/public/eda-chip-design-msa-poster-02-1797921441538.jpg?x-oss-process=image/format,webp)](https://file.cdn.minimax.io/public/eda-chip-design-msa-demo-02-1797921441538.mp4)

MSA Accelerator Design Showcase

Hardware validation was completed on two types of FPGA platforms, including HyperS2C’s VeriTiger-QV19P. Operating at 100 MHz, the accelerator passed 49.2 million sets of test stimuli with bit-for-bit identical outputs. A single layer of computation with a 32K-token context took 136 microseconds.

Beyond validating the accelerator’s computational performance, we further tested its practical applicability by using it in the inference process of a large AI model.

For this stage, we selected MiniMax H3. The FPGA-based accelerator prototype handled part of the attention computation, while the GPU performed the remaining computations. Together, they successfully generated a video with a resolution of 960 × 544, a duration of approximately 5.17 seconds, and stereo audio.

According to the project team’s evaluation, with a 32K-token context and the same latency constraint, **the MSA accelerator design achieved up to 7.86 times the energy efficiency of the CUDA implementation measured on an NVIDIA RTX PRO 6000 Blackwell GPU.**

![FPGA prototype system](https://file.cdn.minimax.io/public/eda-chip-design-fpga-03-1797921441538.png?x-oss-process=image/format,webp)

FPGA prototype system

Currently, Analog Design Bench uses an open-source 130 nm process design kit and evaluates only pre-layout simulation results for circuit netlists. It does not yet fully cover complex device effects at advanced process nodes, physical layout design, or post-parasitic-extraction simulation and signoff.

We are continuing to improve the evaluation framework, building private test sets with safeguards against data contamination and gradually extending evaluation to encompass the full commercial EDA workflow. In the future, we will open-source more complete, scalable methodologies and make them available through Chip First Exam.

On the engineering side, the accelerator’s energy efficiency evaluation and hardware measurements also have a defined scope of applicability. We evaluated a specific sparse attention workload with a 32K-token context under a given latency constraint. The results are influenced by the process library and hardware prototype configuration and cannot be directly generalized to other scenarios.

Our progress in analog and digital circuit design has so far been concentrated primarily on front-end design and tasks with clearly defined constraints. Our next areas of exploration include handling complex parasitic effects at advanced process nodes, completing full-chip physical implementation, and achieving final tapeout signoff.

## **Bringing Together Chinese AI Models, Chips, and EDA Tools**

A frequently asked question in the industry is: **“As large AI models become more capable, will they replace EDA?”**

After several months of hands-on experience with closed-loop workflows, we have come to a clear conclusion: **the cheaper generation becomes, the more valuable verification becomes.**

Large models excel at understanding intent, writing scripts, and rapidly exploring vast design spaces through trial and error. But at scales ranging from millions to hundreds of millions of gates, ensuring circuit correctness, achieving timing closure, and completing design-rule signoff all require the deterministic computation provided by industrial-grade EDA tools.

Deep integration of Chinese-developed commercial EDA tools into training environments is creating a clear two-way relationship.

On one side, the constraint systems and execution logs of commercial EDA tools allow models to continually improve under real-world engineering constraints. On the other, fine-grained, open, programmable low-level interfaces enable agents to invoke tools frequently in headless mode and automate iterative design, accelerating the evolution of Chinese-developed EDA toward AI-native workflows.

Building on these efforts, we have entered into strategic partnerships with four Chinese EDA companies:

- **Empyrean Technology:** Jointly developing AI agents for chip design.
- **Primarius Technologies:** Collaborating on analog chip design.
- **Giga Design Automation:** Advancing digital chip design.
- **Xpeedic:** Exploring chip packaging solutions.

Together, we aim to drive the continued, mutually reinforcing evolution of large AI models and industrial software.

![Strategic partnership signing ceremony between MiniMax and Primarius Technologies](https://file.cdn.minimax.io/public/eda-chip-design-primarius-04-1797921441538.jpg?x-oss-process=image/format,webp)![Strategic partnership signing ceremony between MiniMax and Giga Design Automation](https://file.cdn.minimax.io/public/eda-chip-design-giga-05-1797921441538.jpg?x-oss-process=image/format,webp)

![Strategic partnership signing ceremony between MiniMax and Empyrean Technology](https://file.cdn.minimax.io/public/eda-chip-design-empyrean-06-1797921441538.jpg?x-oss-process=image/format,webp)![Strategic partnership signing ceremony between MiniMax and Xpeedic](https://file.cdn.minimax.io/public/eda-chip-design-xpeedic-07-1797921441538.jpg?x-oss-process=image/format,webp)

Dan Shengzhao, Senior Vice President of Primarius Technologies; Wu Lifeng, Deputy General Manager of Empyrean Technology; Wang Yucheng, Senior Vice President and CTO of Giga Design Automation; and Dai Wenliang, President of Xpeedic, attended the signing ceremony.

In real-world chip development, engineers remain responsible for defining the top-level architecture, setting task boundaries, establishing acceptance criteria, and giving final tapeout signoff.

AI agents expand a team’s capacity for experimentation, enabling engineers to validate more architectural ideas within the same development cycle. They also help translate frontier algorithms into energy-efficient specialized hardware more quickly, creating a virtuous cycle among Chinese-developed AI models, chips, and EDA tools.

If you are a practicing chip design expert or are passionate about bringing AI to chip design, we invite you to join **the MiniMax 10x Team**.

**Contact:** [10x@minimaxi.com](mailto:10x@minimaxi.com)

We look forward to working with more experts to build the evaluation frameworks and tools that underpin AI-powered chip design and to continually expand the boundaries of what it can achieve.

![MiniMax brand animation](https://file.cdn.minimax.io/public/eda-chip-design-minimax-08-1797921441538.webp)
