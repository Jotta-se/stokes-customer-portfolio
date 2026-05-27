# -------------------------------------------------------------
# STEP 01 — Carga e auditoria das transações cruas
# Ingestão das bases anuais, auditoria de nulos e descarte preventivo
# de registros inválidos (sem ID de cliente) para evitar distorções.
# -------------------------------------------------------------
import pandas as pd
import numpy as np

# cp1252 é o encoding real. decimal=',' porque preço vem com vírgula.
# Customer ID carregado como texto para manter a integridade dos códigos.
def carrega(caminho):
    df = pd.read_csv(caminho, sep=';', encoding='cp1252', decimal=',',
                     dtype={'Customer ID': 'object'})
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'],
                                       format='%d/%m/%Y %H:%M')
    return df

arquivos = [
    'input/Year_2009-2010_online_retail_II.csv',
    'input/Year_2010-2011_online_retail_II.csv',
]
df = pd.concat([carrega(f) for f in arquivos], ignore_index=True)
total_originais = len(df)

print(f"Formato Bruto: {total_originais:,} transações x {df.shape[1]} colunas\n")

num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
txt_cols = df.select_dtypes(exclude=[np.number]).columns.tolist()
print(f"Numéricas ({len(num_cols)}): {num_cols}")
print(f"Texto ({len(txt_cols)}): {txt_cols}\n")

# Substituição de formatos de texto nulo por NaN real
df_limpo = df.replace(to_replace=["null","NULL","NA","na",""], value=np.nan)

# ── Diagnóstico por variável ──────────────────────────────────
print("=== Diagnóstico por variável ===\n")
diag = []
for col in df_limpo.columns:
    faltantes = df_limpo[col].isna().sum()
    diag.append({
        "Variável"      : col,
        "Tipo"          : str(df_limpo[col].dtype),
        "Preenchidos"   : total_originais - faltantes,
        "Faltantes"     : faltantes,
        "Faltantes (%)" : f"{faltantes / total_originais * 100:.1f}%",
    })
print(pd.DataFrame(diag).to_string(index=False))
print()

# Limpeza e descarte real (dropna)
dados = df_limpo.dropna()
aprov = len(dados) / total_originais * 100

print("=== Aproveitamento após remoção de faltantes ===")
print(pd.DataFrame({
    "Originais"         : [total_originais],
    "Aproveitados"      : [len(dados)],
    "Descartados"       : [total_originais - len(dados)],
    "Aproveitamento (%)": [f"{aprov:.1f}"],
}).to_string(index=False))

# Salva o output limpo para os próximos passos
base_step_01 = dados.copy()
base_step_01.to_csv('output/base_step_01.csv', index=False, sep=';', encoding='cp1252')

print(f"\n>> STEP 01 Concluído | Registros de Input: {total_originais:,} | Registros de Output: {len(base_step_01):,}")