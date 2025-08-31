#!/bin/bash

# --- Configuración ---
# Directorio donde se encuentran las carpetas a procesar
SOURCE_DIR="/datos/silvia/audios_diezmados/BiMep_SafeWAVE2024"

# Ruta a tu script de Python
PYTHON_SCRIPT="/home/silvia/DEFINITIVOS/multisens_hybrid_v5.py"

# Nombre del entorno Mamba/Conda a activar
MAMBA_ENV_NAME="pypam"

# Ruta a la base de tu instalación de Conda/Mamba
CONDA_BASE_PATH="/home/silvia/miniforge3"

# --- Inicialización de Conda/Mamba ---
if [ -f "$CONDA_BASE_PATH/etc/profile.d/conda.sh" ]; then
    echo "Sourcing Conda initialization script..."
    source "$CONDA_BASE_PATH/etc/profile.d/conda.sh"
    if [ -f "$CONDA_BASE_PATH/etc/profile.d/mamba.sh" ]; then
        source "$CONDA_BASE_PATH/etc/profile.d/mamba.sh"
    fi
else
    echo "ERROR: Script de inicialización de Conda/Mamba no encontrado en $CONDA_BASE_PATH/etc/profile.d/conda.sh"
    exit 1
fi

# --- Configuración de paralelismo ---
NUM_CPUS=$(nproc)
MAX_CONCURRENT_PROCESSES=$((NUM_CPUS - 10))
if [ "$MAX_CONCURRENT_PROCESSES" -lt 1 ]; then
    MAX_CONCURRENT_PROCESSES=1
fi

echo "--- Iniciando procesamiento de carpetas ---"
echo "Directorio de origen: $SOURCE_DIR"
echo "Script de Python: $PYTHON_SCRIPT"
echo "Entorno Mamba/Conda: $MAMBA_ENV_NAME"
echo "CPUs detectadas: $NUM_CPUS"
echo "Máximo de procesos concurrentes: $MAX_CONCURRENT_PROCESSES"
echo "----------------------------------------------"

# --- Array de PIDs ---
declare -a PIDS

# --- Activar entorno ---
echo "Activando entorno Mamba/Conda: $MAMBA_ENV_NAME"
if command -v mamba &> /dev/null; then
    mamba activate "$MAMBA_ENV_NAME"
elif command -v conda &> /dev/null; then
    conda activate "$MAMBA_ENV_NAME"
else
    echo "Error: mamba o conda no encontrado."
    exit 1
fi

if [ $? -ne 0 ]; then
    echo "Error al activar el entorno '$MAMBA_ENV_NAME'."
    exit 1
fi
echo "Entorno '$MAMBA_ENV_NAME' activado correctamente."

# --- Bucle para procesar carpetas ---
for dir in "$SOURCE_DIR"/*/ ; do
    if [ -d "$dir" ]; then
        FOLDER_PATH=$(echo "$dir" | sed 's/\/$//')
        echo "Programando procesamiento para carpeta: $FOLDER_PATH"

        # Ejecutar el script en segundo plano
        python "$PYTHON_SCRIPT" "$FOLDER_PATH" &
        PID=$!
        PIDS+=("$PID")

        # Controlar número de procesos concurrentes
        while [ "${#PIDS[@]}" -ge "$MAX_CONCURRENT_PROCESSES" ]; do
            echo "Alcanzado límite de $MAX_CONCURRENT_PROCESSES procesos. Esperando..."
            wait -n "${PIDS[@]}" 2>/dev/null
            # Limpiar PIDs terminados
            for i in "${!PIDS[@]}"; do
                if ! kill -0 "${PIDS[i]}" 2>/dev/null; then
                    unset 'PIDS[i]'
                fi
            done
            PIDS=("${PIDS[@]}")
        done
    fi
done

# --- Esperar procesos restantes ---
echo "Todos los procesos lanzados. Esperando a que finalicen..."
for pid in "${PIDS[@]}"; do
    if kill -0 "$pid" 2>/dev/null; then
        wait "$pid"
    fi
done

# --- Desactivar entorno ---
if command -v mamba &> /dev/null; then
    mamba deactivate
elif command -v conda &> /dev/null; then
    conda deactivate
fi

echo "--- Todos los procesos han finalizado y el entorno ha sido desactivado ---"
