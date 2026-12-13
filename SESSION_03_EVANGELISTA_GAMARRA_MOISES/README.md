# SESSION 03

## Research Protocol

### A Reproducible Trustworthy Artificial Intelligence Framework for Traffic-Flow Forecasting Using Open Data from Peru's National Road Network

**Academic program:** UNMSM Doctoral Program in Deep Technologies\
**Course:** Research Methods and Scientific Integrity in AI and Advanced
Technologies\
**Document type:** Doctoral Research Protocol\
**Research period:** 6 September 2026 -- 5 September 2029

------------------------------------------------------------------------

## 1. Research overview

This research proposes and evaluates a reproducible Trustworthy
Artificial Intelligence (AI) Framework for forecasting traffic flow
using open data from Peru's National Road Network. The central concern
is that predictive accuracy alone does not guarantee that a forecasting
workflow can be reproduced, traced, explained, or trusted when traffic
conditions change.

Following **Design Science Research (DSR)**, the study designs a
computational artifact that integrates data-quality assessment,
reproducible feature engineering, temporal validation, forecasting
models, uncertainty quantification, explainability, and robustness
analysis. The artifact will be evaluated empirically using monthly toll
records from the Ministry of Transport and Communications (MTC).

The Framework will be compared with a conventional forecasting workflow
and a seasonal naïve baseline. The intended contribution combines a
tested computational artifact with reusable design knowledge for more
reliable and reproducible traffic-flow forecasting.

## 2. Research problem and gap

Traffic-flow forecasts can support transportation planning, toll-plaza
operation, and road-network management. However, predictive studies do
not always integrate data traceability, uncertainty, explainability,
robustness, and protection against data leakage within a single
workflow.

The research addresses the gap between obtaining accurate forecasts and
establishing whether those forecasts can be independently verified and
trusted when data or traffic conditions change.

**Research gap:** existing forecasting methods, Trustworthy AI
principles, reproducibility practices, explainability techniques, and
data-governance principles are often treated separately. This research
investigates their integration into one empirically evaluated and
reproducible framework for traffic-flow forecasting using Peruvian open
data.

## 3. Research questions

**General research question**

How can a reproducible Trustworthy AI Framework make Peru's traffic
forecasts more reliable?

**Specific research questions**

-   **RQ1:** How can data quality and traceability be integrated into a
    reproducible traffic-flow forecasting workflow?
-   **RQ2:** How does the Framework perform under temporal validation,
    relative to the conventional workflow and the seasonal naïve
    baseline?
-   **RQ3:** How robust is the Framework when the temporal distribution
    of traffic flow shifts?
-   **RQ4:** How can explainability and uncertainty quantification
    support trustworthy traffic-flow forecasting?

## 4. Hypotheses

The protocol defines four hypotheses for the experimental evaluation:

-   **H1:** The proposed Framework achieves lower forecasting error than
    the conventional workflow, measured by MASE with respect to the
    seasonal naïve baseline under temporal validation.
-   **H2:** The proposed Framework achieves higher reproducibility and
    traceability than the conventional workflow, evidenced by an
    independent reproduction attempt and complete data-to-result
    lineage.
-   **H3:** The proposed Framework maintains more stable forecasting
    performance during periods of temporal distribution shift.
-   **H4:** Integrating explainability and uncertainty quantification
    improves the interpretability and reliability of the forecasting
    Framework.

The protocol specifies a significance level of 0.05 wherever a
statistical test applies. Hypotheses must be defined before examining
test data.

## 5. Research objectives

**General objective**

By September 2029, design, develop, and validate a reproducible
Trustworthy AI Framework for traffic-flow forecasting using MTC open
toll-flow data, and determine through temporal validation, robustness
analysis, and an independent reproduction attempt whether it improves on
a conventional forecasting workflow.

**Specific objectives**

