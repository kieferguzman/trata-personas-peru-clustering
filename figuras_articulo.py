"""
Genera las Figuras 3 a 7 del artículo con las especificaciones de Discover Artificial Intelligence:
TIFF a 600 dpi (LZW), EPS y PDF vectoriales, fuente Arial de 8 a 10 pt al tamaño final de impresión.

Uso:  python figuras_articulo.py
Entrada: data/resultado_clustering_final.xlsx
Salida:  figuras/Fig3.tif, Fig3.eps, Fig3.pdf, ... Fig7.*

Las Figuras 1 (diagrama), 2, 8 y 9 (mapas en QGIS) no se generan con Python.
"""
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch
from sklearn.cluster import DBSCAN
from sklearn.decomposition import PCA
from sklearn.neighbors import NearestNeighbors

BASE = Path(__file__).resolve().parent
ENTRADA = BASE / 'data' / 'resultado_clustering_final.xlsx'
SALIDA = BASE / 'figuras'
SALIDA.mkdir(exist_ok=True)

MM = 1 / 25.4                      # Springer: 84 mm (1 columna), 129 mm (1.5), 174 mm (2 columnas)
AZUL, NARANJA, ROJO, GRIS = '#4C72B0', '#DD8452', '#C44E52', '#9E9E9E'
COLORES_GRUPO = {'C0': '#66C2A5', 'C1': '#FC8D62', 'SC0': '#8DA0CB', 'SC1': '#E78AC3',
                 'SC2': '#A6D854', 'SC3': '#FFD92F', 'Hotspots': '#E5C494'}
ORDEN_GRUPOS = list(COLORES_GRUPO)

mpl.rcParams.update({
    'font.family': 'Arial', 'font.size': 9, 'axes.labelsize': 9, 'xtick.labelsize': 8,
    'ytick.labelsize': 8, 'legend.fontsize': 8, 'axes.linewidth': 0.8, 'lines.linewidth': 1.2,
    'pdf.fonttype': 42, 'ps.fonttype': 42,   # fuentes incrustadas como TrueType
})


def aclarar(color, fraccion):
    """Mezcla un color con blanco (sin transparencia, para que el EPS se vea igual que el TIFF)."""
    rgb = np.array(mpl.colors.to_rgb(color))
    return tuple(rgb + (1 - rgb) * fraccion)


def guardar(fig, nombre):
    for ext, kw in [('tif', {'dpi': 600, 'pil_kwargs': {'compression': 'tiff_lzw'}}),
                    ('eps', {}), ('pdf', {})]:
        fig.savefig(SALIDA / f'{nombre}.{ext}', bbox_inches='tight', **kw)
    plt.close(fig)
    print('Guardado:', nombre)


# --- Datos y grupos -------------------------------------------------------------------------
X = pd.read_excel(ENTRADA, sheet_name='datos_sin_escalar', dtype={'ubigeo': str})
escalada = pd.read_excel(ENTRADA, sheet_name='matriz_escalada', dtype={'ubigeo': str}).set_index('ubigeo')
cols_features = [c for c in X.columns if c not in ('ubigeo', 'distrito_oficial')]
X_num = escalada[cols_features]                       # 204 x 38, escalada con RobustScaler
labels_dbscan = DBSCAN(eps=3.619, min_samples=5).fit_predict(X_num)

# Sub-clustering del ruido (Sección 4.4): eps = 7.893, min_samples = 4
ruido = labels_dbscan == -1
sub = np.full(len(X), np.nan)
sub[ruido] = DBSCAN(eps=7.893, min_samples=4).fit_predict(X_num[ruido])

grupo = np.where(labels_dbscan == 0, 'C0', np.where(labels_dbscan == 1, 'C1', ''))
for s in range(4):
    grupo = np.where(sub == s, f'SC{s}', grupo)
grupo = np.where(sub == -1, 'Hotspots', grupo)
X['grupo'] = grupo
assert X['grupo'].value_counts().reindex(ORDEN_GRUPOS).tolist() == [85, 5, 63, 9, 5, 3, 34]


# --- Fig. 3: gráfico de k-distancias --------------------------------------------------------
k = 5
distancias, _ = NearestNeighbors(n_neighbors=k).fit(X_num).kneighbors(X_num)
k_dist = np.sort(distancias[:, -1])
eps = 3.62
x_eps = np.searchsorted(k_dist, eps)

