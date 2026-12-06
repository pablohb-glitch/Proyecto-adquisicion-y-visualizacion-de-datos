import requests
import pandas as pd

URL = "https://api.football-data.org/v4/competitions/WC/teams"
HEADERS = {"X-Auth-Token": "dcf4acb46d3a43858e861ee31c4b2ab8"}

res = requests.get(URL, headers=HEADERS).json()

jugadores = []
for equipo in res.get("teams"):
    for jugador in equipo.get("squad"):
        jugadores.append({"id": jugador["id"], "nombre": jugador["name"], 
                          "fecha_nacimiento": jugador["dateOfBirth"], 
                          "posicion": jugador["position"], "seleccion": equipo["name"]})

df = pd.DataFrame(jugadores)
df.to_csv("jugadores_mundial_2026.csv", index=False)
