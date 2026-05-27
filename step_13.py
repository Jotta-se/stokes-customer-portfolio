# -------------------------------------------------------------
# STEP 13 — Redução de dimensionalidade (PCA + UMAP, 2D e 3D)
# -------------------------------------------------------------
import os
import warnings
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from scipy.spatial import ConvexHull
import umap

# Silencia warning do UMAP sobre n_jobs quando random_state é usado
warnings.filterwarnings("ignore", category=UserWarning, module="umap")

# Leitura da base real
df = pd.read_csv('output/base_step_11.csv', sep=';', encoding='cp1252')
print(f"Base carregada: {len(df)} clientes, {len(df.columns)} colunas")

# -------------------------------------------------------------
# 1. Seleção de variáveis (herdadas do STEP 12)
# -------------------------------------------------------------
if os.path.exists('output/variaveis_aptas.txt'):
    with open('output/variaveis_aptas.txt', encoding='utf-8') as fh:
        variaveis = [linha.strip() for linha in fh if linha.strip()]
    print(f"\nVariáveis aptas (herdadas do STEP 12): {len(variaveis)}")
else:
    raise FileNotFoundError("variaveis_aptas.txt não encontrado. Rode o STEP 12 antes.")

variaveis_disponiveis = [v for v in variaveis if v in df.columns]
print(f"\nVariáveis selecionadas ({len(variaveis_disponiveis)}/{len(variaveis)}):")
for v in variaveis_disponiveis:
    print(f"  ✓ {v}")

X = df[variaveis_disponiveis].copy()
if X.isnull().any().any():
    print(f"\n⚠ Atenção: há valores ausentes. Preenchendo com mediana...")
    X = X.fillna(X.median())

# -------------------------------------------------------------
# 2. Padronização
# -------------------------------------------------------------
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# -------------------------------------------------------------
# 3. Redução de dimensionalidade
# -------------------------------------------------------------
print("\n🔄 Executando PCA...")
pca_2d = PCA(n_components=2, random_state=42).fit_transform(X_scaled)
pca_3d = PCA(n_components=3, random_state=42).fit_transform(X_scaled)

print("🔄 Executando UMAP...")
reducer_2d = umap.UMAP(n_components=2, random_state=42, n_neighbors=15, min_dist=0.1, n_jobs=1)
reducer_3d = umap.UMAP(n_components=3, random_state=42, n_neighbors=15, min_dist=0.1, n_jobs=1)
umap_2d = reducer_2d.fit_transform(X_scaled)
umap_3d = reducer_3d.fit_transform(X_scaled)

var_2d = PCA(n_components=2, random_state=42).fit(X_scaled).explained_variance_ratio_
var_3d = PCA(n_components=3, random_state=42).fit(X_scaled).explained_variance_ratio_
print(f"\n📊 PCA 2D — variância explicada: {var_2d.round(3)} (total {var_2d.sum():.1%})")
print(f"📊 PCA 3D — variância explicada: {var_3d.round(3)} (total {var_3d.sum():.1%})")

# -------------------------------------------------------------
# 4. Coloração por categoria
# -------------------------------------------------------------
dummies_rfm = [c for c in df.columns if c.startswith('status_rfm_')]
if dummies_rfm:
    rotulo = df[dummies_rfm].idxmax(axis=1).str.replace('status_rfm_', '')
else:
    from sklearn.cluster import KMeans
    kmeans = KMeans(n_clusters=5, random_state=42, n_init=10)
    rotulo = pd.Series(kmeans.fit_predict(X_scaled), name='cluster').astype(str)

categorias = rotulo.unique()
cores = {cat: plt.cm.Set2(i % 10) for i, cat in enumerate(categorias)}
_palette = ['#4C72B0','#DD8452','#55A868','#C44E52','#8172B3','#937860','#DA8BC3','#8C8C8C']
cores_hex = {cat: _palette[i % len(_palette)] for i, cat in enumerate(categorias)}
ids = df['cliente_id'].astype(str).values

# -------------------------------------------------------------
# 5. CLIENTES-FRONTEIRA (convex hull por espaço)
# -------------------------------------------------------------
def fronteira(pts):
    hull = ConvexHull(pts)
    mask = np.zeros(len(pts), dtype=bool)
    mask[np.unique(hull.vertices)] = True
    return mask, hull

front_pca2,  hull_pca2  = fronteira(pca_2d)
front_umap2, hull_umap2 = fronteira(umap_2d)
front_pca3,  hull_pca3  = fronteira(pca_3d)
front_umap3, hull_umap3 = fronteira(umap_3d)

