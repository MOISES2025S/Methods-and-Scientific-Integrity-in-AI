# Session 13 · Publication Ethics, Scientific Integrity and Responsible AI Use

**Course:** Research Methods and Scientific Integrity in AI · Doctoral Program in Deep Technologies · Universidad Nacional Mayor de San Marcos  
**Instructor:** Dr. Loveleen Gaur  
**Student:** Moisés Evangelista Gamarra (26207275) · **Date:** 3 December 2026  
**Thesis topic:** A reproducible trustworthy-AI framework for traffic-flow forecasting using open data from Peru's National Road Network (MTC)

## Contents

| # | File | What it is |
|---|---|---|
| 01 | [Retracted Paper Analysis](01_Retracted_Paper_Analysis_Session13.md) | Deliverable 1: forensic post-mortem of a retracted traffic-flow forecasting paper (750 words, six sections) |
| 02 | [Personal AI Use Policy](02_Personal_AI_Use_Policy_Session13.md) | Deliverable 2: GREEN / AMBER / RED policy and thesis disclosure statement |
| 03 | [Forensic Lab and Session 13 Activities](03_Forensic_Lab_and_Session13_Activities.md) | Appendix: lab results, GRIM by hand, MTC audit, Spot the Violation, Retraction Watch catalog, forensic check on an open-access retraction |
| 04 | [Forensic notebook](04_Session13_Forensic_Notebook_MTC.ipynb) | The Session 13 lab plus my Sections 8–15, executed in Google Colab on 3 Dec 2026 |
| 05 | [Results workbook](05_Forensic_Results_and_MTC_Audit.xlsx) | All results in 9 sheets (download to view) |
| 06 | [Prompt log](06_prompt_log.md) | Every AI use for this assignment, with verification |
| 07 | [Transport retraction catalog](07_RW_Forecasting_Transport_Catalog.csv) | 8 transport / mobility forecasting retractions with the reason stated in each notice |
| 08 | [MTC audit flags](08_MTC_audit_flags.csv) | One row per row of the MTC file, with the audit flags (the source file is not modified) |
| 09 | [Live search hits](09_RW_Forecasting_live_search_transport_hits.csv) | The 19 titles flagged by the transport filter in the live Crossref run, classified |
| — | [docx/](docx/) | Word versions of 01–03 for submission |
| — | [figures/](figures/) | Charts exported from the executed notebook |

## Main results

**Retracted paper.** Angayarkanni, Sivakumar & Ramana Rao (2020), *Hybrid Grey Wolf: Bald Eagle search optimized support vector regression for traffic flow forecasting*, Journal of Ambient Intelligence and Humanized Computing, [10.1007/s12652-020-02182-w](https://doi.org/10.1007/s12652-020-02182-w). Retracted on 14 June 2022 for **peer review manipulation** in a guest-edited issue ([notice](https://doi.org/10.1007/s12652-022-04148-6); Retraction Watch record 37834).

**Retraction Watch search "Forecasting" (live run in Colab).** 258 Crossref records → 230 distinct retracted works with "forecast" in the title → 119 with a Retraction Watch record. Eight concern transport or mobility forecasting; seven notices were read:

- 4 name compromised editorial handling or manipulated peer review (3 in guest-edited issues);
- 4 name irrelevant or inserted references;
- 1 (graph-neural-network traffic-flow forecasting, 2026) was retracted by its own authors for overlap and undeclared data reuse;
- median time from publication to retraction: 23.5 months (range 10–75).

![Months to retraction](figures/rw_months_to_retraction.png)

**Forensic check on an open-access retraction** (Peng et al., 2021, CNN-GRU-AM, [10.1155/2021/5486328](https://doi.org/10.1155/2021/5486328)). The main article's tables are paywalled, so the applicable tests ran on this one. Table 1 does not add up for one district (most likely a dropped digit); 7 of 36 baseline results repeat exact RMSE–MAE pairs from the tuning grid; terminal digits are uniform (p = 0.13); Benford was refused by its gate. Suspicion only, unrelated to the stated retraction reason.

**Audit of my own MTC dataset** (`Flujo_vehicular_registrado_en_peajes_2014-2026_I_3.csv`, SHA-256 `b0055a28c664fadd07ecd92f7bb37e2031684a323b822ba5354ec82a0de88cf0`; 11,532 rows, 82 stations, 2014-01 to 2026-03):

- 37 "duplicate" station-months are administration changes (sum, never drop);
- `VEH_IMD` uses the wrong number of days in six months (397 rows) — I recompute it as `VEH_TOTAL / days`;
- the terminal-digit test flagged an excess of even counts, traced to **seven stations whose counts are all even and double in level from January 2019 and again from January 2021**. This fits counts reported doubled; it is a hypothesis to confirm with MTC / Provías Nacional and a structural break the forecasting model must not learn as real traffic.

![Level shift of the seven even-count stations](figures/mtc_even_stations_level_shift.png)

## Reproduce

1. Open `04_Session13_Forensic_Notebook_MTC.ipynb` in Google Colab.
2. Runtime → Run all. When Section 10 asks, upload the MTC CSV; the notebook prints its SHA-256 and says whether it is the audited file.
3. Sections 6b, 12 and 15 need internet (Crossref). Counts in Section 12 change as new retractions are registered.

## Integrity notes

- The "honest" and "fabricated" datasets in Sections 0–5 are **simulated** (seed 42) by the instructor's lab; they describe no real study.
- Every forensic result here is **suspicion, never proof**. The procedure is: document → contact the corresponding author privately → escalate to the editor. Never a public accusation.
- AI use (ChatGPT, Claude Opus 5.5) is disclosed in each deliverable and recorded in the [prompt log](06_prompt_log.md).

## Pending

- [ ] Verify three references from my thesis bibliography (handbook B2; tables in 03 and 05).
- [ ] Confirm with MTC / Provías Nacional whether counts at the seven stations are reported doubled.
- [ ] Read the C8 retraction notice and the four unverified title hits before citing them.
- [ ] Re-check the C5 values I quote against the PDF (PMC8668360).
- [ ] Sign and date the AI use policy (02).
