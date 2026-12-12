#Referencia: https://docs.python.org/3/library/time.html#time.perf_counter

import argparse
import csv
from pathlib import Path
from time import perf_counter
from cache import Cache
from main import cargar_modelo, consultar
from generar_solicitudes import generar


def main():
    #Leer los parametros que se pasan desde la terminal.
    parser = argparse.ArgumentParser()
    parser.add_argument('--solicitudes', type=int, nargs='+', default=[100])
    parser.add_argument('--capacidades', type=int, nargs='+', default=[40])
    parser.add_argument('--catalogo', type=int, default=7994)
    parser.add_argument('--repeticiones', type=int, default=1)
    parser.add_argument('--exponente', type=float, default=1)
    parser.add_argument('--entorno', default='ubuntu')
    parser.add_argument('--salida', default='resultados/piloto.csv')
    args = parser.parse_args()
    if min(args.solicitudes + args.capacidades + [args.catalogo, args.repeticiones]) <= 0 or args.exponente < 0:
        parser.error('Los tamanos deben ser positivos y el exponente no negativo')
    #Cargar el modelo una sola vez, fuera del tiempo de la bateria.
    modelo, escalador, entrenamiento = cargar_modelo()
    #Primera consulta sin cache para reducir el efecto de inicializacion de bibliotecas.
    ruta = generar(1, args.catalogo, 42, args.exponente)[0]
    print('Preparando primera consulta...', flush=True)
    consultar(ruta, modelo, escalador, entrenamiento)
    Path(args.salida).parent.mkdir(parents=True, exist_ok=True)
    #La configuracion sin cache sirve como referencia.
    configuraciones = [('SIN_CACHE', 0)]
    #Combinar cada capacidad con FIFO y LRU: siete configuraciones con las tres capacidades.
    for capacidad in args.capacidades:
        for politica in ['FIFO', 'LRU']:
            configuraciones.append((politica, capacidad))
    #Medir la bateria completa despues del calentamiento.
    inicio_benchmark = perf_counter()
    with open(args.salida, 'w', newline='') as archivo:
        escritor = None
        for cantidad in args.solicitudes:
            for repeticion in range(1, args.repeticiones+1):
                #La semilla permite repetir la misma secuencia de solicitudes.
                semilla = 42 + repeticion
                #Generar una sola traza por repeticion y reutilizarla en todas las configuraciones.
                rutas = generar(cantidad, args.catalogo, semilla, args.exponente)
                #Guardar la secuencia usada por todas las politicas
                traza = Path(args.salida).with_suffix('')
                traza = str(traza) + f'_traza_{cantidad}_{repeticion}.csv'
                #Guardar las rutas en orden para comprobar que las trazas son iguales.
                with open(traza, 'w', newline='') as f:
                    w = csv.writer(f)
                    w.writerow(['ruta'])
                    for ruta in rutas:
                        w.writerow([ruta])
                for politica, capacidad in configuraciones:
                    #Cada configuracion empieza con una cache vacia o deshabilitada.
                    if capacidad == 0:
                        cache = None
                    else:
                        cache = Cache(capacidad, politica)
                    #Acumular por separado el tiempo de todas las consultas, HIT y MISS.
                    suma = suma_hit = suma_miss = 0
                    print(f'{cantidad} solicitudes | {politica} | capacidad {capacidad} | rep {repeticion}', flush=True)
                    #Medir el tiempo total de esta configuracion.
                    inicio = perf_counter()
                    for i, ruta in enumerate(rutas, 1):
                        #Consultar la cancion y recuperar su estado y tiempo; no guardar predicciones.
                        _, _, _, estado, tiempo = consultar(ruta, modelo, escalador, entrenamiento, cache)
                        #Sumar el tiempo completo de cada solicitud, incluso sin cache.
                        suma += tiempo
                        if estado == 'HIT':
                            #Sumar solo las duraciones de las consultas HIT.
                            suma_hit += tiempo
                        elif estado == 'MISS':
                            #Sumar solo las duraciones de las consultas MISS.
                            suma_miss += tiempo
                        if i % 100 == 0:
                            print(f'  {i}/{cantidad}', flush=True)
                    #Tiempo total del ciclo, incluye tambien el trabajo del experimento.
                    total = perf_counter() - inicio
                    #Sin cache las metricas propias de cache no aplican y quedan vacias.
                    if cache is not None:
                        stats = cache.estadisticas()
                    else:
                        stats = dict.fromkeys(['hits', 'misses', 'reemplazos', 'hit_rate', 'lectura_ms', 'escritura_ms'], None)
                    hit_ms = None
                    miss_ms = None
                    if stats['hits']:
                        hit_ms = 1000 * suma_hit / stats['hits']
                    if stats['misses']:
                        miss_ms = 1000 * suma_miss / stats['misses']
                    #Una fila del CSV por configuracion y repeticion. distintas cuenta rutas unicas.
                    fila = {'entorno': args.entorno, 'catalogo': args.catalogo, 'exponente': args.exponente,
                            'solicitudes': cantidad, 'repeticion': repeticion, 'semilla': semilla,
                            'politica': politica, 'capacidad': capacidad, 'distintas': len(set(rutas)),
                            #Respuesta promedio = suma de tiempos / total de solicitudes, en ms.
                            **stats, 'respuesta_ms': 1000*suma/cantidad,
                            #HIT promedio = suma de tiempos HIT / cantidad de HIT, en ms.
                            'hit_ms': hit_ms,
                            #MISS promedio = suma de tiempos MISS / cantidad de MISS, en ms.
                            'miss_ms': miss_ms,
                            #El tiempo total de la configuracion se guarda en segundos.
                            'total_s': total}
                    if escritor is None:
                        escritor = csv.DictWriter(archivo, fieldnames=list(fila))
                        escritor.writeheader()
                    escritor.writerow(fila)
                    #Escribir inmediatamente para conservar los resultados ya terminados.
                    archivo.flush()
                    print(f'  Terminado: {total:.2f} s | hits: {stats["hits"]} | misses: {stats["misses"]}', flush=True)
    #Tiempo de toda la bateria: incluye trazas, configuraciones y escritura de resultados.
    total = perf_counter() - inicio_benchmark
    #Guardar la duracion de la bateria en un TXT separado.
    Path(args.salida).with_suffix('.tiempo.txt').write_text(str(total)+'\n')
    print(f'Tiempo del benchmark: {total:.2f} s', flush=True)


if __name__ == '__main__':
    main()
