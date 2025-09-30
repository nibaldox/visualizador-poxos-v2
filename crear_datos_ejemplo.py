"""Crear archivo Excel de ejemplo para probar la aplicación."""

import pandas as pd
from datetime import datetime, timedelta
import numpy as np

# Crear datos de ejemplo más realistas
np.random.seed(42)

# Generar 50 pozos de ejemplo
n_pozos = 50

data = {
    'id_pozo': [f'P{i:03d}' for i in range(1, n_pozos + 1)],
    'numero': [str(i) for i in range(1, n_pozos + 1)],
    'este': np.random.uniform(500000, 500500, n_pozos),
    'norte': np.random.uniform(7000000, 7000500, n_pozos),
    'cota': np.random.uniform(1950, 2050, n_pozos),
    'longitud_real': np.random.uniform(12.0, 18.0, n_pozos),
    'longitud_teo': np.random.uniform(14.0, 16.0, n_pozos),
    'diametro': np.random.choice([152.4, 165.1, 177.8], n_pozos),  # Diámetros comunes en pulgadas convertidos a mm
    'kilos_cargados_real': np.random.uniform(100, 200, n_pozos),
    'nombre': np.random.choice(['ANFO', 'EMULSION', 'MIXTO'], n_pozos),
    'fecha_tronadura': [datetime.now() - timedelta(days=np.random.randint(0, 30)) for _ in range(n_pozos)],
    'nombre_banco': [f'Banco_{i//10 + 1}' for i in range(n_pozos)],
    'holes_polygon': [f'Malla_{chr(65 + i//10)}' for i in range(n_pozos)],
    'camion': [f'Camion_{i%5 + 1}' for i in range(n_pozos)],
    'inclinacion_real': np.random.uniform(-5, 5, n_pozos),
    'azimuth_real': np.random.uniform(0, 360, n_pozos),
    'stemming_real': np.random.uniform(2.0, 4.0, n_pozos),
    'water_level': np.random.choice([True, False], n_pozos),
    'number_primes': np.random.randint(1, 4, n_pozos)
}

# Crear DataFrame
df = pd.DataFrame(data)

# Redondear valores numéricos
df['este'] = df['este'].round(2)
df['norte'] = df['norte'].round(2)
df['cota'] = df['cota'].round(1)
df['longitud_real'] = df['longitud_real'].round(1)
df['longitud_teo'] = df['longitud_teo'].round(1)
df['kilos_cargados_real'] = df['kilos_cargados_real'].round(1)
df['inclinacion_real'] = df['inclinacion_real'].round(1)
df['azimuth_real'] = df['azimuth_real'].round(1)
df['stemming_real'] = df['stemming_real'].round(1)

# Guardar como Excel
filename = 'datos_pozos_ejemplo.xlsx'
df.to_excel(filename, index=False, engine='openpyxl')

print(f"✓ Archivo Excel creado: {filename}")
print(f"✓ Número de pozos: {len(df)}")
print(f"✓ Columnas: {list(df.columns)}")
print(f"✓ Rango de fechas: {df['fecha_tronadura'].min().strftime('%Y-%m-%d')} a {df['fecha_tronadura'].max().strftime('%Y-%m-%d')}")
print(f"✓ Bancos: {sorted(df['nombre_banco'].unique())}")
print(f"✓ Mallas: {sorted(df['holes_polygon'].unique())}")

# Mostrar primeras filas
print("\nPrimeras 5 filas:")
print(df.head().to_string())