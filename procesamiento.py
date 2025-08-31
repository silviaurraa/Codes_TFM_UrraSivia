# -*- coding: utf-8 -*-
"""
Created on Mon Aug 25 20:11:37 2025

@author: surra
"""

import pyhydrophone as pyhy
import pypam
import os
import sys

# --- Diccionario de sensibilidades por número de serie ---
sensitivity_map = {
    5927: -174.7,
    6335: -177.2,
    6338: -178.8
}

# --- Configuración general ---
model = "SoundTrap 300 HF"
name = "SoundTrap"
nfft = 65536
binsize = 60.0
include_dirs = False
zipped_files = False
dc_subtract = True

# --- Carpeta de entrada ---
if len(sys.argv) < 2:
    print("Uso: python script.py <ruta_a_carpeta_hidrofono>")
    sys.exit(1)

input_folder = sys.argv[1]  # Ej: /datos/silvia/audios_diezmados/BiMep_SafeWAVE2024/5927

# Extraer el número de serie del nombre de la carpeta
try:
    serial_number = int(os.path.basename(os.path.normpath(input_folder)))
except ValueError:
    print(f"No se pudo extraer un número de serie válido de la carpeta: {input_folder}")
    sys.exit(1)

# Obtener sensibilidad según diccionario
sensitivity = sensitivity_map.get(serial_number)
if sensitivity is None:
    print(f"No hay sensibilidad definida para el número de serie {serial_number}")
    sys.exit(1)

# --- Crear objeto SoundTrap ---
soundtrap = pyhy.soundtrap.SoundTrap(
    name=name,
    model=model,
    serial_number=serial_number,
    sensitivity=sensitivity
)

# --- Crear objeto ASA ---
asa = pypam.ASA(
    hydrophone=soundtrap,
    folder_path=input_folder,
    binsize=binsize,
    nfft=nfft,
    calibration=3.0,
    timezone="UTC",
    include_dirs=include_dirs,
    zipped=zipped_files,
    dc_subtract=dc_subtract,
    gridded_data=False
)

# --- Calcular hybrid_millidecade_bands ---
band = [0, 20000]
milli_psd = asa.hybrid_millidecade_bands(
    db=True,
    method="density",
    band=band,
    percentiles=None
)

print(milli_psd["millidecade_bands"])

# --- Guardar resultados ---
output_file = os.path.join(input_folder, f"hybrid_millidecade_{serial_number}.nc")
milli_psd.to_netcdf(output_file)
print(f"Archivo guardado en: {output_file}")
