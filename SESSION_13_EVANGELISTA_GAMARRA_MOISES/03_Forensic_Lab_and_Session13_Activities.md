**APPENDIX — FORENSIC LAB AND SESSION 13 ACTIVITIES**

Publication Ethics, Scientific Integrity and Responsible AI Use  
Doctoral Program in Deep Technologies · Universidad Nacional Mayor de San Marcos  
Instructor: Dr. Loveleen Gaur  
Student: Moisés Evangelista Gamarra · 3 December 2026

# A. Results from the instructional notebook (simulated data, seed 42)

Important: both datasets in the instructional notebook are simulations. They are not real measurements and do not correspond to the retracted article.

| Test           | Simulated honest data                         | Simulated fabricated data         | Interpretation                                                                                                         |
|----------------|-----------------------------------------------|-----------------------------------|------------------------------------------------------------------------------------------------------------------------|
| Benford        | χ²=10.0; p=0.2624                             | χ²=231.7; p=1.324×10⁻⁴⁵           | The fabricated simulation departs strongly from Benford; the honest simulation does not show a significant difference. |
| Last digit     | 0/5 endings=23.8%; p=0.05775                  | 0/5 endings=75.7%; p=1.366×10⁻²⁴⁵ | The fabricated simulation has an excess of 0 and 5 endings; rounding can also produce such patterns in honest data.    |
| GRIM           | See examples below                            | See examples below                | 3.47 with N=20: impossible; 4.13 with N=15: possible; 2.35 with N=10: impossible.                                      |
| Too-clean test | Observed SD=0.314; expected SD=0.321; p=0.524 | Observed SD=0.025; p=1.961×10⁻⁹   | Extreme consistency is very unlikely under the simulated honest-data scenario.                                         |

The notebook warm-up simulated 20 t-tests on pure noise. The theoretical probability of at least one p\<0.05 is 1−0.95²⁰=0.642; the simulation produced 0.632. This illustrates multiple-testing risk and p-hacking.

| Benford, simulated honest | Benford, simulated fabricated |
|---|---|
| ![](figures/lab_benford_honest.png) | ![](figures/lab_benford_fabricated.png) |
| **Last digit, simulated honest** | **Last digit, simulated fabricated** |
| ![](figures/lab_terminal_honest.png) | ![](figures/lab_terminal_fabricated.png) |

![Too-clean test](figures/lab_too_clean.png)

Interpretation rule: these tests produce warning signals, not proof of fabrication. First rule out transcription errors, rounding, incorrect N, and limits on test applicability.

# B. Two variables in my thesis for which Benford’s Law is invalid

1\. CODIGO_PEAJE: an administrative identifier assigned to each toll unit. Its digits are determined by a coding system, not by a natural multiplicative process.

2\. PERIODO (YYYYMM): a calendar code identifying year and month. Its distribution is determined by the calendar and observation design; Benford’s Law is not appropriate.

# C. GRIM by hand: exercises from the handbook

| Reported mean | N   | Mean × N | Integer sum compatible with rounding?     | Result     |
|---------------|-----|----------|-------------------------------------------|------------|
| 3.47          | 20  | 69.4     | No; rounding interval contains no integer | Impossible |
| 4.13          | 15  | 61.95    | Yes; rounding interval contains 62        | Possible   |
| 2.35          | 10  | 23.5     | No; rounding interval contains no integer | Impossible |

An impossible result indicates that at least one of the reported mean, sample size, or underlying data is inconsistent; it does not by itself prove fraud.

# D. Audit of my MTC dataset (real file, run 3 December 2026)

File: Flujo_vehicular_registrado_en_peajes_2014-2026_I_3.csv (MTC open data), SHA-256 b0055a28c664fadd07ecd92f7bb37e2031684a323b822ba5354ec82a0de88cf0. It holds 11,532 station-month rows and 25 columns: 82 toll stations, 20 departments and 147 periods from 2014-01 to 2026-03; 68 stations cover every period. The 11,528-row and 81-station figures in earlier project notes do not match this file and are retired. The source file was not modified; notebook Section 10 holds the code and 08_MTC_audit_flags.csv the row-level flags.

The research target is VEH_IMD, an aggregated traffic indicator by toll station and month. Digit tests on it are exploratory: station heterogeneity, aggregation and temporal dependence violate their independence assumptions. GRIM and the too-clean test do not apply; internal-consistency checks (totals equal the sum of their components; IMD equals the monthly total divided by days in the month) play GRIM’s role for this data.

