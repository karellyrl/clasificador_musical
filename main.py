#Referencia: https://scikit-learn.org/stable/modules/neighbors.html

import joblib
import pandas as pd
from pathlib import Path
from time import perf_counter
from procesamiento_audio import analizar_audio
from clasificador import crear_vector
from cache import Cache


#Cargar los archivos del modelo una sola vez
def cargar_modelo():
    return (joblib.load('modelo_knn.pkl'), joblib.load('escalador.pkl'),
            pd.read_csv('dataset/entrenamiento.csv'))


#Consultar una cancion con o sin cache
def consultar(ruta, modelo, escalador, entrenamiento, cache=None):
    inicio = perf_counter()
    #Usar la ruta absoluta como clave
    clave = str(Path(ruta).resolve())
    caracteristicas = None
    estado = 'SIN_CACHE'
    if cache is not None:
        caracteristicas = cache.buscar(clave)
        if caracteristicas is not None:
            estado = 'HIT'
        else:
            estado = 'MISS'
    #Extraer las caracteristicas si no estan guardadas
    if caracteristicas is None:
        caracteristicas = analizar_audio(ruta)
        if cache is not None:
            cache.guardar(clave, caracteristicas)
    #Clasificar y buscar canciones similares
    vector = pd.DataFrame([crear_vector(caracteristicas)], columns=escalador.feature_names_in_)
    vector = escalador.transform(vector)
    genero = modelo.predict(vector)[0]
    #Buscar cinco canciones similares
    distancias, indices = modelo.kneighbors(vector, n_neighbors=5)
    similares = entrenamiento.iloc[indices[0]][['ruta', 'genero']].copy()
    similares['distancia'] = distancias[0]
    tiempo = perf_counter() - inicio
    return caracteristicas, genero, similares, estado, tiempo


def main():
    modelo, escalador, entrenamiento = cargar_modelo()
    politica = input('Politica (SIN_CACHE, FIFO, LRU): ').strip().upper()
    if politica == 'SIN_CACHE':
        cache = None
    else:
        capacidad = int(input('Capacidad: '))
        cache = Cache(capacidad, politica)
    while True:
        opcion = input('\n1. Consultar cancion\n2. Estadisticas\n3. Salir\nOpcion: ')
        if opcion == '1':
            ruta = input('Ruta: ').strip()
            if not Path(ruta).is_file():
                print('La cancion no existe')
                continue
            datos, genero, similares, estado, tiempo = consultar(ruta, modelo, escalador, entrenamiento, cache)
            print(estado, '\nGenero:', genero)
            for nombre in ['duracion', 'bpm', 'energia', 'centroide']:
                print(nombre, ':', round(datos[nombre], 4))
            print(similares.to_string(index=False))
            print('Tiempo (s):', tiempo)
        elif opcion == '2':
            if cache is not None:
                print(cache.estadisticas())
            else:
                print('Sin cache')
        elif opcion == '3':
            break


if __name__ == '__main__':
    main()
