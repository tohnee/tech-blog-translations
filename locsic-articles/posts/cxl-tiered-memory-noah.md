---
title: "Why CXL Tiered Memory Thrashes: A Paper Makes the System Weigh Cost and Benefit Before Migrating a Page"
date: 2026-12-14
source: https://locsic.com/thinking/cxl-tiered-memory-noah/
author: Phoenix Lee
license: CC BY-NC-ND 4.0
crawled: 2026-12-20
---

# Why CXL Tiered Memory Thrashes: A Paper Makes the System Weigh Cost and Benefit Before Migrating a Page

> 原文：https://locsic.com/thinking/cxl-tiered-memory-noah/ · Phoenix Lee / Locsic.com · [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/)

---
![Why CXL Tiered Memory Thrashes: A Paper Makes the System Weigh Cost and Benefit Before Migrating a Page](https://locsic.com/media/articles/cxl-tiered-memory-noah/en-cover-site.png)

A recommendation model is running inference and occupies 19.4 GiB of memory. 90% of its embedding-table lookups land on 40% of the rows, and that part of the data never changes. The server has memory tiering enabled with NBT (NUMA Balancing Tiering), the tiering mode of the Linux mainline kernel. The experiment treats local DRAM as the fast tier and the DRAM on the second CPU socket as the slow tier, standing in for CXL memory. The model's run is slower than no tiering (all memory fills the fast tier first, and nothing is ever migrated): in 673 s the system migrated 48.8 million pages, and 52% of the pages promoted to the fast tier were demoted back within 2 s.

This is one experiment in a preprint uploaded to arXiv on December 10 by Chih-Hsuan Chen, Tei-Wei Kuo, and Yuan-Hao Chang of National Taiwan University, titled Noah: Rethinking Thrashing in CXL Tiered Memory. The problem the paper addresses is called thrashing: the system migrates pages back and forth between the two tiers, and performance drops. The authors conclude that existing policies are misled by sampling noise and never check whether a migration is worth its cost. They add one condition to migration: a page is migrated only if it has stayed in its current hot or cold state long enough to pay for the cost of the migration.

In the authors' test environment the condition has a clear effect. When the hot data exceeds the capacity of the fast tier, Noah migrates only 1/27 to 1/11 of the pages that existing systems migrate in the period before the access pattern changes. In the 20 s after the access pattern changes, it migrates as many pages as the most aggressive baseline. With the fast tier at one fifth of the memory footprint, it is the only system that is faster than no tiering on every one of ten real workloads. By comparison, NBT is slower than no tiering on seven of the ten.

This article first explains how the two situations that cause back-and-forth migration arise, then presents the two causes the paper identifies and its countermeasures, and then goes through the experimental evidence and its scope. Three points to keep in mind when reading the paper's conclusions:

- **CXL memory is simulated**. The slow tier in the experiments is emulated with the DRAM on the second CPU socket. No real CXL device is used.
- **The paper is an unreviewed preprint**.
- **The advantage has limits**. When the fast tier is ample and pages rarely migrate back and forth, the advantage is small: on one CacheLib configuration, with the ratio of fast tier to slow tier ranging from 1:2 to 8:1, it is only 1% to 3% faster than ARMS, the best baseline. Its advantage is concentrated where the baselines thrash: the hot set exceeds the fast tier, or the bandwidth of the fast tier is contended.

## 1 Tiered memory works through migration, and migration has a cost

CXL (Compute Express Link) lets a server add one more layer of memory. The CPU accesses it with ordinary load and store instructions, and the operating system sees it as a NUMA node without a CPU. It addresses capacity. According to the data the paper cites, DRAM accounts for up to half of a server's cost, and up to 25% of DRAM sits idle once all of the server's CPU cores have been allocated. For example, billion-scale vector search datasets need tens of TB of memory, embedding tables in recommendation models keep pushing memory demand up, and DIMM capacity is not growing as fast as core counts.

The price is latency. The paper cites two studies in which the time from issuing an access to CXL memory to receiving the data is about twice that of local DRAM. Other published work puts the extra latency of CXL over local DRAM at 50 to 170 ns.

At any moment a large share of the memory an application has allocated is idle. Tiered memory takes advantage of this. It keeps hot pages in local DRAM (called the fast tier below) and cold pages in CXL memory (the slow tier), and migrates pages between the two tiers when the access pattern changes. There are three ways to decide whether a page is hot or cold: read the accessed bit in the page table, use NUMA hint faults, or use PEBS (Processor Event-Based Sampling, an Intel processor mechanism that records one sample after a fixed number of events). The first two see at most one access per page per scan, so many newer systems use PEBS instead. PEBS gives each page very few samples and misses hot pages once the memory footprint grows. TPP is an earlier transparent tiering scheme (ASPLOS 2023), and most of it has been merged into NBT. Colloid (SOSP 2024) is a tiered system built on NBT, and it adds migration based on the latencies of the two tiers.

Migrating one page requires unmapping it, copying it, and remapping it. The paper cites measurements from Nimble (ASPLOS 2019): copying is a small part of the migration time, and most of the time goes to memory management and synchronization in the kernel. So for a migration to pay off, the page must stay in its new tier long enough to cover the time the migration took.

This differs in one respect from swapping between memory and disk. A page on disk must be read into memory before it can be used, so swapping cannot be avoided. In 1968 Denning defined thrashing as severe performance degradation caused by excessive swapping, and the remedy was to keep the working set of every active process in memory. A page on CXL memory can be accessed in place, so migration is an optional optimization. Thrashing arises in tiered memory only because the policy chooses migrations that cannot cover their cost. A NUMA system can also move threads to the node where the data lives, but a CXL memory node has no CPU, so migrating pages is the only tool a tiering policy has.

## 2 Two kinds of back-and-forth migration: the hot set exceeds the fast tier, and the latency order of the two tiers inverts

**Overflow thrashing appears when the hot set exceeds the fast tier, even when the access pattern does not change**. The hot set is the part of the data that is accessed repeatedly over a period of time. The model in the experiment described at the start of this article is DLRM (Meta's deep learning recommendation model): 8 embedding tables, each with 10 million rows of 64 dimensions. 90% of the lookups land on 40% of the rows of each table, and this hot set stays the same throughout the run. The fast tier is one fifth of the memory footprint, and the hot set is about twice the fast tier. Under NBT, DLRM's running time is 1.6 times that with everything in the slow tier and 1.7 times that with no tiering. The 48.8 million pages amount to about 186 GiB, ten times the entire memory footprint. Of the pages promoted to the fast tier, 52% were demoted back to the slow tier within 2 s and 61.2% within 10 s. A page demoted within 2 s receives only a few accesses from the fast tier, too few to cover the cost of two migrations.

The authors measured this separately with the memory update benchmark GUPS. 8 threads perform 64-byte read-modify-writes on a 64 GiB working set, and 90% of them land on a 24 GiB hot set. The fast tier is 16 GiB, so the hot set is 1.5 times the fast tier. For the first 100 s the hot set does not move. It then shifts as a whole to another 24 GiB region and stays there for another 100 s. Under this setup, only the region shift requires migration.

During the first 100 s, every baseline migrated at a roughly steady rate. The tiered system PACT migrated 4.6 million pages (17 GiB), more than the whole fast tier. The other three tiered systems, ARMS, NBT, and Colloid, each migrated about 2 million pages. Shifting the hot set only raises the migration rate by a further factor of two to four. Overflow thrashing alone migrates pages at a quarter to half the rate seen when the entire hot set moves, yet the pages left in the slow tier are as hot as those in the fast tier, so these migrations bring no benefit. The authors of NOMAD (OSDI 2024) reported that TPP does not converge when the hot set exceeds the fast tier and does worse than no migration, and this paper observed the same behavior on NBT.

**Inversion thrashing appears when the bandwidth of the fast tier is contended**. Under contention the latency of the fast tier can exceed that of the slow tier, so the fast tier becomes the slower one and the relation between the two tiers flips. Among the systems the paper compares, only Colloid migrates in this situation. It decides whether to migrate by comparing the latencies of the two tiers measured under load, and it demotes hot pages from the fast tier to the slow tier to ease the load on the fast tier. The problem is that the migration itself changes the contention: once the hot pages leave, the fast tier gets faster and those pages should be promoted back. After they return, the contention returns and they should be demoted again.

The experiment uses GUPS with a 12 GiB working set and a 4 GiB hot set. The fast tier is given 15 GiB, so the whole working set fits in either tier. Every migration then depends only on latency and not on capacity. At about 28 s, 13 antagonist threads start reading and writing their own buffers continuously on the fast tier. With fewer than 13 antagonist threads, GUPS placed entirely in the fast tier is not slower than GUPS placed entirely in the slow tier, and 13 is the smallest number of threads at which this inversion appears. That thread count applies only to this testbed, and on other hardware a different load is needed to make the fast tier slower than the slow tier. The authors chose this intensity because the inversion is real but small: the balance point, where the two tiers have equal latency, is close to the initial placement, with everything in the fast tier, so the benefit of migration is at its smallest and thrashing is most likely.

Colloid's migration never stops. After the antagonist starts, the fast-tier latency jumps to about 1.8 times its original level, slightly above the slow tier, and Colloid demotes pages to the slow tier at 20,000 to 30,000 pages per second. At around 80 s the latencies of the two tiers are essentially equal, within about 2%. For the remaining 220 s it keeps promoting and demoting at about 12,000 pages per second in each direction, with no sign of converging. When the two tiers are equally fast, which tier holds a page makes almost no difference to access latency, and these migrations cannot cover their cost. GUPS ends up about 1% slower under Colloid than with no tiering. The paper also cites a report from TierTune: on DLRM, only 20% of Colloid's attempts reach latency balance.

![How the two forms of thrashing arise: overflow thrashing when the hot set exceeds the fast tier, and inversion thrashing when fast-tier bandwidth contention flips the tiers (Figure 1; source: the experiments in Sections 2.1 to 2.3 of the paper)](https://locsic.com/media/articles/cxl-tiered-memory-noah/en-fig1-thrashing.png?locsic_rev=a1c52c3b59cc6492)

How the two forms of thrashing arise: overflow thrashing when the hot set exceeds the fast tier, and inversion thrashing when fast-tier bandwidth contention flips the tiers (Figure 1; source: the experiments in Sections 2.1 to 2.3 of the paper)

## 3 The first cause: too few samples, so the hotness estimate of each page is noisy

PEBS records one sample every R events. R is also called the sampling period. A smaller R means denser sampling and higher overhead, so systems usually set R somewhere between a few hundred and several tens of thousands. The result is that each page receives very few samples. The authors' example: with R set to 400 and an observation window of 3 s, a page accessed 100 times per second receives on average only 0.75 samples in the window. Two equally hot pages may end up with 0 and 2 samples. The pages most affected are those near the access-rate threshold that separates hot from cold, where a handful of samples decides which tier a page goes to.

The usual remedy is to smooth over time, for example with an exponentially weighted moving average (EWMA), or by halving the hotness periodically. The authors used GUPS to test whether this solves the problem. The working set is 64 GiB, the 12 GiB hot set fits entirely in the fast tier so that migration does not disturb the access pattern, and the hot set shifts once at 100 s. The access pattern is known, so the true access rate of each page can be computed, and comparing the estimate with it gives the error.

The conclusion is that low error and fast recovery cannot be had at the same time. With the EWMA weight α at 0.7 (time constant 0.08 s, meaning a past sample's weight falls to about 37%), the mean absolute error is twice the mean true access rate. With α at 0.01 (time constant 10 s), the error falls to 91% of the mean, and recovery after the access pattern changes takes 30 s. With α at 0.003 (time constant 33 s), the error is still 74% and recovery takes 94 s. No weight achieves both low error and fast recovery: as long as the window is short enough to keep up with access pattern changes, the sampling noise cannot be suppressed.

## 4 The second cause: no check of whether a migration is worth it

Hotness says which tier a page should sit in. Whether migrating it now is worth the cost is a separate question. Existing policies lack this second check. NBT promotes pages that look hot without checking whether they will stay hot long enough.

Each of the existing fixes has a limitation. Rate-limiting migration, or stopping when thrashing is detected, also slows down the migrations that are needed after an access pattern changes. Systems that filter out pages which are hot only briefly rely on a time window, and a longer window falls further behind changes. Some systems combine a fast-updating hotness signal and a slow-updating one, but the accuracy is at best that of the slow signal, and a slow window does not suppress PEBS noise either. ARMS does compare benefit and cost, but it uses the average hot duration across all pages to predict how long one particular page will stay hot. When thrashing pages and pages following the new access pattern coexist, the former are overestimated and the latter are underestimated.

The authors start from the observation that nobody can know in advance how long the hot or cold state of a page will persist, and past behavior does not reliably predict it. What can tell thrashing apart from an access pattern change is what has already happened. Both show up as a burst of migrations. Only after an access pattern change do pages stay long enough in their new state to cover the migration cost.

## 5 Noah's approach: denoise across pages first, then decide whether to migrate by cost and benefit

### Denoising across pages: the hierarchical Gamma-Poisson model

The samples of a single page are too few to judge it. Pooling the samples of all pages is enough to show how much pages really differ from one another. Noah assumes that the true access rate of each page follows a Gamma distribution, which serves as the prior, that is, the assumption about hotness made before any samples are seen. Given the access rate, the sample count follows a Poisson distribution. The prior is multiplied by the information carried by the samples. The result is the posterior, that is, the corrected belief about hotness after seeing the samples, and it is again a Gamma distribution. This property is called conjugacy, and it means the posterior can be computed directly. The paper states that this is an empirical Bayes method, one that takes the distribution of all pages as the prior for each page. Each period has five steps:

- **Compute the mean of the prior**. The mean m of the Gamma distribution is computed from the sample counts of all N resident pages, with pages that were never sampled counted as 0. It is the mean sample count multiplied by R and divided by the window length T.
- **Compute the variance of the prior**. The variance v takes only the part of the spread in sample counts that exceeds Poisson noise. The variance of a Poisson count equals its mean, so the total variance of the sample counts minus the mean leaves what reflects the real differences between pages. That is then multiplied by the square of R/T to convert it into a variance of access rate. If the variance of the sample counts is no greater than their mean, no page can be shown to be hotter than any other, and all pages receive the same hotness m.
- **Calibrate each page**. The posterior mean of a page can be written as a weighted average of its own raw estimate and the overall mean m, with weight w = (T/R) / (β + T/R), where β = m/v. When pages have similar hotness, v is small, β is large, and w is close to 0, so every page is given a hotness close to the mean and sample fluctuation is smoothed away as noise. When hotness differs widely, β is small and w is close to 1, so the page's own samples dominate. The weight is derived from the distribution of all pages; it is not a smoothing parameter set by hand.
- **Fit at two levels**. With one level only, hot and cold pages are fitted in the same distribution, which pulls hot pages down and cold pages up. Noah first calibrates at the level of 2 MiB regions, 512 pages each, whose pooled sample counts approximately follow a Poisson distribution. The access rates of the pages within a region follow a Gamma distribution around the region's access rate, and each page then uses its region's calibrated value as the prior mean.
- **Set the threshold, then add hysteresis**. Following Memtis (SOSP 2023), the hot/cold threshold is set from a histogram of the calibrated hotness so that the pages above it just fill the fast tier. Hysteresis means that the hot or cold label of a page flips only when its hotness has crossed the threshold by more than z·σ, where σ is the standard deviation of the page's posterior and z is 2. Pages with few samples have a large σ and wide hysteresis. Pages with many samples have narrow hysteresis.

The estimation error is measured on the same set of PEBS samples. The hierarchical Gamma-Poisson model, which pools samples across pages before estimating each page, has a mean absolute error of 16% of the mean true access rate and recovers 7 s after the access pattern changes. The EWMA with the closest error (α = 0.003) has an error of 74% and takes 94 s to recover.

Broken down by hotness range, the advantage holds in every range. On hot pages the error is 10% of the true access rate, while every EWMA is above 54%. Cold pages are rarely sampled, and for them the paper gives the absolute error: 0.34 accesses per second. The hierarchy is necessary: the single-level model has an error of 74% on hot pages and nine times the true value on cold pages, worse than every EWMA. After fitting regions separately, the error on hot pages drops to one seventh and the error on cold pages drops to one tenth. The range around the hot/cold threshold is where noise decides label flips. The error in this range is about 12% of its mean access rate, and it recovers within 5 s after the access pattern changes.

### The migration condition: the benefit exceeds the cost multiplied by the thrashing factor

The denoised label only says which tier a page should sit in. Whether to migrate is decided by one inequality: Δa × t × ΔL > θ × C. The left side is called the benefit. The right side is the cost multiplied by the thrashing factor, a measure of how unstable the hot and cold labels have been recently.

- **t is the persistence time**. It is how long the hot or cold label of the page has held since its last flip. The clock restarts when the label flips, and also when the latency ordering of the two tiers changes and the label flips with it. A migration does not reset it. A thrashing page flips frequently around the threshold, so t is short. A page that changed state after an access pattern change keeps its new state, so t keeps growing.
- **Δa is the difference between the calibrated hotness of the page and the hot/cold threshold**. The difference is used rather than the hotness itself because when a page enters a full fast tier, the page it displaces is one near the threshold. When the fast tier is not full the threshold is 0, and the difference is the page's entire hotness.
- **ΔL is the latency difference between the tiers**. A probing thread does one pointer-chasing pass on each tier every 5 ms, following a chain of pointers one access at a time to measure latency. It measures the latency under load and does not depend on a latency model.
- **C is the cost of migrating one page**. It is computed from the throughput of the most recent migrations, with promotions and demotions computed separately. When one promotion requires demoting another page, both costs are counted.
- **θ is the thrashing factor, between 0 and 1**. It equals the share of recent label flips across all pages that flipped back before they could cover the cost of one migration. All flips are counted, whether or not the page was migrated, so it measures how stable the labels are and cannot form a feedback loop with the system's own migrations. When computing θ, old flips are dropped after a fixed number of newer flips, not after a fixed time, so θ also stays stable in periods with no label flips.

The benefit is the time that would already have been saved, up to now, if the page had been migrated at its last flip. It is computed from the page's current hotness difference and the current latency difference between the tiers, not accumulated period by period. Its unit is time, so it can be compared directly with the cost. θ sets how strong the evidence must be. When most flips hold, for example after an access pattern changes, little evidence is enough. When most flips flip back, for example during thrashing, the full cost must be covered before a migration happens.

The paper stresses that the condition comes with no other restriction: there is no rate limiting, no detector for access pattern changes, and no special thrashing mode. Each period, Noah picks the pages whose current tier does not match their label and that satisfy the condition, and migrates them in descending order of hotness, as many as the measured migration throughput allows.

On the authors' testbed, the latency difference between the tiers is 91 ns. For a page that exceeds the threshold by 1000 accesses per second, every 1 s of persistence saves about 91 μs. A page with a difference of only 100 accesses takes ten times as long to cover the same cost. The paper does not give a value for the cost of migrating one page; the system measures it online.

**One condition tells three situations apart**. The left side of the inequality is the product of three factors, and each of the three situations makes one of them smaller or larger, with no dedicated mechanism:

- **Overflow thrashing**. The pages contending for the fast tier have similar hotness. After denoising, the pages near the threshold have a small Δa, and hysteresis keeps most of their labels from flipping at all. The few that do flip revert quickly, before t has time to grow, so the benefit is below the cost. These reverted flips push θ up and make the migration condition stricter. Migration then stops and the fast tier stays as it is.
- **Inversion thrashing**. After hot pages are demoted the contention eases, and ΔL shrinks toward the balance point. The benefit of every page is computed with the current ΔL, so the benefits of all pages shrink together, no matter how long they have persisted. Near the balance point ΔL fluctuates up and down, Colloid reacts to every fluctuation, and its migrations in turn disturb ΔL. Noah's answer is to let the migration cost hold back the migrations these fluctuations would trigger. When the latency difference is small, a page's benefit is below θ × C and the page is not migrated. Only when a fluctuation lasts long enough or grows large enough is a migration triggered.
- **Phase change**. Pages that turn hot or cold stay that way, so t grows. They are truly hot or truly cold, so Δa is large, and the benefit soon exceeds the cost. These flips do not revert; θ falls, and the migration condition for the remaining pages under the new access pattern loosens as well, so migration is not delayed.

When two situations occur together, the same three factors keep them apart. When a phase change is combined with overflow thrashing, the new hot pages persist and get migrated, while the pages near the threshold keep flipping back and forth. When it is combined with inversion thrashing, migration in either direction brings no benefit, and the pages under the new access pattern also wait until ΔL grows.

![Noah's migration rule: the benefit is a product of three factors, and each of the three situations, overflow thrashing, inversion thrashing, and phase change, moves one of them (Figure 2; source: Sections 3.3 and 3.4 of the paper)](https://locsic.com/media/articles/cxl-tiered-memory-noah/en-fig2-rule.png?locsic_rev=3f8965063fc37261)

Noah's migration rule: the benefit is a product of three factors, and each of the three situations, overflow thrashing, inversion thrashing, and phase change, moves one of them (Figure 2; source: Sections 3.3 and 3.4 of the paper)

## 6 What the experiments show

### Experimental setup

Table 1 Testbed

| Item | Configuration |
| --- | --- |
| CPU | 2-socket Intel Xeon Gold 6252N, 24 cores per socket |
| Fast tier | DRAM on node 0: 377 GiB, idle latency 85.5 ns, read bandwidth 109.6 GB/s |
| Slow tier | DRAM on node 1: 382 GiB, 176.5 ns, 29.3 GB/s |
| Operating system | Linux 6.3, with the Colloid kernel patch, no swap |

The slow tier is emulated with the DRAM on the second CPU socket. The idle latencies and read bandwidth in the table are measured from node 0. The latency of the slow tier is 2.1 times that of the fast tier, an extra 91 ns, which falls within the 50 to 170 ns that CXL adds. The cross-socket bandwidth is expected to be comparable to CXL on PCIe 5.0. Noah needs no latency or bandwidth parameter: the latencies of the two tiers are measured by the probing thread, the migration cost is measured from its own migrations, and on a CXL device it relies on the latency and bandwidth of that device.

Unless stated otherwise, a workload runs with 8 threads pinned to node 0. The remaining memory of node 0 is locked, and the fast tier is one fifth of the memory footprint. This ratio is small enough for thrashing to appear, and it is a common ratio in earlier evaluations.

There are seven baselines:

- **All fast**. All memory is placed in the fast tier.
- **All slow**. All memory is placed in the slow tier.
- **No tiering**. The fast tier is filled first, and nothing is ever migrated.
- **NBT**. The tiering mode of the Linux mainline kernel.
- **Colloid**. The original authors' implementation, built on NBT.
- **PACT**. The original authors' code, with the demotion margin changed from 0 to 8 GiB. Without the change, it no longer demotes pages after an access pattern change.
- **ARMS**. Originally a user-level library that maps each tier as a DAX file, a file whose data is accessed directly on the memory device without going through the page cache. To compare on the same kernel, the authors rewrote its policy as a user-level daemon that migrates with move_pages, while keeping two of its features: it tracks hotness at 2 MiB granularity and migrates in batches with 8 threads. Parameters come from ARMS's original paper, and those that paper does not give come from the code of ARMS's original authors.

Jenga is not compared, for three reasons:

- **Gradual cooling**. Its gradual cooling is in essence an EWMA, and Section 3 has already evaluated EWMA.
- **Allocator**. Its allocator is independent of Noah's decision.
- **Kernel version**. Its code is based on Linux 5.15, while the other systems all run on 6.3.

Noah's parameters are R set to 400, a period of 100 ms, a decay window of 3 s, z set to 2, a rescan period of 1 s, and 4 migration threads. Noah and ARMS both leave 128 MiB of the fast tier unused, so that new memory allocations do not wake the kernel's memory reclaim thread kswapd. The kernel tracepoint migrate:remove_migration_pte records the migrations, and the metric is the fraction of promoted pages moved back to the slow tier within 10 s.

### Implementation

Noah is a user-level daemon of about 3,600 lines of C that attaches to the target process. A sampling thread configures PEBS through perf_event_open to sample load events that miss in L3 (MEM_LOAD_RETIRED.L3_MISS) along with the physical address, drains the buffers of each CPU every 10 ms, and maps samples to pages and tiers. Migration threads move pages with move_pages, at most 1024 pages per batch, and the time taken by each batch updates the cost C. Each transparent huge page is tracked and migrated as one 2 MiB unit.

Noah keeps state only for pages that have been sampled and a small number of never-sampled fast-tier pages. Each entry takes 24 bytes, or about 13 bytes in a kernel implementation. Each period Noah visits only three kinds of pages: pages with new samples since the previous period, pages that ranked high in the previous period but were not migrated, and a portion of the table entries chosen in rotation. The cost is that if a page has no new samples, a flip of its label is noticed at most one rescan period late, 1 s by default. The one exception is when the latency ordering of the two tiers has changed, in which case all entries are scanned.

The authors state that Noah only decides whether to migrate. It does not reduce the cost of a single migration and does not change the measure of a page's importance. Several techniques can be combined with Noah: Nimble's parallel migration; NOMAD's page shadowing, a technique that reduces migration cost; the memory-level-parallelism-aware hotness metrics of PACT and Alto; and Jenga's allocator, which places objects likely to turn hot together. To show that the benefit comes from the policy itself, the authors used none of these optimizations except calling move_pages from several threads.

### Overflow thrashing

The authors reran the GUPS experiment from Section 2, with a 24 GiB hot set, a 16 GiB fast tier, and one shift of the hot set at 100 s. Before the access pattern changes, the hot set exceeds the fast tier, and Noah leaves the fast tier as it is. In the first 100 s it migrated only 170,000 pages, against 1.8 million to 4.6 million for the baselines. The pages it migrated fall into two classes. One class is pages near the threshold, whose labels flipped back before the benefit of migrating them could cover the cost. The other class is pages away from the threshold. After they enter the fast tier, each page they push out is as hot as they are, so there is no net benefit.

After the access pattern changes, Noah reacts as fast as the most aggressive baseline. The new hot pages persist long enough, and Noah migrated 3.3 million pages within 20 s, the same as PACT and 2 to 5 times ARMS, NBT, and Colloid. Over the whole run it migrated 6.6 million pages, against 8.1 million to 15.9 million for the baselines. Of its 2.8 million promoted pages, only 126 were demoted back to the slow tier within 10 s. For PACT, NBT, and Colloid the share is 11.2% to 15.5%.

### Inversion thrashing

In the same inversion experiment, Colloid promoted 2.6 million pages and demoted 3.7 million pages in total by the end of the run. Within 5 s of the antagonist starting, Noah had already begun demoting pages; it demoted 3.4 million pages in one batch and barely migrated again from 62 s on. While the antagonist runs, the throughput of GUPS is 74.8 million updates per second under Noah, 64.7 million with no tiering, and 63.8 million under Colloid. Noah is 16% above no tiering and 17% above Colloid.

Noah stops because each batch of demoted pages shrinks ΔL a little, and the benefit of every page shrinks with it. The hottest pages cover the cost first and are demoted first, and GUPS reaches its final throughput in about 20 s. Once ΔL shrinks to near 0, no page has a benefit above θ × C, and the latencies of both tiers settle at around 200 ns.

With 13 antagonist threads, the real workloads show the same pattern: Noah is faster than no tiering and Colloid is slower. The access pattern of bc-kron (betweenness centrality on the kron graph in GAPBS) keeps changing, and the balance point moves with it. Noah migrates in batches throughout the run and moves more pages in total than Colloid, 14.4 million against 8.5 million. Most of its migrations are demotions, 10.7 million pages, which keep easing the load on the fast tier; it runs 6.7% faster than Colloid. On CacheLib its migrations are also more numerous than Colloid's, 8.4 million against 2.7 million, but all of them fall within about 85 s after the antagonist starts, and then it stops. Colloid keeps migrating until the end.

With a stronger antagonist, the balance point is farther from the initial placement, the available benefit of migration is larger, and Colloid no longer migrates back and forth: from 15 threads on, it almost stops promoting. Noah's lead on GUPS therefore shrinks to 3.0% to 6.6%, without disappearing. On bc-kron it stays at 4.4% to 32%, and on CacheLib at 8.4% to 20%.

Table 2 Performance change relative to no tiering while the antagonist threads run

| Workload | System | 13 threads | 15 threads | 18 threads | 21 threads | 24 threads |
| --- | --- | --- | --- | --- | --- | --- |
| GUPS | Noah | +15.8% | +17.8% | +34.2% | +53.7% | +77.1% |
|  | Colloid | -1.3% | +14.4% | +28.5% | +45.9% | +66.2% |
| bc-kron | Noah | +3.2% | +10.5% | +21.5% | +41.0% | +63.6% |
|  | Colloid | -3.3% | +5.8% | +10.1% | +14.1% | +24.4% |
| CacheLib | Noah | +4.5% | +7.0% | +15.5% | +21.3% | +31.7% |
|  | Colloid | -4.3% | -1.3% | +2.8% | +3.7% | +9.5% |

The weakest setting, 13 threads, is exactly where the inversion has just appeared, the benefit of migration is at its smallest, and back-and-forth migration happens most easily. Colloid is slower than no tiering on all three workloads, and Noah is faster on all three. The stronger the antagonist, the more both systems gain from demoting pages, and Colloid's deficit shrinks, though it never overtakes Noah.

### Fast tier size

graph_cache_leader_fbobj in CacheLib has the most dispersed access pattern of the four configurations: half of the accesses fall on 22% of the keys, while in the other three configurations half of the accesses fall on only 0.07% to 7.6% of the keys, so its hot set takes up a large share of the memory footprint. The authors varied the fast-to-slow tier ratio from 1:8 to 8:1.

Noah is the fastest at every ratio, 9% to 25% faster than no tiering. Its lead over ARMS, the best baseline, depends on how much thrashing there is to avoid. On this configuration, the baselines thrash badly when the fast tier is small. Noah leads by 9.4% at 1:4 and 10.0% at 1:8. As the fast tier grows, more of the hot set fits and thrashing eases, and from 1:2 to 8:1 the lead narrows to 1% to 3%, without disappearing.

When the fast tier is small, the loss the baselines suffer from thrashing exceeds the gain from tiering. From 1:8 to 1:2, NBT and Colloid are slower than no tiering. At 1:8 and 1:4 they are even slower than placing everything in the slow tier, and so is PACT at 1:8. This experiment has no bandwidth contention, and Colloid behaves the same way as the NBT it is built on.

The more migration is wasted, the slower the system runs. From 1:8 to 1:2, the order of the systems by the fraction of promoted pages demoted back within 10 s is the same as their order by how much slower they run. At 1:8 this fraction is 0.09% for Noah, 20% for ARMS, 51% for PACT, and 80% for NBT and Colloid. Noah's fraction is below 0.1% at every fast-to-slow tier ratio, and the pages it migrates stay between 1.5 million and 3 million. The baselines migrate more the smaller the fast tier: from 8:1 to 1:8, PACT rises from 2 million pages to 30 million and NBT from 3.2 million pages to 42 million, which at 1:8 is 10 to 14 times Noah's count.

Once the fast tier is large, ARMS has almost no promoted pages demoted back, yet it still migrates 1.9 to 3.0 times the pages Noah does and is only 1% to 3% slower than Noah. The authors judge from this that the benefit and the cost of these migrations are close.

### Real workloads

The fast tier is one fifth of each workload's memory footprint. There are ten workloads in total: betweenness centrality on three graphs in GAPBS (kron, twitter, and friendster, with memory footprints of 19.5, 13.1, and 16.9 GiB), four social-graph cache configurations of CacheLib (16.9 to 29.3 GiB), and three inference configurations of DLRM (19.4 GiB). Noah is the only system faster than no tiering on every workload, by 5% to 50%, and it is never more than 5% behind the fastest system on each workload. NBT is slower than no tiering on seven of the ten workloads, Colloid on six, and PACT and ARMS on two each.

- **CacheLib**. Where the baselines thrash hardest, Noah's gain is also largest. It is the fastest on all four configurations. With the fast tier at one fifth, it is 1.7% to 9.4% faster than ARMS, the best baseline, and 14% to 23% faster than no tiering. It migrated 1.4 million to 2.5 million pages. ARMS migrated 1.2 to 3.6 times as many, and PACT, NBT, and Colloid 4 to 19 times as many. At most 2.7% of its promoted pages were demoted back within 10 s, against 4.7% to 12% for ARMS, 34% to 41% for PACT, and 46% to 67% for NBT and Colloid.
- **GAPBS**. Where the baselines avoid thrashing, Noah is roughly on par with ARMS. On bc, the betweenness centrality computations on three graphs, ARMS migrates as few pages as Noah, 100,000 to 800,000 per round, and both have few demoted back within 10 s, 1% to 4%. ARMS is 2.6% to 4.5% faster, roughly equal to Noah's own overhead of 4.4% on bc-kron. ARMS also migrates in batches with 8 threads in the manner of Nimble; the ARMS authors believe this batching gains about 2% on graph workloads, and Noah could adopt it too. The other baselines all thrash: PACT, NBT, and Colloid migrate 5 to 33 times the pages Noah does, 39% to 74% of which are demoted back within 10 s, and they run 7% to 30% slower than Noah.
- **DLRM**. The three configurations differ in their hot set: in h10 the hot set is 10% of the rows and fits in the fast tier; in h40 it is 40% and exceeds the fast tier; in shift it is 10% and moves twice during the run. Under h10 there is almost no thrashing to avoid, and Noah, PACT, and ARMS are within 1% of one another, 6% to 7% faster than no tiering. NBT and Colloid still migrated 47 million to 48 million pages and are 78% to 103% slower than Noah. Under h40 and shift, Noah is 5% to 7% faster than no tiering and within 2% of PACT, and PACT and ARMS migrate 7 to 11 times its pages. ARMS is in fact 9% to 14% slower than no tiering and 17% to 19% slower than Noah, even though very few of its promoted pages are demoted back.

ARMS falls behind on DLRM for two reasons that compound each other. First, ARMS takes one sample every 10007 events, while PACT and Noah take one every 400. In h40 the lookups are spread over four times as many rows as in h10, so each hot page has fewer chances of being sampled. Noah, run with that sampling period, also loses to no tiering on h40. Second, ARMS tracks hotness at 2 MiB granularity, while the hot data blocks are scattered, so every region mixes hot rows and cold rows. In the shift configuration, Noah loses nothing with ARMS's sampling period, and ARMS, even with Noah's estimator, is still slower than no tiering.

![Three results: pages migrated by each system in the first 100 s of the overflow test, before the access pattern changes; the share of promoted pages demoted again within 10 s at a fast:slow ratio of 1:8; and, at a fast:slow ratio of 1:4, the number of real workloads on which each system runs slower than no tiering, out of ten (Figure 3; source: Sections 5.3, 5.5, and 5.6 of the paper)](https://locsic.com/media/articles/cxl-tiered-memory-noah/en-fig3-results.png?locsic_rev=4bcbbfdafa4e74f5)

Three results: pages migrated by each system in the first 100 s of the overflow test, before the access pattern changes; the share of promoted pages demoted again within 10 s at a fast:slow ratio of 1:8; and, at a fast:slow ratio of 1:4, the number of real workloads on which each system runs slower than no tiering, out of ten (Figure 3; source: Sections 5.3, 5.5, and 5.6 of the paper)

### Ablation and overhead

Table 3 shows the result of replacing one part of Noah at a time.

Table 3 Ablation: the fast tier is one fifth, performance is the slowdown relative to Noah, migrated pages are in millions, and the two GUPS page columns cover the time before the access pattern change and the 20 s after it

| Variant | GUPS performance | GUPS before change | GUPS after change | CacheLib performance | CacheLib pages | bc-kron performance | bc-kron pages |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Noah | baseline | 0.17 | 3.3 | baseline | 2.5 | baseline | 3.1 |
| Raw counts | +6.4% | 12.2 | 3.8 | +14.9% | 36.1 | +16.7% | 42.8 |
| Single-level model | +4.6% | 0.02 | 0 | +18.3% | 0.39 | +28.7% | 0.32 |
| ARMS's EWMA | +2.2% | 9.2 | 2.5 | +12.0% | 34.7 | +13.1% | 38.5 |
| Cost-blind | +0.9% | 8.6 | 4.0 | +9.0% | 53.1 | +2.0% | 15.2 |
| θ fixed at 1 | +0.8% | 0.15 | 1.2 | +4.2% | 1.8 | -0.3% | 2.7 |
| Sampling period 10007 | +2.5% | 0.07 | 0.01 | +9.2% | 0.79 | +1.5% | 1.1 |

Raw counts are the decayed sample counts in the 3 s window used directly, without the weighted calibration across pages and without the z·σ hysteresis. These decayed counts are equivalent to an EWMA with a time constant of 1.5 s. ARMS's EWMA is its history-mode score, a weighted sum of a short-term and a long-term EWMA with time constants of 0.42 s and 4.75 s, without its own phase-change detector. The cost-blind variant keeps the hierarchical estimate and migrates a page as soon as it crosses the threshold.

Both parts are indispensable, and they fail in opposite directions. With denoising across pages replaced by raw counts or ARMS's EWMA, sample fluctuation makes pages near the threshold look as if their benefit already exceeded the cost. Before the GUPS access pattern changes, these variants migrate 71 and 54 times the pages Noah does, and on CacheLib and bc-kron 12 to 15 times, while running 12% to 17% slower. The single-level model fails in the other direction: hot pages are pulled toward the mean, and few pages are hot enough to cover the cost. It does not react at all to the GUPS access pattern change, migrates only one sixth to one tenth of Noah's pages on CacheLib and bc-kron, and runs 18% to 29% slower.

Keeping denoising while ignoring the cost (a page migrates as soon as it crosses the threshold) leads to 50 times Noah's page count before the GUPS access pattern changes, and to 21 times and 4.9 times on CacheLib and bc-kron respectively, with a maximum slowdown of 9.0%. With θ fixed at 1, GUPS migrates only 1.2 million pages in the 20 s after the access pattern changes, against 3.3 million for Noah, and CacheLib is 4.2% slower. With the sampling period R raised to 10007, Noah migrates less: it has only one twenty-fifth of the samples of the default setting and migrates only one third of the pages, barely reacts to the GUPS access pattern change, and runs 1.5% to 9.2% slower.

The overhead is measured separately in a dry-run mode: Noah makes every decision as usual but migrates no pages, and all memory sits in the fast tier. It makes GUPS and bc-kron 3.3% and 4.4% slower than all fast. CacheLib is at -0.7%, that is, not slower. This cost is already included in all the results above. Its peak memory footprint is 0.30 to 0.50 GiB, 0.8% to 1.7% of the memory footprints of the workloads, mostly the user-level hash table. In a kernel implementation, the 4.8 million to 6.2 million pages it tracks would take 13 bytes each, 59 to 77 MiB in total.

## 7 The scope of the conclusions

- **CXL is simulated**. The paper does not discuss real hardware. Here is some background, which is this article's own judgment: on real hardware, one CXL link is shared by several devices and several tenants, and there is also queuing on the device side. None of this is present in the emulated environment. Noah's rule uses only two measured quantities, and on that basis the authors believe it will also work on CXL devices, but that point has not been measured.
- **The baselines are not fully comparable**. ARMS was rewritten by the authors from the paper; the original is a library. PACT has one parameter changed.
- **The advantage depends on sampling density**. At a sampling period of 10007 Noah is too conservative and loses to no tiering on h40 of DLRM. The overhead of taking one sample every 400 events is already counted in its total overhead, but the experiments use only 8 threads, and the paper has no data on how large the sampling overhead would be on servers with more cores.
- **The advantage is small when the fast tier is ample**. On one CacheLib configuration, with the ratio of fast tier to slow tier ranging from 1:2 to 8:1, it is only 1% to 3% faster than ARMS. On bc in GAPBS it is 2.6% to 4.5% slower than ARMS, about equal to its own overhead.
- **Under overflow it chooses not to migrate**. When the pages inside and outside the fast tier are equally hot, migrating them back and forth brings no benefit, and that judgment holds. Leaving the fast tier largely as it is also means that the pages left in the fast tier are the ones that landed in the fast tier when they were allocated. The paper does not discuss whether this is a problem; this article only points out that it is a consequence.
- **The thrashing factor is global**. If several processes are managed by one Noah instance, a process that is thrashing raises θ, and another process that has just gone through an access pattern change then has to wait for more evidence before its pages migrate. This is this article's own judgment. The paper does not say how multiple processes would be deployed, and it tested only a single workload together with one set of antagonist threads.
- **Range of workloads**. The ten real workloads come from three applications. Large-model inference and KV cache workloads are not covered, and the vector search mentioned in the motivation is not directly tested. The paper only states that each transparent huge page is tracked and migrated as one 2 MiB unit. It does not go into how the rule behaves when a huge page mixes hot and cold data.

## 8 Judgment

For teams planning to expand capacity with CXL memory, the most useful numbers in this paper come from NBT's results: under the authors' setup, the tiering mode of the Linux mainline kernel is slower than no tiering on seven of ten workloads, and with a small fast tier, on one CacheLib configuration, it is even slower than placing everything in the slow tier. This does not mean mainline tiering is unusable. The authors measured one specific ratio, a fast tier of one fifth, and one version, Linux 6.3.

Judging from these numbers, before turning on tiering, the first thing to check is whether the policy will thrash on this workload. When the hot set fits in the fast tier, a policy that does not thrash pays off: on h10 of DLRM, Noah, PACT, and ARMS are 6% to 7% faster than no tiering, while NBT and Colloid, which do thrash, still migrate 47 million to 48 million pages. When the hot set does not fit, or moves mid-run, a policy that does not thrash still gains: Noah is 5% to 7% faster than no tiering on h40 and shift of DLRM and 14% to 23% faster on CacheLib, where the baselines thrash hardest. On CacheLib, 34% to 67% of the pages the thrashing baselines promote are demoted back within 10 s. Whether the hot set fits is the condition the paper uses to tell its configurations apart, not a test of whether tiering pays. The metric the paper uses to measure whether migration is wasted is also easy to implement: count from the kernel tracepoint the fraction of promoted pages demoted back within 10 s. When this fraction is high, these migrations bring no benefit.

The methodological conclusion can be pushed further, but the paper has not verified that. Other tiered systems usually have their own admission rules for when to move data, for example an inference engine swapping KV cache between device memory and host memory. Whether such a system can follow the same rule depends first on whether it meets the same premise: both tiers of data can be accessed directly. Swapping between memory and SSD does not meet it. There a page has to be moved sooner or later, and the method can at most help decide when. Whether the rule applies to them needs separate experiments.

Three things to track next:

- **Reproduction on real hardware**. The paper's experiments use simulated CXL memory, and how the results hold up on real CXL devices depends on whether anyone reproduces them. The paper does not mention whether the code is public, which affects how hard reproduction will be.
- **The mainline kernel**. One thing to watch is whether the Linux mainline tiering policy will adopt approaches that make migration conditional on its cost.
- **A comparison with Jenga**. Jenga and Noah target the same goal of eliminating thrashing. The paper does not compare the two, and this article's author has not found a public comparison either.

## How the key numbers in this article were counted, and where they come from

All numbers in this article come from the paper, in the sections listed below.

- **DLRM's results under NBT** (1.6 times, 1.7 times, 48.8 million pages, 52%, 61.2%): Section 2.1 of the paper, Figure 2. Running time is compared with all slow and with no tiering respectively. The fast tier is one fifth of the memory footprint.
- **Pages migrated by each system in the GUPS overflow experiment** (4.6 million, about 2 million, 170,000, 3.3 million): Section 2.2 Figure 3 and Section 5.3 Figure 8 of the paper. The 170,000 is the cumulative count in the 100 s before the access pattern changes. The paper does not list exact values for each baseline, only the range of 1.8 million to 4.6 million.
- **Colloid's results in the inversion experiment** (1.8 times, 20,000 to 30,000 pages per second, about 12,000 pages per second, about 1% slower): Section 2.3 of the paper, Figure 4. The latency is the latency under load that Colloid itself derives from the queue occupancy and request rate of the two tiers.
- **Errors of EWMA and the hierarchical Gamma-Poisson model** (twice, 91%, 74%, 16%, and so on): Section 2.4 Figure 5 and Section 5.2 Figure 7 of the paper. The error is the mean absolute error over all pages over the whole run, divided by the mean true access rate. Recovery time is the time after the change until the error returns to within 5% of its level in the 10 s before the change.
- **Number of the ten workloads on which each system is slower than no tiering** (seven for NBT, six for Colloid, two each for PACT and ARMS): Section 5.6 of the paper, Figure 11. The fast tier is one fifth. Performance is GUPS throughput and the running time of the other workloads over the measured interval.
- **Fraction of promoted pages moved back** (0.09%, 20%, 51%, 80%, and so on): the definition in Section 5.1 and Figure 10 in Section 5.5 of the paper. The numerator is the pages demoted back to the slow tier within 10 s after being promoted to the fast tier, and the denominator is the promoted pages.
- **Overhead measured by the authors themselves** (3.3%, 4.4%, -0.7%): Section 5.7 of the paper, dry-run mode, compared with all fast.
- **91 μs**: this article's own calculation, 1000 accesses per second multiplied by 91 ns. The 91 ns is the latency difference between the tiers on the testbed; see Table 1 of the paper.

Paper: Chih-Hsuan Chen, Tei-Wei Kuo, Yuan-Hao Chang. Noah: Rethinking Thrashing in CXL Tiered Memory. arXiv:2612.16915, submitted December 10, 2026. This article is based on the HTML full text on arXiv (v1), and the information is current as of December 14, 2026.

## Closing

The paper's argument holds together from end to end. Both kinds of thrashing have clear trigger conditions. Each of the two causes is quantified: EWMA cannot have both low error and fast recovery, and in the DLRM experiment with the hot set exceeding the fast tier, more than half of the pages NBT promotes are demoted back within 2 s. Denoising and the cost check are both indispensable, and they fail in opposite directions. Its evidence comes only from an emulated environment on one two-socket server. The conclusion this evidence supports is that back-and-forth migration in tiered memory can be avoided, and that its cost can exceed the gain from tiering. The conclusion it cannot yet support is that the rule works equally well on real CXL devices.

There is one more conclusion on method that this article believes can be generalized. The paper verified it only in one emulated environment. **In a tiered system where both tiers of data can be accessed directly, migration is optional, and it should wait until the benefit already realized exceeds the measured cost**. The paper turns this into a product of three factors, and the migration condition loosens or tightens automatically with how stable the label flips are. When the same structure appears in other tiers, the first thing to confirm is whether migration there has accounted for its cost.
