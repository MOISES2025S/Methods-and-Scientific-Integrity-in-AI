"""
NB4 · Pipeline reproducible de pronóstico de flujo vehicular · MTC Red Vial Nacional · V7
Uso:  PYTHONHASHSEED=0 python src/train.py --data data/FLUJO_VEHICULAR_MTC.xlsx --seed 42

Diseño (horizonte h = 1 mes, one-step-ahead, panel por peaje):
  objetivo    z_t = log1p(VEH_IMD_t) - log1p(VEH_IMD_{t-1})   (tasa de cambio anclada en el último mes)
  predicción  ŷ_t = expm1(log1p(y_{t-1}) + ẑ_t)
  split       TRAIN < año_valid · VALID = año_valid · TEST = año_test (por defecto, último año COMPLETO)
  selección   filtro de varianza/correlación ajustado SOLO con TRAIN; k y modelo elegidos con VALID
  test        se usa una sola vez, tras reentrenar con TRAIN+VALID
  V7          reporta las series excluidas y los valores <= 0 por peaje; Ridge y HistGB
              (early_stopping=False) son deterministas: su DE entre semillas es 0 por diseño
"""
import argparse, hashlib, json, os, random, sys, warnings
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.feature_selection import SelectKBest, f_regression
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore", category=UserWarning)

TARGET = "VEH_IMD"
KEY_CANDIDATES = ["CODIGO_PEAJE", "COD_PEAJE", "ID_PEAJE", "NOMBRE_PEAJE", "PEAJE", "UNIDAD_PEAJE"]
COVID = (pd.Timestamp("2020-03-01"), pd.Timestamp("2021-06-01"))   # se excluye solo del TRAIN
K_GRID = [6, 10, "all"]
CORR_THR = 0.95
MESES = {"ENERO": 1, "FEBRERO": 2, "MARZO": 3, "ABRIL": 4, "MAYO": 5, "JUNIO": 6, "JULIO": 7,
         "AGOSTO": 8, "SETIEMBRE": 9, "SEPTIEMBRE": 9, "OCTUBRE": 10, "NOVIEMBRE": 11, "DICIEMBRE": 12}


# ------------------------------------------------------------------ 1. Reproducibilidad
def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    if os.environ.get("PYTHONHASHSEED") is None:
        print("⚠️  PYTHONHASHSEED no fijado: ejecuta 'PYTHONHASHSEED=0 python ...'", file=sys.stderr)


