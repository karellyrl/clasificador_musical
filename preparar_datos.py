#Referencia: https://github.com/mdeff/fma

from pathlib import Path
import pandas as pd
from procesamiento_audio import analizar_audio
from clasificador import crear_vector
import time

#Leer el CSV de FMA; tiene encabezado de dos niveles e ID como indice.
tracks = pd.read_csv(
    "dataset/fma_metadata/tracks.csv",
    index_col=0,
    header=[0, 1]
)

#Buscar todos los MP3, incluso dentro de subcarpetas.
canciones = sorted(Path("dataset/fma_small").rglob("*.mp3"))

datos = []
#Medir el tiempo total de preparacion del dataset.
inicio = time.perf_counter()

#Procesar cada cancion
for i, ruta in enumerate(canciones):

    try:
        #El nombre del MP3 sin extension corresponde al ID de la cancion.
        id_cancion = int(ruta.stem)

        #Buscar el genero real en los metadatos usando el ID.
        genero = tracks.loc[id_cancion, ("track", "genre_top")]

        if pd.isna(genero):
            #Omitir canciones sin genero conocido.
            continue

        #Procesar el audio y obtener sus caracteristicas.
        caracteristicas = analizar_audio(str(ruta))
        #Convertir las caracteristicas en los 16 valores usados por KNN.
        vector = crear_vector(caracteristicas)

        #Cada fila contiene ID, ruta, genero real y vector numerico.
        fila = [id_cancion, str(ruta), genero] + vector
        datos.append(fila)

        print(
            f"[{i + 1}/{len(canciones)}] {ruta.name} - {genero}",
            flush=True
        )

    #Si un archivo falla, mostrar el error y continuar con los demas.
    except Exception as error:
        print("Error en", ruta.name, error)

#Definir las columnas
columnas = [
    "id", "ruta", "genero",
    "bpm", "energia", "centroide"
]

#Agregar una columna por cada uno de los 13 MFCC.
for i in range(1, 14):
    columnas.append("mfcc" + str(i))

#Guardar las caracteristicas
df = pd.DataFrame(datos, columns=columnas)
#Guardar el dataset de caracteristicas para entrenar y generar las trazas.
df.to_csv("dataset/caracteristicas.csv", index=False)

fin = time.perf_counter()

print("\nCanciones procesadas:", len(df))
print("Tiempo total:", fin - inicio, "segundos")
print("Archivo generado: dataset/caracteristicas.csv")
