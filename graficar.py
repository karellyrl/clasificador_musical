#Referencia: https://matplotlib.org/stable/

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

#Leer solo los experimentos definitivos
carpeta = Path("resultados")
salida = Path("graficas_actualizadas")
salida.mkdir(exist_ok=True)
presentacion = salida / "presentacion"
presentacion.mkdir(exist_ok=True)
detalle = salida / "detalle"
detalle.mkdir(exist_ok=True)
datos = []
#Leer CSV de cargas definitivas; excluir trazas porque solo contienen rutas.
for archivo in sorted(carpeta.glob("carga*.csv")):
    if "traza" in archivo.name:
        continue
    tabla = pd.read_csv(archivo)
    tabla["archivo"] = archivo.name
    #Distinguir las ejecuciones adicionales de la original.
    tabla["ejecucion"] = tabla["repeticion"] + int("_extra" in archivo.name)
    datos.append(tabla)
datos = pd.concat(datos, ignore_index=True)
#Comprobar que estan las 98 ejecuciones esperadas.
assert len(datos) == 98, "Se esperaban 98 pruebas definitivas"
#Unir los resultados originales y adicionales en un solo CSV.
datos.to_csv(salida / "resultados_integrados.csv", index=False)
#Agrupar por carga, entorno, politica y capacidad.
claves = ["solicitudes", "entorno", "politica", "capacidad"]
metricas = ["hits","misses","reemplazos","hit_rate","lectura_ms","escritura_ms","respuesta_ms","hit_ms","miss_ms","total_s"]
grupo = datos.groupby(claves)
#Promediar las metricas de las ejecuciones de cada configuracion.
prom = grupo[metricas].mean().reset_index()
prom["ejecuciones"] = grupo.size().values
#Desviacion estandar: indica cuanto variaron los tiempos entre ejecuciones.
prom["respuesta_sd_ms"] = grupo["respuesta_ms"].std().values
prom.to_csv(salida / "promedios.csv", index=False)
grupo[metricas].std().reset_index().to_csv(salida / "desviaciones.csv", index=False)

def guardar(fig, ruta):
    #Ajustar y guardar la grafica como PNG.
    fig.tight_layout()
    fig.savefig(ruta, dpi=220, bbox_inches="tight")
    plt.close(fig)

orden = [("SIN_CACHE",0),("FIFO",40),("LRU",40),("FIFO",400),("LRU",400),("FIFO",800),("LRU",800)]
etiquetas = ["Sin caché","FIFO 40","LRU 40","FIFO 400","LRU 400","FIFO 800","LRU 800"]
#Recuperar resultados de una carga y entorno en el orden de las configuraciones.
def obtener(n, entorno):
    return prom[(prom.solicitudes == n)&(prom.entorno == entorno)].set_index(["politica","capacidad"]).reindex(orden)

#Aciertos y reemplazos: no duplicar entornos con resultados iguales
for metrica, titulo, unidad, nombre in [
    ("hit_rate","Efectividad de la caché","Aciertos (%)","01_aciertos"),
    ("reemplazos","Reemplazos según capacidad","Reemplazos","02_reemplazos")]:
    fig, ax = plt.subplots(figsize=(9,5))
    for n in [100,1000,10000]:
        t = obtener(n,"ubuntu")
        for politica, estilo in [("FIFO","--"),("LRU","-")]:
            #Cada linea muestra como cambia la metrica al aumentar la capacidad.
            ax.plot(["40","400","800"], t.loc[politica,metrica], marker="o", linestyle=estilo, label=f"{n:,} · {politica}")
    ax.set(xlabel="Capacidad (canciones)",ylabel=unidad,title=titulo)
    if metrica == "hit_rate":
        ax.set_ylim(0, 100)
    ax.legend(ncol=2)
    ax.grid(axis="y",alpha=.25)
    guardar(fig,presentacion / f"{nombre}.png")