fig, ax = plt.subplots(figsize=(129 * MM, 88 * MM))
ax.axhspan(np.percentile(k_dist, 5), np.percentile(k_dist, 75), color='#E0E0E0', lw=0,
           label='Explored range (percentiles 5–75)', zorder=0)
ax.plot(k_dist, color=AZUL, lw=1.4, zorder=2)
ax.axhline(eps, color=ROJO, ls='--', lw=0.9, zorder=1)
ax.plot(x_eps, eps, 'o', color=ROJO, ms=6, label=f'Adopted eps = {eps:.2f}', zorder=3)
ax.set_yscale('log')
ax.set_xlabel('Points sorted by distance (index)')
ax.set_ylabel('Distance to the 5th nearest neighbor')
ax.grid(True, ls='--', lw=0.5, color='#D9D9D9', zorder=0)
ax.legend(loc='upper left', frameon=False)
guardar(fig, 'Fig3')


# --- Fig. 4: proyección PCA de la partición DBSCAN -----------------------------------------
pca = PCA(n_components=2, random_state=42)
coords = pca.fit_transform(X_num)
var = pca.explained_variance_ratio_ * 100

fig, ax = plt.subplots(figsize=(129 * MM, 120 * MM))
estilos = [(-1, 'Noise', dict(marker='x', color=GRIS, s=22, linewidths=1.0)),
           (0, 'Cluster 0', dict(marker='o', color=NARANJA, s=40, edgecolors='black', linewidths=0.5)),
           (1, 'Cluster 1', dict(marker='^', color=AZUL, s=48, edgecolors='black', linewidths=0.5))]
for etiqueta, nombre, estilo in estilos:
    m = labels_dbscan == etiqueta
    ax.scatter(coords[m, 0], coords[m, 1], label=f'{nombre} (n={m.sum()})', zorder=3, **estilo)
ax.set_xlabel(f'PC1 ({var[0]:.1f}%)')
ax.set_ylabel(f'PC2 ({var[1]:.1f}%)')
ax.grid(True, ls='--', lw=0.5, color='#D9D9D9', zorder=0)
ax.legend(loc='upper right', frameon=False)
guardar(fig, 'Fig4')


# --- Fig. 5: radar de los clusters 0 y 1 (desviaciones estándar respecto de la media de los 204 distritos) ---
# Cinco de las variables con mayor tamaño del efecto en la Tabla 4 (|r| > 0.5, q < 0.05)
variables_radar = {'idh': 'Human Development\nIndex (HDI)', 'pct_pobreza_extrema': 'Extreme poverty\n(%)',
                   'densidad': 'Population\ndensity', 'paquete_3_servicios_total': 'Households with three\nbasic services',
                   'pct_locales_agua': 'Establishments with\ndrinking water (%)'}
cols = list(variables_radar)
z = (X[cols] - X[cols].mean()) / X[cols].std()
perfil = {c: z[labels_dbscan == c].mean().to_numpy() for c in (0, 1)}

angulos = np.linspace(0, 2 * np.pi, len(cols), endpoint=False)
cerrar = lambda v: np.append(v, v[0])
fig, ax = plt.subplots(figsize=(129 * MM, 115 * MM), subplot_kw={'polar': True})
ax.fill(cerrar(angulos), cerrar(perfil[1]), color=aclarar(AZUL, 0.85), zorder=1)
ax.fill(cerrar(angulos), cerrar(perfil[0]), color=aclarar(NARANJA, 0.80), zorder=2)
ax.plot(cerrar(angulos), cerrar(perfil[0]), color=NARANJA, ls='--', lw=1.6, marker='o', ms=4,
        label='Cluster 0', zorder=3)
ax.plot(cerrar(angulos), cerrar(perfil[1]), color=AZUL, ls='-', lw=1.6, marker='s', ms=4,
        label='Cluster 1', zorder=4)
ax.set_xticks(angulos)
ax.set_xticklabels(variables_radar.values())
ax.tick_params(axis='x', pad=10)
for etiqueta, angulo in zip(ax.get_xticklabels(), angulos):   # alinear cada etiqueta hacia afuera
    coseno = np.cos(angulo)
    etiqueta.set_horizontalalignment('left' if coseno > 0.1 else 'right' if coseno < -0.1 else 'center')