| Check                      | Result                                                                                                                                                                                                                                                                                                                          | Most innocent reading / action                                                                                                                                                                                           |
|----------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Duplicated station-periods | 37 keys (74 rows) at Ciudad de Dios, Menocucho and Mocce; each pairs a Concesionado and a No concesionado row (33 with one row at zero, 4 split).                                                                                                                                                                               | Administration change. Sum the two rows; never drop one.                                                                                                                                                                 |
| Zero totals                | 838 rows with VEH_TOTAL = 0 (33 of them belong to the pairs above).                                                                                                                                                                                                                                                             | Non-operation or missing month; treat as missing for modelling, not as zero traffic, after checking with the source.                                                                                                     |
| Component identities       | Light-vehicle total exceeds its components at Ilave (+159) and Sicuyani (+84) in 2026-03; heavy and grand totals always consistent.                                                                                                                                                                                             | Probably provisional latest-month data; re-download before final analysis.                                                                                                                                               |
| VEH_IMD = total / days     | 11,082 of 11,532 rows consistent. 397 rows use the wrong divisor for a whole period: Feb 2020 and Feb 2024 divided by 28 instead of 29; Apr, Jun, Sep and Nov 2024 by 31 instead of 30. 53 rows match partial-month operation.                                                                                                  | Reporting artefact of about ±3% in my target. Recompute IMD as VEH_TOTAL / days in month and document it.                                                                                                                |
| Unnamed trailing columns   | Columns 22 and 23 empty; column 24 holds 4 values in 2025-06 (Huarmey, Ica, Moyobamba, Pampa Galera).                                                                                                                                                                                                                           | Undocumented field: keep it and ask the data owner.                                                                                                                                                                      |
| Benford                    | VEH_TOTAL χ²=467.8 and VEH_IMD χ²=457.2 (p \< 10⁻⁹⁰); span 4.5 orders.                                                                                                                                                                                                                                                          | Expected for 82 heterogeneous stations measured repeatedly; not a fraud signal.                                                                                                                                          |
| Terminal digit             | VEH_IMD uniform (p=0.95). VEH_TOTAL not uniform (χ²=50.6, p=8×10⁻⁸): an excess of even digits.                                                                                                                                                                                                                                  | Traced in the next row.                                                                                                                                                                                                  |
| Trace of the even digits   | Seven stations (Chilca, Ica, Jahuay Chincha, Cruce Bayóvar, Mórrope, Ciudad de Dios, Menocucho) report every vehicle-class count as even in 2019 and from 2021 (525 rows). Their level doubles: median 2019/2018 ratio 2.08 vs 1.00 elsewhere; 2021/2020 2.60 vs 1.34. Without those rows the last digits are uniform (p=0.93). | Fits counts reported doubled, e.g. one-direction collection extrapolated to both directions. Hypothesis to confirm with MTC / Provías Nacional: a structural break the forecasting model must not learn as real traffic. |

None of these findings suggests fabrication. Each would have distorted the thesis results if left unexamined, which is the practical case for running the Session 13 tests on one’s own data before modelling.

![Level shift of the seven even-count stations](figures/mtc_even_stations_level_shift.png)

| VEH_TOTAL last digit | VEH_IMD last digit |
|---|---|
| ![](figures/mtc_terminal_veh_total.png) | ![](figures/mtc_terminal_veh_imd.png) |
| **VEH_TOTAL Benford** | **VEH_IMD Benford** |
| ![](figures/mtc_benford_veh_total.png) | ![](figures/mtc_benford_veh_imd.png) |

Code and outputs: [notebook Section 10](04_Session13_Forensic_Notebook_MTC.ipynb) · row-level flags: [08_MTC_audit_flags.csv](08_MTC_audit_flags.csv)

# E. Applicability to the retracted article

No numerical test was run on the main article: the publisher page shows only the abstract (checked 3 December 2026) and the results tables are paywalled. Simulated notebook results and MTC results must not be transferred to it. The applicable checks were run instead on case C5 (Section I), an open-access retraction from the same Retraction Watch search; those results describe C5 only.

# F. Activity B1 — Spot the Violation: suggested answers

| Scenario                                                                   | Classification                     | Brief rationale                                                                                                     |
|----------------------------------------------------------------------------|------------------------------------|---------------------------------------------------------------------------------------------------------------------|
| 1\. Correcting grammar in one’s own text                                   | Ethical (GREEN)                    | AI improves the form of researcher-written text; acknowledge use according to course rules.                         |
| 2\. AI writes the entire abstract                                          | Misconduct / RED                   | The abstract is a core section and must remain the researcher’s intellectual responsibility.                        |
| 3\. Adding a supervisor who made no contribution                           | Misconduct / gift authorship       | The person does not meet the four ICMJE authorship criteria.                                                        |
| 4\. Irrelevant self-citations to increase the h-index                      | Misconduct / citation manipulation | Citations are not selected for scholarly relevance.                                                                 |
| 5\. AI summarizes papers the researcher has read                           | AMBER zone                         | Requires prior approval, disclosure, and a prompt log; the final synthesis remains the researcher’s responsibility. |
| 6\. Submitting the same manuscript simultaneously to two conferences       | Misconduct / duplicate submission  | It duplicates evaluation and may violate venue rules.                                                               |
| 7\. Pasting a confidential peer-review manuscript into an external chatbot | Misconduct / RED                   | It breaches confidentiality and review policies.                                                                    |

