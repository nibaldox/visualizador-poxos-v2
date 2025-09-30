"""Crear archivo Excel con duplicados para probar la funcionalidad."""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def crear_datos_con_duplicados():
    """Crea datos de ejemplo con duplicados intencionalmente."""
    
    # Datos base
    n_pozos = 20
    
    # Generar datos únicos primero
    data = {
        'id_pozo': list(range(1001, 1001 + n_pozos)),
        'numero': list(range(1, n_pozos + 1)),
        'este': np.random.uniform(500000, 501000, n_pozos),
        'norte': np.random.uniform(7000000, 7001000, n_pozos),
        'cota': np.random.uniform(1950, 2050, n_pozos),
        'longitud_real': np.random.uniform(10, 15, n_pozos),
        'longitud_teo': np.random.uniform(12, 16, n_pozos),
        'diametro': np.random.choice([152, 165, 200], n_pozos),
        'kilos_cargados_real': np.random.uniform(800, 1200, n_pozos),
        'nombre': [f'Pozo_{i:03d}' for i in range(1, n_pozos + 1)],
        'fecha_tronadura': [datetime.now() - timedelta(days=np.random.randint(0, 30)) for _ in range(n_pozos)],
        'nombre_banco': np.random.choice(['BANCO_A', 'BANCO_B', 'BANCO_C'], n_pozos),
        'holes_polygon': [f'POLY_{i}' for i in range(1, n_pozos + 1)],
        'camion': np.random.choice(['CAM_001', 'CAM_002', 'CAM_003'], n_pozos),
        'inclinacion_real': np.random.uniform(85, 95, n_pozos),
        'azimuth_real': np.random.uniform(0, 360, n_pozos),
        'stemming_real': np.random.uniform(2.0, 4.0, n_pozos),
        'water_level': np.random.choice([True, False], n_pozos),
        'number_primes': np.random.randint(1, 4, n_pozos)
    }
    
    df = pd.DataFrame(data)
    
    # Agregar duplicados intencionalmente
    # Duplicar algunos pozos completamente
    indices_duplicar = [2, 5, 8, 12, 15]  # Indices que vamos a duplicar
    
    duplicados_lista = []
    for idx in indices_duplicar:
        if idx < len(df):
            # Crear 2-3 copias de cada pozo seleccionado
            n_copias = np.random.randint(2, 4)
            for _ in range(n_copias):
                fila_duplicada = df.iloc[idx].copy()
                # Cambiar ligeramente algunos valores para hacer más realista
                fila_duplicada['kilos_cargados_real'] += np.random.uniform(-50, 50)
                fila_duplicada['longitud_real'] += np.random.uniform(-0.5, 0.5)
                duplicados_lista.append(fila_duplicada)
    
    # Crear DataFrame de duplicados y concatenar
    if duplicados_lista:
        df_duplicados = pd.DataFrame(duplicados_lista)
        df_completo = pd.concat([df, df_duplicados], ignore_index=True)
    else:
        df_completo = df
    
    # Mezclar el orden
    df_completo = df_completo.sample(frac=1).reset_index(drop=True)
    
    # Redondear valores numéricos
    df_completo['este'] = df_completo['este'].round(2)
    df_completo['norte'] = df_completo['norte'].round(2)
    df_completo['cota'] = df_completo['cota'].round(1)
    df_completo['longitud_real'] = df_completo['longitud_real'].round(1)
    df_completo['longitud_teo'] = df_completo['longitud_teo'].round(1)
    df_completo['kilos_cargados_real'] = df_completo['kilos_cargados_real'].round(1)
    df_completo['inclinacion_real'] = df_completo['inclinacion_real'].round(1)
    df_completo['azimuth_real'] = df_completo['azimuth_real'].round(1)
    df_completo['stemming_real'] = df_completo['stemming_real'].round(1)
    
    return df_completo

if __name__ == "__main__":
    print("Creando archivo Excel con duplicados...")
    
    df = crear_datos_con_duplicados()
    
    # Mostrar estadísticas
    print(f"Total de filas: {len(df)}")
    duplicados = df[df.duplicated(subset=['id_pozo'], keep=False)]
    print(f"Filas con IDs duplicados: {len(duplicados)}")
    ids_duplicados = duplicados['id_pozo'].unique()
    print(f"IDs únicos duplicados: {len(ids_duplicados)}")
    print(f"IDs duplicados: {list(ids_duplicados)}")
    
    # Guardar archivo
    filename = 'datos_pozos_con_duplicados.xlsx'
    df.to_excel(filename, index=False)
    print(f"\n✅ Archivo guardado como: {filename}")
    print(f"📊 Estadísticas:")
    print(f"   - Total filas: {len(df)}")
    print(f"   - IDs únicos: {df['id_pozo'].nunique()}")
    print(f"   - IDs duplicados: {len(ids_duplicados)}")
    print(f"   - Filas duplicadas: {len(duplicados)}")