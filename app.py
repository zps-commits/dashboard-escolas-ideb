"""
Dashboard de Educação Brasileira — IDEB
Análise de escolas brasileiras: IDEB, alunos e infraestrutura.
Fonte de dados: escolas.csv
"""

import pandas as pd
import plotly.express as px
import streamlit as st

# ----------------------------------------------------------------------
# 1. CONFIGURAÇÃO DA PÁGINA
# ----------------------------------------------------------------------
st.set_page_config(
    page_title="Dashboard IDEB — Educação Brasileira",
    page_icon="🎓",
    layout="wide",
)

st.title("🎓 Dashboard de Educação Brasileira — IDEB")
st.caption(
    "Análise do IDEB (2021 e 2023), quantidade de alunos e infraestrutura escolar."
)


# ----------------------------------------------------------------------
# 2. CARREGAMENTO DOS DADOS (com cache e tratamento de erro)
# ----------------------------------------------------------------------
@st.cache_data
def carregar_dados(caminho: str = "escolas.csv") -> pd.DataFrame:
    """Lê o CSV de escolas. O cache evita reler o arquivo a cada interação."""
    df = pd.read_csv(caminho)
    return df


try:
    df = carregar_dados()
except FileNotFoundError:
    st.error(
        "❌ Arquivo **escolas.csv** não encontrado. "
        "Coloque o arquivo na mesma pasta do app.py e recarregue a página."
    )
    st.stop()

# Colunas opcionais — só usamos se realmente existirem no arquivo
tem_internet = "Internet" in df.columns
tem_biblioteca = "Biblioteca" in df.columns


# ----------------------------------------------------------------------
# 3. FILTROS NA SIDEBAR
# ----------------------------------------------------------------------
st.sidebar.header("🔎 Filtros")

# Filtro por Região
regioes = sorted(df["Regiao"].unique())
regioes_sel = st.sidebar.multiselect(
    "Região", options=regioes, default=regioes
)

# Filtro por UF (depende das regiões já escolhidas)
ufs_disponiveis = sorted(df[df["Regiao"].isin(regioes_sel)]["UF"].unique())
ufs_sel = st.sidebar.multiselect(
    "UF (Estado)", options=ufs_disponiveis, default=ufs_disponiveis
)

# Filtro por mínimo de alunos
min_alunos_dataset = int(df["Alunos"].min())
max_alunos_dataset = int(df["Alunos"].max())
min_alunos = st.sidebar.slider(
    "Mínimo de alunos",
    min_value=min_alunos_dataset,
    max_value=max_alunos_dataset,
    value=min_alunos_dataset,
)

# Filtro por Internet (somente se a coluna existir)
internet_sel = "Todos"
if tem_internet:
    internet_sel = st.sidebar.radio(
        "Possui Internet?", options=["Todos", "Sim", "Nao"], horizontal=True
    )

# Filtro por Biblioteca (somente se a coluna existir)
biblioteca_sel = "Todos"
if tem_biblioteca:
    biblioteca_sel = st.sidebar.radio(
        "Possui Biblioteca?", options=["Todos", "Sim", "Nao"], horizontal=True
    )

# ----------------------------------------------------------------------
# Aplicação dos filtros
# ----------------------------------------------------------------------
df_filtrado = df[
    df["Regiao"].isin(regioes_sel)
    & df["UF"].isin(ufs_sel)
    & (df["Alunos"] >= min_alunos)
].copy()

if tem_internet and internet_sel != "Todos":
    df_filtrado = df_filtrado[df_filtrado["Internet"] == internet_sel]

if tem_biblioteca and biblioteca_sel != "Todos":
    df_filtrado = df_filtrado[df_filtrado["Biblioteca"] == biblioteca_sel]


# ----------------------------------------------------------------------
# 4. TRATAMENTO DE CASO VAZIO
# ----------------------------------------------------------------------
if df_filtrado.empty:
    st.warning(
        "⚠️ Nenhuma escola encontrada com os filtros selecionados. "
        "Ajuste os filtros na barra lateral para visualizar os dados."
    )
    st.stop()


# ----------------------------------------------------------------------
# 5. KPIs / MÉTRICAS
# ----------------------------------------------------------------------
st.subheader("📌 Indicadores Gerais")

total_escolas = len(df_filtrado)
total_alunos = int(df_filtrado["Alunos"].sum())
media_ideb_2021 = df_filtrado["IDEB_2021"].mean()
media_ideb_2023 = df_filtrado["IDEB_2023"].mean()
variacao_media = media_ideb_2023 - media_ideb_2021

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Escolas", total_escolas)
col2.metric("Alunos", f"{total_alunos:,}".replace(",", "."))
col3.metric("Média IDEB 2021", f"{media_ideb_2021:.2f}")
col4.metric("Média IDEB 2023", f"{media_ideb_2023:.2f}")
col5.metric("Variação IDEB", f"{variacao_media:+.2f}", delta=f"{variacao_media:+.2f}")