# G. Three-reference verification checklist

The handbook requires three references from the thesis draft to be checked for DOI resolution, matching title/authors/year, retraction status, and full-text reading. The complete thesis bibliography was not present in the materials available for this task, so no references have been invented.

| Actual thesis reference           | DOI resolves | Metadata match | Retraction status checked | Full text opened/read |
|-----------------------------------|--------------|----------------|---------------------------|-----------------------|
| Complete from thesis bibliography | Pending      | Pending        | Pending                   | Pending               |
| Complete from thesis bibliography | Pending      | Pending        | Pending                   | Pending               |
| Complete from thesis bibliography | Pending      | Pending        | Pending                   | Pending               |

# H. Retraction Watch “Forecasting” search: transport and mobility cases

The Retraction Watch Database title search for “Forecasting” was reproduced through the Crossref REST API, which carries Retraction Watch records as update-to entries with source “retraction-watch”. On 3 December 2026 the query returned 258 Crossref records, a count that also includes retraction notices and matches on journal names. Eight retractions concern transport or mobility forecasting. For seven of them the notice was opened and its stated reason recorded; for C8 the notice could not be opened, so no reason is attributed. Notebook Section 12 re-runs the search and Section 13 holds the catalog.

Live run in Colab (3 December 2026). The notebook query returned 258 Crossref records, which reduce to 230 distinct retracted works with “forecast” in the title; 119 of them already carry a Retraction Watch record. The transport keyword filter flagged 19 titles: the eight cases below, the four unverified hits listed after them, and seven false positives (telecom and network traffic, new-energy-vehicle markets, a COVID-19 sector study and a travel-and-leisure stock index). A keyword filter only shortlists. In that table the retraction date is the earliest date in Crossref’s update records, which for Elsevier titles is the publisher’s metadata date rather than the retraction; the dates below come from the notices. All 16 catalog DOIs (8 articles and 8 notices) were found in Crossref, and each article lists its retraction (notebook Section 15).

| ID        | Article (short title)                                                | Journal                                                 | Published → retracted   | Reason stated in the notice                                                                                                                                                                                                                 |
|-----------|----------------------------------------------------------------------|---------------------------------------------------------|-------------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| C1 (main) | Hybrid Grey Wolf: Bald Eagle search optimized support vector…        | Journal of Ambient Intelligence and Humanized Computing | 2020-06-13 → 2022-06-14 | Peer review manipulation. Guest-edited issue: editorial process compromised by a third party; peer review manipulated; Editor-in-Chief no longer confident in results and conclusions.                                                      |
| C2        | Machine learning and IoTs for forecasting prediction of smart road…  | Soft Computing                                          | 2022-11-23 → 2024-10-23 | Peer review manipulation; citation manipulation. Guest-edited issue: compromised editorial handling and peer review; inappropriate or irrelevant references; content out of scope. No confidence in results.                                |
| C3        | Spatio-temporal Dynamic Graph Convolutional Probability Sparse…      | International Journal of Automotive Technology          | 2025-03-31 → 2026-05-27 | Text recycling / redundant publication; undisclosed data reuse. Substantial overlap with other articles submitted to different journals; part of the data reused from the authors' earlier publication without appropriate acknowledgement. |
| C4        | A deep learning approach on short-term spatiotemporal distribution…  | Neural Computing and Applications                       | 2018-04-07 → 2024-07-17 | Peer review manipulation; citation manipulation. Guest-edited issue: compromised editorial handling and peer review; inappropriate or irrelevant references; content out of scope. No confidence in results.                                |
| C5        | CNN-GRU-AM for Shared Bicycles Demand Forecasting                    | Computational Intelligence and Neuroscience             | 2021-12 → 2023-12-13    | Peer review manipulation. Publisher investigation found evidence of systematic manipulation of the publication and peer-review process.                                                                                                     |
| C6        | Time series based road traffic accidents forecasting via SARIMA and… | Heliyon                                                 | 2023-12 → 2025-12-09    | Citation manipulation. Investigation identified references irrelevant to the article; the authors could not satisfactorily explain them.                                                                                                    |
| C7        | Forecasting the transportation energy demand with the help of…       | Heliyon                                                 | 2023-11 → 2025-04-02    | Citation manipulation. Six citations were added at the author-proof stage without the Editor's approval; the Editor lost confidence in the findings.                                                                                        |
| C8        | Enhancing prediction and analysis of UK road traffic accident…       | Heliyon                                                 | 2024-04 → 2025-02-25    | Not verified: notice not opened.                                                                                                                                                                                                            |

