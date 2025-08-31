# -*- coding: utf-8 -*-
"""
Created on Wed Aug 27 21:49:04 2025

@author: silvi
"""

# con la formula de Diego-Tortosa et al 2025

import xarray as xr
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os

directorio = r"c:\use\OneDrive - AZTI\IA_NOISE\Code\DEFINITIVOS\resultados\bimep\calib"
center_freqs = np.array([
    31.25, 39.37, 49.61, 62.50, 78.75, 99.21, 125.00, 157.49,
    198.43, 250.00, 314.98, 396.85, 500.00, 629.96, 793.70, 1000.00,
    1259.92, 1587.40, 2000.00, 2519.84, 3174.80, 4000.00, 5039.68,
    6349.60, 8000.00, 10079.37, 12699.21, 16000.00, 20158.74, 25398.42
])
bandas_plot = [62.50, 125.00, 1000.00]  # bandas que quieres graficar
colores = {62.50: 'red', 125.00: 'blue', 1000.00: 'green'}


# --- FUNCIÓN QUE PROCESA UN ARCHIVO ---
def procesar_archivo(path_nc):
    ds = xr.open_dataset(path_nc)
    nombre = os.path.splitext(os.path.basename(path_nc))[0]

    # Extraer variables relevantes
    psd_in_db = ds['millidecade_bands']
    freq_bins = ds['frequency_bins'].values

    # Diccionario para almacenar SPL por banda
    spl_bandas = {}
    for cf in center_freqs:
        # Definir los límites de la banda de octava
        lower = cf / np.sqrt(2)
        upper = cf * np.sqrt(2)

        # Encontrar los índices de los bins que caen en esta banda
        idxs = np.where((freq_bins >= lower) & (freq_bins <= upper))[0]

        if len(idxs) == 0:
            continue

        # Número de bins en la banda
        N_bins = len(idxs)

        # Sumar las potencias lineales de los bins
        sum_potencias = np.sum(10**(psd_in_db[:, idxs] / 10.0), axis=1)

        # Calcular el ancho de banda total
        ancho_banda = upper - lower

        # Aplicar la fórmula SPL de Diego-Tortosa et al.
        spl_bandas[cf] = xr.DataArray(
            10 * np.log10((sum_potencias / N_bins) * np.sqrt(ancho_banda)),
            coords={'id': ds['datetime']},
            dims=['id'],
            attrs={'units': 'dB re 1 µPa', 'description': f'SPL banda centrada en {cf} Hz'}
        )

    # Estadísticos (igual que antes)
    stats = []
    for cf, da in spl_bandas.items():
        valores = da.values
        stats.append([
            cf,
            np.mean(valores),
            np.median(valores),
            np.percentile(valores, 5),
            np.percentile(valores, 10),
            np.percentile(valores, 50),
            np.percentile(valores, 90),
            np.percentile(valores, 95)
        ])

    columns = ['Frequency Band [Hz]', 'Mean [dB re 1uPa]', 'Median [dB re 1uPa]',
               'L5 [dB re 1uPa]', 'L10 [dB re 1uPa]', 'L50 [dB re 1uPa]',
               'L90 [dB re 1uPa]', 'L95 [dB re 1uPa]']

    df_stats = pd.DataFrame(stats, columns=columns).round(2)
    df_stats.to_csv(f"estadisticos_{nombre}_SPL.csv", index=False)
    print(f"Guardado CSV: estadisticos_{nombre}_SPL.csv")

    return nombre, spl_bandas


# --- PROCESAR TODOS LOS ARCHIVOS ---
archivos_nc = [os.path.join(directorio, f) for f in os.listdir(directorio) if f.endswith(".nc")]

resultados = [procesar_archivo(f) for f in archivos_nc]

# --- GRAFICO CON SUBPLOTS (uno por archivo) ---
fig, axs = plt.subplots(len(resultados), 1, figsize=(12, 4*len(resultados)), sharex=True)

if len(resultados) == 1:
    axs = [axs]  # asegurar lista si solo hay 1 subplot

for ax, (nombre, spl_bandas) in zip(axs, resultados):
    for cf in bandas_plot:
        ax.plot(
            spl_bandas[cf]['id'],
            spl_bandas[cf].values,
            label=f'{cf} Hz',
            color=colores[cf]
        )
    ax.set_ylabel("SPL [dB re 1 µPa]")
    ax.set_title(nombre[-4:])  # <-- solo 4 dígitos
    ax.grid(True)
    ax.legend()

axs[-1].set_xlabel("Tiempo")
plt.tight_layout()
plt.savefig("grafico_hidrofonos.png", dpi=300)
plt.show()
print("Guardado gráfico: grafico_hidrofonos.png")