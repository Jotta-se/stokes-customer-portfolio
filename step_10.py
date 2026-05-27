# -*- coding: utf-8 -*-
"""
-------------------------------------------------------------
STEP 10 — One-Hot Encoding das variáveis categóricas
Converte B2B_B2C, status_rfm e continente em colunas binárias
para permitir modelagem puramente numérica.
-------------------------------------------------------------
"""
import pandas as pd
import numpy as np

# Lê a base já diagnosticada e descrita
df = pd.read_csv('output/base_step_09.csv', sep=';', encoding='cp1252', dtype={'cliente_id': 'str'})
total_input = len(df)

print(f"=== STEP 10 — One-Hot Encoding ===\n")
print(f"Clientes lidos: {total_input:,}")
print(f"Shape antes do encoding: {df.shape}\n")

# Identifica colunas categóricas (excluindo cliente_id que é identificador)
cols_categoricas = ['B2B_B2C', 'status_rfm', 'continente']
cols_numericas_originais = [c for c in df.columns if c not in cols_categoricas and c != 'cliente_id']

print(f"Colunas categóricas a encodar: {cols_categoricas}")
print(f"Colunas numéricas preservadas: {len(cols_numericas_originais)}\n")

# Aplica One-Hot Encoding
df_encoded = pd.get_dummies(
    df,
    columns=cols_categoricas,
    prefix=cols_categoricas,
    drop_first=False,  # Mantém todas as categorias (não dropa a primeira)
    dtype=int          # Converte True/False para 1/0
)

print(f"Shape após encoding: {df_encoded.shape}")
print(f"Novas colunas criadas: {df_encoded.shape[1] - df.shape[1]}\n")

# Mostra as colunas one-hot criadas
cols_onehot = [c for c in df_encoded.columns if any(c.startswith(prefix + '_') for prefix in cols_categoricas)]
print(f"=== Colunas One-Hot criadas ({len(cols_onehot)}) ===\n")
for col in cols_onehot:
    count_1 = df_encoded[col].sum()
    pct = count_1 / len(df_encoded) * 100
    print(f"  {col:40s} | {count_1:>5,} clientes ({pct:5.1f}%)")

# Reordena colunas: cliente_id + numéricas originais + one-hot
df_encoded = df_encoded[['cliente_id'] + cols_numericas_originais + cols_onehot]

print(f"\n=== Resumo final ===")
print(f"  Total de colunas: {df_encoded.shape[1]}")
print(f"    - 1 identificador (cliente_id)")
print(f"    - {len(cols_numericas_originais)} numéricas originais")
print(f"    - {len(cols_onehot)} one-hot encoded")

# Persistência
base_step_10 = df_encoded.copy()
base_step_10.to_csv('output/base_step_10.csv', index=False, sep=';', encoding='cp1252')

print(f"\n>> STEP 10 Concluído | Input: {total_input:,} clientes | Output: {len(base_step_10):,} clientes")
print(f"   Shape final: {base_step_10.shape[0]:,} linhas x {base_step_10.shape[1]} colunas")