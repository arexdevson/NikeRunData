import streamlit as st
import matplotlib.cm as cm
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sqlalchemy import create_engine
from sqlalchemy.exc import ProgrammingError
from dotenv import load_dotenv
import os
import seaborn as sns

# --- CONFIGURAÇÃO ---
st.set_page_config(page_title="Análise de Corridas Nike", layout="wide")
st.title("🏃‍♂️ Painel de Corridas - Nike Run Club (via PostgreSQL)")

# --- CARREGAR VARIÁVEIS DE AMBIENTE ---
load_dotenv()

DB_HOST = os.getenv('DB_HOST_PROD')
DB_PORT = os.getenv('DB_PORT_PROD')
DB_NAME = os.getenv('DB_NAME_PROD')
DB_USER = os.getenv('DB_USER_PROD')
DB_PASS = os.getenv('DB_PASS_PROD')

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# --- FUNÇÕES ---
@st.cache_data
def get_data():
    try:
        engine = create_engine(DATABASE_URL)
        query = "SELECT * FROM public.corridas_nike_formatado"  # 👉 ajuste aqui o nome da sua tabela
        df = pd.read_sql(query, engine)
        df["inicio"] = pd.to_datetime(df["inicio"], errors="coerce")
        return df
    except ProgrammingError as e:
        st.error(f"Erro ao acessar o banco: {e}")
        return pd.DataFrame()

def exibir_valores_no_grafico(ax):
    for p in ax.patches:
        ax.annotate(f"{p.get_height():.2f}",
                    (p.get_x() + p.get_width() / 2., p.get_height()),
                    ha='center', va='center', xytext=(0, 8),
                    textcoords='offset points', fontsize=9, color='black', weight='bold')

def sugerir_nomes_cluster(df_cluster):
    nomes = []
    for i in range(df_cluster["Cluster"].nunique()):
        sub = df_cluster[df_cluster["Cluster"] == i]
        dist = sub["Distância (km)"].mean()
        vel = sub["Velocidade média (km/h)"].mean()
        dur = sub["Duração (min)"].mean()
        temp = sub["Temperatura (°C)"].mean()

        if dist > 7 and dur > 45:
            nome = "Longão de Resistência"
        elif vel > 10 and dist < 5:
            nome = "Treino de Velocidade"
        elif temp >= 28:
            nome = "Corrida em Calor Intenso"
        else:
            nome = "Corrida Moderada"
        nomes.append((i, nome))
    return nomes


# --- CARREGAR DADOS ---
with st.spinner("Carregando dados do banco..."):
    df = get_data()

if df.empty:
    st.warning("Nenhum dado foi retornado da tabela. Verifique a conexão ou a query SQL.")
    st.stop()

# --- MENU LATERAL ---
aba = st.sidebar.radio("Selecione a análise:", [
    "📊 Análise Exploratória",
    "🧩 Clusterização de Treinos",
    "📈 Tendência Mensal"
])

# --- ABA 1: ANÁLISE EXPLORATÓRIA ---
if aba == "📊 Análise Exploratória":
    st.header("📊 Análise Exploratória de Corridas")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Distância média por dia da semana")
        dist_media = df.groupby("Dia da Semana")["Distância (km)"].mean().reindex(
            ["Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira", "Sábado", "Domingo"]
        )
        fig, ax = plt.subplots(figsize=(7,4))
        dist_media.plot(kind="bar", color="royalblue", ax=ax)
        ax.set_ylabel("Distância média (km)")
        exibir_valores_no_grafico(ax)
        st.pyplot(fig)

    with col2:
        st.subheader("Velocidade média (km/h) por dia da semana")
        vel_media = df.groupby("Dia da Semana")["Velocidade média (km/h)"].mean().reindex(
            ["Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira", "Sábado", "Domingo"]
        )
        fig, ax = plt.subplots(figsize=(7,4))
        vel_media.plot(kind="bar", color="orange", ax=ax)
        ax.set_ylabel("Velocidade média (km/h)")
        exibir_valores_no_grafico(ax)
        st.pyplot(fig)

    st.markdown("---")
    st.subheader("📅 Evolução da distância ao longo do tempo (por ano)")

    df["Ano"] = df["inicio"].dt.year

    anos = sorted(df["Ano"].unique())

    for ano in anos:
        grupo = df[df["Ano"] == ano].sort_values("inicio")
        
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.plot(grupo["inicio"], grupo["Distância (km)"], marker="o", color='tab:blue')
        
        # rótulos de valores
        for j, v in enumerate(grupo["Distância (km)"]):
            ax.text(grupo["inicio"].iloc[j], v + 0.1, f"{v:.1f}", ha='center', fontsize=8)
        
        ax.set_ylabel("Distância (km)")
        ax.set_xlabel("Data")
        ax.set_title(f"Evolução da Distância - {ano}")
        
        st.pyplot(fig)

