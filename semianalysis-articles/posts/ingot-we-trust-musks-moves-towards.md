---
title: "Ingot We Trust: Musk’s Moves Towards U.S. Solar Supremacy"
subtitle: "ChipBook, Tesla's Fort Bend and SpaceX's Bastrop solar fabs, why the tools arrived years early, the HJT and TOPCon split, and what 2,102 crystal pullers mean in gigawatts and land"
date: 2026-12-17
source: https://newsletter.semianalysis.com/p/ingot-we-trust-musks-moves-towards
crawled: 2026-12-22
authors: ["Chaim Eisenberg", "Robert Boswall", "Wega Chu", "Simi Sherman", "Dylan Patel"]
tags: []
audience: only_paid
paywalled: true
---

# Ingot We Trust: Musk’s Moves Towards U.S. Solar Supremacy

**ChipBook, Tesla's Fort Bend and SpaceX's Bastrop solar fabs, why the tools arrived years early, the HJT and TOPCon split, and what 2,102 crystal pullers mean in gigawatts and land**

> ⚠️ 付费订阅文章：以下正文为公开可见的预览部分，在付费墙处截断，并非全文。/ Paid post: only the publicly visible preview portion is archived; the body is truncated at the paywall.

# **The Anomaly in the Data**

Factories and construction projects start as a paper trail before they ever break ground. For a solar factory there are of course permitting requests, but more than that tools have to be ordered, assembled, and shipped a year or more before the first wafer is made. When they are imported everyone one of those crates crosses a customs border with a declared code, weight and value.

