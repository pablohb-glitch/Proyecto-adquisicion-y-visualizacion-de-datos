import os
os.getcwd()
import pandas as pd
import matplotlib.pyplot as plt 
pd.set_option("display.max_columns", None)
pd.set_option("display.max_rows", None)
import re
from sklearn.linear_model import LinearRegression

def df_estudio(df:pd.DataFrame):
        df1 = pd.DataFrame({
            "Dytpes" : df.dtypes.astype(str),
            "%nulos": (df.isna().mean()*100).round(2),
            "nº de nulos": df.isna().sum(),
            "valores_unicos": df.nunique(),
            "numero_repetido": [df[col].duplicated().sum() for col in df.columns],  ## ayuda de la IA 
        })
        print(df1)

def df_jugadores_inicio()->pd.DataFrame:
    df_squad_players = pd.read_csv(r"FIcheros\2026squads_and_players.csv",sep=";", encoding="utf-8")
    df_players_stats = pd.read_csv(r"FIcheros\2026player_stats.csv",sep=";", encoding="utf-8")
    df_national_teams= pd.read_csv(r"FIcheros\2026nationalteams.csv",sep=",", encoding="utf-8")


    columnas_players_stats_csv = ["player_id","player_name","team_id","matches_played","minutes_played","goals","assists","shots"
                              ,"yellow_cards","red_cards","saves","goals_conceded","average_rating",]

    columnas_nationalteam_csv = ["team_name","team_id"]  ### merge con team_id
    col_squad_players_csv = ["position","market_value_eur","club_team","player_id","caps"] ### merge con el player_id
    
    ### caps nº de partidos con la seleccion csv de squads an players 

    jugadores: pd.DataFrame=  df_players_stats[columnas_players_stats_csv]
    jugadores = pd.merge(jugadores,df_national_teams[columnas_nationalteam_csv],"left","team_id",indicator="merge_national")
    jugadores = pd.merge(jugadores,df_squad_players[col_squad_players_csv],"left","player_id",indicator="merge_squad_csv")


    print(f"filas despues de los merges:\n{jugadores[["merge_squad_csv","merge_national"]].value_counts()}")

    df_estudio(jugadores)

    def limpiar_duplicados(df:pd.DataFrame):
        print(df["player_name"].value_counts())
        jugadores_repetidos = df.loc[df.duplicated(subset=["player_name","player_id"])].sort_values("player_id")
        print(jugadores_repetidos.head())

        jugadores_sin_duplicados = df.drop_duplicates()

        print(jugadores_sin_duplicados["player_name"].value_counts())
        print(jugadores_sin_duplicados.loc[jugadores_sin_duplicados.duplicated(subset="player_name",keep=False)])
        print("PUede haber la coincidencia de que dos jugadores se llamen igual => no se elimina ese dato son diferentes")

        return jugadores_sin_duplicados
    
    jugadores = limpiar_duplicados(jugadores)
    print("VOlvemos a ver la tabla de estudios:\n")
    df_estudio(jugadores)
    print("Ahora vamos a explorar posibles datos centinelas")
    
    def posibles_centinelas_erratas(df:pd.DataFrame):
        columnas = df.select_dtypes("number").columns.tolist()
        print("nº de datos negativos en col numéricas:")
        for i in columnas:
            print(f"col {i}<0: {(df[i]<0).sum()}")
            print(f"repeticiones valores:\n{df[i].value_counts()}")

    posibles_centinelas_erratas(jugadores)

    def imputar_valor_mercado(df:pd.DataFrame):
        jugadores = df.copy()
        print(f" nº de selecciones: {jugadores["team_name"].nunique()}\nselecciones={jugadores["team_name"].unique()}")
        jugadrores_selec = jugadores.groupby(by="team_name").agg({"market_value_eur":"mean"})
        medias_sel = jugadrores_selec["market_value_eur"].to_dict() ## sino lo devuelve como un dic dentro de otro con pirmera clave "market_value_eur" 
        print(medias_sel)
        jugadores["market_value_eur"] = jugadores["market_value_eur"].fillna(jugadores["team_name"].map(medias_sel))  ## mapear la selec del jugador con el dict de medias 
        return jugadores
    
    jugadores = imputar_valor_mercado(jugadores)

    def observar_datos_nulos(df:pd.DataFrame):
        posiciones = df["position"].unique().tolist()
        jugadores_pos = df.groupby(by="position").mean(numeric_only=True)
        jugadores_pos.drop(columns=["player_id","team_id","matches_played","minutes_played","caps","market_value_eur","average_rating"])
        
        for posicion in posiciones:
            print(f"{posicion}:\n")
            print(df[df["position"]==posicion].isna().sum())
    observar_datos_nulos(jugadores)
        
    def imputar_stats_GK(df:pd.DataFrame):
        print(""""Vamos a imputar los datos qeu faltan de los porteros mediante imputacion
          por media ya que los porteros suelen tener todo el mismo valor en las variables 
          goles,asistencias,disparos,amarillas y rojas""")
        for i in ["goals","assists","shots","yellow_cards","red_cards"]:
            moda_gk = df.loc[df["position"] == "GK", i].mode()[0]
            df.loc[df["position"]=="GK",i]= df.loc[df["position"] == "GK", i].fillna(moda_gk)
        return df
    jugadores = imputar_stats_GK(jugadores)

    def imputar_stats_DEF(df:pd.DataFrame):
        print("Vamos a imputar los datos faltantes de los defensas por la media segun rangos de valores de mercado")
        condicion = df["position"]=="DEF"

        rangos_market = {"bajo":5000000,"medio":20000000,"alto":50000000} ## datos puestos manualmente buscndo en transfer market 

        def nivel(value,rangos:dict):
            for i in rangos.keys():
                if  value<= rangos[i]:

                    return i
            return "elite"
        
        niveles = df.loc[condicion,"market_value_eur"].apply(nivel,rangos= rangos_market)

        for col in ["goals","assists","shots","yellow_cards","red_cards"]:
            medias_nivel = df.loc[condicion].groupby(niveles)[col].transform("mean")
            df.loc[condicion, col] = df.loc[condicion, col].fillna(medias_nivel)

        
        return df
    
    jugadores = imputar_stats_DEF(jugadores)
    def imputar_stats_MED(df:pd.DataFrame):
            print("Vamos a imputar los datos faltantes de los medio centros por la media segun rangos de valores de mercado")
            condicion = df["position"]=="MID"
           
            rangos_market = {"bajo":8000000,"medio":30000000,"alto":75000000} ## datos puestos manualmente buscndo en transfer market 

            def nivel(value,rangos:dict):
                for i in rangos.keys():
                    if  value<= rangos[i]:

                        return i
                return "elite"
            
            niveles = df.loc[condicion,"market_value_eur"].apply(nivel,rangos= rangos_market)

            for col in ["goals","assists","shots","yellow_cards","red_cards"]:
                medias_nivel = df.loc[condicion].groupby(niveles)[col].transform("mean")
                df.loc[condicion, col] = df.loc[condicion, col].fillna(medias_nivel)
                 
            return df
    jugadores = imputar_stats_MED(jugadores)
    def imputar_stats_FWD(df:pd.DataFrame):
                print("Vamos a imputar los datos faltantes de los FWD centros por la media segun rangos de valores de mercado")
                condicion = df["position"]=="FWD"
               
                rangos_market = {"bajo":12000000,"medio":40000000,"alto":100000000} ## datos puestos manualmente buscndo en transfer market 
    
                def nivel(value,rangos:dict):
                    for i in rangos.keys():
                        if  value<= rangos[i]:
    
                            return i
                    return "elite"
                
                niveles = df.loc[condicion,"market_value_eur"].apply(nivel,rangos= rangos_market)
    
                for col in ["goals","assists","shots","yellow_cards","red_cards"]:
                    medias_nivel = df.loc[condicion].groupby(niveles)[col].transform("mean")
                    df.loc[condicion, col] = df.loc[condicion, col].fillna(medias_nivel)
                            
                return df
    jugadores = imputar_stats_FWD(jugadores)
    jugadores.loc[jugadores["position"] != "GK",["saves","goals_conceded"]]=jugadores.loc[jugadores["position"] != "GK", ["saves","goals_conceded"]].fillna(0)
    df_estudio(jugadores)
    jugadores.set_index("player_name")
    jugadores = jugadores.rename(columns={
        "player_name": "nombre_jugador",
        "team_name": "seleccion_nacional",
        "club_team": "club_jugador",
        "caps": "partidos_seleccion",
        "position": "posicion",
        "market_value_eur": "valor_mercado",
        "matches_played": "partidos_jugados",
        "minutes_played": "minutos_jugados",
        "goals": "goles",
        "assists": "asistencias",
        "shots": "tiros",
        "yellow_cards": "tarjetas_amarillas",
        "red_cards": "tarjetas_rojas",
        "saves": "paradas",
        "goals_conceded": "goles_concedidos",
        "average_rating": "calificacion_media"
    })
    columnas_definitivas = ["nombre_jugador", "seleccion_nacional", "club_jugador",
                            "partidos_seleccion", "posicion", "valor_mercado", 
                            "partidos_jugados", "minutos_jugados", "goles",
                            "asistencias", "tiros", "tarjetas_amarillas",
                            "tarjetas_rojas", "paradas", "goles_concedidos",
                            "calificacion_media"]
    jugadores = jugadores[columnas_definitivas]
    return jugadores

