# Registro de uso de inteligencia artificial

Herramientas utilizadas: ChatGPT (OpenAI) y Claude (Anthropic).

## ChatGPT

1. Quiero desarrollar una aplicación que permita clasificar canciones por género musical utilizando el conjunto de datos FMA small. Mi idea es recorrer los archivos MP3, obtener el género de cada canción a partir de los metadatos y utilizar Librosa para extraer sus características acústicas, como el ritmo, la energía, el centroide espectral y los MFCC. Quiero guardar estas características en un archivo CSV para no tener que procesar nuevamente todas las canciones durante el entrenamiento.

2. Para la clasificación quiero utilizar KNN, separando el 80% de las canciones para entrenamiento y el 20% para pruebas, conservando la proporción de los géneros musicales. Como las características tienen diferentes escalas, quiero estandarizar los valores antes de calcular las distancias. También quiero probar diferentes cantidades de vecinos mediante validación cruzada, seleccionar la que obtenga mayor exactitud y guardar el modelo y el escalador para utilizarlos posteriormente.

3. Quiero que la aplicación permita ingresar la ruta de una canción, extraer sus características y predecir su género con el modelo que ya se entrenó. Además de la clasificación, quiero aprovechar las distancias que calcula KNN para recuperar las cinco canciones más cercanas del conjunto de entrenamiento y mostrarlas como recomendaciones.

4. Para aplicar los conceptos de jerarquía de memoria, quiero implementar una caché en RAM que almacene las características acústicas de las canciones que ya fueron consultadas. Mi idea es utilizar la ruta absoluta de cada canción como clave y sus características como valor. Cuando se solicite una canción, primero se debe buscar en la caché. Si se encuentra, se recuperan sus características directamente; si no, se procesa el archivo MP3 y se guardan los datos obtenidos. En ambos casos se debe realizar la clasificación y la búsqueda de canciones similares.

5. Quiero implementar dos políticas de reemplazo para comparar su comportamiento. En FIFO, cuando la caché alcance su capacidad máxima, quiero eliminar la canción que ingresó primero, independientemente de cuántas veces se haya consultado. Para LRU, quiero actualizar el orden de las canciones cada vez que se consulten, de manera que se elimine aquella que lleva más tiempo sin utilizarse. ¿Cómo puedo implementar ambas políticas utilizando una misma estructura de datos y permitiendo seleccionar la capacidad de la caché?

6. Para generar las solicitudes quiero simular el comportamiento de una aplicación musical en la que algunas canciones son más populares que otras. Mi idea es asignar una posición de popularidad a cada canción y utilizar una distribución de Zipf, donde las primeras posiciones tengan mayor probabilidad de ser seleccionadas. Quiero que el muestreo sea con reemplazo para permitir que una canción se solicite varias veces y utilizar semillas para reproducir las mismas secuencias de solicitudes.

7. Quiero diseñar una batería de experimentos que permita comparar la aplicación sin caché y con las políticas FIFO y LRU. Para cada política quiero utilizar capacidades de 40, 400 y 800 canciones, con cargas de 100, 1000 y 10000 solicitudes. Todas las configuraciones deben recibir la misma secuencia de canciones y comenzar con una caché vacía para que la comparación se realice bajo las mismas condiciones.

8. Necesito medir por separado los tiempos de las operaciones de la caché y los tiempos completos de las consultas. Para la lectura quiero medir cuánto tarda la búsqueda de las características, y para la escritura, cuánto tarda su almacenamiento, incluyendo el reemplazo cuando sea necesario. También quiero registrar la cantidad de HIT, MISS y reemplazos, el tiempo promedio de las consultas HIT y MISS, el tiempo promedio de respuesta y el tiempo total de ejecución. Los resultados deben guardarse en archivos CSV para analizarlos posteriormente.

9. Quiero ejecutar la misma aplicación dentro de un contenedor de Docker para comparar su rendimiento con la ejecución directa en Ubuntu. Como el conjunto de canciones ocupa varios GB, no quiero copiarlo dentro de la imagen. Mi idea es incluir únicamente el código, las dependencias y los archivos del modelo, y montar los directorios del dataset y de resultados para acceder a las canciones y conservar los archivos generados.

## Claude

Consultas reconstruidas para confirmar con el historial de la herramienta.

1. Quiero revisar la implementación de la caché para asegurarme de que realmente se evita el procesamiento del audio cuando una canción ya fue consultada. La caché debe almacenar únicamente las características acústicas, no el archivo MP3 ni el resultado de la clasificación. También quiero comprobar que las políticas FIFO y LRU actualicen correctamente el orden de las canciones y que los reemplazos se realicen solamente cuando se alcance la capacidad máxima.

2. Ayúdame a revisar la estructura del programa de experimentos. Quiero cargar el modelo una sola vez, realizar una consulta inicial antes de comenzar las mediciones y generar una secuencia de solicitudes que pueda reutilizarse en todas las configuraciones. Cada prueba debe comenzar con una caché vacía y guardar sus resultados de manera independiente, sin modificar el funcionamiento del clasificador.

3. Tengo los resultados de las pruebas realizadas en Ubuntu y Docker. Quiero organizar los archivos CSV por cantidad de solicitudes, política de reemplazo y capacidad de caché. Para las configuraciones con varias ejecuciones quiero calcular los promedios y generar gráficas que permitan comparar los porcentajes de aciertos, los reemplazos y los diferentes tiempos medidos. También quiero distinguir el tiempo promedio de respuesta del tiempo total de una batería de experimentos.