# Percentuais de infraestrutura (só se as colunas existirem)
if tem_internet or tem_biblioteca:
    colA, colB = st.columns(2)
    if tem_internet:
        pct_internet = (df_filtrado["Internet"] == "Sim").mean() * 100
        colA.metric("% Escolas com Internet", f"{pct_internet:.0f}%")
    if tem_biblioteca:
        pct_biblioteca = (df_filtrado["Biblioteca"] == "Sim").mean() * 100
        colB.metric("% Escolas com Biblioteca", f"{pct_biblioteca:.0f}%")

st.divider()


# ----------------------------------------------------------------------
# 6. GRÁFICOS EM ABAS (st.tabs)
# ----------------------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs(
    ["🏫 IDEB por Escola", "📈 Evolução 2021→2023", "🗺️ Por Região/UF", "🏗️ Infraestrutura"]
)

# --- Aba 1: IDEB 2023 por escola (barras) ---
with tab1:
    st.markdown("#### IDEB 2023 por Escola")
    df_ord = df_filtrado.sort_values("IDEB_2023", ascending=False)
    fig1 = px.bar(
        df_ord,
        x="IDEB_2023",
        y="Escola",
        orientation="h",
        color="IDEB_2023",
        color_continuous_scale="Blues",
        text="IDEB_2023",
    )
    fig1.update_layout(yaxis=dict(autorange="reversed"), height=max(400, total_escolas * 25))
    st.plotly_chart(fig1, use_container_width=True)

# --- Aba 2: Comparação IDEB 2021 vs 2023 ---
with tab2:
    st.markdown("#### Comparação IDEB 2021 x 2023")
    df_long = df_filtrado.melt(
        id_vars="Escola",
        value_vars=["IDEB_2021", "IDEB_2023"],
        var_name="Ano",
        value_name="IDEB",
    )
    df_long["Ano"] = df_long["Ano"].str.replace("IDEB_", "")
    fig2 = px.bar(
        df_long,
        x="Escola",
        y="IDEB",
        color="Ano",
        barmode="group",
        color_discrete_map={"2021": "#9ecae1", "2023": "#08519c"},
    )
    fig2.update_layout(xaxis_tickangle=-45, height=500)
    st.plotly_chart(fig2, use_container_width=True)

# --- Aba 3: Média do IDEB por Região e por UF ---
with tab3:
    st.markdown("#### Média do IDEB por Região e por UF")
    c1, c2 = st.columns(2)

    media_regiao = (
        df_filtrado.groupby("Regiao")[["IDEB_2021", "IDEB_2023"]]
        .mean()
        .reset_index()
        .sort_values("IDEB_2023", ascending=False)
    )
    fig3a = px.bar(
        media_regiao,
        x="Regiao",
        y="IDEB_2023",
        color="IDEB_2023",
        color_continuous_scale="Greens",
        text_auto=".2f",
        title="Média IDEB 2023 por Região",
    )
    c1.plotly_chart(fig3a, use_container_width=True)

    media_uf = (
        df_filtrado.groupby("UF")["IDEB_2023"]
        .mean()
        .reset_index()
        .sort_values("IDEB_2023", ascending=False)
    )
    fig3b = px.bar(
        media_uf,
        x="UF",
        y="IDEB_2023",
        color="IDEB_2023",
        color_continuous_scale="Oranges",
        text_auto=".2f",
        title="Média IDEB 2023 por UF",
    )
    c2.plotly_chart(fig3b, use_container_width=True)

# --- Aba 4: Infraestrutura (Internet e Biblioteca) ---
with tab4:
    st.markdown("#### Infraestrutura Escolar")
    if not (tem_internet or tem_biblioteca):
        st.info("As colunas de infraestrutura (Internet/Biblioteca) não existem no arquivo.")
    else:
        cols = st.columns(2)
        if tem_internet:
            cont_int = df_filtrado["Internet"].value_counts().reset_index()
            cont_int.columns = ["Internet", "Quantidade"]
            fig_int = px.pie(
                cont_int,
                names="Internet",
                values="Quantidade",
                title="Escolas com Internet",
                color="Internet",
                color_discrete_map={"Sim": "#08519c", "Nao": "#cccccc"},
                hole=0.4,
            )
            cols[0].plotly_chart(fig_int, use_container_width=True)
        if tem_biblioteca:
            cont_bib = df_filtrado["Biblioteca"].value_counts().reset_index()
            cont_bib.columns = ["Biblioteca", "Quantidade"]
            fig_bib = px.pie(
                cont_bib,
                names="Biblioteca",
                values="Quantidade",
                title="Escolas com Biblioteca",
                color="Biblioteca",
                color_discrete_map={"Sim": "#238b45", "Nao": "#cccccc"},
                hole=0.4,
            )
            cols[1].plotly_chart(fig_bib, use_container_width=True)


# ----------------------------------------------------------------------
# 7. TABELA COMPLETA (expander + dataframe)
# ----------------------------------------------------------------------
st.divider()
with st.expander("📋 Ver tabela completa dos dados filtrados"):
    st.dataframe(df_filtrado, use_container_width=True)
    st.caption(f"Exibindo {len(df_filtrado)} de {len(df)} escolas do arquivo original.")
