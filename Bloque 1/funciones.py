import os
os.getcwd()
import pandas as pd
import matplotlib.pyplot as plt 
pd.set_option('display.max_columns', None)
pd.set_option('display.max_rows', None)
from sklearn.linear_model import LinearRegression

def df_jugadores_inicio()->pd.DataFrame:
    df_squad_players = pd.read_csv(r"FIcheros\2026squads_and_players.csv",sep=";")
    df_players_stats = pd.read_csv(r"FIcheros\2026player_stats.csv",sep=";")
    df_national_teams= pd.read_csv(r"FIcheros\2026nationalteams.csv",sep=",")


    columnas_players_stats_csv = ['player_id','player_name','team_id','matches_played','minutes_played','goals','assists','shots'
                              ,'yellow_cards','red_cards','saves','goals_conceded','average_rating',]

    columnas_nationalteam_csv = ['team_name','team_id']  ### merge con team_id
    col_squad_players_csv = ['position','market_value_eur','club_team','player_id','caps'] ### merge con el player_id
    
    ### caps nº de partidos con la seleccion csv de squads an players 

    jugadores: pd.DataFrame=  df_players_stats[columnas_players_stats_csv]
    jugadores = pd.merge(jugadores,df_national_teams[columnas_nationalteam_csv],'left','team_id',indicator='merge_national')
    jugadores = pd.merge(jugadores,df_squad_players[col_squad_players_csv],'left','player_id',indicator='merge_squad_csv')


    print(f"filas despues de los merges:\n{jugadores[['merge_squad_csv','merge_national']].value_counts()}")

    def df_estudio(df:pd.DataFrame):
        df1 = pd.DataFrame({
            "Dytpes" : df.dtypes.astype(str),
            "%nulos": (df.isna().mean()*100).round(2),
            "nº de nulos": df.isna().sum(),
            "valores_unicos": df.nunique(),
            "numero_repetido": [df[col].duplicated().sum() for col in df.columns],  ## ayuda de la IA 
        })
        print(df1)

    df_estudio(jugadores)

    def limpiar_duplicados(df:pd.DataFrame):
        print(df['player_name'].value_counts())
        jugadores_repetidos = df.loc[df.duplicated(subset=["player_name",'player_id'])].sort_values("player_id")
        print(jugadores_repetidos.head())

        jugadores_sin_duplicados = df.drop_duplicates()

        print(jugadores_sin_duplicados['player_name'].value_counts())
        print(jugadores_sin_duplicados.loc[jugadores_sin_duplicados.duplicated(subset="player_name",keep=False)])
        print("PUede haber la coincidencia de que dos jugadores se llamen igual => no se elimina ese dato son diferentes")

        return jugadores_sin_duplicados
    
    jugadores = limpiar_duplicados(jugadores)
    print("VOlvemos a ver la tabla de estudios:\n")
    df_estudio(jugadores)
    print("Ahora vamos a explorar posibles datos centinelas")
    
    def posibles_centinelas_erratas(df:pd.DataFrame):
        columnas = df.select_dtypes('number').columns.tolist()
        print("nº de datos negativos en col numéricas:")
        for i in columnas:
            print(f"col {i}<0: {(df[i]<0).sum()}")
            print(f"repeticiones valores:\n{df[i].value_counts()}")

    posibles_centinelas_erratas(jugadores)

    def imputar_valor_mercado(df:pd.DataFrame):
        jugadores = df.copy()
        print(f" nº de selecciones: {jugadores['team_name'].nunique()}\nselecciones={jugadores['team_name'].unique()}")
        jugadrores_selec = jugadores.groupby(by='team_name').agg({'market_value_eur':'mean'})
        medias_sel = jugadrores_selec['market_value_eur'].to_dict() ## sino lo devuelve como un dic dentro de otro con pirmera clave 'market_value_eur' 
        print(medias_sel)
        jugadores['market_value_eur'] = jugadores['market_value_eur'].fillna(jugadores['team_name'].map(medias_sel))  ## mapear la selec del jugador con el dict de medias 
        return jugadores
    
    jugadores = imputar_valor_mercado(jugadores)

    def observar_datos_nulos(df:pd.DataFrame):
        posiciones = df['position'].unique().tolist()
        jugadores_pos = df.groupby(by='position').mean(numeric_only=True)
        jugadores_pos.drop(columns=['player_id','team_id','matches_played','minutes_played','caps','market_value_eur','average_rating'])
        
        for posicion in posiciones:
            print(f"{posicion}:\n")
            print(df[df['position']==posicion].isna().sum())
    observar_datos_nulos(jugadores)
        
    def imputar_stats_GK(df:pd.DataFrame):
        print(""""Vamos a imputar los datos qeu faltan de los porteros mediante imputacion
          por media ya que los porteros suelen tener todo el mismo valor en las variables 
          goles,asistencias,disparos,amarillas y rojas""")
        for i in ['goals','assists','shots','yellow_cards','red_cards']:
            moda_gk = df.loc[df['position'] == 'GK', i].mode()[0]
            df.loc[df['position']=='GK',i]= df.loc[df['position'] == 'GK', i].fillna(moda_gk)
        return df
    jugadores = imputar_stats_GK(jugadores)

    def imputar_stats_DEF(df:pd.DataFrame):
        print("Vamos a imputar los datos faltantes de los defensas por la media segun rangos de valores de mercado")
        condicion = df['position']=='DEF'

        rangos_market = {'bajo':5000000,'medio':20000000,'alto':50000000} ## datos puestos manualmente buscndo en transfer market 

        def nivel(value,rangos:dict):
            for i in rangos.keys():
                if  value<= rangos[i]:

                    return i
            return 'elite'
        
        niveles = df.loc[condicion,'market_value_eur'].apply(nivel,rangos= rangos_market)

        for col in ['goals','assists','shots','yellow_cards','red_cards']:
            medias_nivel = df.loc[condicion].groupby(niveles)[col].transform('mean')
            df.loc[condicion, col] = df.loc[condicion, col].fillna(medias_nivel)
        
        return df
    
    jugadores = imputar_stats_DEF(jugadores)
    def imputar_stats_MED(df:pd.DataFrame):
            print("Vamos a imputar los datos faltantes de los medio centros por la media segun rangos de valores de mercado")
            condicion = df['position']=='MID'
           
            rangos_market = {'bajo':8000000,'medio':30000000,'alto':75000000} ## datos puestos manualmente buscndo en transfer market 

            def nivel(value,rangos:dict):
                for i in rangos.keys():
                    if  value<= rangos[i]:

                        return i
                return 'elite'
            
            niveles = df.loc[condicion,'market_value_eur'].apply(nivel,rangos= rangos_market)

            for col in ['goals','assists','shots','yellow_cards','red_cards']:
                medias_nivel = df.loc[condicion].groupby(niveles)[col].transform('mean')
                df.loc[condicion, col] = df.loc[condicion, col].fillna(medias_nivel)
                 
            return df
    jugadores = imputar_stats_MED(jugadores)
    def imputar_stats_FWD(df:pd.DataFrame):
                print("Vamos a imputar los datos faltantes de los FWD centros por la media segun rangos de valores de mercado")
                condicion = df['position']=='FWD'
               
                rangos_market = {'bajo':12000000,'medio':40000000,'alto':100000000} ## datos puestos manualmente buscndo en transfer market 
    
                def nivel(value,rangos:dict):
                    for i in rangos.keys():
                        if  value<= rangos[i]:
    
                            return i
                    return 'elite'
                
                niveles = df.loc[condicion,'market_value_eur'].apply(nivel,rangos= rangos_market)
    
                for col in ['goals','assists','shots','yellow_cards','red_cards']:
                    medias_nivel = df.loc[condicion].groupby(niveles)[col].transform('mean')
                    df.loc[condicion, col] = df.loc[condicion, col].fillna(medias_nivel)
                            
                return df
    jugadores = imputar_stats_FWD(jugadores)
    jugadores.loc[jugadores['position'] != "GK",['saves','goals_conceded']]=jugadores.loc[jugadores['position'] != "GK", ['saves','goals_conceded']].fillna(0)
    df_estudio(jugadores)
    jugadores.set_index('player_name')
    return jugadores