1.  **Data quality and traceability --- September 2027:** assess the
    quality, completeness, and traceability of MTC toll records from
    2014 to the first quarter of 2026, and develop a reproducible,
    leakage-free data and feature-engineering pipeline. Evidence
    includes the share of missing and inconsistent records detected and
    treated, and documented lineage for every derived feature.
2.  **Forecasting performance --- April 2028:** compare the proposed
    Framework against the conventional workflow and seasonal naïve
    baseline under temporal validation. MASE is the primary metric; MAE,
    RMSE, and MAPE are secondary metrics.
3.  **Robustness and uncertainty --- July 2028:** evaluate performance
    during distribution shifts, including holidays, road blockades, and
    the COVID-19 period, and quantify uncertainty through changes in
    MASE and empirical coverage of 80% and 95% prediction intervals.
4.  **Trustworthiness and independent reproduction --- February 2029:**
    evaluate SHAP-based explainability, data-to-result traceability, and
    an independent reproduction attempt. Evidence includes
    feature-attribution stability across validation windows and
    agreement between original and reproduced results.

## 6. Research paradigm and methodology

The study adopts a **pragmatist philosophical position** and **Design
Science Research** as its main methodology. The central contribution is
a computational artifact: the Reproducible Trustworthy AI Framework. Its
value will be assessed by whether it works in practice and addresses the
identified research problem.

The DSR process includes:

1.  Problem identification and motivation.
2.  Definition of solution objectives.
3.  Design and development of the artifact.
4.  Demonstration.
5.  Evaluation.
6.  Communication.

The process is iterative, particularly between development and
evaluation.

The experimental evaluation uses temporal validation to preserve
chronological order and prevent models from accessing future
information.

## 7. Dataset and forecasting models

**Dataset source:** Ministry of Transport and Communications (MTC),
Peru.

**Dataset:** *Flujo Vehicular Registrado en las Unidades de Peaje de la
Red Vial Nacional (2014--2026 I Trimestre)*, published through the
National Open Data Portal of the Peruvian Government.

The protocol proposes comparing:

-   Seasonal naïve baseline.
-   Classical time-series models, including ARIMA-type approaches.
-   Gradient Boosting models: XGBoost, LightGBM, and CatBoost.
-   Deep Learning models when computationally feasible.

All models are intended to use the same temporal splits and test
observations to ensure a fair comparison. The protocol specifies
training with data through December 2023, testing from January 2024 to
March 2026, and model selection through rolling-origin evaluation within
the training period.

## 8. Evaluation dimensions and metrics

  -----------------------------------------------------------------------
  Dimension               Evidence                Purpose
  ----------------------- ----------------------- -----------------------
  Predictive performance  MASE, MAE, RMSE, MAPE   Assess forecast quality

  Uncertainty             Prediction intervals    Quantify uncertainty
                          and empirical coverage  

  Robustness              Performance under       Assess stability when
                          distribution shift      conditions change

  Reproducibility         Independent             Test whether results
                          reproduction            can be reproduced

  Traceability            Data-to-result lineage  Audit the workflow

  Explainability          SHAP                    Explain model behavior

  Data quality            Quality and missingness Support reliable data
                          checks                  use
  -----------------------------------------------------------------------

MASE is the primary accuracy metric because it is scale-free and
compares forecasts against a naïve reference. MAE, RMSE, and MAPE are
also reported; MAPE is interpreted cautiously when traffic volumes are
low.

## 9. Data leakage and reproducibility

The protocol identifies potential leakage sources in time-series machine
learning, including:

-   Temporal leakage.
-   Train-test contamination.
-   Preprocessing leakage.
-   Feature leakage.
-   Leakage introduced through imputation or feature selection.

The workflow is designed to preserve chronological order, use temporal
validation, document missing-data treatment, and maintain traceability
from source records to derived features and results.

The study distinguishes:

-   **Repeatability:** the same team obtains comparable results under
    the same conditions.
-   **Reproducibility:** a different team obtains the same result using
    the artifacts released with the study.
