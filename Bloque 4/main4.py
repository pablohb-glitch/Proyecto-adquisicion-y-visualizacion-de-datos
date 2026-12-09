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

print("Se puede ver como la cantidad de jugadores en los primeros meses es ligeramente mayor en los primeros meses del año y se va reduciendo en lo posteriores.",
      "Por tanto podemos afirmar que existe relación entre la fecha de nacimiento y el éxito deportivo.")

ids_ligas = ["PD", "PL","BL1","SA", "FL1"] # Buscamos el id de cada liga solicitada
dataframes_ligas = []
for id in ids_ligas:
    res = extraer(f"/competitions/{id}/teams") # Extraemos la información de la liga id
    jugadores = []
    for equipo in res.get("teams", f"No se ha podido extraer los equipos de {id}"):
        for jugador in equipo.get("squad", f"No she ha podido extraer los jugadores del equipo {equipo}"):
            jugadores.append(jugador)
    dataframes_ligas.append(pd.DataFrame(jugadores))

cantidades = {}
sum = 0
n = 0
ligas = ["LaLiga", "Premier League", "Bundesliga", "Serie A", "Ligue 1"]
for liga in dataframes_ligas:
    coincidencias = pd.merge(df_mundial, liga, on="id", how="inner")
    cantidad = len(coincidencias)
    cantidades[ligas[n]] = cantidad
    sum += cantidad
    n += 1
cantidades["Total"] = sum
print(cantidades)

