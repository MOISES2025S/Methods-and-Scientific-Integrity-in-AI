# Pipeline reproducible de flujo vehicular MTC · V7
**Reproducible MTC Traffic-Flow Pipeline · Research Methods & Scientific Integrity in AI · Sesión 5 · UNMSM**

Autor: Moisés Evangelista Gamarra · Programa de Doctorado, Universidad Nacional Mayor de San Marcos

Pronóstico mensual a un paso (h = 1 mes) del índice medio diario vehicular (`VEH_IMD`) por unidad de peaje de la Red Vial Nacional del Perú. El proyecto está construido para que cualquier persona pueda volver a ejecutarlo y obtener **el mismo número**.

> **Resumen.** En TEST 2025, HistGradientBoosting (elegido en VALID 2024 en las 30 semillas) obtiene MASE 0.4844, MAPE 5.22 % y R² dentro de cada peaje 0.7199. Es un **29.2 % mejor que el mejor baseline**, y es mejor que Naive en el 70 % de los peajes (Wilcoxon p = 0.0002). La auditoría funcional de fuga pasa los 8 controles. En origen móvil (TEST 2023, 2024 y 2025), el modelo elegido siempre supera al mejor baseline; RandomForest y HistGB, en cambio, se alternan y ninguno domina de forma estable.

---

## 1. Datos

| Campo | Valor |
|---|---|
| Fuente | Ministerio de Transportes y Comunicaciones (MTC) · Plataforma Nacional de Datos Abiertos |
| Dataset | Flujo vehicular registrado en las unidades de peaje de la Red Vial Nacional, 2014 – 2026-I |
| URL | https://www.datosabiertos.gob.pe/dataset/flujo-vehicular-registrado-en-las-unidades-de-peaje-de-la-red-vial-nacional-2014-%E2%80%93-2026-i |
| Archivo | `data/raw/Flujo_vehicular_registrado_en_peajes_2014-2026_I.csv` |
| MD5 | `bb6e20c8830af2511da8746ca42f6aa3` |
| Registros | 11,528 filas · 22 columnas · 82 peajes · enero de 2014 a marzo de 2026 |

El archivo crudo **no se publica** en este repositorio hasta confirmar las condiciones de redistribución del MTC. Descárgalo desde la URL, colócalo en `data/raw/` y verifica su huella:

```bash
md5sum data/raw/Flujo_vehicular_registrado_en_peajes_2014-2026_I.csv   # bb6e20c8830af2511da8746ca42f6aa3
```

El manifiesto completo (nombre, tamaño, MD5, SHA-256, URL y fecha de descarga) está en `data/metadata/DATA_MANIFEST.json`.

### Organización por capas

| Capa | Contenido | ¿En Git? |
|---|---|---|
| `data/raw/` | archivo fuente, sin cambios | No |
| `data/interim/` | productos intermedios de inspección | No |
| `data/processed/` | dataset listo para modelar | No |
| `data/metadata/` | manifiesto de la fuente | Sí |
| `data/quality/` | auditoría de calidad, figura del split y auditoría de fuga | Sí |
| `outputs/` | métricas y predicciones por corrida | No (registradas en MLflow) |

Es una organización local inspirada en las capas de un Data Lake; no es un despliegue en la nube.

### Calidad de datos

| Aspecto | Resultado |
|---|---|
| Formato de `VEH_IMD` | miles con espacio (`"5 543"`): 7,436 valores no se leen sin conversión y 0 quedan sin convertir |
| Filas desalineadas (campo extra) | 4, excluidas |
| Duplicados exactos | 0 |
| Duplicados por peaje y periodo | 37: 33 tienen `VEH_IMD` ≤ 0 y 4 tienen valores distintos, que se promedian |
| Valores `VEH_IMD` ≤ 0 | 838, tratados como faltantes. Los peajes con más casos son `05PE28ASOC1` y `15PE16TNA1` (53 cada uno) y `08PE28ARUM1` (52) |
| Panel limpio | 11,213 filas peaje-mes · 527 meses faltantes que **no se interpolan** |
| Filas modelables | 8,615, con los 13 rezagos completos |
| Peajes modelados | 81 de 82. Se excluye `02PE1NSNT1`, que solo tiene 13 meses válidos y no alcanza los 14 consecutivos que se necesitan |

La serie nacional y el split temporal están en `data/quality/serie_nacional_split.png`, y el informe completo en `data/quality/calidad_datos.json`.

