# -------------------------------------------------------------
# STEP 02 — Análise descritiva das variáveis qualitativas
# Identifica colunas categóricas, filtra por cardinalidade e
# exibe tabela resumo: nº de categorias e moda.
# -------------------------------------------------------------
import pandas as pd
import numpy as np

# Lê o output do STEP anterior (Input)
df = pd.read_csv('output/base_step_01.csv', sep=';', encoding='cp1252', dtype={'Customer ID': 'str'})
df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
total_input = len(df)

# Regra de cardinalidade: colunas com mais de 50 categorias
# são tratadas como identificadores e descartadas da análise.
txt_cols     = df.select_dtypes(exclude=[np.number]).columns.tolist()
qualitativas = [c for c in txt_cols if df[c].nunique() <= 50]
descartadas  = [c for c in txt_cols if c not in qualitativas]

print(f"Qualitativas analisadas ({len(qualitativas)}): {qualitativas}")
print(f"Ignoradas por alta cardinalidade (IDs): {descartadas}\n")

# Tabela descritiva por variável qualitativa
linhas = []
for col in qualitativas:
    moda = df[col].mode().iloc[0]
    freq = (df[col] == moda).sum()
    linhas.append({
        "Variável"   : col,
        "Categorias" : df[col].nunique(),
        "Moda"       : f"{moda} ({freq} | {freq/len(df)*100:.1f}%)",
    })

tabela = pd.DataFrame(linhas)

print("=== Análise descritiva das variáveis categóricas (qualitativas) ===\n")
print(tabela.to_string(index=False))

# Salva o output deste step (Output)
base_step_02 = df.copy()
base_step_02.to_csv('output/base_step_02.csv', index=False, sep=';', encoding='cp1252')

print(f"\n>> STEP 02 Concluído | Registros de Input: {total_input:,} | Registros de Output: {len(base_step_02):,}")