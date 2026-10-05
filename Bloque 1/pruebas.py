import os
os.getcwd()
import pandas as pd
import matplotlib.pyplot as plt 
pd.set_option("display.max_columns", None)
pd.set_option("display.max_rows", None)

def df_estudio(df:pd.DataFrame):
        df1 = pd.DataFrame({
            "Dytpes" : df.dtypes.astype(str),
            "%nulos": (df.isna().mean()*100).round(2),
            "nº de nulos": df.isna().sum(),
            "valores_unicos": df.nunique(),
            "numero_repetido": [df[col].duplicated().sum() for col in df.columns],  ## ayuda de la IA 
        })
        print(df1)

def limpiar_duplicados(df:pd.DataFrame):
    print(df["player_name"].value_counts())
    jugadores_repetidos = df.loc[df.duplicated(subset=["player_name","player_id"])].sort_values("player_id")
    print(jugadores_repetidos.head())

    jugadores_sin_duplicados = df.drop_duplicates()

    print(jugadores_sin_duplicados["player_name"].value_counts())
    print(jugadores_sin_duplicados.loc[jugadores_sin_duplicados.duplicated(subset="player_name",keep=False)])
    print("PUede haber la coincidencia de que dos jugadores se llamen igual => no se elimina ese dato son diferentes")

    return jugadores_sin_duplicados


def df_partidos_inicio():

    matches = pd.read_csv(r"Ficheros\matches_mundial2026.csv", sep = ";") # Info general de los partidos
    teams = pd.read_csv(r"Ficheros\2026nationalteams.csv", sep = ",") # Info naciones
    venues = pd.read_csv(r"Ficheros\worldcup_venues.csv", sep = ";") # Info estadios
    stages = pd.read_csv(r"Ficheros\tournament_stages.csv", sep = ",") # Info etapas mundial
    referees = pd.read_csv(r"Ficheros\index_referees.csv", sep = ";") # Info  árbitros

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
    partidos.to_csv("partidos_revision.csv", sep=";", index=False, encoding="utf-8-sig")

    # Hacemos un estudio del dataframe actual para arreglar las anomalias restantes
    print("-------------------------------")
    df_estudio(partidos)
    print(partidos.head(30))

    partidos["pais_partido"] = partidos["pais_partido"].str.upper()

    moda_arbitros = partidos["arbitro_partido"].mode()[0]
    partidos["arbitro_partido"] = partidos["arbitro_partido"].fillna(moda_arbitros)


df_partidos_inicio()