def df_eventos():
    match_register = pd.read_csv(r"FIcheros\2026match_register.csv",sep=";")
    df_players_stats = pd.read_csv(r"FIcheros\2026player_stats.csv",sep=";")
    df_players_stats = df_players_stats[['player_name','player_id']].copy()
    
    def df_estudio(df:pd.DataFrame):
        df1 = pd.DataFrame({
            "Dytpes" : df.dtypes.astype(str),
            "%nulos": (df.isna().mean()*100).round(2),
            "nº de nulos": df.isna().sum(),
            "valores_unicos": df.nunique(),
            "numero_repetido": [df[col].duplicated().sum() for col in df.columns]}) 
        print(df1)

        
    df_estudio(match_register)
    match_register= match_register.merge(df_players_stats,how='left',indicator='merge')
    match_register.drop(columns=['merge','player_id'],inplace=True)
    match_register.set_index('event_id',inplace=True)
    print(match_register.head(),match_register.shape)
    
    match_register.drop_duplicates(inplace=True)
    match_register.dropna(subset=['match_id','event_type','team_id'],inplace=True)
    match_register.dropna(subset='player_name',inplace=True)
    df_estudio(match_register)

    print(match_register['event_type'].value_counts())
    match_register['event_type']= match_register['event_type'].replace({'Review VAR':'VAR Review'})
    df_estudio(match_register)
    match_register['minute'] = match_register['minute'].interpolate('linear')
    df_estudio(match_register)
    
    return match_register
def imputar_average_rating_regresion(df: pd.DataFrame) -> pd.DataFrame:
        print("Imputando average_rating mediante Regresión Lineal por posición...")

        # 1. Definir variables predictoras según el rol
        features_gk = ['saves', 'goals_conceded', 'yellow_cards', 'red_cards']
        features_campo = ['goals', 'assists', 'shots', 'yellow_cards', 'red_cards']
        target = 'average_rating'

        # 2. Máscaras para segmentar
        es_gk = df['position'] == 'GK'
        es_campo = df['position'] != 'GK'

        def _ajustar_e_imputar(mask, features):
            sub = df[mask]
            
            # Filas completas para entrenar y filas nulas para predecir
            train_mask = sub[target].notna()
            impute_mask = sub[target].isna()

            if impute_mask.sum() == 0:
                return  # No hay nulos que imputar en este grupo

            X_train = sub.loc[train_mask, features]
            y_train = sub.loc[train_mask, target]
            X_impute = sub.loc[impute_mask, features]

            # Entrenar regresión
            modelo = LinearRegression()
            modelo.fit(X_train, y_train)

            # Predecir e imputar
            predicciones = modelo.predict(X_impute)
            
            # Opcional: restringir al rango típico de notas (1.0 a 10.0)
            predicciones = predicciones.clip(min=1.0, max=10.0)

            df.loc[sub[impute_mask].index, target] = predicciones

        # 3. Ejecutar para porteros y jugadores de campo
        _ajustar_e_imputar(es_gk, features_gk)
        _ajustar_e_imputar(es_campo, features_campo)

        return df


jugadores = df_jugadores_inicio()

jugadores = imputar_average_rating_regresion(jugadores) ## modificarlo











