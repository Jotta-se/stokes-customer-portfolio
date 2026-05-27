# -------------------------------------------------------------
# STEP 04 — Engenharia de variável: continente a partir de Country
# Mapeia todos os países conhecidos da base para seu continente.
# A única exceção aceita é quando o campo Country está vazio (NaN).
# -------------------------------------------------------------
import pandas as pd
import numpy as np

# Lê o output do STEP anterior (Input)
df = pd.read_csv('output/base_step_03.csv', sep=';', encoding='cp1252', dtype={'Customer ID': 'str'})
df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'])
total_input = len(df)

pais_para_continente = {
    # ── Europa ────────────────────────────────────────────────
    'United Kingdom'      : 'Europa',
    'EIRE'                : 'Europa',
    'France'              : 'Europa',
    'Germany'             : 'Europa',
    'Spain'               : 'Europa',
    'Portugal'            : 'Europa',
    'Italy'               : 'Europa',
    'Belgium'             : 'Europa',
    'Netherlands'         : 'Europa',
    'Switzerland'         : 'Europa',
    'Austria'             : 'Europa',
    'Sweden'              : 'Europa',
    'Norway'              : 'Europa',
    'Finland'             : 'Europa',
    'Denmark'             : 'Europa',
    'Poland'              : 'Europa',
    'Greece'              : 'Europa',
    'Cyprus'              : 'Europa',
    'Czech Republic'      : 'Europa',
    'Lithuania'           : 'Europa',
    'Latvia'              : 'Europa',
    'Estonia'             : 'Europa',
    'Malta'               : 'Europa',
    'Iceland'             : 'Europa',
    'Channel Islands'     : 'Europa',
    'European Community'  : 'Europa',
    'Croatia'             : 'Europa',
    'Serbia'              : 'Europa',
    'Hungary'             : 'Europa',
    'Romania'             : 'Europa',
    'Slovakia'            : 'Europa',
    'Bulgaria'            : 'Europa',
    'Slovenia'            : 'Europa',
    'Luxembourg'          : 'Europa',
    # ── América do Norte ──────────────────────────────────────
    'USA'                 : 'América do Norte',
    'Canada'              : 'América do Norte',
    'Bermuda'             : 'América do Norte',
    'Mexico'              : 'América do Norte',
    # ── América Central / Caribe ──────────────────────────────
    'West Indies'         : 'América Central',
    # ── América do Sul ────────────────────────────────────────
    'Brazil'              : 'América do Sul',
    'Argentina'           : 'América do Sul',
    'Colombia'            : 'América do Sul',
    'Chile'               : 'América do Sul',
    'Peru'                : 'América do Sul',
    # ── Ásia ──────────────────────────────────────────────────
    'Japan'               : 'Ásia',
    'Hong Kong'           : 'Ásia',
    'Singapore'           : 'Ásia',
    'Korea'               : 'Ásia',
    'Thailand'            : 'Ásia',
    'Israel'              : 'Ásia',
    'Lebanon'             : 'Ásia',
    'Bahrain'             : 'Ásia',
    'Saudi Arabia'        : 'Ásia',
    'United Arab Emirates': 'Ásia',
    'India'               : 'Ásia',
    'China'               : 'Ásia',
    'Taiwan'              : 'Ásia',
    'Malaysia'            : 'Ásia',
    'Philippines'         : 'Ásia',
    'Indonesia'           : 'Ásia',
    'Pakistan'            : 'Ásia',
    'Bangladesh'          : 'Ásia',
    'Vietnam'             : 'Ásia',
    'Sri Lanka'           : 'Ásia',
    'Qatar'               : 'Ásia',
    'Kuwait'              : 'Ásia',
    'Jordan'              : 'Ásia',
    'Oman'                : 'Ásia',
    'Iraq'                : 'Ásia',
    'Iran'                : 'Ásia',
    # ── África ────────────────────────────────────────────────
    'Nigeria'             : 'África',
    'RSA'                 : 'África',
    'South Africa'        : 'África',
    'Egypt'               : 'África',
    'Morocco'             : 'África',
    'Ghana'               : 'África',
    'Kenya'               : 'África',
    # ── Oceania ───────────────────────────────────────────────
    'Australia'           : 'Oceania',
    'New Zealand'         : 'Oceania',
    # ── Não especificado ──────────────────────────────────────
    'Unspecified'         : 'Não especificado',
}

# Mapeia e detecta países sem cobertura (excluindo nulos)
df['continente'] = df['Country'].map(pais_para_continente)

sem_mapa = (
    df.loc[df['continente'].isna() & df['Country'].notna(), 'Country']
    .unique()
    .tolist()
)

if sem_mapa:
    print(f"AVISO: {len(sem_mapa)} país(es) sem continente — adicionado ao dicionário:")
    for p in sem_mapa:
        print(f"  · {p}")
    # Fallback: marca como "Não especificado"
    df.loc[df['continente'].isna() & df['Country'].notna(), 'continente'] = 'Não especificado'
    print()
else:
    print("OK: todos os países preenchidos foram mapeados.\n")

# Distribuição por continente (totais)
print("=== Distribuição por continente ===\n")
dist = (df.groupby('continente', dropna=False)
          .size()
          .reset_index(name='Registros')
          .sort_values('Registros', ascending=False))
dist['% Total'] = (dist['Registros'] / len(df) * 100).map(lambda x: f"{x:.1f}%")
print(dist.to_string(index=False))

# Detalhamento: países dentro de cada continente
print("\n=== Detalhamento por continente → país ===\n")
total_geral = len(df)

for continente in dist['continente']:
    registros_cont = dist.loc[dist['continente'] == continente, 'Registros'].values[0]
    pct_cont = registros_cont / total_geral * 100
    print(f"── {continente}  ({registros_cont:,} registros | {pct_cont:.1f}% do total)")

    paises = (df[df['continente'] == continente]
              .groupby('Country', dropna=False)
              .size()
              .reset_index(name='Registros')
              .sort_values('Registros', ascending=False))
    paises['% Continente'] = (paises['Registros'] / registros_cont * 100).map(lambda x: f"{x:.1f}%")
    paises['% Total']      = (paises['Registros'] / total_geral    * 100).map(lambda x: f"{x:.2f}%")

    print(paises.to_string(index=False))
    print()

# Salva o output deste step (Output)
base_step_04 = df.copy()
base_step_04.to_csv('output/base_step_04.csv', index=False, sep=';', encoding='cp1252')

print(f">> STEP 04 Concluído | Registros de Input: {total_input:,} | Registros de Output: {len(base_step_04):,}")
