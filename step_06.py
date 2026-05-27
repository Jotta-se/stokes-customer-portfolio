# -*- coding: utf-8 -*-
"""
-------------------------------------------------------------
STEP 06 — Agregação por cliente: a CARTEIRA nasce aqui
groupby('Customer ID') gera 1 linha por cliente com:
  • 13 variáveis numéricas comerciais reais
  • 1 categórica comportamental (B2B/B2C por critério P75 AND P75)
  • 1 categórica comportamental (status_rfm com agrupamento de nichos <5%)
  • continente
-------------------------------------------------------------
"""
import pandas as pd
import numpy as np

# Lê o output do STEP anterior (Input)
df = pd.read_csv('output/base_step_05.csv', sep=';', encoding='cp1252',
                 dtype={'Customer ID': 'str'})
df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
total_input = len(df)

compras    = df[(~df['eh_cancelamento']) & (df['Quantity']>0) & (df['Price']>0)]
devolucoes = df[df['eh_cancelamento']]
data_ref   = compras['InvoiceDate'].max() + pd.Timedelta(days=1)

g = compras.groupby('Customer ID')

carteira = pd.DataFrame({
    'recencia_dias'       : (data_ref - g['InvoiceDate'].max()).dt.days,
    'frequencia_compra'   : g['Invoice'].nunique(),
    'valor_monetario'     : g['valor'].sum(),
    'produtos_distintos'  : g['StockCode'].nunique(),
    'tempo_vida_dias'     : (g['InvoiceDate'].max() - g['InvoiceDate'].min()).dt.days,
    'total_itens'         : g['Quantity'].sum(),
    'continente'          : g['continente'].agg(lambda s: s.mode().iloc[0]),
})

carteira['ticket_medio'] = carteira['valor_monetario'] / carteira['frequencia_compra']
carteira['intervalo_medio_dias'] = np.where(
    carteira['frequencia_compra']>1,
    carteira['tempo_vida_dias']/(carteira['frequencia_compra']-1), 0)
carteira['itens_por_pedido']    = carteira['total_itens'] / carteira['frequencia_compra']
carteira['gasto_medio_por_item']= carteira['valor_monetario'] / carteira['total_itens']
carteira['produtos_por_pedido'] = carteira['produtos_distintos'] / carteira['frequencia_compra']
carteira['valor_por_dia_vida']  = np.where(
    carteira['tempo_vida_dias']>0,
    carteira['valor_monetario']/carteira['tempo_vida_dias'], carteira['valor_monetario'])

dev = devolucoes.groupby('Customer ID')['valor'].sum().abs().reindex(carteira.index).fillna(0)
carteira['taxa_devolucao_percentual'] = (dev/(carteira['valor_monetario']+dev)*100).round(2)

# ─────────────────────────────────────────────────────────────
# Engenharia B2B/B2C — critério defensável P75 AND P75
# Atacadista = compra cara (ticket alto) E em volume (itens/pedido alto)
# ─────────────────────────────────────────────────────────────
p75_ticket = carteira['ticket_medio'].quantile(0.75)
p75_itens  = carteira['itens_por_pedido'].quantile(0.75)

carteira['B2B_B2C'] = np.where(
    (carteira['ticket_medio']     >= p75_ticket) &
    (carteira['itens_por_pedido'] >= p75_itens),
    'B2B', 'B2C'
)

# ─────────────────────────────────────────────────────────────
# Engenharia RFM Status — critério defensável por Mediana (P50)
# R (Recência): Menor é melhor (<= P50)
# F (Frequência): Maior é melhor (> P50)
# M (Monetário): Maior é melhor (> P50)
# ─────────────────────────────────────────────────────────────
p50_r = carteira['recencia_dias'].median()
p50_f = carteira['frequencia_compra'].median()
p50_m = carteira['valor_monetario'].median()

is_R = carteira['recencia_dias'] <= p50_r
is_F = carteira['frequencia_compra'] > p50_f
is_M = carteira['valor_monetario'] > p50_m

