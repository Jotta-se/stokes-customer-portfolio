# -*- coding: utf-8 -*-
"""
-------------------------------------------------------------
STEP 08 — Análise descritiva das variáveis qualitativas da CARTEIRA
Foca nas categóricas comportamentais (B2B_B2C) e geográficas.
-------------------------------------------------------------
"""
import pandas as pd
import numpy as np

df = pd.read_csv('output/base_step_07.csv', sep=';', encoding='cp1252', dtype={'cliente_id': 'str'})
total_clientes = len(df)

txt_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()
qualitativas = [c for c in txt_cols if c != 'cliente_id' and df[c].nunique() <= 50]
descartadas  = [c for c in txt_cols if c not in qualitativas]

print(f"Qualitativas analisadas ({len(qualitativas)}): {qualitativas}")
print(f"Ignoradas (IDs): {descartadas}\n")

linhas = []
for col in qualitativas:
    moda_serie = df[col].mode()
    if not moda_serie.empty:
        moda = moda_serie.iloc[0]
        freq = (df[col] == moda).sum()
        linhas.append({
            "Variável"   : col,
            "Categorias" : df[col].nunique(),
            "Moda"       : f"{moda} ({freq} | {freq/len(df)*100:.1f}%)",
        })
        
        print(f"--- Distribuição de '{col}' ---")
        dist = df[col].value_counts(dropna=False).reset_index()
        dist.columns = ['Categoria', 'Contagem']
        dist['%'] = (dist['Contagem'] / len(df) * 100).map(lambda x: f"{x:.1f}%")
        print(dist.to_string(index=False))
        print()

tabela = pd.DataFrame(linhas)
print("=== Resumo das variáveis categóricas da carteira ===\n")
print(tabela.to_string(index=False))

base_step_08 = df.copy()
base_step_08.to_csv('output/base_step_08.csv', index=False, sep=';', encoding='cp1252')
print(f"\n>> STEP 08 Concluído | Clientes de Input: {total_clientes:,} | Clientes de Output: {len(base_step_08):,}")