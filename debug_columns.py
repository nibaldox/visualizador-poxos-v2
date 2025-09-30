"""Debug específico del error de columnas múltiples."""

import sys
import os
import pandas as pd

# Configurar path
src_path = os.path.join(os.path.dirname(__file__), 'src')
sys.path.insert(0, src_path)

def debug_excel_columns():
    """Debug de las columnas del Excel."""
    print("=== DEBUGGING EXCEL COLUMNS ===")
    
    # Leer archivo Excel directamente
    excel_file = "datos_pozos_ejemplo.xlsx"
    
    if not os.path.exists(excel_file):
        print(f"❌ Archivo {excel_file} no encontrado")
        return
    
    # Leer Excel raw
    df_raw = pd.read_excel(excel_file)
    print(f"✓ DataFrame cargado: {df_raw.shape}")
    print(f"✓ Columnas originales: {list(df_raw.columns)}")
    print(f"✓ Tipos de datos:")
    for col in df_raw.columns:
        print(f"   {col}: {df_raw[col].dtype}")
    
    # Simular el proceso de normalización
    print("\n=== SIMULANDO PROCESO DE CARGA ===")
    
    try:
        from infrastructure.services.excel_loader_service import ExcelDataLoaderService
        from shared.config import Config
        
        config = Config()
        service = ExcelDataLoaderService(config)
        
        # Paso 1: Normalizar nombres
        print("1. Normalizando nombres...")
        df_norm = service.normalizar_nombres_columnas(df_raw)
        print(f"   Columnas después de normalizar: {list(df_norm.columns)}")
        
        # Paso 2: Mapear columnas
        print("2. Mapeando columnas...")
        df_map = service.mapear_columnas_estandar(df_norm)
        print(f"   Columnas después de mapear: {list(df_map.columns)}")
        
        # Paso 3: Asignar xyz (AQUÍ ESTÁ EL ERROR)
        print("3. Asignando coordenadas xyz...")
        print(f"   Antes - columnas: {list(df_map.columns)}")
        print(f"   'z' existe: {'z' in df_map.columns}")
        print(f"   'cota' existe: {'cota' in df_map.columns}")
        print(f"   'profundidad' existe: {'profundidad' in df_map.columns}")
        
        if 'cota' in df_map.columns:
            print(f"   Tipo de 'cota': {df_map['cota'].dtype}")
            print(f"   Muestra de 'cota': {df_map['cota'].head()}")
        
        # El problema está aquí
        df_xyz = service.asignar_coordenadas_xyz(df_map)
        print(f"   ✅ Coordenadas xyz asignadas correctamente")
        print(f"   Columnas después de xyz: {list(df_xyz.columns)}")
        
    except Exception as e:
        print(f"❌ Error en paso 3: {e}")
        import traceback
        traceback.print_exc()
        
        # Debug más profundo
        print("\n=== DEBUG PROFUNDO ===")
        
        # Verificar el contenido de 'cota' si existe
        if 'cota' in df_map.columns:
            print(f"Columna 'cota':")
            print(f"  Tipo: {type(df_map['cota'])}")
            print(f"  Shape: {df_map['cota'].shape}")
            print(f"  Values: {df_map['cota'].values[:5]}")
            
            # Verificar si hay problemas con los valores
            try:
                test_assign = df_map.copy()
                test_assign['z'] = df_map['cota']
                print("✓ Asignación directa funciona")
            except Exception as e2:
                print(f"❌ Error en asignación directa: {e2}")

if __name__ == "__main__":
    debug_excel_columns()