def md5(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


# ------------------------------------------------------------------ 2. Carga
def load_raw(path):
    path = Path(path)
    if path.suffix.lower() in (".xlsx", ".xls"):
        df = pd.read_excel(path)
    else:
        try:
            df = pd.read_csv(path, sep=None, engine="python", encoding="utf-8")
        except UnicodeDecodeError:
            df = pd.read_csv(path, sep=None, engine="python", encoding="latin-1")
    df.columns = [str(c).strip().upper() for c in df.columns]
    drop = df.isna().all().to_numpy() & np.array([c.startswith("UNNAMED") or c == "" for c in df.columns])
    vacias = [str(c) for c in df.columns[drop]]
    df = df.loc[:, ~drop]
    sin_nombre = [c for c in df.columns if c.startswith("UNNAMED") or c == ""]
    mal = df[sin_nombre].notna().any(axis=1) if sin_nombre else pd.Series(False, index=df.index)
    df.attrs["columnas_vacias_eliminadas"] = vacias
    df.attrs["filas_desalineadas"] = df.loc[mal].astype(str).to_dict("records")      # campo extra = columnas corridas
    df = df.loc[~mal].drop(columns=sin_nombre)
    if TARGET not in df.columns:
        raise ValueError(f"El dataset debe contener {TARGET}. Columnas: {list(df.columns)}")
    return df


def to_number(s):
    """Convierte VEH_IMD detectando el formato de separadores en TODA la columna.
    '1,234.5' -> 1234.5 (miles con coma) · '1.234,5' -> 1234.5 (decimal con coma) · '1234.5' -> 1234.5"""
    if pd.api.types.is_numeric_dtype(s):
        return s.astype(float), "numérico nativo"
    s = s.astype(str).str.strip().str.replace("\u00a0", " ", regex=False)
    espacio = s.str.contains(r"\d[ ']\d{3}", na=False).any()               # '1 234' (miles con espacio)
    t = s.str.replace(r"[\s']", "", regex=True)
    t = t.mask(t.str.upper().isin(["", "NAN", "NONE", "NULL", "-"]))
    if t.str.contains(r"^-?[\d.]*,\d{1,2}$", na=False).any():
        return pd.to_numeric(t.str.replace(".", "", regex=False).str.replace(",", ".", regex=False),
                             errors="coerce"), "miles '.' / decimal ','"
    if t.str.contains(",", na=False).any():
        return pd.to_numeric(t.str.replace(",", "", regex=False), errors="coerce"), "miles ',' / decimal '.'"
    return pd.to_numeric(t, errors="coerce"), ("miles con espacio '1 234'" if espacio else "sin separador de miles")


def detect_key(df):
    return next((c for c in KEY_CANDIDATES if c in df.columns), None)


def parse_fecha(df):
    if "PERIODO" in df.columns:          # 201401 · 201401.0 · '2014-01' -> '201401'
        p = (df["PERIODO"].astype(str).str.replace(r"\.0$", "", regex=True)
             .str.replace(r"\D", "", regex=True).str[:6])
        return pd.to_datetime(p, format="%Y%m", errors="coerce")
    if {"ANIO", "MES"} <= set(df.columns):
        mes = df["MES"].astype(str).str.strip().str.upper().map(MESES)
        mes = mes.fillna(pd.to_numeric(df["MES"], errors="coerce"))
        return pd.to_datetime(dict(year=pd.to_numeric(df["ANIO"], errors="coerce"), month=mes, day=1),
                              errors="coerce")
    if "FECHA" in df.columns:
        f = pd.to_datetime(df["FECHA"], errors="coerce", dayfirst=True)
        return f.dt.to_period("M").dt.to_timestamp()
    raise ValueError("El dataset debe contener PERIODO, ANIO+MES o FECHA.")


# ------------------------------------------------------------------ 3. Auditoría de calidad (sobre datos crudos)
def audit(df, key):
    fecha = parse_fecha(df)
    y_directo = pd.to_numeric(df[TARGET], errors="coerce")
    y, formato = to_number(df[TARGET])
    malos = df.loc[y.isna() & df[TARGET].notna(), TARGET]
    nulls = df.isna().sum()
    llave = pd.DataFrame({"k": df[key].astype(str) if key else "NACIONAL", "f": fecha})
    dup_mask = llave.duplicated(keep=False)
    return {
        "filas": int(len(df)), "columnas": int(df.shape[1]),
        "columna_serie": key or "(ninguna: serie nacional)",
        "n_series": int(df[key].nunique()) if key else 1,
        "periodo_min": str(fecha.min().date()), "periodo_max": str(fecha.max().date()),
        "nulos_por_columna": {c: int(v) for c, v in nulls[nulls > 0].items()},
        "duplicados_exactos": int(df.duplicated().sum()),
        "duplicados_serie_periodo": int(llave.duplicated().sum()),   # incluye los exactos
        "fecha_invalida": int(fecha.isna().sum()),
        "duplicados_con_target_<=0": int(((y <= 0) & dup_mask).sum()),
        "duplicados_con_valores_distintos": int(pd.DataFrame({"k": llave["k"], "f": llave["f"], "y": y})[dup_mask & (y > 0)]
                                                .groupby(["k", "f"])["y"].nunique().gt(1).sum()),
        "ejemplos_duplicados_serie_periodo": pd.DataFrame({"serie": llave["k"], "fecha": llave["f"].dt.strftime("%Y-%m"),
                                                           TARGET: df[TARGET].astype(str)})[dup_mask].head(6).values.tolist(),
        "filas_desalineadas_excluidas": len(df.attrs.get("filas_desalineadas", [])),
        "ejemplos_filas_desalineadas": df.attrs.get("filas_desalineadas", [])[:4],
        "columnas_vacias_eliminadas": df.attrs.get("columnas_vacias_eliminadas", []),
        "target_nulo": int(df[TARGET].isna().sum()),
        "target_formato_detectado": formato,
        "target_no_numerico_lectura_directa": int(y_directo.isna().sum() - df[TARGET].isna().sum()),
        "target_no_numerico_tras_conversion": int(len(malos)),
        "ejemplos_no_numericos": malos.astype(str).unique()[:5].tolist(),
        "target_menor_igual_0": int((y <= 0).sum()),
        "target_menor_igual_0_por_serie_top10": {str(k): int(v) for k, v in
                                                 (y <= 0).groupby(llave["k"]).sum().sort_values(ascending=False)
                                                 .head(10).items() if v > 0},
        "target_min_max": [float(y.min()), float(y.max())],
    }


# ------------------------------------------------------------------ 4. Limpieza -> panel mensual por serie
def clean(df, key):
    df = df.drop_duplicates().copy()
    df["FECHA"] = parse_fecha(df)
    df[TARGET] = to_number(df[TARGET])[0]
    df["SERIE"] = df[key].astype(str).str.strip().str.upper() if key else "NACIONAL"
    df = df.dropna(subset=["FECHA", TARGET])
    df = df[df[TARGET] > 0]
    # duplicados serie-periodo con valores distintos -> media (cuantificados en la auditoría)
    panel = df.groupby(["SERIE", "FECHA"], as_index=False)[TARGET].mean()
    # rejilla mensual completa: los meses faltantes quedan NaN y NO se interpolan (interpolar usa el futuro)
    parts = []
    for s, g in panel.groupby("SERIE", sort=True):
        idx = pd.date_range(g["FECHA"].min(), g["FECHA"].max(), freq="MS", name="FECHA")
        parts.append(g.set_index("FECHA")[[TARGET]].reindex(idx).reset_index().assign(SERIE=s))
    return pd.concat(parts, ignore_index=True)


# ------------------------------------------------------------------ 5. Feature engineering (solo pasado: shift >= 1)
FEATURES = ["lag_1", "lag_2", "lag_3", "lag_12", "d_1", "d_12", "seas_step",
            "rm_3", "rm_12", "rs_3", "gap_12", "mes", "mes_sin", "mes_cos"]


def build_features(panel):
    p = panel.sort_values(["SERIE", "FECHA"]).reset_index(drop=True)
    p["LOGY"] = np.log1p(p[TARGET])
    g = p.groupby("SERIE")["LOGY"]
    for L in (1, 2, 3, 12, 13):
        p[f"lag_{L}"] = g.shift(L)
    roll = lambda w, f: p.groupby("SERIE")["lag_1"].transform(lambda s: getattr(s.rolling(w), f)())
    p["rm_3"], p["rm_12"], p["rs_3"] = roll(3, "mean"), roll(12, "mean"), roll(3, "std")
    p["d_1"] = p["lag_1"] - p["lag_2"]              # último cambio mensual
    p["d_12"] = p["lag_1"] - p["lag_13"]            # cambio interanual del último mes
    p["seas_step"] = p["lag_12"] - p["lag_13"]      # el mismo paso de mes un año antes
    p["gap_12"] = p["lag_1"] - p["rm_12"]           # desvío respecto de la media anual
    p["mes"] = p["FECHA"].dt.month
    p["mes_sin"] = np.sin(2 * np.pi * p["mes"] / 12)
    p["mes_cos"] = np.cos(2 * np.pi * p["mes"] / 12)
    p["Z"] = p["LOGY"] - p["lag_1"]                 # objetivo: tasa de cambio
    p["Y_NAIVE"] = np.expm1(p["lag_1"])
    p["Y_SNAIVE"] = np.expm1(p["lag_12"])
    return p.dropna(subset=FEATURES + ["Z"]).reset_index(drop=True)


# ------------------------------------------------------------------ 6. Split temporal
def temporal_split(data, valid_year, test_year, excluir_covid):
    yr = data["FECHA"].dt.year
    tr, va, te = data[yr < valid_year], data[yr == valid_year], data[yr == test_year]
    if excluir_covid:
        tr = tr[~tr["FECHA"].between(*COVID)]
    if min(len(tr), len(va), len(te)) == 0:
        raise ValueError(f"Split vacío: train={len(tr)} valid={len(va)} test={len(te)}")
    return tr.copy(), va.copy(), te.copy()


# ------------------------------------------------------------------ 7. Selección de variables (ajustada solo con TRAIN)
def feature_filter(X, z):
    cols = [c for c in X.columns if X[c].std() > 1e-8]                    # varianza ~0
    rel = X[cols].corrwith(z).abs().fillna(0.0)
    order = sorted(cols, key=lambda c: (-rel[c], c))                       # orden determinista
    corr = X[cols].corr().abs()
    keep = []
    for c in order:                                                        # redundancia |r| > umbral
        if all(corr.loc[c, k] <= CORR_THR for k in keep):
            keep.append(c)
    table = pd.DataFrame({"feature": order, "abs_corr_con_Z": [rel[c] for c in order],
                          "conservada": [c in keep for c in order]})
    return keep, table


def make_model(name, seed):
    if name == "Ridge":
        return make_pipeline(StandardScaler(), Ridge(alpha=1.0))
    if name == "RandomForest":
        return RandomForestRegressor(n_estimators=150, max_depth=10, min_samples_leaf=5,
                                     random_state=seed, n_jobs=1)
    return HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, min_samples_leaf=20,
                                         l2_regularization=1.0, early_stopping=False, random_state=seed)


