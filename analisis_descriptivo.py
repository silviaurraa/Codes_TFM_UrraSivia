# -*- coding: utf-8 -*-
"""
Created on Tue Aug 26 14:22:19 2025

@author: surra
"""

import xarray as xr
import numpy as np
import os

def resumen_dataset(nc_file):
    ds = xr.open_dataset(nc_file)
    
    print(f"\nResumen de {nc_file}")
    
    # Número de archivos y duración total
    num_archivos = len(np.unique(ds['file_path'].values))
    duracion_total_s = ds['end_sample'].max().item() - ds['start_sample'].min().item()
    #duracion_total_h = duracion_total_s / ds.attrs.get('fs', 1) / 3600  # convertir a horas
    duracion_horas = (ds["end_sample"] - ds["start_sample"]).sum().item() / ds.attrs["fs"] / 3600
    duracion_horas = int(duracion_horas)
    print(f"Número de archivos: {num_archivos}")
    print(f"Duración total grabada (h): {duracion_horas} h")
    
    # Rango de fechas
    fechas = ds['datetime'].values
    print(f"Rango de fechas: {fechas.min()} a {fechas.max()}")
    
    # Máximos y mínimos de dB (millidecade_bands)
    db_max = ds['millidecade_bands'].max().item()
    db_min = ds['millidecade_bands'].min().item()
    print(f"Valores de dB: mínimo = {db_min:.2f}, máximo = {db_max:.2f}")
    
    # Frecuencias
    f_min = ds['frequency_bins'].min().item()
    f_max = ds['frequency_bins'].max().item()
    print(f"Rango de frecuencias: {f_min:.2f} Hz a {f_max:.2f} Hz")
    
    # Sensibilidad usada
    if 'hydrophone_sensitivity' in ds.attrs:
        print(f"Sensibilidad hidrófono: {ds.attrs['hydrophone_sensitivity']} dB")
    else:
        print("Sensibilidad hidrófono: no definida en atributos")

# --- Bucle para procesar todos los .nc de un directorio ---
directorio = r"c:\use\OneDrive - AZTI\IA_NOISE\Code\DEFINITIVOS\resultados\bimep"
for archivo in os.listdir(directorio):
    if archivo.endswith(".nc"):
        resumen_dataset(os.path.join(directorio, archivo))