---

## 2. Diseño del pipeline

- **Objetivo:** `z_t = log1p(y_t) − log1p(y_{t−1})`; pronóstico `ŷ_t = expm1(log1p(y_{t−1}) + ẑ_t)`. Se modela la tasa de cambio porque los árboles no extrapolan niveles.
- **Partición temporal:**

  | Conjunto | Periodo | Filas |
  |---|---|---|
  | TRAIN | 2015-02 a 2023-12, sin el periodo COVID 2020-03 a 2021-06 | 6,067 |
  | VALID | 2024 | 704 |
  | TEST | 2025, el último año completo | 763 |

  Los meses de 2026-01 a 2026-03 quedan fuera, porque 2026 todavía no es un año completo.
- **Variables (14), solo del pasado (`shift ≥ 1`):** `lag_1/2/3/12`, `d_1`, `d_12`, `seas_step`, `rm_3`, `rm_12`, `rs_3`, `gap_12`, `mes`, `mes_sin`, `mes_cos`.
- **Selección de variables:**
  - un filtro de varianza ≈ 0 y de redundancia |r| > 0.95, ajustado **solo con TRAIN**, deja 9 variables: `gap_12`, `d_1`, `rs_3`, `d_12`, `mes`, `seas_step`, `mes_sin`, `lag_1`, `mes_cos`;
  - después, `SelectKBest(k)` **dentro** del `Pipeline`, con `k ∈ {6, 10, all}`.
- **Modelos:** Ridge, RandomForest y HistGradientBoosting, frente a los baselines Naive (`y_{t−1}`) y Seasonal Naive (`y_{t−12}`).
- **Protocolo:** el modelo y `k` se eligen con VALID; luego se reentrena con TRAIN+VALID y TEST se usa **una sola vez**.
- **Métricas:** MAE, RMSE, MAPE, R² dentro de cada peaje, MASE y mejora (skill) frente al mejor baseline. El R² agrupado no se reporta, porque la diferencia de tamaño entre peajes lo infla (~0.99).

---

## 3. Auditoría funcional de fuga de información · **PASS (8/8)**

Cada control se **mide ejecutando el código**; ninguno se declara a mano. El informe está en `data/quality/data_leakage_audit.json`.

| Control | Cómo se mide | Evidencia | Resultado |
|---|---|---|---|
| A · Rejilla mensual contigua | saltos entre meses consecutivos de cada peaje | 0 saltos distintos de 1 mes | PASS |
| B · Rezagos verificados por fecha | `lag_L` frente al valor observado L meses antes | 8,615 filas verificadas por cada rezago (1, 2, 3 y 12) | PASS |
| C · Perturbación del futuro | se alteran al azar todos los valores desde 2025-01 y se comparan las variables anteriores | 7,726 filas idénticas | PASS |
| D · Orden temporal | TRAIN < VALID < TEST | 2015-02..2023-12 < 2024 < 2025 | PASS |
| D · COVID fuera de TRAIN | ninguna fila de 2020-03 a 2021-06 en TRAIN | 0 filas | PASS |
| E · Filtro de variables | años que recibe el filtro durante una ejecución espiada | 2015–2023 (solo TRAIN) | PASS |
| E · Selección de k y modelo | años que reciben los ajustes de selección | solo TRAIN (sin 2024) | PASS |
| E · TEST nunca se ajusta | años que reciben los 9 ajustes registrados | 2015–2024 (sin 2025) | PASS |

Una auditoría que pasa respalda estos controles. No prueba la ausencia de toda fuga posible en la generación de los datos del MTC.

---

## 4. Resultados · TEST 2025 · 30 semillas

Se usaron las semillas 0 a 28 y 42. Se reporta media ± DE y el semiancho del IC 95 % de la media entre semillas. En VALID, el modelo principal fue **HistGB en 30 de 30 semillas**.

| Modelo | MAE (media ± DE) | IC 95 % (±) | MASE | R² dentro | Skill vs mejor baseline | Nota |
|---|---|---|---|---|---|---|
| RandomForest | 172.45 ± 2.33 | 0.87 | 0.4543 ± 0.0026 | 0.6908 | +0.3010 | depende de la semilla |
| **HistGB (principal)** | **174.75 ± 0.00** | **0.00** | **0.4844** | **0.7199** | **+0.2916** | determinista |
| Naive (y_t−1) | 246.69 | — | 0.6125 | 0.2787 | 0.0000 | baseline |
| Ridge | 249.99 ± 0.00 | 0.00 | 0.6398 | 0.3267 | −0.0134 | determinista |
| SNaive (y_t−12) | 363.43 | — | 0.9716 | 0.2527 | −0.4732 | baseline |

