# NSF Design Review Process — Context for Theia/ngGONG

Public information on the formal NSF design review process that governs the
ngGONG design phase, and what it implies for the DMS evidence package.
Sources are listed at the end; all quantitative detail should be confirmed
against the controlled project schedule and award terms.

## ngGONG funding context

- NSO received **$19M from the NSF Mid-Scale Research Infrastructure Level 1
  (MSRI-1) program**, announced September 24, 2025, to fund the conceptual and
  preliminary designs of a six-observatory network through ~September 2028.
- Construction would require a follow-on proposal, most likely an **MREFC
  (Major Research Equipment and Facilities Construction) award** for projects
  over $100M.
- A June 2026 NOAA Science Advisory Board report assesses ngGONG as a
  **high-risk option operationally**: if funded and built, it "would likely
  not be operational until the latter half of the 2030s," leaving a data gap
  after GONG's ~2030 end-of-life. This framing may shape how the project
  argues continuity in reviews.
- The SPIE paper "From blank sheet to global network: practical lessons and
  best practices standing up the ngGONG design project" (August 2026),
  written by the ngGONG project team, describes the actual design-project
  setup and is worth consulting directly.

## NSF design stage-gate structure

The authoritative description is NSF's **Research Infrastructure Guide (RIG)**.
The Design Stage is divided into three phases, each ending in a formal,
rigorous NSF review of the Project Execution Plan. Each review is explicitly
**a potential off-ramp** — advancement to the next phase is not guaranteed.

### Conceptual Design Phase → CDR

The phase advances the approximate definition of cost, scope, and technical
requirements from the Development Stage, determines feasibility (often
through prototyping), and produces updated drafts of most PEP elements. The
CDR package must show:

- Science requirements with **technical requirements flowed down** from
  them, including prioritization of the science objectives.
- A **system-level design** defining all functional requirements and major
  systems.
- An **operations concept**: initial annual O&M cost estimates, staffing
  ranges, potential governance models, science support activities.
- An **initial risk analysis** identifying enabling technologies, high-risk
  or long-lead items, and R&D needed to reduce risk to acceptable levels.
- **Initial acquisition strategies** for unique project considerations.
- **Parametric cost estimates** and a notional integrated master schedule.

### Preliminary Design Phase → PDR

Produces a **bottom-up scope, cost, schedule, and risk analysis** mature
enough to determine the Project Total Cost and overall duration for a given
fiscal-year start, and to support a budget request to Congress. Ends with NSF
approval to proceed to final design.

### Final Design Phase → FDR

Verifies that project planning and management meet the requirements for
readiness to receive funding and begin construction. Ends with an NSF
recommendation to approve the obligation of construction funds.

## Review mechanics

- Each stage-gate review is conducted by an **external panel of scientific,
  technical, and project-management experts**, which advises NSF on the
  sufficiency of progress and the technical readiness to advance — including
  the project-management capability of the awardee's team.
- Standard NSF merit-review criteria (**Intellectual Merit, Broader
  Impacts**) apply alongside programmatic and technical criteria from the
  original solicitation.
- Panel findings feed an internal NSF **Facilities Readiness Panel**, which
  combines them with in-house financial and business analyses and makes a
  recommendation to the NSF Director on advancement.
- Each stage-gate submission includes a **funding request for the next
  phase** plus the latest update of the **Project Execution Plan (PEP)** —
  the PEP (a 10-section format defined in the RIG) is the primary deliverable
  being matured across reviews.
- A **Design Execution Plan (DEP)** describes the design-phase work itself;
  for Major Facilities it is submitted at Design Stage entry and revised at
  CDR and PDR. For mid-scale projects the DEP is submitted per the funding
  announcement.
- **Mid-scale projects follow a tailored version** of this process per their
  funding announcement — the full Major Facility apparatus applies if ngGONG
  goes to MREFC, but the MSRI-1 award terms specify which gates actually
  apply to the current design phase.

## Implications for the Theia/DMS work

- The repo's `docs/path_to_cdr.md` calls the gate "CoDR"; NSF documents call
  it **CDR**. Matching NSF terminology in review-facing material is safer.
- The DMS evidence list in `path_to_cdr.md` maps well onto the RIG's CDR
  elements — but NSF reviews the **project's overall readiness and
  management capability**, not just technical design. The DMS package feeds a
  larger ngGONG PEP; expect requirements for traceability to science
  objectives and for credible O&M/staffing estimates, not just latency
  benchmarks.
- Each gate is a funding decision, so the cost/schedule/risk workstream is
  not optional review dressing — it is part of what is being judged.
- The exact review contract (which gates apply to a mid-scale design award,
  dates, board composition, required content) is set by the MSRI-1 award
  terms and funding announcement. Confirm with the Software and Controls
  Manager rather than assuming the full Major Facility sequence.

## References

1. NSF, *Research Infrastructure Guide* (NSF 25-200, current revision) —
   design stage-gate reviews, external panels, Facilities Readiness Panel:
   https://nsf-gov-resources.nsf.gov/files/nsf25200.pdf
2. NSF, *Research Infrastructure Guide* (NSF 21-107, December 2021) — Design
   Stage overview, CDR/PDR/FDR descriptions:
   https://nsf-gov-resources.nsf.gov/pubs/2021/nsf21107/nsf21107.pdf
3. NSF, *Major Facilities Guide* (NSF 19-068, September 2019) — earlier
   edition; Design Stage phases and review detail:
   https://nsf-gov-resources.nsf.gov/pubs/2019/nsf19068/nsf19068.pdf
4. NSF, *Research Infrastructure Guide, Section 3.4 — Design Stage
   Planning* — Design Execution Plan (DEP) requirements:
   https://nsf-gov-resources.nsf.gov/files/3.4-Design-Stage-Planning.pdf
5. NSO press release, "NSO Receives Funding from NSF to Design the
   Next-Generation Solar Observing Network," September 24, 2025 — $19M
   MSRI-1 award, six observatories:
   https://nso.edu/press-release/nso-receives-funding-from-nsf-to-design-the-next-generation-solar-observing-network-to-advance-solar-science-and-space-weather-forecasting/
6. NOAA Science Advisory Board, *Critical Observations for Space Weather
   Forecast Operations* (EISWG Rapid Response Report, June 2026) — ngGONG
   design-phase funding, MREFC path, operational timeline risk:
   https://library.oarcloud.noaa.gov/noaa_documents.lib/NOAA_Science_Advisory_Board/EISWG_Rapid_Response_on_Space_Weather.pdf
7. NSO ngGONG project page:
   https://nso.edu/telescopes/nggong/
8. "From blank sheet to global network: practical lessons and best
   practices standing up the ngGONG design project," SPIE, August 2026:
   https://doi.org/10.1117/12.3103884