conditions = [
    ( is_R &  is_F &  is_M),  # 111
    (~is_R &  is_F &  is_M),  # 011
    ( is_R &  is_F & ~is_M),  # 110
    (~is_R &  is_F & ~is_M),  # 010
    ( is_R & ~is_F &  is_M),  # 101
    (~is_R & ~is_F &  is_M),  # 001
    ( is_R & ~is_F & ~is_M),  # 100
    (~is_R & ~is_F & ~is_M)   # 000
]
choices = [
    'Campeão',
    'Fiel em Risco',
    'Fiel Baixo Ticket',
    'Fiel Baixo Ticket em Risco',
    'Alto Valor Pontual',
    'Ex-Grande Cliente',
    'Novato / Ocasional',
    'Inativo'
]

carteira['status_rfm'] = np.select(conditions, choices, default='Não Classificado')

# ─────────────────────────────────────────────────────────────
# Agrupamento de nichos RFM (< 5% da base) para evitar Z-score extremo
# Categorias raras viram "Outros / Nicho" para estabilizar o PCA/UMAP
# ─────────────────────────────────────────────────────────────
threshold_pct = 5.0
total_clientes = len(carteira)

dist_rfm_antes = carteira['status_rfm'].value_counts()
categorias_nicho = dist_rfm_antes[dist_rfm_antes / total_clientes * 100 < threshold_pct].index.tolist()

if categorias_nicho:
    carteira['status_rfm'] = carteira['status_rfm'].apply(
        lambda x: 'Outros / Nicho' if x in categorias_nicho else x
    )

# Finalização
carteira = carteira.reset_index().rename(columns={'Customer ID':'cliente_id'})
carteira['cliente_id'] = carteira['cliente_id'].astype(float).astype(int)

for c in ['valor_monetario','ticket_medio','intervalo_medio_dias','itens_por_pedido',
          'gasto_medio_por_item','produtos_por_pedido','valor_por_dia_vida']:
    carteira[c] = carteira[c].round(2)

# ─────────────────────────────────────────────────────────────
# Auditoria
# ─────────────────────────────────────────────────────────────
print(f"Clientes na carteira: {len(carteira):,}")
print(f"Variáveis: 13 numéricas + B2B_B2C + status_rfm + continente\n")

print("=== Critério B2B/B2C (defensável) ===\n")
print(f"  P75 ticket_medio     : {p75_ticket:,.2f}")
print(f"  P75 itens_por_pedido : {p75_itens:,.2f}")
print(f"  Regra                : ticket >= P75  AND  itens/pedido >= P75\n")

dist_b2b = carteira['B2B_B2C'].value_counts().reset_index()
dist_b2b.columns = ['Tipo', 'Clientes']
dist_b2b['%']    = (dist_b2b['Clientes'] / len(carteira) * 100).map(lambda x: f"{x:.1f}%")
print(dist_b2b.to_string(index=False))

print("\n=== Critério RFM (defensável por Mediana) ===\n")
print(f"  P50 Recência (dias)     : {p50_r:,.0f}")
print(f"  P50 Frequência (compras): {p50_f:,.0f}")
print(f"  P50 Monetário (valor)   : {p50_m:,.2f}\n")

if categorias_nicho:
    print(f"⚠️  Agrupamento de nichos (< {threshold_pct}% da base):")
    for cat in categorias_nicho:
        count = dist_rfm_antes[cat]
        pct = count / total_clientes * 100
        print(f"     • {cat}: {count:,} clientes ({pct:.1f}%) → 'Outros / Nicho'")
    print()

dist_rfm = carteira['status_rfm'].value_counts().reset_index()
dist_rfm.columns = ['Status', 'Clientes']
dist_rfm['%'] = (dist_rfm['Clientes'] / len(carteira) * 100).map(lambda x: f"{x:.1f}%")
print("=== Distribuição final de status_rfm (após agrupamento) ===\n")
print(dist_rfm.to_string(index=False))

# Salva o output deste step (Output)
base_step_06 = carteira.copy()
base_step_06.to_csv('output/base_step_06.csv', index=False, sep=';', encoding='cp1252')

print(f"\n>> STEP 06 Concluído | Registros de Input: {total_input:,} | "
      f"Registros de Output: {len(base_step_06):,}")