def df_eventos_inicio()->pd.DataFrame:
    match_register = pd.read_csv(r"FIcheros\2026match_register.csv",sep=";", encoding="utf-8")
    df_players_stats = pd.read_csv(r"FIcheros\2026player_stats.csv",sep=";", encoding="utf-8")
    df_players_stats = df_players_stats[["player_name","player_id"]].copy()
    
    def df_estudio(df:pd.DataFrame):
        df1 = pd.DataFrame({
            "Dytpes" : df.dtypes.astype(str),
            "%nulos": (df.isna().mean()*100).round(2),
            "nº de nulos": df.isna().sum(),
            "valores_unicos": df.nunique(),
            "numero_repetido": [df[col].duplicated().sum() for col in df.columns]}) 
        print(df1)

        
    df_estudio(match_register)
    match_register= match_register.merge(df_players_stats,how="left",indicator="merge")
    match_register.drop(columns=["merge","player_id"],inplace=True)
    match_register.set_index("event_id",inplace=True)
    print(match_register.head(),match_register.shape)
    
    match_register.drop_duplicates(inplace=True)
    match_register.dropna(subset=["match_id","event_type","team_id"],inplace=True)
    match_register.dropna(subset="player_name",inplace=True)
    df_estudio(match_register)

    print(match_register["event_type"].value_counts())
    match_register["event_type"]= match_register["event_type"].replace({"Review VAR":"VAR Review"})
    df_estudio(match_register)
    match_register["minute"] = match_register["minute"].interpolate("linear")
    df_estudio(match_register)

    df_national_teams= pd.read_csv(r"FIcheros\2026nationalteams.csv",sep=",", encoding="utf-8")
    match_register = match_register.merge(df_national_teams[["team_id", "team_name"]], on="team_id", how="left")
    match_register = match_register.rename(columns={
        "minute": "minuto_evento",
        "match_id": "index_partido",
        "player_name": "nombre_jugador",
        "event_type": "tipo_evento",
        "team_name": "seleccion_evento"})
    match_register.index.name = "index_evento"
    # Reordenamos
    match_register = match_register[["minuto_evento", "index_partido", "nombre_jugador", "tipo_evento", "seleccion_evento"]]
    # Limpiamos los datos de la columna minuto_evento
    # Para empezar redondeamos los valores decimales
    match_register["minuto_evento"] = match_register["minuto_evento"].round().astype(int)
    # Luego buscamos los valores no admisibles como negativos o superiores al límite de tiempo de un partido y mediante una imputación por interpolación los arreglamos

    return match_register

