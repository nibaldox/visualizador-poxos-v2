"""Script simple de lanzamiento para Streamlit con path correcto."""

import os
import sys
import subprocess

# Obtener el directorio actual
current_dir = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.join(current_dir, 'src')

# Configurar PYTHONPATH
env = os.environ.copy()
env['PYTHONPATH'] = src_path

# Ejecutar Streamlit con el entorno configurado
cmd = [
    sys.executable, 
    "-m", "streamlit", 
    "run", 
    os.path.join(src_path, "main_refactored.py"),
    "--server.port=8502"  # Usar puerto diferente por si el 8501 está ocupado
]

print(f"Ejecutando: {' '.join(cmd)}")
print(f"PYTHONPATH: {env['PYTHONPATH']}")

# Ejecutar el comando
subprocess.run(cmd, env=env)