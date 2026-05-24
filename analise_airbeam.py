import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import folium

from folium.plugins import HeatMap


# =============================================================================
# 1. CARREGAMENTO E LIMPEZA DOS DADOS
# =============================================================================

nome_arquivo = 'medida_2_transporte_coletivo_1963151__20260511-3846783-ieipr6.csv'

# -----------------------------------------------------------------------------
# O arquivo do AirBeam possui metadados nas primeiras linhas
# -----------------------------------------------------------------------------
df = pd.read_csv(nome_arquivo, skiprows=8)

# -----------------------------------------------------------------------------
# Renomeando colunas para facilitar a manipulação
# -----------------------------------------------------------------------------
df.rename(columns={
    '1:Measurement_Value': 'Temperatura_F',
    '2:Measurement_Value': 'PM1',
    '3:Measurement_Value': 'PM10',
    '4:Measurement_Value': 'PM2_5',
    '5:Measurement_Value': 'Umidade'
}, inplace=True)

# -----------------------------------------------------------------------------
# Convertendo timestamp para datetime
# -----------------------------------------------------------------------------
df['Timestamp'] = pd.to_datetime(df['Timestamp'])

# -----------------------------------------------------------------------------
# Convertendo temperatura Fahrenheit -> Celsius
# -----------------------------------------------------------------------------
df['Temperatura_C'] = (df['Temperatura_F'] - 32) * 5 / 9

# -----------------------------------------------------------------------------
# Filtrando até 11 de Maio às 10:50:00
# -----------------------------------------------------------------------------
df = df[df['Timestamp'] <= '2026-05-11 10:50:00']

# -----------------------------------------------------------------------------
# Removendo linhas com GPS ausente
# -----------------------------------------------------------------------------
df = df.dropna(subset=['Latitude', 'Longitude'])

# -----------------------------------------------------------------------------
# Suavização da curva de PM2.5
# rolling(10) = média móvel de 10 pontos
# -----------------------------------------------------------------------------
df['PM2_5_suave'] = df['PM2_5'].rolling(10).mean()


# =============================================================================
# 2. ANÁLISE EXPLORATÓRIA (CÁLCULOS ESTATÍSTICOS)
# =============================================================================

print("\n--- Resumo Estatístico das Variáveis ---")

colunas_analise = [
    'Temperatura_C',
    'Umidade',
    'PM1',
    'PM2_5',
    'PM10'
]

print(df[colunas_analise].describe())

print("\n--- Matriz de Correlação (Pearson) ---")

print(df[colunas_analise].corr())


# =============================================================================
# 3. CONFIGURAÇÕES DE GRÁFICOS DE MATERIAL PARTICULADO
# =============================================================================

sns.set_theme(style="whitegrid")


# -----------------------------------------------------------------------------
# CONFIGURAÇÃO 1: Todas as partículas juntas
# -----------------------------------------------------------------------------
plt.figure(figsize=(12, 5))

plt.plot(
    df['Timestamp'],
    df['PM1'],
    label='PM1',
    alpha=0.7,
    color='tab:blue'
)

plt.plot(
    df['Timestamp'],
    df['PM2_5'],
    label='PM2.5',
    alpha=0.8,
    color='tab:orange'
)

plt.plot(
    df['Timestamp'],
    df['PM10'],
    label='PM10',
    alpha=0.6,
    color='tab:green'
)

plt.title(
    'Concentração de Material Particulado (MP) - Visão Geral Sobreposta',
    fontsize=14,
    fontweight='bold'
)

plt.xlabel('Horário da Coleta', fontsize=12)

plt.ylabel(
    'Concentração ($\mu g/m^3$)',
    fontsize=12
)

plt.legend(fontsize=11)

plt.tight_layout()

plt.savefig(
    'grafico_mp_1_todos_juntos.png',
    dpi=300
)

plt.close()


# -----------------------------------------------------------------------------
# CONFIGURAÇÃO 2: Painel comparativo separado
# -----------------------------------------------------------------------------
fig, axs = plt.subplots(
    3,
    1,
    figsize=(12, 10),
    sharex=True
)

# PM1
axs[0].plot(
    df['Timestamp'],
    df['PM1'],
    color='tab:blue',
    linewidth=1.5
)

axs[0].set_title(
    'Evolução Isolada - $PM_{1}$',
    fontsize=12,
    fontweight='bold'
)

axs[0].set_ylabel(
    'Conc. ($\mu g/m^3$)',
    fontsize=10
)

# PM2.5
axs[1].plot(
    df['Timestamp'],
    df['PM2_5'],
    color='tab:orange',
    linewidth=1.5
)

axs[1].plot(
    df['Timestamp'],
    df['PM2_5_suave'],
    color='red',
    linewidth=2,
    label='Média móvel'
)

axs[1].legend()

axs[1].set_title(
    'Evolução Isolada - $PM_{2.5}$',
    fontsize=12,
    fontweight='bold'
)

axs[1].set_ylabel(
    'Conc. ($\mu g/m^3$)',
    fontsize=10
)

# PM10
axs[2].plot(
    df['Timestamp'],
    df['PM10'],
    color='tab:green',
    linewidth=1.5
)

axs[2].set_title(
    'Evolução Isolada - $PM_{10}$',
    fontsize=12,
    fontweight='bold'
)

axs[2].set_ylabel(
    'Conc. ($\mu g/m^3$)',
    fontsize=10
)

axs[2].set_xlabel(
    'Horário da Coleta',
    fontsize=12
)