def limpiar_fechas(columna):
     
    # Para empezar vamos a eliminar las horas
    horas = re.compile(r"T(.)*Z")
    columna = horas.sub("", columna)
    # Ahora cambiamos los meses en texto por su correspondiente número
    patron_junio = re.compile(r"(junio|Junio|june|June|jun|Jun)")
    patron_julio = re.compile(r"(julio|Julio|july|July|jul|Jul)")
    conectores = re.compile(r" de ")
    columna = patron_junio.sub("06", columna)
    columna = patron_julio.sub("07", columna)
    columna = conectores.sub(" ", columna)

    # Caso de tener año primero
    fecha = re.compile(r"(\d{4})(\d{2})(\d{2})")
    columna = fecha.sub(r"\3/\2/\1" ,columna)
    # Resto de fechas
    fecha = re.findall(r"\d+", columna)  
    n1 = fecha[0]
    n2 = fecha[1]
    n3 = fecha[2]    
    if len(n1) > 2:
        año = n1
        mes = n2
        dia = n3  
        
    else:
        año = n3
        if n2 == "06" or n2 == "07":
            mes = n2
            dia = n1
        else:
            mes = n1
            dia = n2 
    if len(año) == 2:
        año = f"20{año}"
    if mes == "06":
        mes = "junio"
    else:
        mes = "julio"
    return f"{dia}/{mes}/{año}" 

