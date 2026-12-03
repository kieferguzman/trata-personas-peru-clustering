# Density-based clustering of human trafficking patterns in Peru (2017–2022)

Code and derived data for the article:

> Serafin-Murga E, Guzman-Veliz K, Sánchez-Garcés J, Saboya Rios N. *An Intelligent Density-Based Clustering Model for Segmenting and Interpreting Prevalent Patterns of Human Trafficking in Peru*. Submitted to *Discover Artificial Intelligence* (Springer Nature).

The workflow integrates 3,460 human trafficking complaints recorded by the Peruvian National Police (PNP, 2017–2022) with district-level socioeconomic and basic-service access indicators for 204 districts. It compares DBSCAN, HDBSCAN and OPTICS using the density-based clustering validation index (DBCV) and profiles the resulting clusters.

- **Archived version (Zenodo):** https://doi.org/10.5281/zenodo.22457432
- **Source code (GitHub):** https://github.com/kieferguzman/trata-personas-peru-clustering

## Repository contents

| Path | Description |
|---|---|
| `limpieza_data.ipynb` | Cleans the PNP complaint records, pivots them from long to wide format (86 categories) and attaches district population |
| `desagregar_distritos_concatenadas.ipynb` | Distributes complaints from police divisions covering several districts proportionally to population |
| `clustering.ipynb` | Builds the 38-variable dataset, scales it (RobustScaler), runs DBSCAN / HDBSCAN / OPTICS, computes DBCV, profiles clusters, sub-clusters the noise component, exports figures and the QGIS table, and runs the group comparisons: Mann–Whitney U, Kruskal–Wallis and IndVal (9,999 permutations, seed 42) with Benjamini–Hochberg and Holm corrections |
| `analisis_distribucion.ipynb` | Shapiro–Wilk normality tests and Kruskal–Wallis tests across the final groups |
| `figuras_articulo.py` | Generates Figs. 3–7 of the article from `data/` as 600 dpi TIFF plus EPS and PDF (`python figuras_articulo.py`) |
| `figuras/` | Output of `figuras_articulo.py` |
| `data/resultado_clustering_final.xlsx` | Derived dataset (see below) |
| `data/csv/` | The same six sheets as UTF-8 CSV files |
| `data/raw/` | Not included: place the raw files here before running the notebooks (see below) |
| `salidas/` | Not included: created when the notebooks run |
| `requirements.txt` | Python dependencies |

### Derived dataset (`data/resultado_clustering_final.xlsx`)

| Sheet | Rows | Content |
|---|---|---|
| `matriz_escalada` | 204 | The 38 variables scaled with RobustScaler, plus the DBSCAN label |
| `datos_sin_escalar` | 204 | The 38 variables in their original units |
| `clusters_por_distrito` | 204 | Cluster labels from DBSCAN, HDBSCAN and OPTICS (`-1` = noise) |
| `grupos_finales` | 204 | Final typology of seven groups (C0, C1, SC0–SC3, individual atypical hotspots) |
| `comparativa_algoritmos` | 3 | Best configuration, number of clusters, noise (%) and DBCV per algorithm |
| `variable_dictionary` | 38 | Description, unit and source of each variable |

Districts are identified by `ubigeo`, the six-digit INEI geographic code. Keep it as text so leading zeros are preserved.

## Raw data sources

The raw files are not redistributed here. They are publicly available from the original providers:

| File expected by the notebooks | Content | Source |
|---|---|---|
| `data_denuncias.xlsx` | Human trafficking complaints (PNP), 2017–2022 | Ministry of the Interior (MININTER) open data portal |
| `UBIGEO_POBLACION.xlsx` (sheet `Distrital`) | District population, 2020 | National Institute of Statistics and Informatics (INEI) |
| `data_cetplan.xlsx` (sheets `cetplan`, `data_accesibilidad`) | Socioeconomic and accessibility indicators | National Center for Strategic Planning (CEPLAN) |

## How to reproduce

1. Install Python 3.14 and the dependencies:

   ```bash
   python -m venv .venv
   source .venv/bin/activate        # Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Download the raw files listed above into `data/raw/`, keeping the file names shown.
3. Start Jupyter from the repository root (`jupyter lab`) so the relative paths work. All outputs are written to `salidas/`.
4. Run the notebooks in this order:

   1. `limpieza_data.ipynb` → `salidas/denuncias_procesado_final.xlsx`
   2. `desagregar_distritos_concatenadas.ipynb` → `salidas/denuncias_distrital_final_ubigeo.xlsx`
   3. `clustering.ipynb` → `salidas/dataset_clustering_final.xlsx`, `resultado_clustering_final.xlsx`, `subclustering_ruido.xlsx`, `tabla_para_qgis.csv`, `resultados_estadisticos.xlsx`, `figuras/`
   4. `analisis_distribucion.ipynb` → normality and Kruskal–Wallis results

Figs. 3–7 can be regenerated directly from the derived dataset with `python figuras_articulo.py`, which does not need the raw files. Fig. 1 is a diagram and Figs. 2, 8 and 9 are maps.

Random procedures use a fixed seed (`random_state = 42`). Maps were produced in QGIS by joining `tabla_para_qgis.csv` to the official INEI district boundaries on `ubigeo`.

## Use of generative AI

The code was developed with the assistance of Claude (Anthropic). The authors reviewed and validated all code and results against the original data.

## License

- Code: MIT License (see `LICENSE`).
- Derived data: Creative Commons Attribution 4.0 International (CC BY 4.0).

## How to cite

Serafin Murga E, Guzman Veliz KS, Sanchez Garces JA, Saboya Rios N. Density-based clustering of human trafficking patterns in Peru (2017–2022) [dataset and code]. Zenodo; 2026. https://doi.org/10.5281/zenodo.22457432

## Contact

Elvis Serafin-Murga, Universidad Peruana Unión, Lima, Peru · elvisserafin@upeu.edu.pe · ORCID [0009-0008-9869-1685](https://orcid.org/0009-0008-9869-1685)