fig.suptitle(
    'Painel Comparativo de Material Particulado (Até 10:50)',
    fontsize=15,
    fontweight='bold',
    y=0.98
)

plt.tight_layout()

plt.savefig(
    'grafico_mp_2_separados_painel.png',
    dpi=300
)

plt.close()


# -----------------------------------------------------------------------------
# CONFIGURAÇÃO 3: Gráficos individuais
# -----------------------------------------------------------------------------
particulas_dict = {
    'PM1': 'tab:blue',
    'PM2_5': 'tab:orange',
    'PM10': 'tab:green'
}

for nome_coluna, cor_grafico in particulas_dict.items():

    plt.figure(figsize=(10, 4))

    plt.plot(
        df['Timestamp'],
        df[nome_coluna],
        color=cor_grafico,
        linewidth=1.5
    )

    plt.title(
        f'Série Temporal Isolada - {nome_coluna} (Até 10:50)',
        fontsize=13,
        fontweight='bold'
    )

    plt.xlabel(
        'Horário da Coleta',
        fontsize=11
    )

    plt.ylabel(
        'Concentração ($\mu g/m^3$)',
        fontsize=11
    )

    plt.tight_layout()

    plt.savefig(
        f'grafico_mp_3_isolado_{nome_coluna.lower()}.png',
        dpi=300
    )

    plt.close()


# =============================================================================
# 4. PM2.5 x TEMPO
# =============================================================================

plt.figure(figsize=(12, 5))

# Curva original
plt.plot(
    df['Timestamp'],
    df['PM2_5'],
    color='lightcoral',
    linewidth=1,
    alpha=0.5,
    label='PM2.5 Original'
)

# Curva suavizada
plt.plot(
    df['Timestamp'],
    df['PM2_5_suave'],
    color='red',
    linewidth=2,
    label='PM2.5 Suavizado'
)

plt.title(
    'Concentração de PM2.5 ao Longo do Tempo',
    fontsize=14,
    fontweight='bold'
)

plt.xlabel(
    'Horário da Coleta',
    fontsize=12
)

plt.ylabel(
    'Concentração de PM2.5 ($\mu g/m^3$)',
    fontsize=12
)

plt.legend()

plt.tight_layout()

plt.savefig(
    'grafico_pm25_tempo.png',
    dpi=300
)

plt.close()


# =============================================================================
# 5. MAPA DO TRAJETO
# =============================================================================

mapa_trajeto = folium.Map(
    location=[
        df['Latitude'].mean(),
        df['Longitude'].mean()
    ],
    zoom_start=15
)

# Coordenadas do trajeto
coordenadas = list(
    zip(
        df['Latitude'],
        df['Longitude']
    )
)

# Linha do trajeto
folium.PolyLine(
    coordenadas,
    color='blue',
    weight=4,
    opacity=0.8
).add_to(mapa_trajeto)

# Início
folium.Marker(
    coordenadas[0],
    popup='Início do Trajeto',
    icon=folium.Icon(color='green')
).add_to(mapa_trajeto)

# Final
folium.Marker(
    coordenadas[-1],
    popup='Fim do Trajeto',
    icon=folium.Icon(color='red')
).add_to(mapa_trajeto)

# Salva mapa
mapa_trajeto.save('mapa_trajeto.html')


# =============================================================================
# 6. HEATMAP ESPACIAL DE PM2.5
# =============================================================================

mapa_heatmap = folium.Map(
    location=[
        df['Latitude'].mean(),
        df['Longitude'].mean()
    ],
    zoom_start=15
)

# Dados do heatmap
dados_heatmap = [
    [
        row['Latitude'],
        row['Longitude'],
        row['PM2_5']
    ]
    for index, row in df.iterrows()
]

HeatMap(
    dados_heatmap,
    radius=12,
    blur=18,
    max_zoom=1
).add_to(mapa_heatmap)

mapa_heatmap.save('heatmap_pm25.html')


# =============================================================================
# 7. BOXPLOT DAS PARTÍCULAS
# =============================================================================

plt.figure(figsize=(10, 6))

sns.boxplot(
    data=df[['PM1', 'PM2_5', 'PM10']]
)

plt.title(
    'Distribuição Estatística das Partículas',
    fontsize=14,
    fontweight='bold'
)

plt.ylabel(
    'Concentração ($\mu g/m^3$)',
    fontsize=12
)

plt.tight_layout()

plt.savefig(
    'boxplot_particulas.png',
    dpi=300
)

plt.close()


# =============================================================================
# 8. HEATMAP DE CORRELAÇÃO
# =============================================================================

plt.figure(figsize=(8, 6))

matriz_corr = df[colunas_analise].corr()

sns.heatmap(
    matriz_corr,
    annot=True,
    cmap='coolwarm',
    fmt='.2f'
)

plt.title(
    'Mapa de Correlação entre Variáveis',
    fontsize=14,
    fontweight='bold'
)

plt.tight_layout()

plt.savefig(
    'heatmap_correlacao.png',
    dpi=300
)

plt.close()


# =============================================================================
# 9. FINALIZAÇÃO
# =============================================================================

print("\nAnálises e gráficos gerados com sucesso!")

print("""
Arquivos criados:

GRÁFICOS:
- grafico_mp_1_todos_juntos.png
- grafico_mp_2_separados_painel.png
- grafico_mp_3_isolado_pm1.png
- grafico_mp_3_isolado_pm2_5.png
- grafico_mp_3_isolado_pm10.png
- grafico_pm25_tempo.png
- boxplot_particulas.png
- heatmap_correlacao.png

MAPAS:
- mapa_trajeto.html
- heatmap_pm25.html
""")