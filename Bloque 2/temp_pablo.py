import plotly.express as px
import streamlit as st
import pandas as pd

def grafico_barras_partido(eventos, partido):
    cond = (eventos["index_partido"] == partido)
    valores = eventos[cond]
    df = pd.crosstab(valores["tipo_evento"], valores["minuto_evento"])
    st.bar_chart(df)

def mapa_calor(eventos, partidos):
    partidos = partidos.rename(columns={"Unnamed: 0":"index_partido"})    
    df = pd.merge(eventos, partidos[["index_partido", "ronda"]], on="index_partido")
    tipo_elegido = st.sidebar.selectbox("Evento elegido:", options=["Todos"] + list(df["tipo_evento"].unique())) # Esto he mirado con IA como se hacía
    if tipo_elegido != "Todos":
        df = df[df["tipo_evento"] == tipo_elegido]

    fig = px.density_heatmap(df, x="minuto_evento", y="tipo_evento", nbinsx=100, color_continuous_scale="Viridis", title="Concentración de Eventos por Minuto")
    fig.update_layout(xaxis=dict(range=[0, 120]))
    st.plotly_chart(fig, use_container_width=True)

def grafico_circular(eventos, partidos):
    selecciones = sorted(pd.concat([partidos["seleccion_local"], partidos["seleccion_visitante"]]).unique())   
    seleccion_elegida = st.selectbox("Selecciona una selección nacional:", options=selecciones)
    df = eventos[eventos["seleccion_evento"] == seleccion_elegida]
    fig = px.pie(df, names='tipo_evento', hole=0.4, title=f"Eventos de {seleccion_elegida}")
    st.plotly_chart(fig, width='stretch')

if __name__ == "__main__":

    partidos = pd.read_excel(r"partidosWC26.xlsx")
    eventos = pd.read_excel(r"eventosWC26.xlsx")
    jugadores = pd.read_excel(r"jugadoresWC26.xlsx")

    grafico_barras_partido(eventos, 1)
    mapa_calor(eventos, partidos)
    grafico_circular(eventos, partidos)