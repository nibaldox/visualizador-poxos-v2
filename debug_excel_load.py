"""Script de debug para probar la carga de archivos Excel."""

import sys
import os
import traceback

# Agregar el directorio src al path
src_path = os.path.join(os.path.dirname(__file__), 'src')
sys.path.insert(0, src_path)
print(f"Agregado al path: {src_path}")

# Verificar que el path existe
if not os.path.exists(src_path):
    print(f"ERROR: El directorio {src_path} no existe")
    exit(1)

# Listar contenido del directorio src
print("Contenido de src:", os.listdir(src_path))

try:
    print("=== TESTING IMPORTS ===")
    
    print("Importando configuración...")
    from shared.config import CONFIG
    print("✓ Config importado")
    
    print("Importando excepciones...")
    from shared.exceptions import ValidationError, ProcessingError
    print("✓ Excepciones importadas")
    
    print("Importando entidades...")
    from domain.entities.pozo import Pozo, Coordenada, DatosPerforacion, DatosCarga
    print("✓ Entidades importadas")
    
    print("Importando repositorio...")
    from infrastructure.repositories.pozos_repository_impl import PozosRepository
    print("✓ Repositorio importado")
    
    print("Importando casos de uso...")
    from application.use_cases.pozos_use_cases import CargarDatosPozosUseCase
    print("✓ Casos de uso importados")
    
    print("\n=== TESTING REPOSITORY ===")
    repositorio = PozosRepository()
    use_case = CargarDatosPozosUseCase(repositorio)
    print("✓ Repositorio y caso de uso creados")
    
    print("\n=== TESTING EXCEL SERVICE ===")
    from infrastructure.services.excel_loader_service import ExcelDataLoaderService
    excel_service = ExcelDataLoaderService()
    print("✓ Excel service creado")
    
    # Crear un DataFrame de prueba
    import pandas as pd
    data = {
        'id_pozo': ['P001', 'P002'],
        'numero': ['1', '2'],
        'este': [500000, 500010],
        'norte': [7000000, 7000010],
        'cota': [2000, 2005],
        'longitud_real': [15.0, 16.0],
        'diametro': [165.0, 165.0],
        'kilos_cargados_real': [150.0, 160.0]
    }
    df_test = pd.DataFrame(data)
    print("✓ DataFrame de prueba creado")
    
    # Simular archivo Excel
    from io import BytesIO
    buffer = BytesIO()
    df_test.to_excel(buffer, index=False, engine='openpyxl')
    buffer.seek(0)
    print("✓ Buffer Excel simulado creado")
    
    print("\n=== TESTING LOAD PROCESS ===")
    try:
        pozos = use_case.execute(buffer)
        print(f"✓ Pozos cargados exitosamente: {len(pozos)}")
        for i, pozo in enumerate(pozos[:3]):  # Solo mostrar primeros 3
            print(f"  - Pozo {i+1}: {pozo.numero}, Factor carga: {pozo.factor_carga:.2f}")
    except Exception as e:
        print(f"✗ Error en carga: {e}")
        print("Traceback:")
        traceback.print_exc()
    
    print("\n=== TODOS LOS TESTS COMPLETADOS ===")
    
except Exception as e:
    print(f"✗ Error en imports o configuración: {e}")
    print("Traceback completo:")
    traceback.print_exc()