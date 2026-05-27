# -------------------------------------------------------------
# STEP 03 — Análise descritiva das variáveis numéricas
# Identifica colunas numéricas e exibe tabela resumo:
# Min., Max., Amplitude, Média, 1º quartil, Mediana e 3º quartil.
# -------------------------------------------------------------
import pandas as pd
import numpy as np

# Lê o output do STEP anterior (Input)
df = pd.read_csv('output/base_step_02.csv', sep=';', encoding='cp1252', dtype={'Customer ID': 'str'})
df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
total_input = len(df)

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

print("=== Análise descritiva das variáveis numéricas (quantitativas) ===\n")
print(tabela.to_string(index=False))

# Salva o output deste step (Output)
base_step_03 = df.copy()
base_step_03.to_csv('output/base_step_03.csv', index=False, sep=';', encoding='cp1252')

print(f"\n>> STEP 03 Concluído | Registros de Input: {total_input:,} | Registros de Output: {len(base_step_03):,}")
