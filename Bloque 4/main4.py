import requests
import pandas as pd
import re
import matplotlib.pyplot as plt


def extraer(endpoint):
    # Para sacar los endpoints hay que buscarlos en https://www.football-data.org/documentation/quickstart
    url = "https://api.football-data.org/v4"
    headers = {"X-Auth-Token": "dcf4acb46d3a43858e861ee31c4b2ab8"}
    return requests.get(f"{url}{endpoint}", headers=headers).json()
    
res = extraer("/competitions/WC/teams") # Obtenemos la información de los equipos del mundial
jugadores = []
for equipo in res.get("teams"): # Para cada equipo obtenemos la información de sus jugadores
    for jugador in equipo.get("squad"):
        jugadores.append({"id": jugador["id"], "nombre": jugador["name"], 
                          "fecha_nacimiento": jugador["dateOfBirth"], 
                          "posicion": jugador["position"], "seleccion": equipo["name"]})
df_mundial = pd.DataFrame(jugadores)
### df_mundial.to_csv("jugadores_mundial_2026.csv", index=False) # Guardamos los datos por si hacen falta luego

meses = []
for fecha in df_mundial["fecha_nacimiento"]:
    partes = re.findall(r"\d+", str(fecha)) # Dividimos las fechas a partir de regex
    if len(partes) == 3:
        meses.append(int(partes[1])) # Extraemos el mes de la fecha

conteo = pd.Series(meses).value_counts().sort_index() # Contamos la cantidad de jugadores que cumple cada mes

# Hacemos el gráfico para mostrar los jugadores nacidos en cada mes
nombres_meses = ["Enero","Febrero","Marzo","Abril","Mayo","Junio","Julio","Agosto","Septiembre","Octubre","Noviembre","Diciembre"]
plt.figure(figsize=(10, 5))
plt.bar(nombres_meses, conteo.values) 
plt.title("Histograma fechas de nacimiento")
plt.xlabel("Mes de nacimiento")
plt.ylabel("Número de jugadores")
plt.show()
print("")
print("CONCLUSIONES:")
print("-----------------------------------------------------------------------------------------------------------------------------------------------")
print("")
print("Viendo la distribución de los nacimientos de los jugadores a lo largo del año se puede ver como la cantidad de jugadores en los primeros meses" \
" es ligeramente mayor en los primeros meses del año y se va reduciendo en lo posteriores. Por tanto podemos afirmar que existe relación entre la fecha" \
" de nacimiento y el éxito deportivo.")

ids_ligas = ["PD", "PL","BL1","SA", "FL1"] # Buscamos el id de cada liga solicitada
dataframes_ligas = []
for id in ids_ligas:
    res = extraer(f"/competitions/{id}/teams") # Extraemos la información de la liga id
    jugadores = []
    for equipo in res.get("teams", f"No se ha podido extraer los equipos de {id}"): # Los equipos de cada liga
        for jugador in equipo.get("squad", f"No she ha podido extraer los jugadores del equipo {equipo}"): # Los jugadores de cada liga
            jugadores.append(jugador)
    dataframes_ligas.append(pd.DataFrame(jugadores)) # Creamos un dataframe con los jugadores de la liga

cantidades = {}
suma = 0
n = 0
ligas = ["LaLiga (España)", "Premier League (Inglaterra)", "Bundesliga (Alemania)", "Serie A (Italia)", "Ligue 1 (Francia)"]
for liga in dataframes_ligas:
    coincidencias = pd.merge(df_mundial, liga, on="id", how="inner") # Hacemos un merge para hallar los jugadores en una liga y en el mundial
    cantidad = len(coincidencias)
    cantidades[ligas[n]] = cantidad # Metemos la cantidad en el diccionario
    suma += cantidad
    n += 1
cantidades["Total"] = suma # Total jugadores de las 5 grandes ligas en el mundial

coincidencias_selecciones = {}
for seleccion, grupo_seleccion in df_mundial.groupby("seleccion"): # Recorremos la información de los jugadores del mundial agrupados por selección
    coincidencias_selecciones[seleccion] = {}
    total_en_grandes_ligas = 0
    n = 0
    for liga in dataframes_ligas:
        coincidencias = pd.merge(grupo_seleccion, liga, on="id", how="inner") # Mergeamos y sacamos los que estan en una liga y en esa seleccion
        coincidencias_selecciones[seleccion][ligas[n]] = len(coincidencias)  # Metemos la cantidad al diccionario
        n += 1
    total_coincidencias = sum(coincidencias_selecciones[seleccion].values()) # Total en las 5 grandes ligas
    coincidencias_selecciones[seleccion]["Otras"] = len(grupo_seleccion) - total_coincidencias # Jugadores en otras ligas

plt.figure(figsize=(10, 5))
plt.bar(list(cantidades.keys())[:-1], list(cantidades.values())[:-1]) # Quitamos el valor de jugadores de otras ligas de las listas para no representarlo
plt.title("Jugadores de cada una de las 5 grandes ligas en el mundial")
plt.xlabel("Liga")
plt.ylabel("Número de jugadores")
plt.show()
print("")
print("En cuanto a las jugados de cada liga se puede apreciar que la Premier League de Inglaterra cueenta con una presencia claramente" \
" mayor al resto en el mundial. Las demás tienen valores similares.")

df_sel = pd.DataFrame(coincidencias_selecciones).T # Dataframe de la cantidad de jugadores de cada liga por seleccion, traspuesto para mejor visualización
# Lo de la trasposición lo he sacado de la IA porque no sabía como hacer que se viera bien
df_sel.plot(kind="bar", stacked=True, figsize=(14, 6))
plt.title("Jugadores de cada liga por selección")
plt.show()
print("")
print("En el gráfico del os jugadores por selección en cada liga se puede ver como las principales selecciones de Europa se basan en jugadores de las" \
"5 grandes ligas, mientras que las de fuera tienen en su mayoría jugadores de otras ligas. En países con liga dentro de las 5 grandes se nota que la " \
"gran mayoría de los jugadores son de la misma.")

porcentajes = [385/736*100, 417/831*100, cantidades["Total"]/len(df_mundial)*100]
plt.figure(figsize=(7,4))
plt.bar(["2018", "2022", "2026"], porcentajes)
plt.title("Porcentaje de jugadores de las 5 grandes ligas en cada mundial")
plt.xlabel("Valor del porcentaje")
plt.ylabel("Año analizado")
plt.show()
print("")
print("Analizando el porcentaje de jguadores de las 5 grandes ligas en cada mundial podemos ver como se ha mantenido más o menos en el 50%" \
" en el mundial de 2018 y el de 2022, sin embargo en el 2026 se ha reducido drásticamente, posiblemente debido al aumento de países de fuera" \
"de europa en el mundial.")