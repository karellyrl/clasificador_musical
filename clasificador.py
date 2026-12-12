#Referencia: https://scikit-learn.org/stable/

import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.model_selection import GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score
from sklearn.metrics import classification_report
from sklearn.pipeline import Pipeline


#Convertir las caracteristicas en un vector
def crear_vector(caracteristicas):
    #Vector de 16 valores: BPM, RMS, centroide y 13 MFCC. No incluye duracion.
    return [
        caracteristicas["bpm"],
        caracteristicas["energia"],
        caracteristicas["centroide"]
    ] + caracteristicas["mfcc"]


#Entrenar y evaluar el clasificador
def entrenar():

    #Leer las caracteristicas de las canciones
    datos = pd.read_csv("dataset/caracteristicas.csv")

    #X contiene las caracteristicas numericas; y contiene el genero real.
    X = datos.drop(columns=["id", "ruta", "genero"])
    y = datos["genero"]

    #Separar entrenamiento y prueba antes de ajustar el escalador.
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        #Semilla fija para reproducir la division.
        random_state=42,
        #Conservar aproximadamente la proporcion de generos en ambos conjuntos.
        stratify=y
    )

    #Guardar las filas en el mismo orden que los vectores de entrenamiento.
    datos.loc[X_train.index].to_csv(
        "dataset/entrenamiento.csv", index=False
    )

    datos.loc[X_test.index].to_csv(
        "dataset/pruebas.csv", index=False
    )

    #Pipeline ajusta el escalador y KNN juntos, evitando usar datos de validacion para ajustar el escalador.
    pipeline = Pipeline([
        #StandardScaler usa media y desviacion estandar para hacer comparables las escalas.
        ("escalador", StandardScaler()),
        ("modelo", KNeighborsClassifier())
    ])

    #Probar seis valores de K, no confundir con las cinco recomendaciones.
    parametros = {
        "modelo__n_neighbors": [3, 5, 7, 9, 15, 21]
    }

    #Buscar la mejor cantidad de vecinos
    busqueda = GridSearchCV(
        pipeline,
        parametros,
        #Validacion cruzada de cinco partes: entrenar con cuatro y validar con una, rotando.
        cv=5,
        scoring="accuracy"
    )

    print("Buscando la mejor cantidad de vecinos...", flush=True)

    #Buscar el mejor K usando solo el conjunto de entrenamiento.
    busqueda.fit(X_train, y_train)

    #Mostrar los resultados de cada opcion
    print("\nResultados de validacion cruzada:")

    for parametro, resultado in zip(
        busqueda.cv_results_["params"],
        busqueda.cv_results_["mean_test_score"]
    ):
        vecinos = parametro["modelo__n_neighbors"]
        print("Vecinos:", vecinos,
              "- Exactitud:", round(resultado * 100, 2), "%")

    #Recuperar el escalador y KNN ajustados con la mejor configuracion.
    escalador = busqueda.best_estimator_.named_steps["escalador"]
    modelo = busqueda.best_estimator_.named_steps["modelo"]

    #Predecir los generos del conjunto de prueba, que no se uso para elegir K.
    predicciones = busqueda.predict(X_test)

    #Exactitud = predicciones correctas / total de pruebas.
    exactitud = accuracy_score(y_test, predicciones)

    #Mostrar los resultados
    print("\n--- RESULTADOS FINALES ---")
    print("Total de canciones:", len(datos))
    print("Entrenamiento:", len(X_train))
    print("Pruebas:", len(X_test))
    print("Mejor cantidad de vecinos:", modelo.n_neighbors)
    print("Exactitud:", round(exactitud * 100, 2), "%")

    print("\nReporte de clasificacion:")
    #Mostrar precision, recall y F1 por genero.
    print(classification_report(
        y_test, predicciones, zero_division=0
    ))

    #Guardar KNN y escalador para no volver a entrenar en cada consulta.
    joblib.dump(modelo, "modelo_knn.pkl")
    joblib.dump(escalador, "escalador.pkl")


if __name__ == "__main__":
    entrenar()
