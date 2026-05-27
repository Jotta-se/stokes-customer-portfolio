# -*- coding: utf-8 -*-
"""
-------------------------------------------------------------
STEP 11 — Diagnóstico de Variância e Risco de Z-Score
Analisa todas as variáveis (numéricas + dummies) para proteger
o espaço euclidiano (PCA/UMAP) contra distorções.
Regra de Ouro:
  • Dummies com |Z| extremo alto = Quase-variância zero (RUÍDO -> Excluir)
  • Numéricas com |Z| extremo alto = Outliers de negócio (SINAL -> Manter)
-------------------------------------------------------------
"""
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler

# Lê a base One-Hot do STEP 10
df = pd.read_csv('output/base_step_10.csv', sep=';', encoding='cp1252', dtype={'cliente_id': 'str'})
total_input = len(df)

print(f"=== STEP 11 — Auditoria de Variância (Z-Score) ===\n")
print(f"Clientes analisados: {total_input:,}")
print(f"Objetivo: Identificar o que é RUÍDO estatístico vs SINAL de negócio.\n")

cols_analise = [c for c in df.columns if c != 'cliente_id']
X = df[cols_analise].values

# Padronização para calcular o Z-score de cada variável
scaler = StandardScaler()
X_std = scaler.fit_transform(X)

# Z-score extremo (máximo absoluto) para cada coluna
z_extremos = np.abs(X_std).max(axis=0)
medias = df[cols_analise].mean()
desvios = df[cols_analise].std()

relatorio_dummies = []
relatorio_numericas = []
cols_manter_mapa = ['cliente_id']
cols_excluidas = []

for i, col in enumerate(cols_analise):
    # Identifica se é Dummy (One-Hot) ou Numérica original
    is_dummy = col.startswith(('B2B_B2C_', 'status_rfm_', 'continente_'))
    tipo = 'Dummy' if is_dummy else 'Numérica'
    z_max = z_extremos[i]
    
    if is_dummy:
        # CRITÉRIO DUMMY: |Z| > 5.0 indica quase-variância zero (ruído)
        if z_max > 5.0:
            status = '🔴 RUÍDO'
            acao = 'EXCLUIR DO MAPA'
            cols_excluidas.append(col)
        else:
            status = '🟢 SINAL'
            acao = 'MANTER'
            cols_manter_mapa.append(col)
            
        relatorio_dummies.append({
            'Variável': col.replace('continente_', '').replace('status_rfm_', '').replace('B2B_B2C_', ''),
            'Categoria_Origem': col.split('_')[0] if '_' in col else col,
            'Média': f"{medias[col]:.3f}",
            '|Z| Máx': f"{z_max:.2f}",
            'Status': status,
            'Ação': acao
        })
    else:
        # CRITÉRIO NUMÉRICA: |Z| alto é BOM (são os outliers que formam a fronteira)
        if z_max > 15.0:
            status = '🐋 WHALE'
            impacto = 'Define a fronteira (Extremos)'
        elif z_max > 8.0:
            status = '🟡 CAUDA'
            impacto = 'Puxa o eixo do PCA'
        else:
            status = '🟢 NORMAL'
            impacto = 'Distribuição estável'
            
        cols_manter_mapa.append(col) # Numéricas sempre entram
        
        relatorio_numericas.append({
            'Variável': col,
            'Média': f"{medias[col]:,.2f}",
            'Desvio': f"{desvios[col]:,.2f}",
            '|Z| Máx': f"{z_max:.2f}",
            'Status': status,
            'Impacto no Mapa': impacto
        })

# ─────────────────────────────────────────────────────────────
# BLOCO 1: DUMMIES (O perigo da quase-variância zero)
# ─────────────────────────────────────────────────────────────
print("🚨 BLOCO 1: DUMMIES (One-Hot) — Teste de Quase-Variância Zero")
print("   (Se |Z| > 5, a categoria é rara/dominate demais. Vira ruído no PCA.)\n")

df_dummies = pd.DataFrame(relatorio_dummies).sort_values('|Z| Máx', ascending=False)
# Formatação visual para o console
print(df_dummies.to_string(index=False))

# ─────────────────────────────────────────────────────────────
# BLOCO 2: NUMÉRICAS (O sinal dos outliers de negócio)
# ─────────────────────────────────────────────────────────────
print("\n📊 BLOCO 2: NUMÉRICAS — Teste de Outliers (Cauda Longa)")
print("   (|Z| alto aqui é BOM: são os 'Whales' que desenham a fronteira de Stokes.)\n")

df_numericas = pd.DataFrame(relatorio_numericas).sort_values('|Z| Máx', ascending=False)
print(df_numericas.to_string(index=False))

# ─────────────────────────────────────────────────────────────
# RESUMO E PERSISTÊNCIA
# ─────────────────────────────────────────────────────────────
print("\n" + "="*60)
print("📋 RESUMO DA AUDITORIA")
print("="*60)
print(f"  ✅ Variáveis Aprovadas para o Mapa : {len(cols_manter_mapa) - 1}")
print(f"  ❌ Dummies Excluídas (Ruído)       : {len(cols_excluidas)}")
if cols_excluidas:
    print(f"     -> {', '.join(cols_excluidas)}")

# Salva a base LIMPA para o STEP 12 (Mapa)
base_step_11 = df[cols_manter_mapa].copy()
base_step_11.to_csv('output/base_step_11.csv', index=False, sep=';', encoding='cp1252')

print(f"\n>> STEP 11 Concluído | Base salva sem as dummies distorcidas.")
print(f">> O STEP 12 (Mapa) já receberá a matriz matematicamente segura.")