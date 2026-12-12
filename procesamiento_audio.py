#Referencia: https://librosa.org/doc/latest/

import librosa
import numpy as np

#Funcion para analizar una cancion
def analizar_audio(ruta):

    #Cargar el audio a 22050 muestras por segundo; sr es la frecuencia de muestreo.
    audio, sr = librosa.load(ruta, sr=22050)

    #Duracion en segundos; se muestra al usuario pero no se usa en el vector KNN.
    duracion = librosa.get_duration(y=audio, sr=sr)

    #Estimar el tempo en pulsaciones por minuto (BPM).
    tempo, _ = librosa.beat.beat_track(y=audio, sr=sr)
    #Convertir el tempo a un numero decimal.
    bpm = float(np.asarray(tempo).item())

    #RMS mide la amplitud del sonido; se promedia sobre los fragmentos del audio.
    energia = np.mean(librosa.feature.rms(y=audio))

    #Centroide espectral: indica si predominan frecuencias altas o bajas.
    centroide = np.mean(
        librosa.feature.spectral_centroid(y=audio, sr=sr)
    )

    #MFCC: 13 coeficientes relacionados con el timbre, calculados por fragmentos.
    mfcc = librosa.feature.mfcc(y=audio, sr=sr, n_mfcc=13)
    #Promediar cada coeficiente a lo largo del audio para obtener 13 numeros.
    mfcc_promedio = np.mean(mfcc, axis=1)

    #Regresar un diccionario con las caracteristicas que se pueden guardar en cache.
    return {
        "duracion": float(duracion),
        "bpm": bpm,
        "energia": float(energia),
        "centroide": float(centroide),
        "mfcc": mfcc_promedio.tolist()
    }