MODELS = ["Ridge", "RandomForest", "HistGB"]


def pipeline(name, k, seed):
    return make_pipeline(SelectKBest(f_regression, k=k), make_model(name, seed))   # selección dentro del Pipeline


# ------------------------------------------------------------------ 8. Métricas
def mase_scale(fit_df):
    """Escala MASE por serie: MAE del naive estacional (y_t vs y_{t-12}) en el periodo de ajuste."""
    e = (fit_df[TARGET] - fit_df["Y_SNAIVE"]).abs()
    return e.groupby(fit_df["SERIE"]).mean()


def metrics(df, yhat, scale):
    y = df[TARGET].to_numpy()
    e = np.abs(y - yhat)
    s = df["SERIE"].map(scale).to_numpy()
    ok = np.isfinite(s) & (s > 0)
    dev = y - df.groupby("SERIE")[TARGET].transform("mean").to_numpy()
    return {
        "MAE": float(e.mean()),
        "RMSE": float(np.sqrt(mean_squared_error(y, yhat))),
        "MAPE_pct": float(np.mean(e / y) * 100),
        "R2_pooled": float(r2_score(y, yhat)),   # inflado por la varianza ENTRE peajes: solo en CSV, no reportar
        "R2_within": float(1 - np.sum((y - yhat) ** 2) / np.sum(dev ** 2)),   # R² intra-serie (sin varianza entre peajes)
        "MASE": float(np.mean(e[ok] / s[ok])),
    }


