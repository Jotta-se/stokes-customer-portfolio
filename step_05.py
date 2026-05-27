# -------------------------------------------------------------
# STEP 05 — Engenharia de variáveis de transação
# Cria 'valor' e 'tipo_transacao' por linha.
# A limpeza de Customer ID agora é feita no STEP 01 para evitar
# distorções estatísticas nas descritivas (Steps 02, 03 e 04).
#
# Lógica de classificação:
#   Cancelamento  → Invoice começa com 'C'  (nota de crédito formal)
#   Devolução     → Quantity < 0, Invoice NÃO começa com 'C'
#                   (ajuste manual: avaria, perda, correção de stock)
#   Compra        → demais registros (transação normal)
# -------------------------------------------------------------
import pandas as pd
import numpy as np

# Lê o output do STEP anterior (Input)
df = pd.read_csv('output/base_step_04.csv', sep=';', encoding='cp1252', dtype={'Customer ID': 'str'})
df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
total_input = len(df)

print(f"Transações ativas (já filtradas no STEP 01): {total_input:,}\n")

# Valor monetário por linha (negativo em cancelamentos e devoluções)
df['valor'] = df['Price'] * df['Quantity']

# Classificação do tipo de transação
eh_c = df['Invoice'].astype(str).str.startswith('C')
eh_qtd_neg = df['Quantity'] < 0

df['tipo_transacao'] = np.select(
    condlist  = [eh_c,              eh_qtd_neg & ~eh_c],
    choicelist= ['Cancelamento',    'Devolução'],
    default   =  'Compra',
)

# Mantém flag booleana de retro-compatibilidade
df['eh_cancelamento'] = eh_c

# Resumo por tipo
print("=== Distribuição por tipo de transação ===\n")
resumo = (df.groupby('tipo_transacao', sort=False)
            .agg(
                Registros  = ('valor', 'count'),
                Valor_Total= ('valor', 'sum'),
            )
            .reset_index())
resumo['% Registros'] = (resumo['Registros'] / len(df) * 100).map(lambda x: f"{x:.1f}%")
resumo['Valor_Total']  = resumo['Valor_Total'].map(lambda x: f"{x:,.2f}")
resumo = resumo.sort_values('Registros', ascending=False)
print(resumo.to_string(index=False))

print("\n=== Resumo de 'valor' (todas as transações) ===\n")
print(pd.DataFrame([{
    "Min."    : f"{df['valor'].min():,.2f}",
    "Max."    : f"{df['valor'].max():,.2f}",
    "Média"   : f"{df['valor'].mean():,.2f}",
    "Mediana" : f"{df['valor'].median():,.2f}",
    "Total"   : f"{df['valor'].sum():,.2f}",
}]).to_string(index=False))

# Salva o output deste step (Output)
base_step_05 = df.copy()
base_step_05.to_csv('output/base_step_05.csv', index=False, sep=';', encoding='cp1252')

print(f"\n>> STEP 05 Concluído | Registros de Input: {total_input:,} | Registros de Output: {len(base_step_05):,}")
