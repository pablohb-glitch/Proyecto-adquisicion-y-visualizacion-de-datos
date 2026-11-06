import pandas as pd
import numpy as np
import plotly.express as px
import streamlit as st

def jugadores_stream():
    df_jugadores = pd.read_excel(r'jugadoresWC26.xlsx')
    print(df_jugadores.columns)
    st.set_page_config(
        page_title="Analisis jugadores Mundial",
        layout='centered',
    )
    st.subheader("Filtros del Analisis")
    df_180 = df_jugadores[df_jugadores['minutos_jugados']>=180].copy()

    criterio = st.radio(
    "Selecciona el criterio para filtrar los datos:",
    options=["Sin filtro", "Selección", "Partidos Jugados", "Posición"],
    horizontal=True)
    df_plot = df_180.copy()
    df_plot = df_180.copy()

    if criterio == "Selección":
        opciones_pais = sorted(df_180["seleccion_nacional"].unique())
        sel_pais = st.multiselect("Selecciona una o más selecciones:", opciones_pais, default=opciones_pais[:4])
        if sel_pais:
            df_plot = df_180[df_180["seleccion_nacional"].isin(sel_pais)]

    elif criterio == "Partidos Jugados":
        min_pj = int(df_180["partidos_jugados"].min())
        max_pj = int(df_180["partidos_jugados"].max())
        rango_pj = st.slider("Rango de partidos disputados:", min_pj, max_pj, (min_pj, max_pj))
        df_plot = df_180[df_180["partidos_jugados"].between(rango_pj[0], rango_pj[1])]

    elif criterio == "Posición":
        opciones_pos = sorted(df_180["posicion"].unique())
        sel_pos = st.multiselect("Selecciona posición(es):", opciones_pos, default=opciones_pos)
        if sel_pos:
            df_plot = df_180[df_180["posicion"].isin(sel_pos)]

        # Gráfico de dispersión
    grafico = px.scatter(
        df_plot,
        x="valor_mercado",
        y="calificacion_media",
        color="posicion",
        hover_name="nombre_jugador",
        hover_data={
            "seleccion_nacional": True,
            "partidos_jugados": True,
            "minutos_jugados": True,
            "valor_mercado": ":,.0f",
            "calificacion_media": ":.2f"
        },
        labels={
            "valor_mercado": "Valor de Mercado (€)",
            "calificacion_media": "Calificación Media",
            "posicion": "Posición"
        },
        title=f"Valor de Mercado vs Calificación Media ({len(df_plot)} jugadores)",
        template="plotly_white",
    )



    st.plotly_chart(grafico, use_container_width=True)

    if len(df_plot) > 2:
        pearson = df_plot["valor_mercado"].corr(df_plot["calificacion_media"])
        
        col_m1, col_m2 = st.columns(2)
        col_m1.metric("Correlación Lineal (Pearson)", f"{pearson:.3f}")
    ## 2 grafica
        st.subheader("TOP 15")

    def min_max(col):
        rango = col.max() - col.min()
        return (col - col.min()) / rango if rango > 0 else 0
    # Manejo seguro de minutos para evitar divisiones por 0
    minutos_seguros = df_jugadores["minutos_jugados"].replace(0, pd.NA)

    df_jugadores["goles_minuto"] = (df_jugadores["goles"] / minutos_seguros).fillna(0)
    df_jugadores["asistencias_minuto"] = (df_jugadores["asistencias"] / minutos_seguros).fillna(0)
    df_jugadores["goles_asistencias_minuto"] = ((df_jugadores["goles"] + df_jugadores["asistencias"]) / minutos_seguros).fillna(0)
    df_jugadores["goles_concedidos_minuto"] = (df_jugadores["goles_concedidos"] / minutos_seguros).fillna(0)
    df_jugadores["tarjetas_amarillas_minuto"] = (df_jugadores["tarjetas_amarillas"] / minutos_seguros).fillna(0)
    df_jugadores["tarjetas_rojas_minuto"] = (df_jugadores["tarjetas_rojas"] / minutos_seguros).fillna(0)
    df_jugadores["ranking_mercado_int"] = df_jugadores["valor_mercado"].rank(ascending=False, method="min").astype(int)
    df_jugadores["metrica_agregada"] = (
    0.35 * min_max(df_jugadores["goles_minuto"]) +
    0.25 * min_max(df_jugadores["asistencias_minuto"]) +
    0.15 * min_max(df_jugadores["calificacion_media"]) -
    0.10 * min_max(df_jugadores["goles_concedidos_minuto"]) -
    0.05 * min_max(df_jugadores["tarjetas_amarillas_minuto"]) -
    0.10 * min_max(df_jugadores["tarjetas_rojas_minuto"]))

    metricas_dict = {
    "Métrica Agregada Ponderada": "metrica_agregada",
    "Goles por Minuto": "goles_minuto",
    "Goles + Asistencias por Minuto": "goles_asistencias_minuto",
    "Asistencias por Minuto": "asistencias_minuto",
    "Goles Concedidos por Minuto": "goles_concedidos_minuto",
    "Tarjetas Amarillas por Minuto": "tarjetas_amarillas_minuto",
    "Tarjetas Rojas por Minuto": "tarjetas_rojas_minuto"}
    metrica_seleccionada = st.selectbox("Seleccione la métrica a visualizar en barras:", list(metricas_dict.keys()))
    col_metrica = metricas_dict[metrica_seleccionada]



    min_minutos = st.slider("Minutos mínimos jugados para entrar al Top 15:", min_value=45, max_value=300, value=90)
    df_filtrado_top = df_jugadores[df_jugadores["minutos_jugados"] >= min_minutos].copy()

    orden_asc = col_metrica in ["goles_concedidos_minuto", "tarjetas_amarillas_minuto", "tarjetas_rojas_minuto"]
    top15 = df_filtrado_top.sort_values(by=col_metrica, ascending=orden_asc).head(15).copy()

    # 5. Gráfico de barras horizontales
    fig_barras = px.bar(
        top15,
        x=col_metrica,
        y="nombre_jugador",
        orientation="h",
        text="ranking_mercado_int",
        color="valor_mercado",
        color_continuous_scale="Blues",
        hover_data={
            "seleccion_nacional": True,
            "posicion": True,
            "minutos_jugados": True,
            "goles": True,
            "asistencias": True,
            "ranking_mercado_int": True,
            "valor_mercado": ":,.0f"
        },
        labels={
            col_metrica: metrica_seleccionada,
            "nombre_jugador": "Jugador",
            "valor_mercado": "Valor de Mercado (€)",
            "ranking_mercado_int": "Ranking Mercado"
        },
        title=f"Top 15 Jugadores: {metrica_seleccionada} (Puesto en Valor de Mercado)",
        template="plotly_white"
    )

    fig_barras.update_layout(yaxis=dict(autorange="reversed"))
    fig_barras.update_traces(textposition="outside")

    st.plotly_chart(fig_barras, use_container_width=True)

    st.subheader(" Gráfico de Burbujas: Minutos Jugados vs Calificación Media")

    df_jugadores["ha_marcado"] = "Sin Gol"
    df_jugadores.loc[df_jugadores["goles"] > 0, "ha_marcado"] = "Marcó Gol"

    selecciones_disp = sorted(df_jugadores["seleccion_nacional"].dropna().unique())
    sel_pais = st.multiselect(
        "Filtrar por Selección:",
        options=selecciones_disp,
        default=[])
    posiciones_disp = sorted(df_jugadores["posicion"].dropna().unique())

    sel_pos = st.multiselect(
        "Filtrar por Posición:",
        options=posiciones_disp,
        default=[]
    )
    df_burbujas = df_jugadores.copy()
    if sel_pais:
        df_burbujas = df_burbujas[df_burbujas["seleccion_nacional"].isin(sel_pais)]

    if sel_pos:
        df_burbujas = df_burbujas[df_burbujas["posicion"].isin(sel_pos)]

    # 4. Gráfico de burbujas en Plotly
    fig_bubble = px.scatter(
        df_burbujas,
        x="minutos_jugados",
        y="calificacion_media",
        size="valor_mercado",
        color="ha_marcado",
        color_discrete_map={
            "Marcó Gol(es)": "#00CC96",  # Verde destacado
            "Sin Gol": "#636EFA"          # Azul
        },
        hover_name="nombre_jugador",
        hover_data={
            "seleccion_nacional": True,
            "posicion": True,
            "club_jugador": True,
            "goles": True,
            "asistencias": True,
            "valor_mercado": ":,.0f",
            "minutos_jugados": True,
            "ha_marcado": False
        },
        labels={
            "minutos_jugados": "Minutos Jugados",
            "calificacion_media": "Calificación Media",
            "valor_mercado": "Valor de Mercado (€)",
            "ha_marcado": "Goles"
        },
        title=f"Minutos vs Calificación Media ({len(df_burbujas)} jugadores)",
        template="plotly_white",
        size_max=38
    )


    

    fig_bubble.update_layout(
    xaxis=dict(gridcolor="#F0F2F6"),
    yaxis=dict(gridcolor="#F0F2F6"),
    legend_title_text="GOL/ NO GOL"
    )

    st.plotly_chart(fig_bubble, use_container_width=True)