The idea that such data can be tracked and tactically used is the premise behind [ChipBook](https://semianalysis.com/chipbook/), our proprietary OSINT engine for turning monthly customs, filings and supply-chain data into leading indicators. That is how this story started, with a line in a trade table that went from near zero to more than 500 units in a single month.

The [SemiAnalysis ChipBook](https://semianalysis.com/chipbook/) tracks thousands of open-source datapoints monthly across the AI supply chain in order to discover interesting anomalies that appear in the raw data before companies start reporting. This data includes, for example, China’s monthly exports of semiconductor and solar equipment by product, destination, and month. Most months, the crystal puller line for the US is empty. From January 2025 through June 2026, China exported 15 monocrystalline silicon pullers to the US, worth $2.1M in total. Then, out of the blue, in four months they shipped… 2,102.

***We flagged this anomaly to our [Energy Model](https://semianalysis.com/energy-model/) and [ChipBook](https://semianalysis.com/chipbook/) institutional clients in October.***

[Sign Up to ChipBook Here](https://semianalysis.com/chipbook/)

![](https://substack-post-media.s3.amazonaws.com/public/images/55da535b-597d-40d2-ab9d-521dda9fe22c_1600x899.png)
*China exports to the US of ingot and wafer equipment, Jan–Oct 2026. Source: SemiAnalysis ChipBook*

The month-by-month run was 540 pullers in July ($143M), 410 in August ($113M), 780 in September ($246M), and 372 in October ($121M). That is $624M of pullers. The US took 94% of China’s worldwide puller exports by units and 97% by value over that time period.

![](https://substack-post-media.s3.amazonaws.com/public/images/aa138889-2b1f-477f-b022-66af1ec77d1e_2048x1152.png)
*China crystal puller exports to the US by month. Source: SemiAnalysis ChipBook*

[Subscribe now](https://newsletter.semianalysis.com/subscribe?)

Rushed orders like this often point to stockpiling ahead of an expected trade restriction, much like China’s purchases of ASML lithography equipment in 2023–2024. Instincts would treat this type of movement with similar suspicion, but in this case the pullers did not travel alone. The same data shows:

> - **Wire saws:** 507 units worth $157M from July to October (plus 22 units worth $6.4M landed in June, before any pullers). 2026 YTD exports to the US total $164M (88% of China’s worldwide saw exports by value), against $6.8M for all of 2025.
> - **Squaring grinders:** 86 units worth $68M in October alone at about $795k each.
> - **Other wafer tools:** 19 units, $16M, mostly in October.
> - **Polishing tools:** zero (why this is interesting, below).

Read in process order, this is a factory arriving piece by piece. Pullers grow the ingot, grinders square it into a brick, wire saws slice the brick into wafers. A complete ingot-to-wafer line is the only thing that needs all three, and the arrival sequence is what you would expect from an entity looking to ramp a vertically integrated line of solar production capacity.

![](https://substack-post-media.s3.amazonaws.com/public/images/2586aa03-79d9-4e25-b8f9-532f3df26617_728x410.gif)

On the US side, import records show about $211M of these tools entering through August 2026 with near perfect value alignment in a one month lag (which is expected when factoring in shipment timings) landing in Texas and California, the two key entry points to ‘Musk Industries’ on the Gulf and West coasts.

## Solar, Not Semiconductor

Funnily enough, the primary reason we track this particular type of equipment is since it is the same one (from a classification perspective) used to grow semiconductor grade silicon boules. And we track it as a leading indicator for semiconductor wafer production. The same machine type grows ingots for 300mm semiconductor wafers and for solar wafers, so the first question was how do we properly classify this. Four datapoints point towards solar:

> - **Price.** The average puller value rose from about $265k in July to $326k in October, an average near $297k, which points towards Chinese solar Czochralski (CZ) puller pricing. 300mm semiconductor pullers sell for several times as much (low to mid single digit $M).
> - **Weight.** Declared weight per unit rose from about 16t in July and August to 20–21t in September and October (alongside the price). This supports complete machines rather than subassemblies or individual components.
> - **Volume.** A large 300mm wafer plant runs roughly hundreds of pullers, not thousands. The only scaled US 300mm project is GlobalWafers in Sherman, and it is already built. There are no new major wafer efforts in the US. Nothing in the US semiconductor supply chain can or needs to absorb 2,102 ingot pullers.
> - **No polishers.** Prime semiconductor wafers need CMP tools. Solar wafers do not. Not one CMP tool shipped with this batch, another reason why we believe that these tools are for solar.

This is the kind of analysis [ChipBook](https://semianalysis.com/chipbook/) is built for. Because it tracks units, weight and value for multiple items, we can focus our analysis to see what a machine is from the numbers alone.

[Sign Up to ChipBook Here](https://semianalysis.com/chipbook/)

## Who Is Buying

Most customs data goes by geography and does not carry end-customer consignees, so the buyer is an inference. Four threads point at Musk Industries:

> - **The lawsuit.** [Linton Crystal Technologies sued Zhejiang Jingsheng](https://electrek.co/2026/09/30/tesla-solar-factory-patent-war-chinese-suppliers-linton-jingsheng/), China’s largest puller maker, for patent infringement in the Eastern District of Texas. The complaint says the two competed for a major US solar project, which Jingsheng won, and cites market reports of [a Jingsheng contract for a 10 GW/yr Texas line](https://now.solar/2026/10/17/patent-lawsuit-points-to-10-gw-ingot-and-wafer-equipment-import-for-teslas-10-billion-texas-solar-factory-pv-magazine-usa/) with 2026 deliveries.
> - **The order.** [SMM reported](https://news.smm.cn/news/103862198) that Jingsheng won Tesla’s 10 GW/yr Texas wafer-line order for 210 mm pullers, crucibles and slicing tools, worth about RMB 3B with delivery due in Q3, and that Gaoce won slicing tools for H2 2026.
> - **The gap.** July–October puller exports alone ($624M) exceed the roughly $420M reported order, which also included crucibles and slicing. So either there is more than one tranche, or more than one production line.
> - **The second Musk buyer.** SpaceX is hiring in Bastrop for a [development lead](https://spacecrew.com/space-jobs/mvc25dsc-spacex-starlink-development-lead-solar-ingot-and-wafer) to run trials on ingot pullers, crop-and-square tools and multi-wire saws, and for a technician to [commission silicon ingot pulling equipment](https://job-boards.greenhouse.io/spacex/jobs/8637606002).

Our wording for the consignee question is “Musk-linked, primarily Tesla.” Tesla is the only party with a filed ingot-and-wafer project large enough to absorb the volume, and SpaceX cannot be ruled out for a slice at this point in time. A Tesla posting in Needville, covered below, now asks for Czochralski ingot growth experience.

## **What the Tools Are For: 100 GW. Twice.**

The shipments are the clearest public trace from an equipment standpoint of a build-out Musk has framed as two programs. At the WEF in Davos he said “the SpaceX and Tesla teams, both separately,” are building to 100 GW a year of US solar manufacturing. Tesla’s own calls track the progression:

> - **Q4 2025:** Musk set the goal of “100 GW a year of solar cell production.” The CFO said capex guidance “does not include potential investments in solar cell manufacturing.”
> - **Q1 2026:** Tesla had started placing orders “for solar manufacturing equipment.”
> - **Q2 2026:** scope runs “from silicon refinement to producing the solar cell.”
> - **Q3 2026:** 2026 capex was cut to about $20B, but solar capacity was named as a driver of capex growth over the next few years. The Q3 10-Q says Tesla is “expanding our scope of manufacturing to include semiconductor and solar fabrication”.

No earnings call names a site, a GW figure per plant, or a delivery date. At the Dec 3 shareholder meeting, Tesla [reiterated](https://x.com/Tesla/status/2128602962062905759) an initial US goal of 100 GW a year, and Musk showed Project ‘Crystal Sun’ with about 15 million square feet of buildings at that scale, but gave no date for the target and no phase-one capacity. A search through Tesla’s job ads, however, does give one. A [Quality Engineer, Solar Manufacturing](https://www.tesla.com/careers/search/job/quality-engineer-solar-manufacturing--292653) posting in Needville, in Fort Bend County, says the hire “will help deploy 100GW of solar manufacturing from raw materials on American soil before the end of 2028,” a quarter ahead of the Q1 2029 start in Tesla’s filings. The same posting covers “ingot, wafer, and cell processes” and says “Knowledge and experience with crystalline silicon solar cell manufacturing including ingot growth (Czochralski), wafer slicing, and cell processing is strongly preferred.” CZ crystal growth is what the 2,102 pullers do, so Tesla is hiring in Fort Bend County to run exactly the kind of tools China shipped. [The Q3 deck](https://www.sec.gov/Archives/edgar/data/1318605/000162828026066738/exhibit9914.htm) has no solar row in its capacity tables and says only that the build-out is “underway”. The tools say more than the calls do, so we followed them.

![](https://substack-post-media.s3.amazonaws.com/public/images/1a8473a5-8a7e-4e5c-9497-d4a08626c2df_584x863.png)
*Source: Tesla job posting, Quality Engineer, Solar Manufacturing (Needville, TX), tesla.com/careers*

# **Following the Tools to Texas**

Public filings place Musk’s solar build at four Texas sites: Tesla’s ingot-to-module plant in Fort Bend County, Tesla’s polysilicon plant in Nueces County, Tesla’s leased space in Brookshire, and SpaceX’s campus in Bastrop County.

Only two show construction: SpaceX has a cell plant under roof in Bastrop, and Tesla has begun extensive earthworks at Fort Bend at classic Musk speed. Nueces is still an application, though its fields now show vehicle tracks, and Brookshire is existing leased space that Tesla is fitting out as a Megapack factory, with no public sign of solar, though the site appears on the [federal Foreign-Trade Zone case list](https://www.trade.gov/staff-cases-2026) with a minor boundary modification (Zone 84, Houston) dated Jul 16 2026. That would let imported tools wait there duty-deferred, but nothing public shows they are.

[Subscribe now](https://newsletter.semianalysis.com/subscribe?)

![](https://substack-post-media.s3.amazonaws.com/public/images/154274b3-aa7d-40ce-ade7-c232cc77bc99_2044x2023.png)
*Two solar supply chains, the four Texas sites and the construction timeline. County shading shows the county, not the site footprint. Source: SemiAnalysis, from job postings, Texas filings and company statements*

## **Tesla: Project Crystal Sun, Fort Bend County**

[Tesla’s state application (J0050)](https://assets.comptroller.texas.gov/open-data/jeti/J0050/J0050-tesla-lamar-app.pdf), signed Jul 22 2026, describes a $10.1B ingot-to-cell campus: $1.52B of buildings and site improvements and $8.60B of equipment over 2026–2028, construction from 2026, commercial operations in 2029, and 9,712 permanent jobs by 2033. The equipment list names “Ingot Manufacturing Equipment” and “Wafer Manufacturing Equipment” alongside coating, metallization, cell test and utilities. [Supplement 2](https://assets.comptroller.texas.gov/open-data/jeti/J0050/J0050-tesla-lamar-appsupp2.pdf) describes the product as “photovoltaic solar cells and assembled solar modules.” The application also says another viable site, outside Texas, is competing for the project, with details in a confidential supplement.

The spending plan is front-loaded: $2.33B in 2026 ($1.98B equipment, $350M buildings), $3.29B in 2027 and $4.49B in 2028. The $860M of Chinese tools shipped through October is about 43% of the 2026 equipment budget.

![Title: 844410d81100e113458ec15a49287cc2c8446445.jpg - Description: 844410d81100e113458ec15a49287cc2c8446445.jpg](https://substack-post-media.s3.amazonaws.com/public/images/a2387649-1006-42c9-aa0c-dc895914ef08_864x661.png)
*Reinvestment Zone No. 34 boundary from the Kroll map in Tesla’s state application, overlaid on satellite imagery. Tesla’s consultant said this is not the final site plan. Source: Texas Comptroller , SemiAnalysis*

**What has been approved.** [The Comptroller recommended approval](https://assets.comptroller.texas.gov/open-data/jeti/J0050/J0050-tesla-lamar-rec.pdf) in late August. Lamar CISD approved its 50% operations-tax limitation for 2029–2038 on a 7–0 vote on Sep 15, sending it on to the Governor’s office. On Oct 22, the same day our satellite imagery below shows no earth movement at the Tesla site, Fort Bend County approved the package 4–0, with the interim county judge abstaining: a Chapter 312 abatement, a Chapter 381 agreement, a drainage district abatement, a true-up PILOT, and a [non-objection agreement](https://agendalink.fortbendcountytx.gov/docs/2026/CCTDD/20261022_4147/69391_DD6_-_FTZ_Agreement.pdf) to extending Foreign-Trade Zone No. 149 (Port Freeport) over the 1,731.84-acre tract. No matching case is on the federal FTZ staff case list yet. Back in August, commissioners removed two planned thoroughfares that crossed the tract, a change the County Engineer said “would facilitate the development of a significant industrial project”.

[The county contract](https://agendalink.fortbendcountytx.gov/docs/2026/CCTR/20261022_4148/69131_25A_-_Fort_Bend_County_-_Chapter_312_Tax_Abatement_Agreement__-_Project_Crystal_Sun%28v8%29.pdf) sets the deadlines on the project: construction must start by Jun 30 2027, commercial cell production by Dec 31 2030, and $10B must be invested by the later of end-2031 or two years after commercial operations begin. It also excuses delays if ERCOT does not approve the grid connection in time, the only hard power signal in any filing. [Headcount commitments](https://www.statesman.com/business/article/tesla-solar-project-texas-22490074.php) step from 2,500 to 9,712 over the first four operating years at a minimum average of $55 an hour. Tesla’s own filing however gives a separate schedule: 1,942 permanent jobs in 2029, adding roughly the same each year to 9,712 by 2033, with construction employment peaking at 1,147. These are two separate views, the county’s contractual commitments and Tesla’s own projection, and both reach 9,712. The Comptroller’s analysis puts the school tax benefit at $115.2M with an $11.5M performance bond, and requires the agreement to be signed within a year of its letter. The school-side bond behind the tax limit requires only 75 jobs.

**What has been permitted.** Two permits exist; neither is a building permit.

> 1. [TCEQ construction stormwater authorization TXR1511ZU](https://www2.tceq.texas.gov/wq_dpa/index.cfm?fuseaction=home.permit_summary&lgl_ident_txt=TXR1511ZU&lgl_id=33399667&pita_id=33399670&phys_id=33399669&princ_id=657464652005046&affil_role=2&reg_ent_id=850577772026292&permit_type_code=SWC&return_to=permit_list), “TESLA - AUSTIN POINT,” active from Oct 19 2026, three days before the county vote. The operator is Ranger Excavating of Austin, with 1,540 acres to be disturbed from Oct 23 2026 to Oct 26 2028.
> 2. [Fort Bend Fire Marshal Site Civil Permit #2026-3162](https://www.fbcfmopermits.com/public/permits/details/6afde52a1f2566e87f5edd89) for “Tesla Solar Factory,” Tesla, Inc. as applicant, submitted and approved Nov 18 2026. The county requires site and civil approval before vertical permits can be filed, so building permits are next.

On Nov 23 the county asked for [four full-time fire inspectors](https://agendalink.fortbendcountytx.gov/docs/2026/CCTR/20261123_4156/69758_Fire_Marshal_-_New_Positions__-_Crystal_Sun.pdf) “for the duration of the Crystal Sun Project construction”. Still missing are a TCEQ air or wastewater permit, a groundwater permit from the Fort Bend Subsidence District, a state building registration, and a deed to Tesla on the appraisal roll.

**What is happening on the ground.** [An Aug 8 drone flyover](https://x.com/SERobinsonJr/status/2086802488242454544) posted on X shows an untouched site. Sentinel-2 imagery shows pasture on Oct 22, the day of the county vote, then large cleared pads, a second clearing to the northeast and a network of haul roads by Nov 6. By Nov 26 the work had spread: the central pad pushed west and south, a new block opened in the southwest by Big Creek, and large uniform strips appeared across the central and southwest pads. We estimate roughly 250–450 acres of newly bare ground by Nov 26, about 15–25% of the plant tract. The Dec 11 frame shows the pace has not slowed. The west, central and southwest clearings have merged into one continuous worked footprint, a new pad has opened between the central block and the northeast clearing, the northeast pad along Whaley-Long Point Road is bare end to end and has pushed south, and the bright strips now cover most of the central and southwest pads. Bare ground on Dec 11 is well beyond our Nov 26 estimate: in seven weeks the site went from pasture to campus-scale earthworks. [A Nov 8 flyover](https://x.com/SERobinsonJr/status/2119802588841316632) shows clearing, equipment staging and leveling. Musk replied “Project Crystal Sun” to the footage. At the 6:15 mark, a large pad is being built in strips with what looks like lime or cement stabilization, which reads as engineered subgrade rather than simple clearing; the bright strips in the Nov 26 and Dec 11 frames fit that reading, though 10 m imagery cannot show foundations.

![](https://substack-post-media.s3.amazonaws.com/public/images/31227648-8b99-42fe-ac5c-e05e6cb52189_820x767.gif)
*Project Crystal Sun construction progress, Oct 22, Nov 6, Nov 26 and Dec 11 2026. Source: SemiAnalysis, Copernicus Sentinel-2*

**Power and water.** Neither is disclosed. A Kroll representative told commissioners on Oct 8 that Tesla has not completed the design and [cannot yet give more precise water-use estimates](https://coveringkaty.com/news/fort-bend/tesla%E2%80%99s-10-billion-fort-bend-project-gets-first-public-revie/), though Tesla plans to reuse nearly all of its process water, and [a Tesla engineer told the Lamar CISD hearing](https://www.houstonpublicmedia.org/articles/news/fort-bend/2026/09/16/561908/fort-bend-county-tesla-factory-lamar-cisd-lcisd-school-board-results-tax-break/), “We’ll be implementing a significant wastewater facility to minimize water to the facility”. The closest US analogue is Qcells Cartersville, [3.3 GW of ingot, wafer and cell capacity](https://www.renewableenergyworld.com/energy-business/the-first-vertically-integrated-solar-facility-in-the-u-s-is-now-in-operation/) built for [$2.5B, 90 MW of power and 3.5 million gallons of water](https://grist.org/energy/how-this-georgia-factory-is-surviving-americas-solar-policy-whiplash/).

Scaling Qcells by capex puts Fort Bend near 13 GW, which implies roughly 225–365 MW of load and 5–14 million gallons a day before reuse. At our 28 GW base case for the pullers, the same ratios give roughly 480–760 MW and 10–30 million gallons a day. For scale, all of Fort Bend County used [212.1 million gallons a day in 2025](https://fbsubsidence.org/wp-content/uploads/2026/05/2025_FBSD_AGR_Final_FullReport.pdf), 88.5 million of it groundwater. Groundwater wells need a Subsidence District permit and a public hearing, and Tesla was not among [the 34 applicants on the Nov 5 notice](https://fbsubsidence.org/wp-content/uploads/2026/10/Hearing-Notice-2026-11-05.pdf).

Those ranges use Qcells’ ratios of about 27 MW and 1.1 million gallons a day per GW, assuming its water figure is daily, and a bottom-up check from [IRENA’s energy assumptions](https://www.irena.org/-/media/Files/IRENA/Agency/Publication/2026/Feb/IRENA_TEC_Solar_PV_Supply_Cost_Tool_2026.pdf) of 0.9 kWh per wafer for ingot and wafer and 0.056 kWh/W for cells, about 17 MW per GW. Whichever case holds, ‘Crystal Sun’ is a several-hundred-megawatt load on an already stressed ERCOT grid, which is why the county contract carves out ERCOT delays.

## Tesla Upstream: Nueces County Polysilicon

On Nov 18, the day of the Fort Bend site permit, [Tesla filed application J0054](https://assets.comptroller.texas.gov/open-data/jeti/J0054/J0054-tesla-tuloso-midway-app.pdf) for a $3.108B polysilicon plant on about 837 acres along SH 44 near Robstown: Siemens-process trichlorosilane, distillation and CVD reactors making polysilicon “for use in single-crystal silicon ingots and N-type, high-efficiency solar cells”. Spending runs 2027–2030, with operations in 2030 and 515 jobs by 2032. Tesla does not yet own the parcels on the appraisal roll and has applied for no permits. There is no ingot, wafer or sawing equipment in this filing; that sits in Fort Bend. Capacity is undisclosed; [PV Tech](https://www.pv-tech.org/tesla-3-1-billion-polysilicon-facility-texas-2030/) infers about 40,000t from capex and Saur Energy cites 30,000–40,000t.

![Title: c95ba2ef8c876d21fd34416452d90d5197a1bcf0.jpg - Description: c95ba2ef8c876d21fd34416452d90d5197a1bcf0.jpg](https://substack-post-media.s3.amazonaws.com/public/images/91ebfbd4-5b48-480d-8b92-87aed85dc7ee_720x567.png)
*The 12 parcels along State Highway 44 in Tesla’s Nueces County application. Source: Texas Comptroller*

[The application is the only thing posted](https://comptroller.texas.gov/economy/development/prop-tax/jeti/application-details.php?id=J0054): no Comptroller recommendation, no board vote and no county abatement yet. [Tuloso-Midway ISD’s superintendent](https://www.kxxv.com/tesla-seeks-tax-break-for-3-1-billion-plant-in-nueces-county) said the district has been under NDA with Tesla for about six months. The site also faces local friction over power and water. Polysilicon is the most power-hungry step in the chain: at [46–55 kWh per kg](https://www.opis.com/resources/energy-market-news-from-opis/china-tightens-energy-standards-for-polysilicon-wafers/), 30,000–40,000t is roughly 160–250 MW of average load. Hut 8’s Beacon Point campus on the same farm road holds a 1,000 MW grid interconnection. The filing gives no water volume or source, and Nueces County Drainage District No. 2, which covers the site, [sent Tesla a cease-and-desist](https://www.tpr.org/environment/2026-06-03/a-drainage-ditch-and-teslas-lithium-refinery-reveal-texas-permissive-permitting-for-industrial-wastewaters) in April over wastewater from its nearby lithium refinery. [Chinese trade press reported](https://finance.sina.com.cn/roll/2026-07-03/doc-inifpuss2401949.shtml) that Musk awarded a 400,000t polysilicon contract to Shanghai Morimatsu, but none of the parties confirmed it, and it is about ten times what $3.1B buys.

[Subscribe now](https://newsletter.semianalysis.com/subscribe?)

The Nueces fields have not been cleared but they are no longer untouched. Between Nov 6 and Nov 28, satellite imagery shows subtle yet new vehicle tracks fanning south from State Highway 44 near FM 24 across the eastern parcels. That pattern fits survey or geotechnical work, such as soil borings, rather than construction. But based on the progress at Fort Bend, we expect this to move quickly as well.

![](https://substack-post-media.s3.amazonaws.com/public/images/46f58237-411d-4296-8a5b-23ee02d082e3_1100x992.gif)
*Tesla’s Nueces County parcels along State Highway 44, Nov 6 vs Nov 28 2026. Source: SemiAnalysis, Copernicus Sentinel-2*

## SpaceX: The Bastrop Solar Campus

SpaceX’s program sits on its Starlink campus on FM 1209 in Bastrop County. [Permits show a 10 GW/yr cell plant](https://www.bloomberg.com/news/articles/2026-05-21/spacex-aims-to-build-10-gigawatt-solar-factory-near-austin) built on two floors of 5 GW each, and [a state air registration](https://records.tceq.texas.gov/cs/idcplg?IdcService=TCEQ_EXTERNAL_SEARCH_GET_FILE&Rendition=Web&dID=10096844&searchType=External) covers a solar cell manufacturing unit with cleaning, diffusion, etching, chemical deposition and metallization. [Musk has said](https://therealdeal.com/texas/2026/06/12/elon-musks-bastrop-county-empire-set-to-expand-again/) the next addition will be a solar ingot and wafer facility next to the solar cell factory, and [SpaceX’s postings describe](https://job-boards.greenhouse.io/spacex/jobs/8815217002) “insourcing solar cell manufacturing end-to-end, from crystal growth and ingot production through wafering and cell fabrication”. Its “Development Lead, Solar Ingot & Wafer” in Bastrop runs development trials on pullers, crop-and-square tools and multi-wire saws.

Two things stand out, one from a recent permit filing and one from satellite imagery:

> 1. **Gas turbines for the campus.** A September 2026 state [air permit registration](https://www.lostpineswatch.org/documents/spacex-egu-standard-permit-application-2026-09-24.pdf), prepared by Trinity Consultants, covers four GE Vernova LM2500X gas turbines of 37.16 MW each, about 149 MW in total, permitted to run at base load around the clock to “generate power for internal use” at the Starlink Factory Bastrop. The turbines are listed under a contract award rather than a preliminary design, and the generating area sits on the same campus, east of FM 1209. The filing never mentions solar. But it came months after the 10 GW/yr cell plant permits, and on IRENA’s energy assumptions a 10 GW/yr cell line draws roughly 60–70 MW on average, so it would make sense for part of this capacity to serve the cell plant, though not a full ingot-to-cell line as well (roughly 170–270 MW). Behind-the-meter gas would let SpaceX run its cell line without waiting on ERCOT, the same grid risk Tesla’s Fort Bend contract carves out.

![The image illustrates a technical specification sheet detailing a project involving four GE Vernova LM2500 natural gas-fired combustion turbines, each rated at 37.16 MW, with a combined potential output of approximately 149 MW.
AI-generated content may be incorrect.](https://substackcdn.com/image/fetch/$s_!aD_m!,w_1456,c_limit,f_auto,q_auto:good,fl_progressive:steep/https%3A%2F%2Fsubstack-post-media.s3.amazonaws.com%2Fpublic%2Fimages%2Fd5d4da31-5c76-441b-b4cf-41e40caab506_936x219.png)
*Excerpt from SpaceX’s electric generating unit standard permit registration for the Starlink Factory Bastrop, Sep 2026. Source: SpaceX via Lost Pines Watch*
> 2. **The pad next to the solar factory.** Cleared ground at about 30.1522, -97.4153, southwest of the cell plant along Sonny Road, expanded substantially between Oct 5 and Nov 28. By Dec 11 the whole pad was graded, clearing had pushed further south of it, and rectangular grey patches had appeared on the pad that could be slab work, though 10 m imagery cannot confirm foundations. In just over two months the site went from a partly cleared lot to a prepared building pad. It sits next to the cell plant, where Musk has said the ingot and wafer facility will go. The pad sits on the former Prokop tracts which SpaceX acquired. That makes it the best candidate for the ingot and wafer building, but no permit names it, and none of [SpaceX’s TCEQ authorizations](https://www15.tceq.texas.gov/crpub/index.cfm?fuseaction=regent.showSingleRN&re_id=390398542024033) at the site mentions crystal growth or wafering.

![](https://substack-post-media.s3.amazonaws.com/public/images/719cacfa-9600-4228-99a5-3ba97d05e7c4_820x758.gif)
*SpaceX Bastrop construction progress, Oct 5, Nov 28 and Dec 11 2026. Source: SemiAnalysis, Copernicus Sentinel-2*

The equipment is the firmest datapoint. [Singulus will deliver a turnkey heterojunction cell line](https://www.singulus.com/2026/11/10/singulus-spacex-supply-contract/) to SpaceX in H1 2027, worth more than €60M for the first line, with the framework scaling to [more than 100 GW of equipment](https://pv-magazine-usa.com/2026/11/12/singulus-signs-spacex-deal-for-heterojunction-solar-cell-line/). Musk framed it as SpaceX’s and “for Starmind”. Today’s Starlink cells come from outside: [a Guojin Securities teardown](https://news.futunn.com/en/post/73982721/an-invisible-industrial-web-deconstructing-spacex-s-supply-chain) names Taiwan’s TSEC as the main supplier since about 2021, with SpaceX doing the stringing, lamination, cover glass and array assembly itself.

# **Why Order Tools Before There Is a Building**

The pullers reached the US while Fort Bend was still pasture and before Tesla owned the land on the appraisal roll. The equipment is due to sit for roughly two years. Why buy it now?

![](https://substack-post-media.s3.amazonaws.com/public/images/5d937162-faa3-4599-a895-179aadf2c742_2048x1150.png)
*Tools arrived before the paperwork. Sources: SemiAnalysis ChipBook ; application J0050; TCEQ; Fire Marshal; Chapter 312*

## Musk Moves First

Part of the answer is simply how Musk & Co builds. Tesla was placing equipment orders by Q1 2026, before it had filed for a site, and its application was signed in the same month 540 pullers shipped. Tesla says Fort Bend “is not competitive” without the incentives, and still names an out-of-state alternative. Buying the long-lead tools first and settling the building later fits how Musk runs his data center operations too: the enabling equipment, not the shell, sets the ramp.

Three outside clocks also helped set the pace:

> - **China’s export controls.** Beijing blocked Maxwell’s high-end equipment from going to Tesla in May, [per a New York Times report](https://www.newsquawk.com/headlines/chinese-government-has-blocked-exports-of-high-end-solar-manufacturing-equipment-from-a-chinese-supplier-suzhou-maxwell-technologies-to-tesla-tsla-via-nyt-citing-sources). On Oct 16, [MOFCOM and MOST proposed](https://news.metal.com/newscontent/104162853-china-proposes-tighter-solar-technology-export-controls-what-next-for-the-ex-china-region-smm-analysis) adding monocrystalline ingot pulling to the restricted export catalogue, with furnace criteria including a chamber of at least 1,600 mm, a hot zone of at least 35 inches and pulling speed of at least 1.2 mm/min, plus pre-export registration from the announcement date. Pullers already in Texas cannot be caught by a rule that is still a draft.
> - **US tariff exclusions.** [The Section 301 exclusions](https://public-inspection.federalregister.gov/2026-22925.pdf) for 14 types of solar manufacturing equipment, including Czochralski pullers for ingots over 700 kg and ingot squaring saws, run only to Jan 9 2027. USTR has extended them four times since their original May 2025 expiry, to August 2025, then November 2025, November 2026 and now January 2027, so this clock is softer than the 48D deadline. But with recent extensions running only a few months and US-China trade tensions running high, Tesla may simply have preferred to land the tools while the window was open rather than bet on the next renewal.
> - **Price floors on imported cells and panels.** A federal Section 232 price floor on Chinese solar components took effect on Dec 4: 22¢/W for cells and 38¢/W for panels, enforced by a variable tariff on the gap between declared value and the minimum, with an additional 15% duty on ingots and their derivatives in most cases. The floor covers components, not machinery, so wafers and cells made in Texas on imported tools stay outside it. The market had already priced it in: [Anza’s survey](https://pv-magazine-usa.com/2026/12/01/prices-of-imported-solar-modules-spiked-well-ahead-of-section-232-deadline/) has the median imported panel up 43%, from 26.5¢/W in July to 38¢/W in October.

## The 48D Clock

The bigger reason is a tax credit with a hard start date. Tesla lists Section 48D and Section 45X in its state application.

**What 48D pays.** The Advanced Manufacturing Investment Credit, created by the CHIPS Act, [equals 35% of the qualified investment](https://www.law.cornell.edu/uscode/text/26/48D) in an advanced manufacturing facility. The One Big Beautiful Bill Act raised the rate from 25% to 35% for property placed in service after Dec 31 2025. It can be taken as an elective payment, so it works like a cash refund even without tax liability. And it has a cliff: the credit *“shall not apply to property the construction of which begins after December 31, 2026”.*

**What it covers.** Qualified property is tangible, depreciable property, integral to a facility whose primary purpose is making semiconductors or semiconductor equipment. Buildings and their structural components count, except offices and administrative space. [Treasury’s final rules](https://www.federalregister.gov/documents/2024/10/23/2024-23857/advanced-manufacturing-investment-credit-rules-under-sections-48d-and-50) define semiconductor wafer production to include “growing single-crystal ingots and boules, wafer slicing,” and apply that definition to solar wafers. They exclude “precursor materials such as polysilicon,” and say nothing about solar cells or modules. So the pullers, grinders and saws in our data are squarely 48D property; the Nueces polysilicon plant is not.

**How construction “begins.”** [Treasury allows two routes](https://www.ecfr.gov/current/title-26/chapter-I/subchapter-A/part-1/subject-group-ECFRe427f958a26c8f4/section-1.48D-5):

> 1. **The 5% safe harbor.** Pay or incur “five percent or more of the total cost of the property,” then keep construction or efforts continuous. Costs a vendor incurs building the equipment under contract count as the taxpayer’s as they are incurred.
> 2. **The physical work test.** Begin “physical work of a significant nature,” with no dollar minimum. Excavating foundations and pouring pads count. So does off-site manufacturing of semiconductor equipment under a binding written contract, if the tools are not standard vendor inventory. Planning, permits, surveys and “clearing a site” do not.

Three more rules shape the spending. Buildings and tools are one project if two or more factors apply, such as one owner, contiguous land, a shared utility supply or shared permits; ‘Crystal Sun’ is one owner on one site under one stormwater permit. If costs overrun, the safe harbor still covers properties worth up to “twenty times” what was paid or incurred by the deadline. And continuity is deemed met if the plant is placed in service within ten calendar years.

Put together, the tools explain the timing. Tesla does not need a building permit to beat the 48D deadline; it needs tools paid for, delivered or under construction by vendors before Dec 31, and the grading on site does not count on its own.

On our read, Tesla probably clears the 5% test on tools alone, but four things could break that, and none is public: whether the tools are Tesla’s rather than SpaceX’s; whether customs value matches cost “incurred” for tax, which depends on delivery and title; whether final project cost stays inside the 20× cover; and how much of the cell line qualifies. That is why we treat about $3.5B, 35% of the full $10.1B, as a ceiling and the ingot-and-wafer share as the more likely base. Foundation concrete before Dec 31 would settle the physical work route; watch the December flyovers and satellite imagery.

## The 45X Clock

The production credit adds urgency once the plant runs. Section 45X pays $12 per square meter of wafers, 4¢ per watt of cells and 7¢ per watt of modules for US-made parts sold to an unrelated buyer, but it [phases down](https://www.law.cornell.edu/uscode/text/26/45X) to 75% in 2030, 50% in 2031 and 25% in 2032, then zero. With operations planned for Q1 2029, Fort Bend gets about one full-value year. At our 28 GW base case, that is about $1.1B a year for cells and about $2.0B for modules, though from 2027 a plant can only add the two together if it makes both on site and at least 65% of the module’s material cost is US-made.

Sales to SpaceX should still qualify: 45X treats companies as related only under common control, which Tesla and SpaceX are not (yet), and even related-party sales can count by election. The bigger constraint is Chinese content. From 2026, a part loses the credit if too much of its [material cost](https://taxnews.ey.com/news/2026-0457-new-interim-framework-provides-some-clarity-on-prohibited-foreign-entity-compliance-for-renewable-energy-credit-claims) comes from Chinese suppliers, with the required non-Chinese share for solar parts rising to 80% in 2029. Chinese pullers don’t count against it, but Chinese polysilicon would, which is another reason to build Nueces.

## **Texas Politics**

After the recent midterm elections, Texas’s Nov 3 governor’s race went to Democrat Gina Hinojosa, who takes office in January 2027. And even though she is not a growth abolitionist, she is definitely more of a hardliner than others on the exploitation of the State and its resources after the recent data center boom. This and her future policies matter because Texas’s school-tax deals need the governor: [approval by the Governor and the school district is required](https://gov.texas.gov/business/page/texas-jobs-energy-technology-and-innovation-jeti) for a JETI agreement. Lamar CISD sent Tesla’s Fort Bend agreement to the Governor’s office in September, and we found no public sign it has been signed. Hinojosa campaigned on [ending tax breaks for large data centers](https://www.ksat.com/news/local/2026/11/05/gina-hinojosas-plans-for-texas-dollar1500-checks-data-centers-and-medicaid/) and a moratorium on new data-center approvals, though she has not said how she would treat manufacturing incentives like JETI. Since the vote, Tesla’s pace has picked up: earthworks at Fort Bend spread across the tract through Nov 26, the county approved the site civil permit on Nov 18 and asked for four dedicated fire inspectors on Nov 23, and Tesla filed its Nueces application on Nov 18. That fits a company racing to lock in permits, local approvals and visible construction before the January handover, and Nueces, which still needs every approval, is the more exposed of the two sites.

# **Two Cell Lines: HJT at SpaceX, Tesla Still Open**

Polysilicon is the one step with no ground or space recipe, and the pullers are the same machines either way. From the wafer onward, the two programs need different things. The clearest split is the cell.

## **HJT, HIT and TOPCon**

Both companies will make n-type or p-type monocrystalline cells from Czochralski wafers. The two leading architectures are:

> - **Heterojunction (HJT, also SHJ).** A thin monocrystalline wafer sandwiched between ultra-thin amorphous silicon layers and transparent conductive oxide on both faces. “HIT” (“Heterojunction with Intrinsic Thin layer”) is Panasonic’s trademark for the same structure; Sanyo began making HIT modules in 1997, and other vendors sold the process as HJT after the patents expired. Every step stays below about 200°C, and [the line is 4–6 steps long](https://en.tongwei.cn/index.php/blog/830.html).
> - **TOPCon.** Tunnel oxide passivated contact, the high-temperature successor to PERC: boron diffusion, a tunnel oxide and doped polysilicon layer deposited by LPCVD or PECVD, and a 12–14 step line. It holds [about 70% or more of the market](https://www.jinkosolar.com/en/site/newsdetail/3175).

HIT has been made under Tesla’s roof before. [Panasonic produced HIT cells at Tesla’s Gigafactory 2](https://www.pv-tech.org/panasonic-pulling-out-of-solar-production-at-teslas-buffalo-plant/) in Buffalo and left by the end of September 2020.

![](https://substack-post-media.s3.amazonaws.com/public/images/f4004d1f-579a-4c83-94ae-70ca3b0b0e96_2048x1152.png)
*HJT against TOPCon. Sources: Tongwei, JinkoSolar, Singulus*

On price, the two are near parity as products. In one October 2026 InfoLink week, HJT module quotes were 4% above TOPCon in China and 4% below outside China. Since the quote ranges overlap, “roughly at parity” is the fair summary. The line is the expensive part: HJT cell lines cost [two to three times as much per GW](https://www.pv-magazine.com/2026/04/07/heterojunction-vs-topcon-in-perovskite-silicon-tandem/) to build.

## **SpaceX: HJT, and Why a Space Cell Is Different**

SpaceX’s choice is on the record through the Singulus order. The reasons follow from what a space array optimizes.

> - **Thin wafers and watts per kilogram.** SpaceX targets [above 250 W/kg](https://job-boards.greenhouse.io/spacex/jobs/8917749002). HJT’s low-temperature process suits 50–70 µm wafers; LONGi’s 57 µm HJT cell [reached 26.06%](https://link.springer.com/article/10.1038/s41586-023-06948-y).
> - **A Western turnkey line.** Singulus is German. That sidesteps the risk that China restricts exports of advanced cell-making tools, which clouded Tesla’s talks with Maxwell over HJT equipment.
> - **Cost is not the constraint.** Triple-junction III-V space cells cost about [$250–450 per watt](https://www.energy.gov/documents/2026-ieso-space-photovoltaics-workshop). Against that, any HJT premium over TOPCon is noise.
> - **No cover glass.** [SpaceX’s CFO said](https://www.sec.gov/Archives/edgar/data/1181412/000162828026041761/fwp_cfointerview.htm) “you don’t need the glass protection on these cells because there’s no environmental issues when you’re up in vacuum”. [Cover glass, not the cell, dominates the cost](https://phys.org/news/2026-09-silicon-solar-cells-satellite-power.html) of a silicon space array; in a University of Surrey case study, HJT cells cost about $86–91 but $15,300–16,300 once 150 µm space glass was added. About 80% of Western space-grade cover glass comes from one Teledyne site in Wales.

Skipping glass shifts the radiation burden onto the cell, and that is where the dopant matters. Radiation knocks silicon atoms out of the lattice, and the defects cut minority-carrier lifetime. In p-type silicon the minority carriers are electrons, which diffuse about three times faster than holes, and the defects radiation creates in p-type are [less effective at capturing them](https://ntrs.nasa.gov/api/citations/19690010351/downloads/19690010351.pdf). That is why space cells moved to p-type bases in the early 1960s. Recent tests agree: [n-type HJT cells lost 97.6%](https://pmc.ncbi.nlm.nih.gov/articles/PMC13418752/) of efficiency at the highest dose against 31.8% for p-type, and [UNSW found](https://www.pv-magazine.com/2025/11/24/the-impact-of-electron-irradiation-on-perc-topcon-solar-cell-performance) n-type TOPCon the most radiation-sensitive of the cells it tested. Gallium-doped p-type wafers now carry [no cost penalty on the ground](https://cea.hal.science/cea-04513443/document).

We ran a first-principles radiation model across cell, cover and orbit choices. After five years at 800 km sun-synchronous with no front cover, an 80 µm gallium-doped p-type HJT cell keeps about 46% of its power; a 130 µm n-type TOPCon cell, a standard ground cell, keeps about 12%; an n-type HJT cell of the kind sold for rooftops keeps 1–11%. These are scenario outputs, not forecasts. Doping type moves the result more than any cover or orbit choice in the matrix.

![](https://substack-post-media.s3.amazonaws.com/public/images/56029972-2e4f-47c5-8a7b-9dd1a9bd2f15_1598x1100.png)
*One-at-a-time changes from the baseline cell, five years in orbit. Source: SemiAnalysis radiation simulation (scenario, not a forecast)*

The one flight test of bare modern silicon was worse than our model. On [Caltech’s SSPD-1](https://unswhoexgroup.com/wp-content/uploads/2025/11/2026lisolmat.pdf) at about 500 km, a bare p-type PERC cell kept 43% after 310 days, one under 4 µm of polyimide kept 64%, and one under cover glass about 98%. No SpaceX document we read names a coating or encapsulant; [its FCC response](https://www.scribd.com/document/1045612919/SpaceX-Response-05-29-2026) describes only “lightweight, flexible thin-film photovoltaic materials and supporting substrates”, and Starlink V3 arrays are made as a [continuous roll of solar blanket](https://starlink.com/updates/starlink-version-3-satellites). Short life is what makes silicon usable in orbit at all; Starlink’s design life is about five years. But 80% of the AI satellites are planned for 680–1,000 km, where [NASA’s annual dose for silicon](https://ntrs.nasa.gov/api/citations/19940006926/downloads/19940006926.pdf) is about 2.8 times higher than at 500 km.

![](https://substack-post-media.s3.amazonaws.com/public/images/8b3ad2ce-415d-4c81-beaf-ee87c71220e7_1597x1000.png)
*Power remaining after five years at 800 km sun-synchronous, by cell and front cover. Source: SemiAnalysis radiation simulation (scenario, not a forecast)*

Orbit choice matters less than the cell, but it is not neutral. SpaceX’s FCC filing lays out 30° inclination shells at 560, 700 and 960 km and sun-synchronous shells at 575, 725 and 985 km. In our model a bare baseline cell keeps 60–76% of its power after five years in the 30° shells and 42–49% in the sun-synchronous ones, where polar passes add solar protons. The CFO says the AI satellites keep their cells in the sun 24 hours a day, which fits the sun-synchronous shells, the harsher case. Damage is front-loaded: [power falls with the log of dose](https://www.spenvis.oma.be/help/background/soldam/soldam.html), so the first year takes the largest bite. SpaceX’s device physics posting nonetheless asks engineers to “predict 25+ year mission lifetimes”.

HJT for orbit has its own weak points:

> - **P-type is harder in HJT.** The low-temperature process rules out gettering of metal contamination, which is why HJT makers prefer n-type wafers. A p-type space HJT cell needs very clean ingots.
> - **UV.** [In extended UV soaking](https://en.wikipedia.org/wiki/Heterojunction_solar_cell), HJT modules were more susceptible to damage than PERC or PERT, and the conductive oxide “can be sensitive to UV and moisture if not sealed correctly”. Without glass, the cell sees the full orbital UV.
> - **Thin-wafer yield.** [An older line study](https://arxiv.org/pdf/1906.06770) saw about 93% yield at 90 µm and under 80% below 80 µm.
> - **Western tool premium.** European HJT lines carry a 25–40% premium over Chinese ones, and the capacity of the first €60M Singulus line is undisclosed.

The rest of the array diverges from a ground panel too. A rooftop-style panel is about 11.5 kg/m² and 19 W/kg, with glass about 75% of the weight; [flexible space blankets reach 100 W/kg](https://www.nasa.gov/smallsat-institute/sst-soa/power-subsystems/). Ground TOPCon warranties run 30 years; low Earth orbit design life is 5–7 years. Ground panels are certified for 200 thermal cycles, while the ISS sees about 5,800 a year. SpaceX started with earth-grade cells and [qualifies new batches by flying them](https://www.pv-tech.org/from-megawatts-to-gigawatts-how-space-is-pulling-silicon-pv-off-the-ground/).

None of these changes the math against the incumbent. One AI1 array would cost $52M–95M in III-V cells against about $82,000 in HJT cells, and 120 GW a year would be about 60,000 times today’s roughly 2 MW a year of III-V space supply. Silicon gives up efficiency instead: AI1’s 250 W/m² is about 18% of the 1,361 W/m² available in orbit, and silicon loses about a tenth of its efficiency under the space spectrum. Launch then outweighs the cell; [ARK estimates Starship](https://app.dealroom.co/news/note/cathie-wood-orbital-compute-could-undercut-data-centres-on-earth-within-two-years-as-ark-puts-starship-at-358-kg-in-2027) at $358/kg in 2027 and about $100/kg in 2028.

So SpaceX’s cell is HJT in name and on our reading likely p-type in substance, and it will need its own ingots. The pullers are the same; the melt is not. [Dopant is added to the polysilicon charge](https://www.jrsttechnology.com/knowledge/silicon-ingot-quality-oxygen-resistivity-lifetime) in the crucible, phosphorus for n-type and boron or gallium for p-type, and no amount of sorting turns Tesla’s n-type ingots into gallium p-type. [Polysilicon and purchasing could be pooled](https://www.tesla.com/careers/search/job/sr-process-engineer-solar-manufacturing-274950); wafers, cells and modules cannot. SpaceX has not disclosed its dopant.

There is one middle path. Pullers already produce natural purity bins: in recharge Czochralski, several ingots come from one crucible and [impurities build up in the melt](https://www.jrsttechnology.com/knowledge/recharge-czochralski-rcz-multiple-ingots-one-crucible) with each pull, and [NorSun reported](https://www.helmholtz-berlin.de/media/media/projekte/hercules/hercules-m36-workshop/hercules-norsun-2016-10-02.pdf) its second and third ingots per crucible had significantly lower lifetime. A shared fleet could send first pulls to SpaceX and later pulls to Tesla, but only if both used the same dopant, which the physics argues against. Nothing in the postings points to such a split; SpaceX is hiring to run its own pullers in Bastrop.

Everything written above started as an abnormal line in a trade table. [ChipBook](https://semianalysis.com/chipbook/) turns thousands of monthly customs, filings and supply-chain datapoints into leading indicators. Paired with our [Energy Model](https://semianalysis.com/energy-model/), it's how our institutional clients saw Musk's solar build and our sizing ahead of others.

[Sign Up to ChipBook Here](https://semianalysis.com/chipbook/)

## Tesla: Undecided

Tesla’s filings name no cell technology. The polysilicon application says only “N-type, high-efficiency solar cells”, which fits both HJT and TOPCon. The public evidence points both ways.

**The case for HJT (HIT) at Tesla**

> - **Tesla tried to buy it.** [Tesla planned to source HJT equipment](https://www.thelec.net/news/articleView.html?idxno=6700) from Chinese suppliers including Maxwell in its [reported $2.9B purchase](https://uk.finance.yahoo.com/news/exclusive-tesla-talks-chinese-firms-020232072.html). [Beijing’s talks with Maxwell](https://www.reuters.com/legal/litigation/china-weighs-curbs-exports-solar-manufacturing-equipment-us-2026-04-15) centered on curbing HJT tool shipments to the US, and the tools were then blocked. A blocked order is still a revealed preference.
> - **Heat and bifaciality.** A −0.26%/°C temperature coefficient and 85–90% bifaciality matter for utility-scale arrays in Texas heat.
> - **Patents.** [PV Tech cites](https://www.pv-tech.org/heterojunction-a-new-home-in-the-us/) TOPCon’s intellectual-property history as a main reason US makers choose HJT, and the US International Trade Commission opened a Section 337 investigation into TOPCon products. Toyo plans 1.5 GW of HJT cells in Houston.
> - **One platform with SpaceX.** Shared tool families, one Western supplier and one process team could serve both companies, even with different wafers.

**The case for TOPCon at Tesla**

> - **Industry notes.** [Tiger Brokers wrote](https://www.itiger.com/news/1180017686) that Tesla “has largely selected the TOPCon path, with initial orders expected around 2-3GW,” with S.C New Energy a prime candidate.
> - **Hiring.** Tesla is hiring a [diffusion furnace engineer](https://www.linkedin.com/jobs/view/staff-diffusion-furnace-manufacturing-engineer-solar-manufacturing-at-tesla-4420225128) for solar (the posting is in Fremont), and [another posting](https://www.linkedin.com/jobs/view/staff-manufacturing-development-engineer-solar-manufacturing-at-tesla-4420225116) lists “Wet bench, CVD & PVD & ALD, Furnace, Screen Printing, Laser”. The core HJT flow uses neither furnaces nor ALD.
> - **Capital and supply chain.** TOPCon lines cost $15M–20M per GW against $35M–45M for HJT, and can be upgraded from PERC. On the ground, where per-watt price is the whole comparison, that gap matters in a way it does not for SpaceX.
> - **The price Tesla has to beat.** Chinese TOPCon modules were [$0.106/W FOB in November](https://www.pv-magazine.com/2026/11/20/chinas-topcon-solar-module-export-prices-slip-as-makers-clear-low-efficiency-stock-ahead-of-new-standard/), against a [US median of $0.385/W in October](https://www.pv-tech.org/us-module-prices-surge-section-232/). A US module with US-made TOPCon cells costs [over $0.37/W to build](https://pv-magazine-usa.com/2026/08/31/u-s-domestic-solar-modules-near-cost-parity-with-global-supply/) against under $0.12/W in China. Outside analysts still model Tesla on TOPCon: [Finlay Colville’s scenario](https://www.solarpowerworldonline.com/2026/02/imagine-if-teslas-100-gw-solar-factory-gets-built/) assumes 60 GW of TOPCon, then back-contact, at about 13¢/W of equipment capex.
> - **Track record.** HIT “was eventually overtaken by mono PERC and TOPCon cell designs”, and Panasonic’s Buffalo cells never made it into Tesla’s Solar Roof.

Neither path is free of China risk. The Oct 16 draft controls restrict TOPCon and back-contact process technology (LPCVD and PECVD layers, ALD, high-temperature boron diffusion) and HJT film deposition on wafers of 110 µm or thinner, above stated throughput thresholds. Mixed lines, TOPCon first on Chinese tools already shipped and HJT later on Western tools, would reconcile both sets of signals.

## What Is Still TBD

![](https://substack-post-media.s3.amazonaws.com/public/images/fe9727c3-b881-49d7-b75a-da088a514c1a_2048x1152.png)
*Open questions on cell technology. Source: SemiAnalysis*

# **What 2,102 Pullers Buy: Capacity and Land**