# --- ABA 2: CLUSTERIZAÇÃO ---
elif aba == "🧩 Clusterização de Treinos":
    st.header("🧩 Identificação de Tipos de Treino (Clusterização)")

    # --- Features novas ---
    df["Ritmo (min/km)"] = df["Duração (min)"] / df["Distância (km)"]

    features = ["Distância (km)", "Velocidade média (km/h)", "Duração (min)", "Ritmo (min/km)", "Temperatura (°C)"]
    X = df[features].dropna()

    # --- Padronização ---
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # --- Clusterização ---
    kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
    clusters = kmeans.fit_predict(X_scaled)

    df_cluster = df.loc[X.index].copy()
    df_cluster["Cluster"] = clusters

    # --- Sugestão de nomes (ajustável) ---
    def sugerir_nomes_cluster(df_cluster):
        nomes = []
        for i in range(df_cluster["Cluster"].nunique()):
            sub = df_cluster[df_cluster["Cluster"] == i]
            
            # --- Médias das features ---
            avg_dist = sub["Distância (km)"].mean()
            avg_speed = sub["Velocidade média (km/h)"].mean()
            avg_dur = sub["Duração (min)"].mean()
            avg_temp = sub["Temperatura (°C)"].mean()
            
            # --- Score simples de intensidade ---
            # Ajuste os pesos conforme fizer sentido
            score = 0
            # Distância (mais longa = +1)
            if avg_dist > 6:
                score += 1
            elif avg_dist > 4.5:
                score += 0.5
            
            # Velocidade (mais rápida = +1)
            if avg_speed > 8:
                score += 1
            elif avg_speed > 6:
                score += 0.5
            
            # Duração (mais longa = +0.5)
            if avg_dur > 40:
                score += 0.5
            elif avg_dur > 30:
                score += 0.25
            
            # Temperatura (mais quente = treino mais difícil = +0.25)
            if avg_temp > 30:
                score += 0.25
            elif avg_temp > 25:
                score += 0.1
            
            # --- Classificação final ---
            if score >= 2:
                nome = "Corrida Intensa"
            elif score >= 1:
                nome = "Corrida Moderada"
            else:
                nome = "Corrida Leve"
            
            nomes.append((i, nome))
        
        return nomes

    nomes_clusters = sugerir_nomes_cluster(df_cluster)
    mapa_nomes = {i: nome for i, nome in nomes_clusters}
    df_cluster["Tipo de Treino"] = df_cluster["Cluster"].map(mapa_nomes)

    fig, ax = plt.subplots(figsize=(8,5))

    # Normalizar temperatura para colormap
    norm_temp = (df_cluster["Temperatura (°C)"] - df_cluster["Temperatura (°C)"].min()) / \
                (df_cluster["Temperatura (°C)"].max() - df_cluster["Temperatura (°C)"].min())

    cores_clusters = ["royalblue", "orange", "green"]

    for i in range(3):
        sub = df_cluster[df_cluster["Cluster"] == i]
        sc = ax.scatter(
            sub["Distância (km)"],
            sub["Velocidade média (km/h)"],
            s=sub["Duração (min)"],        # tamanho = duração
            c=norm_temp[sub.index],        # cor = temperatura
            cmap='coolwarm',
            alpha=0.7,
            edgecolor=cores_clusters[i],   # contorno = cluster
            label=f"{mapa_nomes[i]} ({len(sub)})"
        )

    ax.set_xlabel("Distância (km)")
    ax.set_ylabel("Velocidade média (km/h)")
    ax.set_title("Clusters de Corridas (Tamanho = Duração, Cor = Temperatura)")

    # legenda clusters
    ax.legend()

    # adicionar colorbar para temperatura
    sm = plt.cm.ScalarMappable(cmap='coolwarm', norm=plt.Normalize(vmin=df_cluster["Temperatura (°C)"].min(),
                                                                    vmax=df_cluster["Temperatura (°C)"].max()))
    sm.set_array([])
    cbar = plt.colorbar(sm, ax=ax)
    cbar.set_label("Temperatura (°C)")

    st.pyplot(fig)

    # --- Tabela final ---
    st.dataframe(df_cluster[["inicio", "Dia da Semana", "Distância (km)", 
                            "Velocidade média (km/h)", "Duração (min)", 
                            "Temperatura (°C)", "Calorias (kcal)", "Ritmo (min/km)", "Tipo de Treino"]])
# --- ABA 3: TENDÊNCIA MENSAL ---
elif aba == "📈 Tendência Mensal":
    st.header("📈 Evolução Mensal de Performance")

    df["AnoMes"] = df["inicio"].dt.to_period("M").astype(str)

    resumo = df.groupby("AnoMes").agg({
        "Distância (km)": "sum",
        "Velocidade média (km/h)": "mean",
        "Calorias (kcal)": "mean",
        "Temperatura (°C)": "mean"
    }).reset_index()

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Distância Total por Mês")
        fig, ax = plt.subplots(figsize=(7,4))
        ax.bar(resumo["AnoMes"], resumo["Distância (km)"], color="royalblue")
        for i, v in enumerate(resumo["Distância (km)"]):
            ax.text(i, v + 0.1, f"{v:.1f}", ha='center', fontsize=8)
        plt.xticks(rotation=45)
        st.pyplot(fig)

    with col2:
        st.subheader("Velocidade Média (km/h) por Mês")
        fig, ax = plt.subplots(figsize=(7,4))
        ax.plot(resumo["AnoMes"], resumo["Velocidade média (km/h)"], marker="o", color="orange")
        for i, v in enumerate(resumo["Velocidade média (km/h)"]):
            ax.text(i, v + 0.05, f"{v:.2f}", ha='center', fontsize=8)
        plt.xticks(rotation=45)
        st.pyplot(fig)

    st.markdown("---")
    st.subheader("🔥 Calorias Médias e Temperatura Média por Mês")
    fig, ax1 = plt.subplots(figsize=(9,4))
    ax1.bar(resumo["AnoMes"], resumo["Calorias (kcal)"], color="green", label="Calorias (kcal)")
    ax2 = ax1.twinx()
    ax2.plot(resumo["AnoMes"], resumo["Temperatura (°C)"], color="red", marker="o", label="Temperatura (°C)")
    ax1.legend(loc="upper left")
    ax2.legend(loc="upper right")
    plt.xticks(rotation=45)
    st.pyplot(fig)
