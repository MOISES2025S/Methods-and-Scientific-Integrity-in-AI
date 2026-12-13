"""V7 · Robustez temporal (origen móvil) y comparación pareada por peaje.

Uso:  PYTHONHASHSEED=0 python src/robustness.py --data data/raw/ARCHIVO.csv --seed 42 --n-origins 3

Para cada año de TEST t (los últimos n años completos) se repite el pipeline completo de train.py
con VALID = t-1 y TRAIN < t-1: la selección de k y de modelo vuelve a hacerse solo con VALID.
Después, con las predicciones de TEST, se compara por peaje (prueba de Wilcoxon pareada sobre el
MAE de cada peaje) el modelo principal frente al mejor baseline y frente al mejor modelo alternativo.
"""
import argparse, json, subprocess, sys
from pathlib import Path

import pandas as pd
from scipy.stats import wilcoxon

sys.path.insert(0, str(Path(__file__).resolve().parent))
import train as T  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--data", required=True)
ap.add_argument("--seed", type=int, default=42)
ap.add_argument("--n-origins", type=int, default=3)
ap.add_argument("--out", default="outputs/rolling")
ap.add_argument("--no-mlflow", action="store_true")
a = ap.parse_args()

# años completos disponibles (la misma regla que train.py)
raw = T.load_raw(a.data)
panel = T.clean(raw, T.detect_key(raw))
meses = panel.dropna(subset=[T.TARGET]).groupby(panel["FECHA"].dt.year)["FECHA"].apply(lambda f: f.dt.month.nunique())
completos = [int(y) for y, n in meses.items() if n == 12]
test_years = completos[-a.n_origins:]
print("Orígenes (años de TEST):", test_years)


def per_series_mae(pred, col):
    return (pred[T.TARGET] - pred[col]).abs().groupby(pred["SERIE"]).mean()


def paired(pred, a_col, b_col):
    """Wilcoxon pareado sobre el MAE por peaje; diferencia < 0 favorece a a_col."""
    ma, mb = per_series_mae(pred, a_col), per_series_mae(pred, b_col)
    d = (ma - mb).dropna()
    try:
        p = float(wilcoxon(d, zero_method="wilcox").pvalue) if (d != 0).any() else 1.0
    except ValueError:
        p = float("nan")
    return {"n_peajes": int(len(d)), "mediana_dif_MAE": float(d.median()),
            "pct_peajes_a_mejor": float((d < 0).mean() * 100), "p_wilcoxon": p}


rows, tests = [], []
for t in test_years:
    r = T.main(seed=a.seed, data_path=a.data, out_dir=str(Path(a.out) / f"test_{t}"),
               valid_year=t - 1, test_year=t)
    d = Path(r["out_dir"])
    tm = pd.read_csv(d / "test_modelos.csv")
    pred = pd.read_csv(d / "predicciones_test.csv")
    principal = r["modelo_principal"]
    for _, m in tm.iterrows():
        k = m.get("k", "")
        k = "" if pd.isna(k) else (str(int(float(k))) if str(k).replace(".", "", 1).isdigit() else str(k))
        rows.append({"test_year": t, "valid_year": t - 1, "modelo": m["modelo"],
                     "es_principal": m["modelo"] == principal, "k": k,
                     **{c: m[c] for c in ["MAE", "RMSE", "MAPE_pct", "R2_within", "MASE",
                                         "Skill_vs_SNaive", "Skill_vs_mejor_baseline"]}})
    base = "pred_Naive (y_t-1)" if r["test_Naive"]["MAE"] <= r["test_SNaive"]["MAE"] else "pred_SNaive (y_t-12)"
    otros = tm[~tm["modelo"].isin([principal, "Naive (y_t-1)", "SNaive (y_t-12)"])].sort_values("MAE")
    pares = [(f"pred_{principal}", base)]
    if len(otros):
        pares.append((f"pred_{principal}", f"pred_{otros.iloc[0]['modelo']}"))
    for x, y in pares:
        tests.append({"test_year": t, "A": x.replace("pred_", ""), "B": y.replace("pred_", ""), **paired(pred, x, y)})

res = pd.DataFrame(rows)
pt = pd.DataFrame(tests)
res.round(4).to_csv("results_rolling_origin.csv", index=False)
pt.round(6).to_csv("results_paired_tests.csv", index=False)

print("\nORIGEN MÓVIL · modelo principal elegido en cada VALID y evaluado una vez en su TEST")
cols = ["test_year", "modelo", "k", "MAE", "MASE", "R2_within", "Skill_vs_mejor_baseline"]
print(res[res.es_principal][cols].round(4).to_string(index=False))
prin = res[res.es_principal]
print(f"\nMASE medio {prin.MASE.mean():.4f} ± {prin.MASE.std(ddof=1):.4f} · "
      f"skill vs mejor baseline {prin.Skill_vs_mejor_baseline.mean():+.4f} ± {prin.Skill_vs_mejor_baseline.std(ddof=1):.4f} "
      f"({len(prin)} años de TEST)")
print("\nCOMPARACIÓN PAREADA POR PEAJE (Wilcoxon sobre el MAE de cada peaje; mediana < 0 favorece a A)")
print(pt.round(4).to_string(index=False))

if not a.no_mlflow:
    import mlflow
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip() or "sin-git"
    mlflow.set_tracking_uri(f"sqlite:///{Path('mlflow.db').resolve()}")
    mlflow.set_experiment("NB4_MTC_Rolling_Origin")
    for t in test_years:
        p = res[(res.test_year == t) & res.es_principal].iloc[0]
        with mlflow.start_run(run_name=f"test-{t}"):
            mlflow.log_params({"seed": a.seed, "git_commit": commit, "valid_year": t - 1, "test_year": t,
                               "modelo_principal": p["modelo"], "k": p["k"]})
            mlflow.log_metrics({f"test_{c}": float(p[c]) for c in ["MAE", "RMSE", "MAPE_pct", "R2_within", "MASE",
                                                                   "Skill_vs_mejor_baseline"]})
            mlflow.log_artifacts(str(Path(a.out) / f"test_{t}"))
print("\n✅ results_rolling_origin.csv · results_paired_tests.csv")
print(json.dumps({"test_years": test_years}, ensure_ascii=False))