def grafico_barras_partido(eventos):
    st.subheader("Gráfico de barras de los eventos por partido")
    partido = st.selectbox("Selecciona un partido por índice:", options=sorted(eventos["index_partido"].unique())) # Selección del partido que se quiere ver
    cond = (eventos["index_partido"] == partido) # Condición para el filtro
    valores = eventos[cond] #Filtro para seleccionar unicamente el partido deseado
    df = pd.crosstab(valores["minuto_evento"], valores["tipo_evento"]) # Creación tabla para contar valores
    st.bar_chart(df) #Implementación en el streamlit

def mapa_calor(eventos, partidos):
    st.subheader("Mapa de calor de los eventos por minuto")
    df = pd.merge(eventos, partidos[["index_partido", "ronda"]], on="index_partido") # Juntamos eventos con la ronda en función del indice del partido
    tipo_elegido = st.selectbox("Evento elegido:", options=["Todos"] + list(df["tipo_evento"].unique())) # Tipo evento eligido
    if tipo_elegido != "Todos":
        df = df[df["tipo_evento"] == tipo_elegido] # Si no se escogen todos los eventos solo se coge uno, hay que filtrar el dataframe
        
    # Se crea el gráfico de calor, limitando el eje X para los minutos a 120
    fig = px.density_heatmap(df, x="minuto_evento", y="tipo_evento", nbinsx=100, color_continuous_scale="Viridis", title="Concentración de Eventos por Minuto")
    fig.update_layout(xaxis=dict(range=[0, 120]))
    st.plotly_chart(fig, use_container_width=True)