-   **Replicability:** another team independently applies the
    methodology under a different setup.

An independent reproduction attempt by a third party is included in the
research plan.

## 10. Explainability, uncertainty, and distribution shift

SHAP will be used to explain individual predictions and feature
contributions. SHAP values will not be interpreted as causal evidence.
Because lag and rolling-average features may be correlated, attribution
stability across temporal validation windows will be examined.

The Framework will also assess distribution shifts associated with
holidays, road closures, strikes, blockades, special events, and
atypical periods such as COVID-19. These episodes will be detected,
flagged, evaluated for their effect on performance, and reported.

Prediction intervals will be evaluated through empirical coverage, with
nominal levels of 80% and 95%.

## 11. Trustworthy AI and data governance

The protocol uses the following guiding frameworks and principles:

-   **NIST AI Risk Management Framework (AI RMF 1.0):** risk management
    and trustworthy AI characteristics.
-   **European Commission Ethics Guidelines for Trustworthy AI:**
    reliability, robustness, explainability, transparency, uncertainty
    communication, and human oversight.
-   **FAIR principles:** Findable, Accessible, Interoperable, and
    Reusable data.
-   **TRIPOD+AI:** transparent reporting of prediction models.

Data provenance, source versions, metadata, missing-data treatment,
storage, access, and the conditions for releasing code and derived data
are included in the governance plan. Data and derivatives will only be
released when the original source terms permit it.

## 12. Ethical considerations

The study uses official open data aggregated by toll unit and month and
does not plan direct contact with human participants or use personal
information. The protocol nevertheless recognizes potential harm if
unreliable or poorly explained forecasts inform decisions about toll
operations, road maintenance, or public investment.

The Framework is intended to report uncertainty and limitations
alongside forecasts and not to present SHAP attributions as causal
evidence.

The protocol states that the study will be submitted to the
corresponding UNMSM ethics committee before data processing begins. It
also refers to Peru's National Code of Scientific Integrity, approved
through CONCYTEC Resolution No. 028-2024-CONCYTEC-P.

**Important:** this README describes the protocol's planned ethical
review; it is not evidence that ethics approval has already been
granted.

## 13. Expected results and contributions

The protocol defines five verifiable expected outputs:

1.  A documented data-quality and traceability pipeline with lineage for
    every derived feature.
2.  A comparison against the conventional workflow and seasonal naïve
    baseline; a mean MASE below 1.0 is specified as improvement over the
    naïve reference.
3.  Prediction intervals whose empirical coverage remains within five
    percentage points of nominal 80% and 95% levels.
4.  An independent reproduction that recovers primary metrics within
    ±0.01 of the reported MASE.
5.  An open-source code repository with versioned, citable datasets,
    subject to the source data's licensing conditions.

The intended doctoral contribution combines the artifact, empirical
evidence that supports or refutes the hypotheses, and reusable design
knowledge.

## 14. Research timeline

The protocol covers **36 months**, from **6 September 2026 to 5
September 2029**.

  -----------------------------------------------------------------------
  Research phase                      Planned period
  ----------------------------------- -----------------------------------
  Literature review and research      Sep 2026 -- Feb 2027
  protocol                            

  Ethics review and approval          Oct 2026 -- Feb 2027

  Data acquisition, quality           Mar 2027 -- Jun 2027
  assessment, and preparation         

  Reproducible data pipeline and      Apr 2027 -- Sep 2027
  feature engineering                 

  Baselines, forecasting models, and  Jul 2027 -- Feb 2028
  experimental pipeline               

  Temporal validation and performance Nov 2027 -- Apr 2028
  evaluation                          

  Distribution shift, robustness, and Feb 2028 -- Jul 2028
  uncertainty                         

  Explainability and Trustworthy AI   May 2028 -- Sep 2028
  analysis                            

  Framework integration and           Aug 2028 -- Dec 2028
  reproducibility assessment          

  Independent reproduction and final  Nov 2028 -- Feb 2029
  evaluation                          

  Thesis writing, results             Jan 2029 -- May 2029
  integration, and publications       

  Knowledge transfer to MTC           Mar 2029 -- Jul 2029

  Final thesis, submission, defense,  May 2029 -- Sep 2029
  and publication preparation         
  -----------------------------------------------------------------------