print("\n🧭 Calculando clientes-fronteira (convex hull por espaço)...")
print(f"   PCA  2D: {front_pca2.sum():3d}  |  PCA  3D: {front_pca3.sum():3d}")
print(f"   UMAP 2D: {front_umap2.sum():3d}  |  UMAP 3D: {front_umap3.sum():3d}")

# -------------------------------------------------------------
# FUNÇÕES AUXILIARES (definidas antes dos plots para reutilização)
# -------------------------------------------------------------
def dist_ao_centro(proj):
    c = proj.mean(axis=0)
    return np.linalg.norm(proj - c, axis=1)

carteira = None
if os.path.exists('output/base_step_06.csv'):
    carteira = pd.read_csv('output/base_step_06.csv', sep=';', encoding='cp1252', dtype={'cliente_id': 'str'})
    carteira['cliente_id'] = carteira['cliente_id'].astype(str)

cols_neg = ['valor_monetario','frequencia_compra','recencia_dias','ticket_medio',
            'itens_por_pedido','taxa_devolucao_percentual','continente','B2B_B2C']

def tabela_fronteira(nome, mask, proj):
    dist = dist_ao_centro(proj)
    tab = pd.DataFrame({
        'cliente_id': ids[mask],
        'status_rfm': rotulo[mask].values,
        'dist_centroide': dist[mask].round(4),
    })
    if carteira is not None:
        cols = ['cliente_id'] + [c for c in cols_neg if c in carteira.columns]
        tab = tab.merge(carteira[cols], on='cliente_id', how='left')
    tab = tab.sort_values('dist_centroide', ascending=False)
    print(f"\n📋 LISTA: {nome} ({mask.sum()} vértices)")
    print(tab.to_string(index=False))
    return tab

# -------------------------------------------------------------
# GRÁFICO 2D + LISTAS CORRESPONDENTES
# -------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(18, 8))
for ax, proj, front, hull, titulo in [
    (axes[0], pca_2d,  front_pca2,  hull_pca2,  'PCA 2D'),
    (axes[1], umap_2d, front_umap2, hull_umap2, 'UMAP 2D'),
]:
    for cat in categorias:
        m = (rotulo == cat).values
        ax.scatter(proj[m, 0], proj[m, 1], c=[cores[cat]], label=cat,
                   s=55, alpha=0.7, edgecolors='white', linewidth=0.4, zorder=2)
    for simplex in hull.simplices:
        ax.plot(proj[simplex, 0], proj[simplex, 1], 'k--', lw=1, zorder=3)
    ax.scatter(proj[front, 0], proj[front, 1], facecolors='none',
               edgecolors='crimson', s=160, linewidth=1.8, label='Cliente-fronteira', zorder=5)
    for i in np.where(front)[0]:
        ax.annotate(ids[i], (proj[i, 0], proj[i, 1]), fontsize=7,
                    xytext=(4, 4), textcoords='offset points', zorder=6)
    ax.set_title(f'Clientes-fronteira — {titulo}', fontsize=13, fontweight='bold')
    ax.set_xlabel('Componente 1', fontsize=10)
    ax.set_ylabel('Componente 2', fontsize=10)
    ax.grid(True, alpha=0.3, linestyle='--')
    ax.legend(title='Status RFM', fontsize=9, title_fontsize=10)

