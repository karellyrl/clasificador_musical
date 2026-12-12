# Clasificación musical y evaluación de caché

Aplicación en Python para clasificar canciones con KNN y recomendar cinco canciones similares. Se compara la ejecución sin caché y con las políticas FIFO y LRU, almacenando las características acústicas en RAM.

## Archivos

- `procesamiento_audio.py`: extracción de características.
- `preparar_datos.py`: preparación del CSV de canciones.
- `clasificador.py`: entrenamiento y evaluación de KNN.
- `cache.py`: políticas FIFO y LRU.
- `main.py`: consultas interactivas.
- `generar_solicitudes.py`: solicitudes con distribución Zipf.
- `experimentos.py`: ejecución y medición de pruebas.
- `graficar.py`: gráficas de las 98 ejecuciones definitivas.
- `prompts/prompts.md`: registro de consultas de IA.

## Preparación (Ubuntu)

Se utilizó Python 3.10.12. Desde la carpeta del proyecto:

```bash
sudo apt install ffmpeg libsndfile1 python3-venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Descargar FMA small y FMA metadata desde https://github.com/mdeff/fma y descomprimirlos en `dataset/fma_small/` y `dataset/fma_metadata/`. Debe existir `dataset/fma_metadata/tracks.csv`.

```bash
python preparar_datos.py
python clasificador.py
```

Si ya se tienen los CSV y los archivos `modelo_knn.pkl` y `escalador.pkl`, no es necesario repetir estos pasos.

## Consultar canciones

```bash
python main.py
```

Seleccionar SIN_CACHE, FIFO o LRU, indicar la capacidad cuando corresponda y proporcionar una ruta MP3 existente.

## Experimentos en Ubuntu

Prueba pequeña:

```bash
python experimentos.py --solicitudes 100 --capacidades 40 --salida resultados/piloto.csv
```

Pruebas definitivas:

```bash
for n in 100 1000 10000; do
    python experimentos.py --solicitudes "$n" --capacidades 40 400 800 --repeticiones 1 --entorno ubuntu --salida "resultados/carga${n}.csv" || break
done
for n in 100 1000; do
    python experimentos.py --solicitudes "$n" --capacidades 40 400 800 --repeticiones 2 --entorno ubuntu --salida "resultados/carga${n}_extra.csv" || break
done
```

## Experimentos en Docker

```bash
sudo docker build -t cache-musical .
mkdir -p resultados
for n in 100 1000 10000; do
    sudo docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp \
        -v "$PWD/dataset:/app/dataset:ro" -v "$PWD/resultados:/app/resultados" \
        cache-musical python experimentos.py --solicitudes "$n" \
        --capacidades 40 400 800 --repeticiones 1 --entorno docker \
        --salida "resultados/carga${n}_docker.csv" || break
done
for n in 100 1000; do
    sudo docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp \
        -v "$PWD/dataset:/app/dataset:ro" -v "$PWD/resultados:/app/resultados" \
        cache-musical python experimentos.py --solicitudes "$n" \
        --capacidades 40 400 800 --repeticiones 2 --entorno docker \
        --salida "resultados/carga${n}_docker_extra.csv" || break
done
```

No ejecutar sobre resultados que se quieran conservar: los comandos sobrescriben los archivos con el mismo nombre.

## Resultados y gráficas

Cada prueba guarda un CSV de métricas, las trazas y un TXT con el tiempo de la batería. Para generar las gráficas definitivas se necesitan las 98 ejecuciones y sus archivos de tiempo, sin otros CSV de cargas en `resultados/`.

```bash
python graficar.py
```

Las gráficas y tablas se guardan en `graficas_actualizadas/`. El script no está diseñado para graficar únicamente el piloto.

Cada configuración comienza con caché vacía. Se reutiliza la misma traza entre políticas y entornos. El calentamiento inicial queda fuera de la medición. Las métricas de caché no aplican a SIN_CACHE. No se limpia la caché del sistema operativo. Las cargas de 100 y 1000 tienen tres ejecuciones (dos semillas distintas); la de 10000 tiene una por entorno. La popularidad es simulada y el benchmark mide rendimiento, no exactitud del clasificador.

## Referencias

- FMA: https://github.com/mdeff/fma
- Librosa: https://librosa.org/doc/latest/
- Scikit-learn: https://scikit-learn.org/stable/
- OrderedDict: https://docs.python.org/3/library/collections.html#collections.OrderedDict
- Random: https://docs.python.org/3/library/random.html#random.choices
- Docker: https://docs.docker.com/
- Matplotlib: https://matplotlib.org/stable/