Findings. Four of the seven verified notices (C1, C2, C4, C5) name compromised editorial handling or manipulated peer review, three of them in guest-edited special issues. Four notices (C2, C4, C6, C7) name irrelevant or inserted references. The case closest to my thesis, C3 (graph-neural-network traffic-flow forecasting, 2026), was retracted by its own authors for overlap with articles submitted elsewhere and unacknowledged reuse of their own data. The median time from publication to retraction was 23.5 months (range 10–75; month-level dates for C5–C8). No notice in the catalog alleges fabricated data.

Other transport-related title hits whose notices were not opened (no reason attributed): “Short-term traffic volumes forecasting of road network based on nonparametric regression” (2011 Seventh International Conference on Natural Computation (IEEE), DOI 10.1109/icnc.2011.6022077); “Enhancing Citywide Flow Forecasting through Deep Learning and Spatial Temporal Learning” (2024 ICICACS (IEEE), DOI 10.1109/icicacs60521.2024.10498960); “Forecasting energy use and efficiency in transportation: Predictive scenarios from ANN models” (International Journal of Hydrogen Energy, DOI 10.1016/j.ijhydene.2025.01.474); “Soft computing model using cluster-PCA in Port model for throughput forecasting” (Soft Computing, DOI 10.1007/s00500-020-04786-y).

![Months from publication to retraction](figures/rw_months_to_retraction.png)

Full live hit list: [09_RW_Forecasting_live_search_transport_hits.csv](09_RW_Forecasting_live_search_transport_hits.csv) · catalog: [07_RW_Forecasting_Transport_Catalog.csv](07_RW_Forecasting_Transport_Catalog.csv)

# I. Forensic check on an open-access retracted forecasting paper (C5)

Peng et al. (2021), “CNN-GRU-AM for Shared Bicycles Demand Forecasting”, was retracted by Hindawi in 2023 for systematic manipulation of the publication and peer-review process. Its full text is open access (PMC8668360). All values in Tables 1 and 6–12 were transcribed and compared between the PMC web page and the PMC PDF; the two agreed on every cell. Notebook Section 14 contains the data and code.

| Check                 | Applies?    | Result                                                                                                                                                              | Interpretation                                                                          |
|-----------------------|-------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------|
| Benford               | No          | Values span 1.2 orders of magnitude; the gate refused the test.                                                                                                     | Wrong test, not evidence of innocence.                                                  |
| Terminal digit (2 dp) | Yes, weakly | 292 values; χ²=13.68, p=0.134; 0 or 5 endings 14.7% (digit 0 only 4.8%).                                                                                            | No departure from uniformity detected.                                                  |
| GRIM                  | No          | RMSE, MAE and MAPE are continuous metrics.                                                                                                                          | No integer-scale mean with a participant N to test.                                     |
| Too clean             | No          | No replications with known standard errors.                                                                                                                         | Not applicable.                                                                         |
| Table 1 arithmetic    | Yes         | Zhaoshang: 24,922 − 2,623 = 22,299, but 246,599 effective records are printed.                                                                                      | A total of 249,222 reconciles exactly: most likely a dropped digit.                     |
| MAE ≤ RMSE            | Yes         | 0 violations in 99 dataset-rows and 5 Table 11 rows.                                                                                                                | Consistent.                                                                             |
| Duplicate results     | Yes         | 7 of 36 baseline dataset-rows (LSTM, GRU, CNN, GRU-CNN in Table 9) repeat an exact RMSE–MAE pair from the Table 8 tuning grid; 3 further repeats inside Tables 6–8. | Needs an explanation from the authors; a table-assembly error is the most innocent one. |

Interpretation. The retraction reason (peer-review manipulation) concerns the editorial process, not these numbers, and none of these observations shows fabrication. Under COPE guidance, the proportionate step for an unretracted paper would be to document the cells concerned and ask the corresponding author privately for the raw predictions.

![Terminal digits of the C5 tables](figures/c5_terminal_digit.png)

# Sources and scope

Session 13 Hands-On Handbook, version 3, pages 7 and 9–12; Session13_Integrity_Forensics_Lab_v3 notebook; Springer Nature retraction notice DOI 10.1007/s12652-022-04148-6; original article DOI 10.1007/s12652-020-02182-w; Crossref REST API retraction records for the query “forecasting” (retrieved 3 December 2026); the retraction notices listed in Section H; Peng et al. (2021), DOI 10.1155/2021/5486328, PMC8668360. The forensic lab results in Section A are simulated. The MTC audit in Section D is a separate analysis of my doctoral dataset (MTC file identified by its SHA-256 above). Section I describes case C5 only.
