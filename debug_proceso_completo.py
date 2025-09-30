"""Debug completo del proceso de carga Excel siguiendo el stack trace exacto."""

import sys
import os
import pandas as pd
import traceback

# Configurar path
src_path = os.path.join(os.path.dirname(__file__), 'src')
sys.path.insert(0, src_path)

def debug_proceso_completo():
    """Debug siguiendo exactamente el proceso real de la aplicación."""
    print("=== DEBUG PROCESO COMPLETO ===")
    
    try:
        # Importar lo que usa la aplicación real
        from application.use_cases.pozos_use_cases import CargarDatosPozosUseCase
        from infrastructure.repositories.pozos_repository_impl import PozosRepository
        
        # Crear instancias como en la aplicación real
        repositorio = PozosRepository()
        use_case = CargarDatosPozosUseCase(repositorio)
        
        # Abrir archivo como hace Streamlit
        excel_file = "datos_pozos_ejemplo.xlsx"
        
        print("1. Abriendo archivo...")
        with open(excel_file, 'rb') as f:
            # Llamar al método que falla
            print("2. Ejecutando use_case.execute()...")
            pozos = use_case.execute(f)
            print(f"✅ ÉXITO: {len(pozos)} pozos cargados")
    
    except Exception as e:
        print(f"❌ ERROR: {e}")
        print("\nStack trace completo:")
        traceback.print_exc()
        
        # Debug más específico del repositorio
        print("\n=== DEBUG DEL REPOSITORIO ===")
        
        try:
            from infrastructure.repositories.pozos_repository_impl import PozosRepository
            from infrastructure.services.excel_loader_service import ExcelDataLoaderService
            from shared.config import CONFIG
            
            # Crear servicios manualmente
            service = ExcelDataLoaderService(CONFIG)
            repositorio = PozosRepository()
            
            # Leer Excel paso a paso
            with open(excel_file, 'rb') as f:
                print("1. Cargando archivo Excel...")
                df = service.cargar_archivo_excel(f)
                print(f"   ✓ DataFrame cargado: {df.shape}")
                print(f"   ✓ Columnas: {list(df.columns)}")
                
                print("2. Normalizando nombres...")
                df = service.normalizar_nombres_columnas(df)
                print(f"   ✓ Después de normalizar: {list(df.columns)}")
                
                print("3. Mapeando columnas...")
                df = service.mapear_columnas_estandar(df)
                print(f"   ✓ Después de mapear: {list(df.columns)}")
                
                print("4. Asignando coordenadas xyz...")
                print(f"   Antes - 'z' existe: {'z' in df.columns}")
                print(f"   Antes - 'cota' existe: {'cota' in df.columns}")
                
                # AQUÍ ES DONDE FALLA
                df = service.asignar_coordenadas_xyz(df)
                print(f"   ✓ Después de xyz: {list(df.columns)}")
                
        except Exception as e2:
            print(f"❌ ERROR en debug de repositorio: {e2}")
            traceback.print_exc()
            
            # Debug aún más específico
            print("\n=== DEBUG ULTRA ESPECÍFICO ===")
            
            # Intentar solo el método problemático
            try:
                from infrastructure.services.excel_loader_service import ExcelDataLoaderService
                from shared.config import CONFIG
                
                service = ExcelDataLoaderService(CONFIG)
                
                # Cargar solo hasta el punto del error
                with open(excel_file, 'rb') as f:
                    df = service.cargar_archivo_excel(f)
                    df = service.normalizar_nombres_columnas(df)
                    df = service.mapear_columnas_estandar(df)
                    
                    print(f"Justo antes de asignar_coordenadas_xyz:")
                    print(f"  Shape: {df.shape}")
                    print(f"  Columnas: {list(df.columns)}")
                    print(f"  Index: {df.index}")
                    
                    # Verificar contenido específico
                    if 'cota' in df.columns:
                        cota_info = df['cota']
                        print(f"  Cota - tipo: {type(cota_info)}")
                        print(f"  Cota - shape: {cota_info.shape}")
                        print(f"  Cota - valores únicos: {cota_info.nunique()}")
                    
                    # Intentar hacer la asignación manualmente
                    print("\nIntentando asignación manual...")
                    df_copy = df.copy()
                    
                    if 'z' not in df_copy.columns and 'cota' in df_copy.columns:
                        # Hacer exactamente lo mismo que el método
                        print("  Asignando z = cota...")
                        df_copy['z'] = df_copy['cota']
                        print("  ✅ Asignación manual exitosa")
                        
                        # Ahora llamar al método real
                        print("  Llamando al método real...")
                        df_result = service.asignar_coordenadas_xyz(df)
                        print("  ✅ Método real exitoso también")
                    
            except Exception as e3:
                print(f"❌ ERROR en debug ultra específico: {e3}")
                traceback.print_exc()

if __name__ == "__main__":
    debug_proceso_completo()