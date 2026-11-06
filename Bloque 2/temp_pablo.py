import plotly.express as px
import streamlit as st
import pandas as pd

def grafico_barras_partido(eventos):
    partido = st.selectbox("Selecciona un partido (ID):", options=sorted(eventos["index_partido"].unique())) # Selección del partido que se quiere ver
    cond = (eventos["index_partido"] == partido) # Condición para el filtro
    valores = eventos[cond] #Filtro para seleccionar unicamente el partido deseado
    df = pd.crosstab(valores["minuto_evento"], valores["tipo_evento"]) # Creación tabla para contar valores
    st.bar_chart(df) #Implementación en el streamlit

def mapa_calor(eventos, partidos):
    df = pd.merge(eventos, partidos[["index_partido", "ronda"]], on="index_partido") # Juntamos eventos con la ronda en función del indice del partido
    tipo_elegido = st.sidebar.selectbox("Evento elegido:", options=["Todos"] + list(df["tipo_evento"].unique())) # Tipo evento eligido
    if tipo_elegido != "Todos":
        df = df[df["tipo_evento"] == tipo_elegido] # Si no se escogen todos los eventos solo se coge uno, hay que filtrar el dataframe
        
    # Se crea el gráfico de calor, limitando el eje X para los minutos a 120
    fig = px.density_heatmap(df, x="minuto_evento", y="tipo_evento", nbinsx=100, color_continuous_scale="Viridis", title="Concentración de Eventos por Minuto")
    fig.update_layout(xaxis=dict(range=[0, 120]))
    st.plotly_chart(fig, use_container_width=True)

def grafico_circular(eventos, partidos):
    # Cogemos todas las selecciones que han jugado partidos
    selecciones = sorted(pd.concat([partidos["seleccion_local"], partidos["seleccion_visitante"]]).unique())   
    seleccion_elegida = st.selectbox("Selecciona una selección nacional:", options=selecciones) # Seleccion elegida a partir de la lista anterior
    df = eventos[eventos["seleccion_evento"] == seleccion_elegida] # FIltrado de partidos en función de la selección elegida
    fig = px.pie(df, names="tipo_evento", hole=0.4, title=f"Eventos de {seleccion_elegida}") # Creación gráfico
    st.plotly_chart(fig, width="stretch") # Incorporación gráfico a la página de streamlit

def diagrama_cajas_arbitros(eventos, partidos):
    tarjetas = eventos[eventos["tipo_evento"].isin(["Yellow Card", "Red Card"])] # Para elegir aquellos eventos que son tarjeta
    conteo = tarjetas.groupby("index_partido").size().reset_index(name="total") # Conteo del número de tarjetas en cada parido
    df = pd.merge(partidos, conteo, on="index_partido", how="left").fillna({"total": 0}) # Asociación partidos con el número de tarjetas que han tenido
    df["partido"] = df["seleccion_local"] + " vs " + df["seleccion_visitante"] # Título partido jugado
    fig = px.box(df, x="ronda", y="total", points="all", hover_data=["partido", "arbitro_partido"]) # Creación boxplot
    st.plotly_chart(fig, width="stretch") # Incorporación del gráfico en la página del streamlit

def indice_intervencion_arbitral(eventos, partidos):
    pesos = {"Yellow Card": 1.0, "Red Card": 3.0, "VAR Review": 1.0, "Goal": 0.2} # Lista del valor de cada evento
    df = eventos
    # A continuación se crean las opciones que dan a eligir la ronda y la selección
    df['puntos'] = df['tipo_evento'].map(pesos).fillna(0) # Asignación de puntos en función de su peso
    indice = df.groupby('index_partido')['puntos'].sum().reset_index(name='indice') # Suma de los puntos de cada partido
    df = pd.merge(partidos, indice, on="index_partido", how="left").fillna({"indice": 0}) #Asociación de cad partido con sus puntos
    # Ahora se da a elegir mediante estas cajas la ronda y selección en especifíco que se desea estudiar
    ronda = st.selectbox("Ronda:", options=["Todas"] + sorted(df["ronda"].dropna().unique().tolist()))
    sel = st.selectbox("Selección:", options=["Todas"] + sorted(pd.concat([df["seleccion_local"], df["seleccion_visitante"]]).unique().tolist()))
    if ronda != "Todas": 
        df = df[df["ronda"] == ronda]
    if sel != "Todas": 
        df = df[(df["seleccion_local"] == sel) | (df["seleccion_visitante"] == sel)]

    medias = df.groupby("arbitro_partido")["indice"].mean().reset_index(name="media") # Calculamos la media de cada árbirtro
    df = pd.merge(df, medias, on="arbitro_partido", how="left") # Asociamos a cada árbitro su media

    # Creación del gráfico
    fig = px.scatter(df, x="indice", y="arbitro_partido", color="ronda")
    fig.add_trace(px.scatter(medias, x="media", y="arbitro_partido").update_traces(marker=dict(symbol="diamond", size=12, color="red")).data[0])
    st.plotly_chart(fig, width="stretch") # Incorporación del gráfico en la página del streamlti

    
if __name__ == "__main__":
    # Importación de datos
    partidos = pd.read_excel(r"partidosWC26.xlsx")
    partidos = partidos.rename(columns={"Unnamed: 0":"index_partido"}) # Para renombrar la columna correspondiente a los indices de los partidos
    eventos = pd.read_excel(r"eventosWC26.xlsx")
    jugadores = pd.read_excel(r"jugadoresWC26.xlsx")

    grafico_barras_partido(eventos)
    mapa_calor(eventos, partidos)
    grafico_circular(eventos, partidos)
    diagrama_cajas_arbitros(eventos, partidos)
    indice_intervencion_arbitral(eventos, partidos)