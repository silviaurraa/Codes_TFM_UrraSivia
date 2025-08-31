# -*- coding: utf-8 -*-
"""
Created on Wed Aug 27 14:59:17 2025

@author: surra
"""

import pypam
import xarray as xr
import numpy as np
import matplotlib as mpl
mpl.rcParams['text.usetex'] = False

# Abrir dataset original
milli_psd_day = xr.open_dataset(
    r"c:\use\OneDrive - AZTI\IA_NOISE\Code\DEFINITIVOS\resultados\bimep\calib\hybrid_millidecade_nfft65536_6338.nc"
)

# ---------------------------
# FILTRAR SOLO FRECUENCIAS POSITIVAS
# ---------------------------
# Obtener índices de bins con frecuencia > 0
idxs = np.where(milli_psd_day['frequency_bins'].values > 0)[0]

# Filtrar solo la variable que vamos a analizar (millidecade_bands)
millidecade_bands_pos = milli_psd_day['millidecade_bands'].isel(frequency_bins=idxs)
freq_bins_pos = milli_psd_day['frequency_bins'].isel(frequency_bins=idxs)

# Crear un dataset temporal para pypam
ds_pos = millidecade_bands_pos.to_dataset(name="millidecade_bands")
ds_pos = ds_pos.assign_coords(frequency_bins=freq_bins_pos)

# ---------------------------
# CÁLCULO SPD
# ---------------------------
percentiles = [5, 10, 50, 90, 95]
spd = pypam.utils.compute_spd(ds_pos, data_var="millidecade_bands", percentiles=percentiles)

# ---------------------------
# GRAFICAR SPD
# ---------------------------
pypam.plots.plot_spd(spd)

# ---------------------------
# GRAFICAR RESUMEN DEL DATASET
# ---------------------------
pypam.plots.plot_summary_dataset(
    ds_pos,
    data_var="millidecade_bands",
    percentiles=percentiles,
    freq_coord="frequency_bins",
)
