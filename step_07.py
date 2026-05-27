# -*- coding: utf-8 -*-
"""
-------------------------------------------------------------
STEP 07 — Diagnóstico e auditoria da CARTEIRA de clientes
Verifica integridade, tipos e nulos após a agregação do STEP 06.
-------------------------------------------------------------
"""
import pandas as pd
import numpy as np

df = pd.read_csv('output/base_step_06.csv', sep=';', encoding='cp1252', dtype={'cliente_id': 'str'})
total_clientes = len(df)

print(f"Formato da Carteira: {total_clientes:,} clientes x {df.shape[1]} colunas\n")

num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
txt_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()

print(f"Numéricas ({len(num_cols)}): {num_cols}")
print(f"Texto/Categóricas ({len(txt_cols)}): {txt_cols}\n")

print("=== Diagnóstico de nulos por variável ===\n")
diag = []
for col in df.columns:
    faltantes = df[col].isna().sum()
    diag.append({
        "Variável"      : col,
        "Tipo"          : str(df[col].dtype),
        "Preenchidos"   : total_clientes - faltantes,
        "Faltantes"     : faltantes,
        "Faltantes (%)" : f"{faltantes / total_clientes * 100:.2f}%",
    })
print(pd.DataFrame(diag).to_string(index=False))

base_step_07 = df.copy()
base_step_07.to_csv('output/base_step_07.csv', index=False, sep=';', encoding='cp1252')
print(f"\n>> STEP 07 Concluído | Clientes de Input: {total_clientes:,} | Clientes de Output: {len(base_step_07):,}")