#Comparar tiempos de respuesta en las tres cargas
for n in [100,1000,10000]:
    u, c = obtener(n,"ubuntu"), obtener(n,"docker")
    x = np.arange(7)
    fig, ax = plt.subplots(figsize=(10,5))
    #Comparar Ubuntu y Docker con barras juntas. Las barras de error muestran desviacion estandar cuando hay repeticiones.
    for t, offset, etiqueta in [(u,-.19,"Ubuntu"),(c,.19,"Docker")]:
        ax.bar(x+offset,t.respuesta_ms,.38,label=etiqueta,yerr=t.respuesta_sd_ms if n != 10000 else None,capsize=3)
    ax.set_xticks(x,etiquetas,rotation=20)
    ax.set(ylabel="Tiempo promedio (ms)",title=f"Respuesta · {n:,} solicitudes")
    ax.legend()
    carpeta_grafica = detalle
    if n == 10000:
        carpeta_grafica = presentacion
    guardar(fig, carpeta_grafica / f"03_respuesta_{n}.png")
    #Separar tiempos de consulta completa (HIT/MISS) de operaciones internas (lectura/escritura).
    for metricas2, titulo, unidad, factor, nombre in [
        (["hit_ms","miss_ms"],"Consulta completa: HIT y MISS","Tiempo (ms)",1,"04_hit_miss"),
        #Multiplicar ms por 1000 para obtener microsegundos en lectura y escritura.
        (["lectura_ms","escritura_ms"],"Operaciones internas de caché","Tiempo (µs)",1000,"05_lectura_escritura")]:
        for entorno,t in [("ubuntu",u),("docker",c)]:
            fig,ax=plt.subplots(figsize=(9,5))
            x2=np.arange(6)
            for i,m in enumerate(metricas2):
                #Excluir SIN_CACHE porque no tiene estas metricas.
                ax.bar(x2+(-.19 if i==0 else .19),t[m].iloc[1:]*factor,.38,label={"hit_ms":"HIT","miss_ms":"MISS","lectura_ms":"Lectura","escritura_ms":"Escritura"}[m])
            ax.set_xticks(x2,etiquetas[1:],rotation=20)
            ax.set(ylabel=unidad,title=f"{titulo} · {n:,} · {entorno}")
            ax.legend()
            carpeta_grafica = detalle
            if n == 10000 and entorno == "ubuntu":
                carpeta_grafica = presentacion
            guardar(fig, carpeta_grafica / f"{nombre}_{n}_{entorno}.png")

#Comparar duracion media por bateria equivalente de siete configuraciones
filas=[]
for n in [100,1000,10000]:
    for entorno in ["ubuntu","docker"]:
        base=f"carga{n}"+("_docker" if entorno=="docker" else "")
        #Leer el tiempo total de la bateria original en segundos.
        total=float((carpeta/f"{base}.tiempo.txt").read_text())
        extra=carpeta/f"{base}_extra.tiempo.txt"
        rep=1
        if extra.exists():
            #Sumar el tiempo de las dos ejecuciones adicionales si existen.
            total+=float(extra.read_text())
            rep+=2
        #Dividir el tiempo acumulado entre el numero de ejecuciones de la bateria.
        filas.append([n,entorno,total,rep,total/rep])
baterias=pd.DataFrame(filas,columns=["solicitudes","entorno","total_s","ejecuciones","media_bateria_s"])
baterias.to_csv(salida/"baterias.csv",index=False)
fig,ax=plt.subplots(figsize=(8,5))
x=np.arange(3)
for entorno,offset in [("ubuntu",-.19),("docker",.19)]:
    t=baterias[baterias.entorno==entorno]
    ax.bar(x+offset,t.media_bateria_s,.38,label=entorno.capitalize())
ax.set_xticks(x,["100","1000","10000"])
ax.set(xlabel="Solicitudes",ylabel="Segundos (escala logarítmica)",title="Duración media de una batería equivalente")
#Escala logaritmica para visualizar cargas con duraciones muy diferentes.
ax.set_yscale("log")
ax.legend()
guardar(fig,presentacion/"06_baterias.png")
print("Resultados y gráficas guardados en",salida)
