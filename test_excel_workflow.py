"""Test específico para simular la carga de Excel como en la aplicación."""

import sys
import os
import traceback

# Configurar path
src_path = os.path.join(os.path.dirname(__file__), 'src')
sys.path.insert(0, src_path)

def test_excel_loading():
    """Test completo de carga de Excel."""
    try:
        print("=== TESTING EXCEL LOADING COMO EN LA APP ===")
        
        # Importar dependencias
        from application.use_cases.pozos_use_cases import CargarDatosPozosUseCase
        from infrastructure.repositories.pozos_repository_impl import PozosRepository
        from shared.exceptions import ValidationError, ProcessingError
        
        # Crear instancias
        repositorio = PozosRepository()
        use_case = CargarDatosPozosUseCase(repositorio)
        
        # Cargar archivo Excel de ejemplo
        excel_file = "datos_pozos_ejemplo.xlsx"
        
        if not os.path.exists(excel_file):
            print(f"❌ Archivo {excel_file} no encontrado")
            return False
        
        print(f"✓ Archivo {excel_file} encontrado")
        
        # Simular carga como en Streamlit
        with open(excel_file, 'rb') as f:
            print("✓ Archivo abierto en modo binario")
            
            try:
                pozos = use_case.execute(f)
                print(f"✅ ÉXITO: {len(pozos)} pozos cargados")
                
                # Mostrar algunos detalles
                if pozos:
                    primer_pozo = pozos[0]
                    print(f"   Primer pozo: {primer_pozo.numero}")
                    print(f"   Coordenadas: ({primer_pozo.coordenada.este:.1f}, {primer_pozo.coordenada.norte:.1f})")
                    print(f"   Factor de carga: {primer_pozo.factor_carga:.2f} kg/m")
                    print(f"   Banco: {primer_pozo.nombre_banco}")
                
                return True
                
            except ValidationError as e:
                print(f"❌ Error de validación: {e}")
                return False
            except ProcessingError as e:
                print(f"❌ Error de procesamiento: {e}")
                return False
            except Exception as e:
                print(f"❌ Error inesperado: {e}")
                traceback.print_exc()
                return False
    
    except Exception as e:
        print(f"❌ Error en configuración: {e}")
        traceback.print_exc()
        return False

def test_metricas_calculation():
    """Test cálculo de métricas."""
    try:
        print("\n=== TESTING METRICS CALCULATION ===")
        
        from application.services.calculador_metricas import CalculadorMetricas
        from application.use_cases.pozos_use_cases import CargarDatosPozosUseCase
        from infrastructure.repositories.pozos_repository_impl import PozosRepository
        
        # Cargar pozos
        repositorio = PozosRepository()
        use_case = CargarDatosPozosUseCase(repositorio)
        
        with open("datos_pozos_ejemplo.xlsx", 'rb') as f:
            pozos = use_case.execute(f)
        
        # Calcular métricas
        calculador = CalculadorMetricas()
        metricas = calculador.calcular_todas_las_metricas(pozos)
        
        print(f"✅ Métricas calculadas:")
        print(f"   Nivel de riesgo general: {metricas.nivel_riesgo_general.value}")
        
        if metricas.estadisticos_factor_carga:
            stats = metricas.estadisticos_factor_carga
            print(f"   Factor de carga promedio: {stats.media:.2f} kg/m")
            print(f"   Coeficiente de variación: {stats.coeficiente_variacion:.3f}")
        
        if metricas.metricas_longitud:
            longitud = metricas.metricas_longitud
            print(f"   % Sub-perforados: {longitud.porcentaje_sub_perforados:.1f}%")
            print(f"   % Sobre-perforados: {longitud.porcentaje_sobre_perforados:.1f}%")
        
        return True
        
    except Exception as e:
        print(f"❌ Error calculando métricas: {e}")
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🧪 TESTING COMPLETE EXCEL WORKFLOW\n")
    
    success1 = test_excel_loading()
    success2 = test_metricas_calculation() if success1 else False
    
    print(f"\n📊 RESULTADOS:")
    print(f"   Carga de Excel: {'✅ ÉXITO' if success1 else '❌ FALLO'}")
    print(f"   Cálculo de métricas: {'✅ ÉXITO' if success2 else '❌ FALLO'}")
    
    if success1 and success2:
        print("\n🎉 TODOS LOS TESTS PASARON - La aplicación debería funcionar correctamente")
    else:
        print("\n⚠️  HAY PROBLEMAS - Revisar errores arriba")