def reconstruct(df, z_hat):
    return np.expm1(df["lag_1"].to_numpy() + z_hat)


def evaluate(df, scale, fitted):
    rows = {"Naive (y_t-1)": df["Y_NAIVE"].to_numpy(), "SNaive (y_t-12)": df["Y_SNAIVE"].to_numpy()}
    out = {n: metrics(df, yh, scale) for n, yh in rows.items()}
    preds = dict(rows)
    for name, (k, model, cols) in fitted.items():
        preds[name] = reconstruct(df, model.predict(df[cols]))
        out[name] = {"k": k, **metrics(df, preds[name], scale)}
    mae_sn, mae_nv = out["SNaive (y_t-12)"]["MAE"], out["Naive (y_t-1)"]["MAE"]
    for n in out:
        out[n]["Skill_vs_SNaive"] = 1 - out[n]["MAE"] / mae_sn
        out[n]["Skill_vs_mejor_baseline"] = 1 - out[n]["MAE"] / min(mae_sn, mae_nv)
    return out, preds


# ------------------------------------------------------------------ 9. Una corrida reproducible
def main(seed=42, data_path="data/FLUJO_VEHICULAR_MTC.xlsx", out_dir="outputs",
         valid_year=None, test_year=None, excluir_covid=True):
    set_seed(seed)
    raw = load_raw(data_path)
    key = detect_key(raw)
    calidad = audit(raw, key)
    if calidad["target_no_numerico_tras_conversion"] > 0.01 * calidad["filas"]:
        raise ValueError(f"{calidad['target_no_numerico_tras_conversion']} valores de {TARGET} no numéricos; "
                         f"ejemplos: {calidad['ejemplos_no_numericos']}")
    panel = clean(raw, key)
    data = build_features(panel)
    # series del archivo que no llegan al modelado (p. ej., historia insuficiente para 13 rezagos completos)
    en_archivo = set(raw[key].astype(str).str.strip().str.upper()) if key else {"NACIONAL"}
    excluidas = sorted(en_archivo - set(data["SERIE"]))
    meses_validos = panel.dropna(subset=[TARGET]).groupby("SERIE")["FECHA"].nunique()
    series_info = {"en_archivo": len(en_archivo), "modeladas": int(data["SERIE"].nunique()),
                   "excluidas": {s: int(meses_validos.get(s, 0)) for s in excluidas}}   # serie -> meses válidos
    meses = panel.dropna(subset=[TARGET]).groupby(panel["FECHA"].dt.year)["FECHA"].apply(lambda f: f.dt.month.nunique())
    completos = [int(y) for y, n in meses.items() if n == 12]
    test_year = int(test_year or completos[-1])          # último año COMPLETO (un año parcial no es un test anual)
    valid_year = int(valid_year or test_year - 1)
    posteriores = data[data["FECHA"].dt.year > test_year]["FECHA"]
    tr, va, te = temporal_split(data, valid_year, test_year, excluir_covid)

    keep, relevance = feature_filter(tr[FEATURES], tr["Z"])

    # 9a. selección de k y de modelo con VALID (el TEST no se toca)
    sc_tr, val_rows, best_k = mase_scale(tr), [], {}
    for name in MODELS:
        for k in dict.fromkeys("all" if k == "all" or k >= len(keep) else k for k in K_GRID):
            m = pipeline(name, k, seed).fit(tr[keep], tr["Z"])
            r = metrics(va, reconstruct(va, m.predict(va[keep])), sc_tr)
            val_rows.append({"modelo": name, "k": k, **r})
    val_table = pd.DataFrame(val_rows).sort_values(["MAE", "modelo"]).reset_index(drop=True)
    for name in MODELS:
        best_k[name] = val_table[val_table["modelo"] == name].iloc[0]["k"]
    principal = val_table.iloc[0]["modelo"]
    val_base, _ = evaluate(va, sc_tr, {})

    # 9b. reentrenar con TRAIN+VALID y evaluar TEST una sola vez
    fit = pd.concat([tr, va])
    fitted = {n: (best_k[n], pipeline(n, best_k[n], seed).fit(fit[keep], fit["Z"]), keep) for n in MODELS}
    test_scores, preds = evaluate(te, mase_scale(fit), fitted)
    sel = fitted[principal][1].named_steps["selectkbest"]
    selected = [c for c, s in zip(keep, sel.get_support()) if s]

    # artefactos
    out = Path(out_dir) / f"seed_{seed}"
    out.mkdir(parents=True, exist_ok=True)
    (out / "calidad_datos.json").write_text(json.dumps(calidad, indent=2, ensure_ascii=False))
    relevance.to_csv(out / "relevancia_variables.csv", index=False)
    val_table.to_csv(out / "validacion_modelos.csv", index=False)
    pd.DataFrame(test_scores).T.rename_axis("modelo").reset_index().to_csv(out / "test_modelos.csv", index=False)
    te[["SERIE", "FECHA", TARGET]].assign(**{f"pred_{n}": v for n, v in preds.items()}) \
        .to_csv(out / "predicciones_test.csv", index=False)

    rnd = lambda d: {k: (round(v, 4) if isinstance(v, float) else v) for k, v in d.items() if k != "R2_pooled"}
    return {
        "seed": seed, "data_md5": md5(data_path), "out_dir": str(out),
        "split": {"train": f"<= {valid_year - 1}" + (" (sin 2020-03..2021-06)" if excluir_covid else ""),
                  "valid": valid_year, "test": test_year,
                  "excluidos_post_test": (f"{posteriores.min():%Y-%m}..{posteriores.max():%Y-%m}"
                                          if len(posteriores) else "ninguno")},
        "filas": {"train": len(tr), "valid": len(va), "test": len(te)},
        "n_series": int(data["SERIE"].nunique()),
        "series": series_info,
        "calidad": {k: calidad[k] for k in ("duplicados_exactos", "duplicados_serie_periodo", "target_nulo",
                                           "target_formato_detectado", "target_no_numerico_lectura_directa",
                                           "target_no_numerico_tras_conversion", "target_menor_igual_0",
                                           "filas_desalineadas_excluidas", "fecha_invalida",
                                           "target_menor_igual_0_por_serie_top10")},
        "features": {"creadas": len(FEATURES), "tras_filtro": len(keep), "seleccionadas": selected},
        "modelo_principal": principal, "k": best_k[principal],
        "valid_principal": rnd(val_table.iloc[0].drop(["modelo", "k"]).to_dict()),
        "valid_SNaive_MAE": round(val_base["SNaive (y_t-12)"]["MAE"], 4),
        "valid_Naive_MAE": round(val_base["Naive (y_t-1)"]["MAE"], 4),
        "test_principal": rnd({k: v for k, v in test_scores[principal].items() if k != "k"}),
        "test_SNaive": rnd(test_scores["SNaive (y_t-12)"]),
        "test_Naive": rnd(test_scores["Naive (y_t-1)"]),
    }


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/FLUJO_VEHICULAR_MTC.xlsx")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", default="outputs")
    ap.add_argument("--valid-year", type=int, default=None)
    ap.add_argument("--test-year", type=int, default=None)
    ap.add_argument("--con-covid", action="store_true", help="no excluir 2020-03..2021-06 del TRAIN")
    a = ap.parse_args()
    print(json.dumps(main(a.seed, a.data, a.out, a.valid_year, a.test_year, not a.con_covid),
                     indent=2, ensure_ascii=False))