**Modelo principal (HistGB, `k = all`) en TEST 2025:**

| MAE | RMSE | MAPE | R² dentro | MASE | Skill vs SNaive | Skill vs mejor baseline |
|---|---|---|---|---|---|---|
| 174.75 | 395.71 | 5.22 % | 0.7199 | 0.4844 | +0.5192 | +0.2916 |

En VALID 2024 había obtenido MAE 236.75 y MASE 0.5408.

- **Por qué la DE es 0:** Ridge y HistGB (`early_stopping=False`) no dependen de la semilla, así que su DE = 0 es una propiedad del modelo, no una prueba de robustez. Solo RandomForest varía, con una DE del MAE de 2.33 entre las 30 semillas.
- **RandomForest frente a HistGB:** RandomForest tiene un MAE medio algo menor en TEST (172.45 frente a 174.75), pero el modelo principal se eligió con VALID, como exige el protocolo, y no con TEST.

---

## 5. Robustez temporal · origen móvil (semilla 42)

Se repite todo el pipeline con cada uno de los 3 últimos años completos como TEST. En cada caso, el modelo y `k` se eligen de nuevo con el VALID del año anterior.

| TEST | VALID | Modelo elegido | k | MAE | MASE | R² dentro | Skill vs mejor baseline |
|---|---|---|---|---|---|---|---|
| 2023 | 2022 | RandomForest | 6 | 315.73 | 0.7239 | −0.1162 | +0.1031 |
| 2024 | 2023 | RandomForest | all | 267.72 | 0.5987 | 0.4755 | +0.1960 |
| 2025 | 2024 | HistGB | all | 174.75 | 0.4844 | 0.7199 | +0.2916 |

**Media de los 3 años:** MASE 0.6023 ± 0.1198 · skill vs mejor baseline +0.1969 ± 0.0943.

### Comparación pareada por peaje (Wilcoxon sobre el MAE de cada peaje)

| TEST | A (elegido) | B | Peajes | Mediana de dif. MAE (A − B) | Peajes donde A es mejor | p |
|---|---|---|---|---|---|---|
| 2023 | RandomForest | SNaive | 65 | −25.42 | 61.5 % | 0.0032 |
| 2023 | RandomForest | HistGB | 65 | −1.99 | 52.3 % | 0.3620 |
| 2024 | RandomForest | SNaive | 64 | −29.85 | 73.4 % | 0.0001 |
| 2024 | RandomForest | HistGB | 64 | +8.44 | 34.4 % | 0.0023 |
| 2025 | HistGB | Naive | 71 | −18.37 | 70.4 % | 0.0002 |
| 2025 | HistGB | RandomForest | 71 | +6.22 | 35.2 % | 0.0437 |

Una mediana negativa favorece a A. Solo entran los peajes con meses válidos en el año de TEST.

### Interpretación

1. **Frente a los baselines, el resultado es consistente.** En los tres años el modelo elegido en VALID supera al mejor baseline, tanto en el agregado (skill entre +0.10 y +0.29) como peaje por peaje (61–73 % de los peajes, p ≤ 0.0032).
2. **Entre RandomForest y HistGB no hay un ganador estable.** En 2023 no difieren (p = 0.36). En 2024 y 2025, el modelo **no** elegido en VALID fue mejor en la mayoría de los peajes (p = 0.0023 y p = 0.0437). Por eso conviene reportarlos como dos ensambles de árboles de desempeño comparable, y no afirmar que uno es superior.
3. **2023 es el año más difícil.** El MASE es más alto y el R² dentro es negativo: en ese año, el modelo explica menos variación dentro de cada peaje que su propia media anual, aunque sí reduce el MAE frente al mejor baseline. El desempeño mejora en 2024 y 2025.

Los resultados completos están en `results_rolling_origin.csv` y `results_paired_tests.csv`.

---

## 6. Cómo reproducir

