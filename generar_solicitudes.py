#Referencia: https://docs.python.org/3/library/random.html#random.choices

import random
import pandas as pd


#Generar solicitudes con Zipf acotada
def generar(cantidad, catalogo, semilla, exponente=1):
    #Leer las rutas del catalogo de canciones procesadas.
    rutas = pd.read_csv('dataset/caracteristicas.csv')['ruta'].tolist()
    #Semilla fija 42: asignar siempre el mismo ranking de popularidad simulada.
    random.Random(42).shuffle(rutas)
    #Limitar el catalogo al numero de canciones solicitado.
    rutas = rutas[:catalogo]
    #Zipf: peso = 1/rango^exponente. Con exponente 1, la primera pesa el doble que la segunda.
    pesos = []
    for rango in range(1, len(rutas) + 1):
        peso = 1 / rango**exponente
        pesos.append(peso)
    #choices normaliza los pesos y selecciona con reemplazo; una cancion puede repetirse. La semilla controla la secuencia.
    return random.Random(semilla).choices(rutas, weights=pesos, k=cantidad)