def grafico_circular(eventos, partidos):
    st.subheader("Gráfico circular del porcentaje de eventos de cada selección")
    # Cogemos todas las selecciones que han jugado partidos
    selecciones = sorted(pd.concat([partidos["seleccion_local"], partidos["seleccion_visitante"]]).unique())   
    seleccion_elegida = st.selectbox("Selecciona una selección nacional:", options=selecciones) # Seleccion elegida a partir de la lista anterior
    df = eventos[eventos["seleccion_evento"] == seleccion_elegida] # FIltrado de partidos en función de la selección elegida
    fig = px.pie(df, names="tipo_evento", hole=0.4, title=f"Eventos de {seleccion_elegida}") # Creación gráfico
    st.plotly_chart(fig, width="stretch") # Incorporación gráfico a la página de streamlit

def diagrama_cajas_arbitros(eventos, partidos):
    st.subheader("Diagrama de cajas de la distribución de tarjetas rojas de cada árbirtro")
    tarjetas = eventos[eventos["tipo_evento"].isin(["Yellow Card", "Red Card"])] # Para elegir aquellos eventos que son tarjeta
    conteo = tarjetas.groupby("index_partido").size().reset_index(name="total") # Conteo del número de tarjetas en cada parido
    df = pd.merge(partidos, conteo, on="index_partido", how="left").fillna({"total": 0}) # Asociación partidos con el número de tarjetas que han tenido
    df["partido"] = df["seleccion_local"] + " vs " + df["seleccion_visitante"] # Título partido jugado
    fig = px.box(df, x="ronda", y="total", points="all", hover_data=["partido", "arbitro_partido"]) # Creación boxplot
    st.plotly_chart(fig, width="stretch") # Incorporación del gráfico en la página del streamlit

def indice_intervencion_arbitral(eventos, partidos):
    st.subheader("Índice de intervención arbitral")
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

st.header("Bloque 2 proyecto colaborativo")
jugadores_stream()
partidos = pd.read_excel(r"partidosWC26.xlsx")
partidos = partidos.rename(columns={"Unnamed: 0":"index_partido"}) # Para renombrar la columna correspondiente a los indices de los partidos
eventos = pd.read_excel(r"eventosWC26.xlsx")
jugadores = pd.read_excel(r"jugadoresWC26.xlsx")

grafico_barras_partido(eventos)
mapa_calor(eventos, partidos)
grafico_circular(eventos, partidos)
diagrama_cajas_arbitros(eventos, partidos)
indice_intervencion_arbitral(eventos, partidos)