```bash
git clone <URL-de-este-repositorio> && cd mtc-repro
pip install -r requirements.txt
# 1) descarga el CSV del MTC en data/raw/ y verifica su MD5 (sección 1)
DATA="data/raw/Flujo_vehicular_registrado_en_peajes_2014-2026_I.csv"
# 2) una corrida: debe dar exactamente el resultado de la sección 4
PYTHONHASHSEED=0 python src/train.py --data "$DATA" --seed 42
# 3) 30 semillas registradas en MLflow -> results_summary.csv, results_by_model.csv
PYTHONHASHSEED=0 python src/run_mlflow.py --data "$DATA" --n-seeds 30
# 4) origen móvil (3 años de TEST) y prueba pareada por peaje
PYTHONHASHSEED=0 python src/robustness.py --data "$DATA" --seed 42 --n-origins 3
```

`PYTHONHASHSEED=0` va **antes** de `python`: solo tiene efecto si se fija al arrancar el intérprete. Dos corridas con la misma semilla producen una salida idéntica; esto se verificó en el Paso 5 del notebook.

Para ver los experimentos registrados:

```bash
mlflow ui --backend-store-uri sqlite:///mlflow.db
```

También puedes ejecutar todo desde `MTC_Reproducible_Pipeline_v7.ipynb` en Google Colab (**Entorno de ejecución → Reiniciar y ejecutar todo**). El tiempo total aproximado es de 8 a 12 minutos.

### Resultado esperado (semilla 42)

```json
{
  "modelo_principal": "HistGB",
  "k": "all",
  "test_principal": {
    "MAE": 174.7465,
    "RMSE": 395.7083,
    "MAPE_pct": 5.2195,
    "R2_within": 0.7199,
    "MASE": 0.4844,
    "Skill_vs_SNaive": 0.5192,
    "Skill_vs_mejor_baseline": 0.2916
  },
  "test_Naive": {
    "MAE": 246.692,
    "RMSE": 634.9405,
    "MAPE_pct": 6.4184,
    "R2_within": 0.2787,
    "MASE": 0.6125,
    "Skill_vs_SNaive": 0.3212,
    "Skill_vs_mejor_baseline": 0.0
  }
}
```

---

## 7. Estructura del repositorio

```
mtc-repro/
├── README.md
├── MTC_Reproducible_Pipeline_v7.ipynb
├── requirements.txt
├── .gitignore
├── src/
│   ├── train.py           # pipeline: calidad → variables → selección → split → modelos → métricas
│   ├── run_mlflow.py      # N semillas en MLflow (30 por defecto): media ± DE e IC 95 %
│   └── robustness.py      # origen móvil + prueba de Wilcoxon pareada por peaje
├── data/
│   ├── metadata/DATA_MANIFEST.json
│   └── quality/           # calidad_datos.json · serie_nacional_split.png · data_leakage_audit.json
├── results_summary.csv          # modelo principal por semilla
├── results_by_model.csv         # media, DE e IC 95 % por modelo
├── results_rolling_origin.csv   # origen móvil 2023–2025
└── results_paired_tests.csv     # Wilcoxon pareado por peaje
```

### Historial de commits de la ejecución

| Commit | Contenido |
|---|---|
| `126f7b3` | Initialize reproducible MTC project (V7) |
| `9849dd0` | Add source manifest (data/metadata) |
| `acfa5e9` | Add functional data-leakage audit and data-quality figure |
| `7f957de` | Add leakage-audited MTC pipeline V7 |
| `f7aa9bf` | Add rolling-origin and paired-test runner |
| `5e98915` | Add rolling-origin results and paired tests |
| `aa1e4b4` | Add MLflow runner (N seeds, mean ± SD, 95% CI) — commit registrado en las 30 corridas de MLflow |
| `f6dd161` | Add results over 30 seeds (mean ± SD, 95% CI) |
| `8424c26` | Add pinned requirements and README V7 |

## 8. Entorno

Google Colab · Python 3.13.18 · numpy 2.4.6 · pandas 2.2.3 · scikit-learn 1.6.1 · scipy 1.16.3 · matplotlib 3.10.0 · openpyxl 3.1.5 · mlflow 3.18.1. Las versiones exactas están fijadas en `requirements.txt`.

## 9. Integridad y uso de los datos

- Los datos provienen de una fuente pública. Cada número reportado lleva el commit de Git que lo generó y la huella MD5 del archivo de entrada.
- TEST se usó una sola vez por cada origen temporal; ninguna decisión de modelado se tomó mirando TEST.
- No se publican los datos crudos ni derivados hasta confirmar la licencia y la atribución que exige el MTC.
- Para citar un resultado, indica el ID del commit (`git log --oneline`) y el MD5 de los datos.
