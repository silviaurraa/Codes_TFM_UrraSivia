# -*- coding: utf-8 -*-
"""
Created on Fri Aug  8 12:07:12 2025

@author: surra
"""

##########################################################################################################################################################
##########################################################################################################################################################

#Para diezmar los audios raw. 
#Procesar desde la terminal conectada al servidor, situarse en la carpeta donde esté este script y correrlo como "python nombre_del_script.py" 

#Se debe modificar:

    # target_sr : la frecuencia de muestreo que se quiera obtener
    # fechas del despliegue que se quiere procesar con el respectivo numero de serie del hidrofono en el diccionario de "deployment_dates"
    # rutas de input y output de los datos: en input ruta de los audios raw y en output donde se quieren guardar los audios diezmados

##########################################################################################################################################################
##########################################################################################################################################################

import os
import librosa
import soundfile as sf
import multiprocessing
from functools import partial
import time
import pandas as pd # Necesario para manejar fechas fácilmente

def process_file(input_path, input_folder, output_folder, target_sr):
    """
    Procesa un único archivo de audio: lo carga, remuestrea y guarda,
    preservando la estructura de subcarpetas.

    Args:
        input_path (str): La ruta completa al archivo de audio de entrada.
        input_folder (str): La ruta a la carpeta de entrada principal.
        output_folder (str): El directorio donde se guardará el archivo procesado.
        target_sr (int): La frecuencia de muestreo objetivo para el remuestreo.
    """
    try:
        # Obtener la ruta relativa del archivo para preservar la estructura de carpetas
        relative_path = os.path.relpath(input_path, input_folder)
        
        # Definir la ruta de salida completa
        output_path = os.path.join(output_folder, relative_path)

        # Crear el directorio de salida si no existe
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        # Cargar el archivo de audio
        y, sr = librosa.load(input_path, sr=None)

        # Remuestrear el audio si es necesario
        if sr != target_sr:

            from scipy.signal import resample_poly, decimate

            # Filtro FIR (Respuesta de Impulso Finita) por defecto
            # Este es un filtro lineal en fase y la función elige un orden adecuado.
            # Generalmente ofrece buena supresión de aliasing.
            #Calcular el factor de diezmado respecto de la frecuencia de muestreo que se tiene y la que se quiere obtener
            q = int(sr/target_sr)
            y_resampled = decimate(y, q=q, ftype='fir')
            print(f"Decimado '{relative_path}' con factor {q} (FIR por defecto).")

            
        else:
            y_resampled = y

        # Guardar el audio remuestreado en la carpeta de salida
        sf.write(output_path, y_resampled, target_sr)
        
        # Devolver un mensaje de éxito
        return f"Procesado con éxito: {relative_path}"

    except Exception as e:
        # Devolver un mensaje de error si algo sale mal
        return f"Error procesando {os.path.basename(input_path)}: {e}"


