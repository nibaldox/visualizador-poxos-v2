"""Debug simplificado del error de asignación de columnas."""

import sys
import os
import pandas as pd

# Configurar path
src_path = os.path.join(os.path.dirname(__file__), 'src')
sys.path.insert(0, src_path)

def debug_simple():
    """Debug simple del error de asignación."""
    print("=== DEBUG SIMPLE DEL ERROR ===")
    
    # Leer archivo Excel directamente
    excel_file = "datos_pozos_ejemplo.xlsx"
    df = pd.read_excel(excel_file)
    
    print(f"✓ DataFrame cargado: {df.shape}")
    print(f"✓ Columnas: {list(df.columns)}")
    
    # Simular exactamente lo que hace asignar_coordenadas_xyz
    print("\n=== SIMULANDO ASIGNACIÓN XYZ ===")
    
    df_test = df.copy()
    
    print(f"Antes - 'z' existe: {'z' in df_test.columns}")
    print(f"Antes - 'cota' existe: {'cota' in df_test.columns}")
    
    # Esta es la línea problemática
    if 'z' not in df_test.columns and 'cota' in df_test.columns:
        print("Intentando asignar df['z'] = df['cota']...")
        try:
            print(f"  Tipo de df['cota']: {type(df_test['cota'])}")
            print(f"  Shape de df['cota']: {df_test['cota'].shape}")
            print(f"  Primeros valores: {df_test['cota'].head()}")
            
            # Intentar la asignación problemática
            df_test['z'] = df_test['cota']
            print("✅ Asignación exitosa")
            
        except Exception as e:
            print(f"❌ Error en asignación: {e}")
            print(f"   Tipo de error: {type(e)}")
            
            # Debug más profundo
            print("\n=== DEBUG MÁS PROFUNDO ===")
            
            # Verificar si 'cota' tiene algún problema
            cota_col = df_test['cota']
            print(f"Info de columna 'cota':")
            print(f"  Dtype: {cota_col.dtype}")
            print(f"  Null values: {cota_col.isnull().sum()}")
            print(f"  Unique values count: {cota_col.nunique()}")
            print(f"  Min/Max: {cota_col.min()} / {cota_col.max()}")
            
            # Verificar si ya existe 'z'
            if 'z' in df_test.columns:
                print(f"ERROR: 'z' ya existe con shape: {df_test['z'].shape}")
                print(f"      Tipo: {type(df_test['z'])}")
                
                # Intentar eliminar z primero
                df_test2 = df_test.drop(columns=['z'])
                try:
                    df_test2['z'] = df_test2['cota']
                    print("✅ Funciona después de eliminar 'z'")
                except Exception as e2:
                    print(f"❌ Sigue fallando: {e2}")

if __name__ == "__main__":
    debug_simple()