ax.set_ylim(-1.5, np.ceil(max(perfil[1].max(), perfil[0].max()) + 0.3))
ax.set_yticks([-1, 0, 1, 2])
ax.set_rlabel_position(20)
ax.grid(color='#BDBDBD', lw=0.6)
ax.legend(loc='upper right', bbox_to_anchor=(1.25, 1.12), frameon=False)
guardar(fig, 'Fig5')


# --- Fig. 6: diagramas de caja de las cuatro variables de la Tabla 6 -----------------------
paneles = [('pct_pobreza_extrema', 'Extreme poverty (%)'),
           ('densidad', 'Population density (inhabitants/km²)'),
           ('paquete_3_servicios_total', 'Households with three basic services (n)'),
           ('comisarias_por_10k_hab', 'Police stations per 10,000 inhabitants')]
fig, ejes = plt.subplots(2, 2, figsize=(174 * MM, 150 * MM))
for ax, (var_, etiqueta), letra in zip(ejes.ravel(), paneles, 'abcd'):
    datos = [X.loc[X['grupo'] == g, var_] for g in ORDEN_GRUPOS]
    cajas = ax.boxplot(datos, patch_artist=True, widths=0.55, whis=1.5,
                       medianprops=dict(color='black', lw=1.4),
                       flierprops=dict(marker='D', markerfacecolor=GRIS, markeredgecolor=GRIS, ms=4))
    for caja, g in zip(cajas['boxes'], ORDEN_GRUPOS):
        caja.set(facecolor=COLORES_GRUPO[g], edgecolor='black', lw=0.8)
    ax.set_xticks(range(1, len(ORDEN_GRUPOS) + 1), ORDEN_GRUPOS, rotation=30, ha='right', rotation_mode='anchor')
    ax.set_xlabel('Group')
    ax.set_ylabel(etiqueta)
    ax.yaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda v, _: f'{v:,.0f}' if abs(v) >= 1000 else f'{v:g}'))
    ax.grid(True, axis='y', ls='--', lw=0.5, color='#D9D9D9')
    ax.set_axisbelow(True)
    ax.set_title(f'({letra})', loc='left', fontweight='bold', fontsize=9)
fig.subplots_adjust(hspace=0.42, wspace=0.34)
guardar(fig, 'Fig6')


# --- Fig. 7: los 20 distritos con mayor tasa de denuncias ----------------------------------
top20 = X.nlargest(20, 'T_TOTAL_tasa').iloc[::-1]
estilo_barra = {'Hotspots': dict(color=COLORES_GRUPO['Hotspots'], hatch=None),
                'SC0': dict(color=COLORES_GRUPO['SC0'], hatch='///')}
fig, ax = plt.subplots(figsize=(129 * MM, 130 * MM))
for y, (_, fila) in enumerate(top20.iterrows()):
    e = estilo_barra.get(fila['grupo'], dict(color=GRIS, hatch=None))
    ax.barh(y, fila['T_TOTAL_tasa'], color=e['color'], hatch=e['hatch'], edgecolor='black', lw=0.6, height=0.78)
    ax.text(fila['T_TOTAL_tasa'] + 0.4, y, f"{fila['T_TOTAL_tasa']:.1f}", va='center', fontsize=8)
ax.set_yticks(range(len(top20)), top20['distrito_oficial'].str.title())
ax.set_xlabel('Complaint rate (per 10,000 inhabitants)')
ax.spines[['top', 'right']].set_visible(False)
ax.set_xlim(0, top20['T_TOTAL_tasa'].max() * 1.08)
presentes = [g for g in estilo_barra if g in set(top20['grupo'])]
nombres = {'Hotspots': 'Individual atypical hotspots', 'SC0': 'SC0'}
ax.legend(handles=[Patch(facecolor=estilo_barra[g]['color'], hatch=estilo_barra[g]['hatch'],
                         edgecolor='black', label=nombres[g]) for g in presentes],
          loc='lower right', frameon=False)
print('Top 20 por grupo:', top20['grupo'].value_counts().to_dict())
guardar(fig, 'Fig7')