def main():
    """
    Función principal para configurar carpetas, encontrar archivos y procesarlos en paralelo.
    """
    # --- Configuración ---
    input_folder = "/datos/silvia/BiMep_SafeWAVE2024/"
    output_folder = "/datos/silvia/audios_diezmados/BiMep_SafeWAVE2024/"
    target_sr = 48000  # Frecuencia de muestreo objetivo

    # --- Fechas de Despliegue por Hidrófono ---
    # Define un diccionario donde la clave es el ID del hidrófono (nombre de la subcarpeta)
    # y el valor es una tupla (fecha_inicio, fecha_fin).
    # Asegúrate de que las fechas sean objetos datetime de pandas para facilitar la comparación.
    # ¡ADVERTENCIA! Ajusta estas fechas y formatos a tus datos reales.
    # Ejemplo: '6338' es el ID de un hidrófono.
    deployment_dates = {
        "6335": (pd.to_datetime("2021-11-11 09:59:58"), pd.to_datetime("2021-12-23 19:59:58")),
        "5927": (pd.to_datetime("2021-11-11 09:59:58"), pd.to_datetime("2022-01-07 08:59:59")),
        "6338": (pd.to_datetime("2021-11-11 09:59:58"), pd.to_datetime("2022-12-29 12:59:58"))
        # Añade aquí todos tus hidrófonos y sus rangos de fechas
    }

    # --- Preparación ---
    # Crear directorios de entrada y salida si no existen
    os.makedirs(input_folder, exist_ok=True)
    os.makedirs(output_folder, exist_ok=True)
    
    # --- Descubrimiento y Filtrado de archivos (recursivo) ---
    file_paths = []
    print("Iniciando descubrimiento y filtrado de archivos...")
    for root, dirs, files in os.walk(input_folder):
        # Determinar el ID del hidrófono a partir del nombre de la subcarpeta
        # Si la estructura es /datos/silvia/input/HIDROFONO_ID/audios...
        # root contendrá la ruta completa, por lo que os.path.basename(root)
        # o el siguiente nivel hacia arriba podría ser el ID
        
        # Una forma común de obtener el ID del hidrófono si las subcarpetas son los IDs:
        # Esto asume que el ID del hidrófono es el nombre de la carpeta inmediatamente bajo input_folder
        relative_root = os.path.relpath(root, input_folder)
        if relative_root == ".": # Si estamos en la carpeta raíz input_folder
            hydrophone_id = None # O puedes tener archivos directamente en la raíz
        else:
            hydrophone_id = relative_root.split(os.sep)[0] # Toma la primera subcarpeta como ID

        # Obtener las fechas de despliegue para este hidrófono
        if hydrophone_id and hydrophone_id in deployment_dates:
            start_date, end_date = deployment_dates[hydrophone_id]
        else:
            # Si no hay ID o no está en el diccionario, puedes decidir si procesar todo
            # o saltar estos archivos. Aquí, los saltaremos por seguridad.
            # print(f"AVISO: No se encontraron fechas de despliegue para el hidrófono '{hydrophone_id}' en '{root}'. Los archivos aquí serán ignorados.")
            start_date, end_date = None, None # Para que el filtro no pase

        for fname in files:
            if fname.lower().endswith(".wav"):
                file_path = os.path.join(root, fname)
                
                # --- EXTRAER FECHA Y HORA DEL NOMBRE DEL ARCHIVO ---
                # Este es un ejemplo para nombres de archivo como '6338.YYMMDDhhmmss.wav'
                # Ajusta el parsing (formato y split) si tus nombres de archivo son diferentes.
                try:
                    # Ejemplo: '6338.241106105958.wav' -> '241106105958'
                    timestamp_str = fname.split('.')[-2] 
                    # Convertir a datetime. Asegúrate de que el formato '%y%m%d%H%M%S'
                    # coincide con tu timestamp_str. Usa '%Y' para año de 4 dígitos.
                    file_datetime = pd.to_datetime(timestamp_str, format='%y%m%d%H%M%S')
                except Exception as e:
                    print(f"AVISO: No se pudo parsear la fecha de '{fname}': {e}. Saltando este archivo.")
                    continue # Saltar al siguiente archivo si no se puede parsear la fecha

                # --- FILTRADO POR FECHA ---
                if start_date and end_date and (start_date <= file_datetime <= end_date):
                    file_paths.append(file_path)
                else:
                    # print(f"Saltando {fname}: Fuera del rango de despliegue de '{hydrophone_id}' o sin rango definido.")
                    pass # Silenciar para muchos archivos, activar para depurar

    if not file_paths:
        print("No se encontraron archivos .wav para procesar dentro de los rangos de fechas definidos.")
        return

    # --- Procesamiento en paralelo ---
    num_processes = max(1, multiprocessing.cpu_count() - 10)
    print(f"Se encontraron {len(file_paths)} archivos .wav para procesar.")
    print(f"Iniciando procesamiento en paralelo con {num_processes} trabajador(es)...")

    start_time = time.time()

    process_func = partial(process_file, input_folder=input_folder, output_folder=output_folder, target_sr=target_sr)

    with multiprocessing.Pool(processes=num_processes) as pool:
        results = pool.map(process_func, file_paths)

    end_time = time.time()

    # --- Informe ---
    print("\n--- Procesamiento Completo ---")
    for result in results:
        print(result)
    
    print(f"\nFinalizado el procesamiento de {len(file_paths)} archivos en {end_time - start_time:.2f} segundos.")


if __name__ == "__main__":
    main()
