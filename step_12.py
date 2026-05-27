# -*- coding: utf-8 -*-
# -------------------------------------------------------------
# STEP 12 — Matriz de correlação das features da CARTEIRA
# Objetivo: diagnosticar redundância entre features ANTES do mapa
# (STEP 13). Features muito correlacionadas entre si distorcem a
# geometria do PCA/UMAP — e é justamente nela que o mapa se baseia
# para projetar a carteira. Limpar isso antes = mapa mais fiel.
#
# Geramos Pearson E Spearman:
#   - Pearson : relação LINEAR.
#   - Spearman: relação por postos, robusta a outliers/curvas.
# Se os dois discordarem num par, ali há não-linearidade/outlier.
#
# Saídas:
#   • correlacao_pearson.csv         (matriz 21x21)
#   • correlacao_spearman.csv        (matriz 21x21)
#   • correlacao_heatmap_pearson.png
#   • correlacao_heatmap_spearman.png
# -------------------------------------------------------------
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# Mesmo padrão de leitura dos STEPs anteriores.
# Lê a saída do STEP 11 (já sem as dummies de continente — ruído).
df = pd.read_csv('output/base_step_11.csv', sep=';', encoding='cp1252',
                 dtype={'cliente_id': 'str'})

# Features = todas as variáveis aprovadas no STEP 11
# (13 numéricas de negócio + 8 dummies comportamentais B2B/RFM).
# Descartamos só o identificador (cliente_id).
ids = ['cliente_id']
features = [c for c in df.columns if c not in ids]
X = df[features].fillna(0)
print(f"Features na matriz: {len(features)}\n")

# Limite ÚNICO de |correlação| para um par ser listado como redundante. 
# Variaveis com alta correlação podem distorcer o resultado do pca, 
# causando uma projeção menos fiel à distribuição original dos dados.
# O limite de 0.9 é considerado alto e garante que apenas correlações muito fortes
# sejam consideradas como redundantes.

LIMITE_CORRELACAO = 0.9

# -------------------------------------------------------------
# Cálculo das duas matrizes de correlação.
# -------------------------------------------------------------
corr_pearson  = X.corr(method='pearson')
corr_spearman = X.corr(method='spearman')

# Salva cada matriz em CSV (sep=';', cp1252) para uso em outro app.
# index=True: os nomes das features são a 1ª coluna.
corr_pearson.to_csv('output/correlacao_pearson.csv',  sep=';', encoding='cp1252')
corr_spearman.to_csv('output/correlacao_spearman.csv', sep=';', encoding='cp1252')
print("CSVs salvos: correlacao_pearson.csv, correlacao_spearman.csv\n")

# -------------------------------------------------------------
# Heatmaps limpos (sem linhas de grade, sem ticks, sem bordas).
# Rótulos dos eixos em 11pt e valores nas células em 9pt.
# -------------------------------------------------------------
for mat, titulo, arquivo in [
    (corr_pearson,  'Pearson (linear)',  'output/correlacao_heatmap_pearson.png'),
    (corr_spearman, 'Spearman (postos)', 'output/correlacao_heatmap_spearman.png'),
]:
    fig, ax = plt.subplots(figsize=(18, 16))

    # Imagem do heatmap (sem linhas de grade)
    im = ax.imshow(mat.values, cmap='RdBu_r', vmin=-1, vmax=1, aspect='auto')
    ax.grid(False)

    # Remove bordas (spines) e marcas dos eixos (ticks)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.tick_params(axis='both', which='both', length=0)

    # Rótulos dos eixos (nomes das variáveis) — fonte 11pt
    ax.set_xticks(range(len(features)))
    ax.set_yticks(range(len(features)))
    ax.set_xticklabels(features, rotation=90, fontsize=11)
    ax.set_yticklabels(features, fontsize=11)

    ax.set_title(f'Matriz de correlação — {titulo}\n{len(features)} features da carteira',
                 fontsize=15, fontweight='bold', pad=20)
    fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)

    # Rótulo DENTRO de cada célula — fonte 9pt, vírgula decimal.
    # Texto branco em fundo escuro (|r| alto), preto em fundo claro.
    valores = mat.values
    for i in range(len(features)):
        for j in range(len(features)):
            r = valores[i, j]
            texto = f"{r:.1f}".replace('.', ',')
            cor = 'white' if abs(r) > 0.5 else 'black'
            ax.text(j, i, texto, ha='center', va='center',
                    color=cor, fontsize=9, fontweight='medium')

    plt.tight_layout()
    plt.savefig(arquivo, dpi=150, bbox_inches='tight')
    plt.show()
    plt.close(fig)
    print(f"Gráfico salvo: {arquivo}")

# -------------------------------------------------------------
# Diagnóstico: pares com |correlação| acima do LIMITE_CORRELACAO.
# Geramos a lista para Pearson E Spearman — pares que aparecem
# em uma e não na outra sinalizam não-linearidade ou outlier.
# -------------------------------------------------------------
def pares_suspeitos(matriz, limite):
    cols = matriz.columns
    achados = []
    for i in range(len(cols)):
        for j in range(i + 1, len(cols)):
            r = matriz.iloc[i, j]
            if abs(r) > limite:
                achados.append((cols[i], cols[j], round(r, 3)))
    return sorted(achados, key=lambda t: -abs(t[2]))

