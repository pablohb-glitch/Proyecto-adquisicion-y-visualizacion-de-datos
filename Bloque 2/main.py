import plotly.express as px
import streamlit as st
import pandas as pd

def grafico_barras_partido(eventos, partido):
    cond = (eventos["index_partido"] == partido)
    valores = eventos[cond]
    print(valores.head(3))
    st.bar_chart(valores)

if __name__ == "__main__":

    partidos = pd.read_excel(r"partidosWC26.xlsx")
    eventos = pd.read_excel(r"eventosWC26.xlsx")
    jugadores = pd.read_excel(r"jugadoresWC26.xlsx")

    grafico_barras_partido(eventos, 1)