# -*- coding: utf-8 -*-
"""
-------------------------------------------------------------
STEP 09 — Análise descritiva das variáveis numéricas da CARTEIRA
Estatísticas das 13 métricas comerciais derivadas.
-------------------------------------------------------------
"""
import pandas as pd
import numpy as np

df = pd.read_csv('output/base_step_08.csv', sep=';', encoding='cp1252', dtype={'cliente_id': 'str'})
total_clientes = len(df)

num_cols = df.select_dtypes(include=[np.number]).columns.tolist()

linhas = []
for col in num_cols:
    serie = df[col].dropna()
    linhas.append({
        "Variável"   : col,
        "Min."       : f"{serie.min():,.2f}",
        "Max."       : f"{serie.max():,.2f}",
        "Amplitude"  : f"{serie.max() - serie.min():,.2f}",
        "Média"      : f"{serie.mean():,.2f}",
        "1º Quartil" : f"{serie.quantile(0.25):,.2f}",
        "Mediana"    : f"{serie.median():,.2f}",
        "3º Quartil" : f"{serie.quantile(0.75):,.2f}",
    })

tabela = pd.DataFrame(linhas)
print("=== Análise descritiva das variáveis numéricas da CARTEIRA ===\n")
print(tabela.to_string(index=False))

base_step_09 = df.copy()
base_step_09.to_csv('output/base_step_09.csv', index=False, sep=';', encoding='cp1252')
print(f"\n>> STEP 09 Concluído | Clientes de Input: {total_clientes:,} | Clientes de Output: {len(base_step_09):,}")