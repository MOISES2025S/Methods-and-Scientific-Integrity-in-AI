**SESSION 13 — RETRACTED PAPER ANALYSIS**

**Publication Ethics, Scientific Integrity and Responsible AI Use**  
Doctoral Program in Deep Technologies · Universidad Nacional Mayor de San Marcos  
Instructor: Dr. Loveleen Gaur  
Student: Moisés Evangelista Gamarra · Date: 3 December 2026

# Selected retracted article

Hybrid Grey Wolf: Bald Eagle search optimized support vector regression for traffic flow forecasting

S. A. Angayarkanni, R. Sivakumar, and Y. V. Ramana Rao · Journal of Ambient Intelligence and Humanized Computing · First published online: 13 June 2020 · Retracted: 14 June 2022.

Article DOI: https://doi.org/10.1007/s12652-020-02182-w  
Official retraction notice: https://doi.org/10.1007/s12652-022-04148-6

# Analysis (750 words)

## 1. Paper metadata

The selected article is “Hybrid Grey Wolf: Bald Eagle search optimized support vector regression for traffic flow forecasting” by S. A. Angayarkanni, R. Sivakumar and Y. V. Ramana Rao, published online on 13 June 2020 in the Journal of Ambient Intelligence and Humanized Computing (print: volume 12, 2021, pages 1293–1304; DOI https://doi.org/10.1007/s12652-020-02182-w). Springer Nature retracted it on 14 June 2022 with the “Retraction Note to: Hybrid Grey Wolf…” (DOI https://doi.org/10.1007/s12652-022-04148-6), which the Retraction Watch Database holds as record 37834. I chose it from the database’s title search for “Forecasting” because it addresses traffic-flow forecasting, the topic of my thesis.

## 2. The violation

The notice supports one classification: peer review manipulation. Springer Nature states: “An investigation concluded that the editorial process of this guest-edited issue was compromised by a third party and that the peer review process has been manipulated.” The Editor-in-Chief therefore no longer has confidence in the results and conclusions. The notice is vague in three respects: it names neither the third party nor the mechanism, and it does not say whether the authors took part. Two authors disagree with the retraction and the third did not respond. The notice alleges no fabrication, falsification or plagiarism, so I attribute none.

## 3. Detection

The Editor-in-Chief and the publisher retracted the article after an investigation. The notice does not say who raised the first concern, or whether a reader, a reviewer, a screening tool or an internal audit produced the signal, so the initial detector remains unknown. Retraction came two years and one day after online publication. That delay is typical of my search, which returned 230 retracted works with “forecast” in the title, 119 of them already indexed by Retraction Watch: across eight transport and mobility cases, the median lag was 23.5 months, and a bike-sharing paper remained in the literature for more than six years.

## 4. System analysis

The weakness is structural, not only individual. The paper appeared in a guest-edited special issue, where the journal delegates reviewer selection and decisions. When reviewer identities are not verified and nobody independent oversees the issue, an intermediary can control the evaluation. The pattern recurs in the database: Springer Nature notices on road-traffic forecasting (Soft Computing, 2024) and bike-sharing forecasting (Neural Computing and Applications, 2024) report compromised editorial handling in guest-edited issues, and a Hindawi notice on bicycle-demand forecasting (2023) reports systematic manipulation of peer review. Several notices also name irrelevant or inserted references, which suggests that citation counts form part of the incentive. Publication pressure and high special-issue volumes probably amplify these weaknesses; this is my structural reading, not a motive the notice assigns to the authors.

## 5. Forensic check

No test could be run on the main article: the publisher’s page shows only the abstract, and inventing means or sample sizes would itself be fabrication. As a substitute, I audited an open-access retraction from the same search, Peng et al. (2021), “CNN-GRU-AM for Shared Bicycles Demand Forecasting” (retracted in 2023). GRIM and the too-clean test do not apply to its continuous error metrics, and the Benford gate refused the data (1.2 orders of magnitude). The terminal-digit test on 292 reported values found no departure from uniformity (χ²=13.68, p=0.13). Two consistency checks did flag issues. Table 1 does not add up for one district (24,922 total versus 246,599 effective records; a total of 249,222 would reconcile it, which suggests a typo), and seven baseline results in Table 9 repeat exact RMSE–MAE pairs from the proposed model’s tuning grid in Table 8. These observations justify a private query to the authors, not an accusation, and they are unrelated to the stated retraction reason.

## 6. Personal transfer

My thesis forecasts traffic flow from open data of Peru’s National Road Network and will probably yield several papers from one dataset, the same risk that led the authors of a 2026 traffic-flow article to retract it for overlap and undeclared data reuse. Running the lab’s tests on my own MTC file already mattered: the terminal-digit test flagged seven toll stations whose counts become all even and double in level from January 2019, a reporting change I must confirm with the MTC before modelling, and VEH_IMD uses the wrong number of days in six months. I will adopt one checkable practice: at each milestone I will archive the raw file with its checksum, code and outputs in a version-controlled repository, and keep a data-reuse register that lists every manuscript using each dataset, so that reuse is always declared. Before submission I will check each reference’s DOI and retraction status, and I will document any anomaly privately before calling it misconduct.

# References and evidence

- Springer Nature. Retraction Note to: Hybrid Grey Wolf: Bald Eagle search optimized support vector regression for traffic flow forecasting. Journal of Ambient Intelligence and Humanized Computing, 14 (Suppl 1), S393 (2023). https://doi.org/10.1007/s12652-022-04148-6

- Angayarkanni, S. A., Sivakumar, R., & Ramana Rao, Y. V. (2021). Hybrid Grey Wolf: Bald Eagle search optimized support vector regression for traffic flow forecasting. Journal of Ambient Intelligence and Humanized Computing, 12, 1293–1304. https://doi.org/10.1007/s12652-020-02182-w (retracted article).

- Crossref REST API. Retraction records for the bibliographic query “forecasting” (filter update-type:retraction), including Retraction Watch record 37834; retrieved 3 December 2026. https://api.crossref.org/works?query.bibliographic=forecasting&filter=update-type:retraction

- Springer Nature. Retraction Note: Machine learning and IoTs for forecasting prediction of smart road traffic flow. Soft Computing, 28, 941 (2024). https://doi.org/10.1007/s00500-024-10246-8

- Springer Nature. Retraction Note: A deep learning approach on short-term spatiotemporal distribution forecasting of dockless bike-sharing system. Neural Computing and Applications, 36, 15927 (2024). https://doi.org/10.1007/s00521-024-10079-4

- Hindawi. Retracted: CNN-GRU-AM for Shared Bicycles Demand Forecasting. Computational Intelligence and Neuroscience (2023). https://doi.org/10.1155/2023/9839787

- Peng, Y., Liang, T., Hao, X., Chen, Y., Li, S., & Yi, Y. (2021). CNN-GRU-AM for Shared Bicycles Demand Forecasting. Computational Intelligence and Neuroscience, 2021, 5486328. https://doi.org/10.1155/2021/5486328 (retracted; open-access full text PMC8668360, source of the values in Section 5).

- Springer Nature. Retraction Note: Spatio-temporal Dynamic Graph Convolutional Probability Sparse Attention Networks for Traffic Flow Forecasting. International Journal of Automotive Technology (2026). https://doi.org/10.1007/s12239-026-00493-z

# AI-use disclosure

I used ChatGPT (version not recorded) on 3 December 2026 to organize the required structure and prepare a first draft. I then used Claude (Anthropic, Claude Opus 5.5) on the same day to reproduce the Retraction Watch “Forecasting” search through Crossref, open the retraction notices, transcribe and cross-check the open-access tables used in Section 5, run the forensic checks in the notebook (including the audit of my MTC dataset), and revise this text to fit 600–800 words. The quotation was checked against the Springer Nature notice, and the transcribed values against two copies of the article (the PMC web page and the PMC PDF). Simulated lab results are labelled as simulated and are not attributed to any article. Every use is recorded in my prompt log. I remain responsible for checking the sources, validating the content, and approving the final submission.
