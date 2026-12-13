"""V7 · Registra N semillas (30 por defecto) en MLflow y reporta media ± DE e IC 95 % de la media.
Ridge y HistGB (early_stopping=False) no dependen de la semilla: su DE = 0 es propiedad del modelo.
Uso:  PYTHONHASHSEED=0 python src/run_mlflow.py --data data/raw/ARCHIVO.csv --n-seeds 30
      PYTHONHASHSEED=0 python src/run_mlflow.py --data data/raw/ARCHIVO.csv --seeds 0,1,2,3,42   (lista explícita)
"""
import argparse, math, subprocess, sys
from pathlib import Path

import mlflow
import pandas as pd
from scipy.stats import t as t_dist

sys.path.insert(0, str(Path(__file__).resolve().parent))
from train import main  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--data", default="data/FLUJO_VEHICULAR_MTC.xlsx")
ap.add_argument("--seeds", default="", help="lista explícita, p. ej. 0,1,2,3,42 (tiene prioridad sobre --n-seeds)")
ap.add_argument("--n-seeds", type=int, default=30, help="número de semillas: 42 + 0, 1, 2, ... hasta completar N")
ap.add_argument("--out", default="outputs")
a = ap.parse_args()
if a.seeds.strip():
    SEEDS = [int(s) for s in a.seeds.split(",")]
else:
    SEEDS = sorted({42, *[s for s in range(a.n_seeds) if s != 42][:a.n_seeds - 1]})
if len(SEEDS) < 2:
    raise ValueError("Se necesitan al menos 2 semillas para estimar la DE.")
print(f"Semillas ({len(SEEDS)}):", SEEDS)

commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"],
                        capture_output=True, text=True).stdout.strip() or "sin-git"
mlflow.set_tracking_uri(f"sqlite:///{Path('mlflow.db').resolve()}")
mlflow.set_experiment("NB4_MTC_Traffic_Forecasting")

principal_rows, model_rows = [], []
for seed in SEEDS:
    with mlflow.start_run(run_name=f"seed-{seed}"):
        r = main(seed=seed, data_path=a.data, out_dir=a.out)
        mlflow.log_params({"seed": seed, "git_commit": commit, "data_md5": r["data_md5"],
                           "modelo_principal": r["modelo_principal"], "k": r["k"],
                           "split_train": r["split"]["train"], "valid_year": r["split"]["valid"],
                           "test_year": r["split"]["test"], "features": ",".join(r["features"]["seleccionadas"])})
        mlflow.log_metrics({f"valid_{k}": v for k, v in r["valid_principal"].items()})
        mlflow.log_metrics({f"test_{k}": v for k, v in r["test_principal"].items()})
        mlflow.log_metric("test_SNaive_MAE", r["test_SNaive"]["MAE"])
        mlflow.log_artifacts(r["out_dir"])
        principal_rows.append({"seed": seed, "modelo": r["modelo_principal"], "k": r["k"],
                               "git_commit": commit, **{f"test_{k}": v for k, v in r["test_principal"].items()}})
        model_rows.append(pd.read_csv(Path(r["out_dir"]) / "test_modelos.csv").assign(seed=seed))

per_seed = pd.DataFrame(principal_rows)
per_seed.to_csv("results_summary.csv", index=False)

by_model = pd.concat(model_rows)
cols = ["MAE", "RMSE", "MAPE_pct", "MASE", "R2_within", "Skill_vs_SNaive", "Skill_vs_mejor_baseline"]
agg = by_model.groupby("modelo")[cols].agg(["mean", lambda s: s.std(ddof=1)])
agg.columns = [f"{c}_{'mean' if s == 'mean' else 'sd'}" for c, s in agg.columns]
n = len(SEEDS)
t_crit = float(t_dist.ppf(0.975, n - 1))
for c in cols:   # IC 95 % de la media entre semillas (semiancho): t_{0.975, n-1} · DE / √n
    agg[f"{c}_ci95"] = t_crit * agg[f"{c}_sd"] / math.sqrt(n)
agg = agg.sort_values("MAE_mean")
agg.round(4).to_csv("results_by_model.csv")

print("\nMODELO PRINCIPAL POR SEMILLA (elegido en VALID, evaluado una vez en TEST)")
print(per_seed.to_string(index=False))
print("\nSELECCIÓN EN VALID · veces que cada modelo fue el principal:", per_seed["modelo"].value_counts().to_dict())
print(f"\nTEST POR MODELO · media ± DE [IC 95 % de la media] sobre {n} semillas")
for m, row in agg.iterrows():
    det = "  (determinista: no usa la semilla)" if row.MAE_sd == 0 and not m.startswith(("Naive", "SNaive")) else ""
    print(f"  {m:18s} MAE {row.MAE_mean:9.2f} ± {row.MAE_sd:6.2f} [±{row.MAE_ci95:5.2f}] | MASE {row.MASE_mean:.4f} ± {row.MASE_sd:.4f}"
          f" | R²within {row.R2_within_mean:.4f} | skill vs mejor baseline {row.Skill_vs_mejor_baseline_mean:+.4f}{det}")
# REPORTAR UN SOLO MODELO: el elegido en VALID con más frecuencia (no mezclar modelos entre semillas)
elegido = per_seed["modelo"].value_counts().sort_index().idxmax()
veces = int((per_seed["modelo"] == elegido).sum())
if veces < len(SEEDS):
    print(f"\n⚠️  La selección en VALID varió entre semillas: {per_seed['modelo'].value_counts().to_dict()}")
row = agg.loc[elegido]
print(f"\nREPORTA ESTO · {elegido} (elegido en {veces}/{len(SEEDS)} semillas) · TEST {len(SEEDS)} semillas:")
print(f"  MASE {row.MASE_mean:.4f} ± {row.MASE_sd:.4f} · R² within {row.R2_within_mean:.4f} ± {row.R2_within_sd:.4f} · "
      f"skill vs mejor baseline {row.Skill_vs_mejor_baseline_mean:+.4f} ± {row.Skill_vs_mejor_baseline_sd:.4f} · "
      f"MAE {row.MAE_mean:.2f} ± {row.MAE_sd:.2f} (IC 95 % de la media ±{row.MAE_ci95:.2f}) · MAPE {row.MAPE_pct_mean:.2f}%")
if row.MAE_sd == 0:
    print(f"  ℹ️  {elegido} es determinista: DE = 0 entre semillas por diseño. La robustez temporal se reporta en el Paso 6B.")