def df_partidos_inicio()->pd.DataFrame:

    matches = pd.read_csv(r"Ficheros\matches_mundial2026.csv", sep = ";", encoding="utf-8") # Info general de los partidos
    teams = pd.read_csv(r"Ficheros\2026nationalteams.csv", sep = ",", encoding="utf-8") # Info naciones
    venues = pd.read_csv(r"Ficheros\worldcup_venues.csv", sep = ";", encoding="utf-8") # Info estadios
    stages = pd.read_csv(r"Ficheros\tournament_stages.csv", sep = ",", encoding="utf-8") # Info etapas mundial
    referees = pd.read_csv(r"Ficheros\index_referees.csv", sep = ";", encoding="utf-8") # Info  árbitros

    # Revisamos posibles anomalías en los dataframes
    lista_ficheros = [matches, teams, venues, stages, referees]
    for fichero in lista_ficheros:
        df_estudio(fichero)
    # Limpieza duplicados, por ahora es lo único necesario para empezar con el dataframe partidos
    matches = matches.drop_duplicates(subset=["match_id"])
    teams = teams.drop_duplicates(subset=["team_id"])
    teams = teams.dropna(subset=["team_id"])
    venues = venues.drop_duplicates(subset=["venue_id"])
    stages = stages.drop_duplicates(subset=["stage_id"])
    referees = referees.drop_duplicates(subset = ["referee_id"])

    columnas_matches = ["match_id", "date", "stage_id",
                        "venue_id", "home_team_id", "away_team_id",
                        "home_score", "away_score", "result_type",
                        "home_penalty_score", "away_penalty_score", "referee_id"]
    # Columnas que se necesitan del dataframe matches, las que tienen id se tienen que
    # cambiar por su valor correspondientes en los otros dataframes
    partidos = matches[columnas_matches].copy()
    partidos = partidos.rename(columns={"match_id":"index_partido", "home_score":"marcador_local", "away_score":"marcador_visitante", "date":"fecha_partido"})
    partidos. set_index("index_partido")
    # La lógica detras del siguiente merge es la siguiente: Nos quedamos con todas las columnas de partidos, luego buscamos en teams
    # qué coincide con el on izquierdo, a partir de eso se crean dos nuevas columnas con el id que coincide y el nombre
    partidos = partidos.merge(teams[["team_id", "team_name"]], left_on="away_team_id", right_on="team_id", how="left")
    # A continuación, eliminamos las columnas ahora innecesarias y se renombra la nueva columna como le corresponde
    partidos = partidos.drop(columns=["away_team_id", "team_id"]).rename(columns={"team_name": "seleccion_visitante"})

    partidos = partidos.merge(teams[["team_id", "team_name"]], left_on="home_team_id", right_on="team_id", how="left")
    partidos = partidos.drop(columns=["home_team_id", "team_id"]).rename(columns={"team_name": "seleccion_local"})

    partidos = partidos.merge(venues[["venue_id", "stadium_name", "city", "country"]], on="venue_id", how="left")
    partidos = partidos.drop(columns=["venue_id"]).rename(columns={"stadium_name":"estadio", "city":"ciudad_partido", "country":"pais_partido"})

    partidos = partidos.merge(stages[["stage_id", "stage_name"]], on="stage_id", how="left")
    partidos = partidos.drop(columns=["stage_id"]).rename(columns={"stage_name":"ronda"})

    partidos["ronda"] = partidos["ronda"].str.strip()
    traductor = {"Group Stage":"Fase de grupos", "Round of 32":"Eliminatoria de 32",
                  "Round of 16":"Octavos de final", "Quarter-finals":"Cuartos de final",
                  "Semi-finals": "Semifinales", "Third-place match": "Partido tercer puesto", "Final": "Final"}
    partidos["ronda"] = partidos["ronda"].map(traductor)

    partidos = partidos.merge(referees[["referee_id", "name"]], on="referee_id", how="left")
    partidos = partidos.drop(columns=["referee_id"]).rename(columns={"name":"arbitro_partido"})

    partidos["result_type"] = partidos["result_type"].map({"Regular":"NO", "Penalties":"NO", "AET":"SI"})
    partidos = partidos.rename(columns={"result_type":"prorroga"})

    partidos[["home_penalty_score", "away_penalty_score"]] = partidos[["home_penalty_score", "away_penalty_score"]].fillna(0)
    for columna in ["home_penalty_score", "away_penalty_score"]:
        partidos[columna] = partidos[columna].apply(lambda x: int(x/10) if x >= 10 else int(x))
    # En la ultima linea me he ayudado de la IA para formar la funcion del apply
    partidos = partidos.rename(columns={"home_penalty_score":"penalty_local", "away_penalty_score":"penalty_visitante"})

    # Para cambiar el orden de las columnas:
    partidos = partidos[["fecha_partido", "ronda", "estadio", "ciudad_partido", "pais_partido", "seleccion_local", "seleccion_visitante",
                         "marcador_local", "marcador_visitante", "prorroga", "penalty_local", "penalty_visitante", "arbitro_partido"]]

    # Hacemos un estudio del dataframe actual para arreglar las anomalias restantes
    print("-------------------------------")
    df_estudio(partidos)
    print(partidos.head(30))
    # En la columna "pais partido", hay datos que no estan bien en mayúsculas, por tanto hay que corregirlo
    partidos["pais_partido"] = partidos["pais_partido"].str.upper()
    # Falta un valor en la columna árbitros, para rellenarlos se debe hacer una imputación, en este caso por moda
    moda_arbitros = partidos["arbitro_partido"].mode()[0]
    partidos["arbitro_partido"] = partidos["arbitro_partido"].fillna(moda_arbitros)
    partidos["fecha_partido"] = partidos["fecha_partido"].astype(str).apply(limpiar_fechas)

    partidos.index = partidos.index + 1 # Para corregir el indice de partidos, que debe empezar en 1
    partidos.index.name = "index_partidos"

    return partidos

if __name__ == "__main__":

    jugadores = df_jugadores_inicio()
    eventos = df_eventos_inicio()
    partidos = df_partidos_inicio()

    partidos.to_excel("partidosWC26.xlsx", index=True)
    eventos.to_excel("eventosWC26.xlsx", index=True)
    jugadores.to_excel("jugadoresWC26.xlsx", index=True)