for nome, matriz in [('Pearson', corr_pearson), ('Spearman', corr_spearman)]:
    achados = pares_suspeitos(matriz, LIMITE_CORRELACAO)
    print(f"\n=== Pares com |{nome}| > {LIMITE_CORRELACAO} "
          f"(candidatos a redundância): {len(achados)} ===")
    if achados:
        for a, b, r in achados[:15]:
            print(f"  {a:35s}  x  {b:35s}  ->  r = {str(r).replace('.', ',')}")
        if len(achados) > 15:
            print(f"  ... e outros {len(achados) - 15} pares (veja o CSV).")
    else:
        print(f"  Nenhum par com |{nome}| > {LIMITE_CORRELACAO}.")

# -------------------------------------------------------------
# Parecer técnico (conciso e coerente com a régua única)
# -------------------------------------------------------------
pares_P = pares_suspeitos(corr_pearson,  LIMITE_CORRELACAO)
pares_S = pares_suspeitos(corr_spearman, LIMITE_CORRELACAO)

# Pares que aparecem em Spearman mas NÃO em Pearson = não-linearidade
set_P = {(a, b) for a, b, _ in pares_P}
set_S = {(a, b) for a, b, _ in pares_S}
nao_lineares = set_S - set_P

print("\n" + "=" * 70)
print("📋 PARECER TÉCNICO — STEP 12")
print("=" * 70)
print(f"  Features analisadas            : {len(features)}")
print(f"  Limite aplicado                : |r| > {LIMITE_CORRELACAO}")
print(f"  Pares redundantes (Pearson)    : {len(pares_P)}")
print(f"  Pares redundantes (Spearman)   : {len(pares_S)}")
print(f"  Pares não-lineares (S>P)       : {len(nao_lineares)}")
print()

if pares_P:
    print(f"  ⚠️  Top 5 redundâncias mais fortes em Pearson:")
    for a, b, r in pares_P[:5]:
        print(f"      • {a}  ↔  {b}  (r={str(r).replace('.', ',')})")
    print()

if nao_lineares:
    print("  💡 Relações não-lineares detectadas (Spearman captura, Pearson não):")
    for a, b in list(nao_lineares)[:5]:
        r_s = corr_spearman.loc[a, b]
        r_p = corr_pearson.loc[a, b]
        print(f"      • {a}  ↔  {b}")
        print(f"        Pearson={str(round(r_p, 2)).replace('.', ',')}  |  "
              f"Spearman={str(round(r_s, 2)).replace('.', ',')}")
    print()

# -------------------------------------------------------------
# SELEÇÃO AUTOMÁTICA DE VARIÁVEIS APTAS PARA O MAPA (STEP 13)
# Poda de redundância: entre variáveis NUMÉRICAS com |r| > limite
# (Pearson OU Spearman), remove a mais redundante no conjunto todo
# (maior soma de |correlações|). Dummies não entram na poda.
# Grava 'output/variaveis_aptas.txt' — é o que o STEP 13 vai consumir.
# -------------------------------------------------------------
numericas = [c for c in features
             if not c.startswith(('B2B_B2C_', 'status_rfm_', 'continente_'))]

absP = corr_pearson.loc[numericas, numericas].abs()
absS = corr_spearman.loc[numericas, numericas].abs()
# Redundância global de cada variável (quanto ela se repete no conjunto)
redund_score = (absS.sum(axis=1) - 1)

removidas = set()
pares_poda = []
for i in range(len(numericas)):
    for j in range(i + 1, len(numericas)):
        a, b = numericas[i], numericas[j]
        rmax = max(absP.iloc[i, j], absS.iloc[i, j])
        if rmax > LIMITE_CORRELACAO:
            pares_poda.append((a, b, rmax))

for a, b, r in sorted(pares_poda, key=lambda t: -t[2]):
    if a in removidas or b in removidas:
        continue
    descarta = a if redund_score[a] > redund_score[b] else b
    removidas.add(descarta)

variaveis_aptas = [c for c in numericas if c not in removidas]

print("\n" + "=" * 70)
print("🎯 SELEÇÃO AUTOMÁTICA DE VARIÁVEIS PARA O MAPA")
print("=" * 70)
print(f"  Numéricas avaliadas : {len(numericas)}")
print(f"  Removidas (redundância |r|>{LIMITE_CORRELACAO}) : {len(removidas)}")
for c in sorted(removidas):
    print(f"      ✗ {c}")
print(f"  APTAS para o STEP 13 : {len(variaveis_aptas)}")
for c in variaveis_aptas:
    print(f"      ✓ {c}")

with open('output/variaveis_aptas.txt', 'w', encoding='utf-8') as fh:
    fh.write('\n'.join(variaveis_aptas))
print("\n  💾 Lista salva: variaveis_aptas.txt (consumida pelo STEP 13)")

print("\n  ✅ Base matricial pronta para o STEP 13 (Mapa de Stokes).")
print(f"\n>> STEP 12 Concluído | Features: {len(features)} | Aptas: {len(variaveis_aptas)}")