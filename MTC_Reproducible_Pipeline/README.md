# Reproducible MTC Traffic-Flow Pipeline (V7)

**Pipeline reproducible de flujo vehicular — MTC, Red Vial Nacional**

This repository contains the research notebook and the Python source files for a reproducible machine-learning pipeline for monthly traffic-flow forecasting using the Peruvian Ministry of Transport and Communications (MTC) toll-station dataset.

## Repository contents

- `notebooks/MTC_Reproducible_Pipeline_v6.ipynb`: original Google Colab/Jupyter workflow supplied with the project.
- `src/train.py`: data preparation, feature engineering, temporal evaluation, model selection and forecasting pipeline.
- `src/run_mlflow.py`: repeated-seed experiments and MLflow tracking.
- `src/robustness.py`: rolling-origin evaluation and paired Wilcoxon comparisons.
- `requirements.txt`: Python package dependencies.
- `CITATION.cff`: citation metadata for this software.
- `LICENSE`: MIT license (permissive reuse; retain copyright and license notice).

## Data source

Dataset: *Flujo vehicular registrado en las unidades de peaje de la Red Vial Nacional (2014–2026-I)*.

Source: https://www.datosabiertos.gob.pe/dataset/flujo-vehicular-registrado-en-las-unidades-de-peaje-de-la-red-vial-nacional-2014-%E2%80%93-2026-i

The raw dataset is not included in this repository. Download it from the official open-data source and keep it locally under `data/raw/` (or provide its path when running the scripts). Check the source's current terms and conditions before redistributing the data.

## Requirements

- Python 3.10 or newer is recommended.
- Git (for commit/version metadata).
- Dependencies listed in `requirements.txt`.

Install dependencies:

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Data format

The source file should be an `.xlsx` or `.csv` file and include:

- `VEH_IMD`: traffic-flow target variable.
- A date field: `PERIODO` (YYYYMM), `ANIO` + `MES`, or `FECHA`.
- Preferably a toll-station identifier, such as `CODIGO_PEAJE` (the pipeline also checks alternative identifier names).

Create the directory if needed:

```bash
mkdir -p data/raw
```

Place the downloaded file in `data/raw/`. Example filename used in the notebook:

```text
data/raw/FLUJO_VEHICULAR_MTC.xlsx
```

## Run the pipeline

From the repository root:

```bash
PYTHONHASHSEED=0 python src/train.py --data data/raw/FLUJO_VEHICULAR_MTC.xlsx --seed 42
```

On Windows PowerShell, set the hash seed for the current session first:

```powershell
$env:PYTHONHASHSEED="0"
python src/train.py --data data/raw/FLUJO_VEHICULAR_MTC.xlsx --seed 42
```

Run repeated-seed experiments (default: 30 seeds):

```bash
PYTHONHASHSEED=0 python src/run_mlflow.py --data data/raw/FLUJO_VEHICULAR_MTC.xlsx --n-seeds 30
```

Run rolling-origin robustness evaluation:

```bash
PYTHONHASHSEED=0 python src/robustness.py --data data/raw/FLUJO_VEHICULAR_MTC.xlsx --seed 42 --n-origins 3
```

The scripts write their results and audit outputs to the project directories described by the notebook and command-line options. Run the notebook cells in order for the complete guided workflow, including setup, data checks, Git history, audit steps and reporting.

## Reproducibility notes

- Use the same input dataset and record its version/fingerprint.
- Record the Git commit associated with each experiment.
- Keep the random seed and software environment fixed when comparing runs.
- Do not commit private data, access tokens, credentials or other sensitive information.
- The notebook includes Google Colab-specific commands and upload/download helpers; the standalone Python scripts are intended to run from a local Python environment.

## Citation

Please cite the archived release using its Zenodo DOI once a release has been published. The `CITATION.cff` file provides software citation metadata; update its version, release date and DOI after creating the release.