The protocol includes a 25--30% time buffer distributed across the
phases. The budget categories include computing and cloud resources,
data storage, software and services, publication fees, conference
attendance, and other research expenses.

## 15. References and guiding literature

The protocol cites the following principal sources:

1.  Carianni, A., & Gemma, A. (2025). *Overview of Traffic Flow
    Forecasting Techniques.* IEEE Open Journal of Intelligent
    Transportation Systems, 6, 848--882.
    https://doi.org/10.1109/OJITS.2025.3580802
2.  Tabassi, E. (2023). *Artificial Intelligence Risk Management
    Framework (AI RMF 1.0).* NIST. https://doi.org/10.6028/NIST.AI.100-1
3.  Pineau, J., et al. (2021). *Improving reproducibility in machine
    learning research.* Journal of Machine Learning Research, 22(164),
    1--20.
4.  Kapoor, S., & Narayanan, A. (2023). *Leakage and the reproducibility
    crisis in machine-learning-based science.* Patterns, 4(9), 100804.
5.  Hevner, A. R., et al. (2004). *Design science in information systems
    research.* MIS Quarterly, 28(1), 75--105.
6.  Peffers, K., et al. (2007). *A design science research methodology
    for information systems research.* Journal of Management Information
    Systems, 24(3), 45--77.
7.  Gregor, S., & Hevner, A. R. (2013). *Positioning and presenting
    design science research for maximum impact.* MIS Quarterly, 37(2),
    337--355.
8.  Collins, G. S., et al. (2024). *TRIPOD+AI statement.* BMJ, 385,
    e078378.
9.  Lundberg, S. M., & Lee, S.-I. (2017). *A unified approach to
    interpreting model predictions.* NeurIPS.
10. Wilkinson, M. D., et al. (2016). *The FAIR Guiding Principles for
    scientific data management and stewardship.* Scientific Data, 3,
    160018.
11. Doran, G. T. (1981). *There's a S.M.A.R.T. way to write management's
    goals and objectives.* Management Review, 70(11), 35--36.
12. Ministerio de Transportes y Comunicaciones (MTC). *Flujo Vehicular
    Registrado en las Unidades de Peaje de la Red Vial Nacional
    (2014--2026 I Trimestre).* Portal Nacional de Datos Abiertos.
13. Afandizadeh, S., et al. (2024). *Deep Learning Algorithms for
    Traffic Forecasting: A Comprehensive Review and Comparison with
    Classical Ones.* Journal of Advanced Transportation, 2024, 9981657.
    https://doi.org/10.1155/2024/9981657
14. Hyndman, R. J., & Koehler, A. B. (2006). *Another look at measures
    of forecast accuracy.* International Journal of Forecasting, 22(4),
    679--688. https://doi.org/10.1016/j.ijforecast.2006.03.001
15. High-Level Expert Group on Artificial Intelligence. (2019). *Ethics
    Guidelines for Trustworthy AI.* European Commission.
16. CONCYTEC. (2024). *Código Nacional de la Integridad Científica.*
    Resolución de Presidencia N.° 028-2024-CONCYTEC-P.

------------------------------------------------------------------------

## Folder contents

This folder should contain the Session 03 Research Protocol and its
supporting materials, such as:

-   `Session3_Research_Protocol_EVANGELISTA_GAMARRA_MOISES.docx`
-   `README.md`
-   Supplementary figures, tables, and references, when applicable.

**Document status:** This README summarizes the research protocol and
its planned methodology, objectives, expected outputs, and timeline.
Planned activities and expected results should not be interpreted as
completed experimental findings or institutional approvals.