plt.suptitle('Projeção da Carteira de Clientes — Espaço 2D', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig('output/projecao_2d.png', dpi=150, bbox_inches='tight', facecolor='white')
plt.show()
plt.close(fig)
print("\n✅ Gráfico salvo: projecao_2d.png")

# Listas dos espaços 2D logo abaixo do gráfico
tab_pca_2d  = tabela_fronteira('PCA 2D',  front_pca2,  pca_2d)
tab_umap_2d = tabela_fronteira('UMAP 2D', front_umap2, umap_2d)

# -------------------------------------------------------------
# GRÁFICOS 3D + LISTAS CORRESPONDENTES
# -------------------------------------------------------------
def mapa_3d_interativo(proj, front, hull, titulo, arquivo):
    fig = go.Figure()
    ex, ey, ez = [], [], []
    for simplex in hull.simplices:
        loop = list(simplex) + [simplex[0]]
        ex += list(proj[loop, 0]) + [None]
        ey += list(proj[loop, 1]) + [None]
        ez += list(proj[loop, 2]) + [None]
    fig.add_trace(go.Scatter3d(x=ex, y=ey, z=ez, mode='lines',
                               line=dict(color='lightgray', width=1), hoverinfo='skip', showlegend=False))
    for cat in categorias:
        m = (rotulo == cat).values & ~front
        fig.add_trace(go.Scatter3d(x=proj[m, 0], y=proj[m, 1], z=proj[m, 2], mode='markers',
                                   name=cat, marker=dict(size=3, color=cores_hex[cat], opacity=0.55),
                                   text=[f'ID {i}<br>{cat}' for i in ids[m]], hoverinfo='text'))
    fig.add_trace(go.Scatter3d(x=proj[front, 0], y=proj[front, 1], z=proj[front, 2],
                               mode='markers+text', name='Cliente-fronteira',
                               marker=dict(size=6, color='crimson', line=dict(color='black', width=1)),
                               text=ids[front], textposition='top center', textfont=dict(size=8),
                               hovertext=[f'FRONTEIRA<br>ID {i}<br>{r}' for i, r in zip(ids[front], rotulo[front])], hoverinfo='text'))
    fig.update_layout(title=titulo, template='plotly_white',
                      scene=dict(xaxis_title='C1', yaxis_title='C2', zaxis_title='C3'),
                      legend=dict(title='Status RFM'), height=750)
    fig.write_html(arquivo, include_plotlyjs='cdn')
    fig.show()
    print(f"✅ Mapa interativo salvo: {arquivo}")

# PCA 3D + Lista
mapa_3d_interativo(pca_3d,  front_pca3,  hull_pca3,
                   'Clientes-fronteira — PCA 3D (Interativo)',  'output/mapa_pca_3d.html')
tab_pca_3d = tabela_fronteira('PCA 3D', front_pca3, pca_3d)

# UMAP 3D + Lista
mapa_3d_interativo(umap_3d, front_umap3, hull_umap3,
                   'Clientes-fronteira — UMAP 3D (Interativo)', 'output/mapa_umap_3d.html')
tab_umap_3d = tabela_fronteira('UMAP 3D', front_umap3, umap_3d)

# -------------------------------------------------------------
# SALVAMENTO DOS CSVs E RESUMO FINAL
# -------------------------------------------------------------
coords = pd.DataFrame({
    'cliente_id': df['cliente_id'],
    'status_rfm': rotulo,
    'fronteira_pca_2d':  front_pca2,
    'fronteira_umap_2d': front_umap2,
    'fronteira_pca_3d':  front_pca3,
    'fronteira_umap_3d': front_umap3,
    'pca_x': pca_2d[:, 0],  'pca_y': pca_2d[:, 1],
    'umap_x': umap_2d[:, 0], 'umap_y': umap_2d[:, 1],
    'pca_x3': pca_3d[:, 0],  'pca_y3': pca_3d[:, 1],  'pca_z3': pca_3d[:, 2],
    'umap_x3': umap_3d[:, 0], 'umap_y3': umap_3d[:, 1], 'umap_z3': umap_3d[:, 2],
})
coords.to_csv('output/projecao_coordenadas.csv', sep=';', encoding='utf-8-sig', decimal=',', index=False)
print("\n✅ Coordenadas salvas: projecao_coordenadas.csv")

eh_qualquer = front_pca2 | front_umap2 | front_pca3 | front_umap3
fronteira_df = coords[eh_qualquer].copy()
if carteira is not None:
    fronteira_df['cliente_id'] = fronteira_df['cliente_id'].astype(str)
    cols_neg_full = ['cliente_id'] + [c for c in cols_neg if c in carteira.columns]
    fronteira_df = fronteira_df.merge(carteira[cols_neg_full], on='cliente_id', how='left')

fronteira_df.to_csv('output/clientes_fronteira.csv', sep=';', encoding='utf-8-sig', decimal=',', index=False)
print(f"✅ Fronteira consolidada salva: clientes_fronteira.csv ({len(fronteira_df)} clientes)")

print("\n" + "="*60)
print("📋 RESUMO DA PROJEÇÃO")
print("="*60)
print(f"• Clientes projetados: {len(coords)}")
print(f"• Variáveis usadas (do STEP 12): {len(variaveis_disponiveis)}")
print(f"• PCA 2D - Variância retida: {var_2d.sum():.1%}")
print(f"• PCA 3D - Variância retida: {var_3d.sum():.1%}")
print(f"• Fronteira PCA  2D: {front_pca2.sum()} | 3D: {front_pca3.sum()}")
print(f"• Fronteira UMAP 2D: {front_umap2.sum()} | 3D: {front_umap3.sum()}")
print(f"• Únicos em ≥1 espaço: {eh_qualquer.sum()}")
print(f"\n🗺️  Mapas gerados:")
print("   • projecao_2d.png      (PCA 2D + UMAP 2D, fronteira própria)")
print("   • mapa_pca_3d.html     (interativo)")
print("   • mapa_umap_3d.html    (interativo)")
print("="*60)