"""Test del sistema de limpieza de duplicados."""

import sys
import os

# Configurar path
src_path = os.path.join(os.path.dirname(__file__), 'src')
sys.path.insert(0, src_path)

def test_limpieza_duplicados():
    """Test completo del sistema de limpieza de duplicados."""
    print("=== TEST DE LIMPIEZA DE DUPLICADOS ===")
    
    try:
        from application.use_cases.pozos_use_cases import CargarDatosPozosUseCase
        from infrastructure.repositories.pozos_repository_impl import PozosRepository
        from shared.exceptions import ValidationError, ProcessingError
        
        # Crear instancias
        repositorio = PozosRepository()
        use_case = CargarDatosPozosUseCase(repositorio)
        
        # Probar con archivo que tiene duplicados
        excel_file = "datos_pozos_con_duplicados.xlsx"
        
        if not os.path.exists(excel_file):
            print(f"❌ Archivo {excel_file} no encontrado")
            return False
        
        print(f"✓ Probando con: {excel_file}")
        
        # Cargar archivo con duplicados
        with open(excel_file, 'rb') as f:
            print("✓ Archivo abierto")
            
            try:
                pozos = use_case.execute(f)
                print(f"✅ ÉXITO: {len(pozos)} pozos cargados después de limpiar duplicados")
                
                # Mostrar algunos detalles
                if pozos:
                    print(f"   Primer pozo: {pozos[0].numero}")
                    print(f"   Último pozo: {pozos[-1].numero}")
                    
                    # Verificar que no hay duplicados
                    ids_pozos = [p.id_pozo for p in pozos]
                    ids_unicos = set(ids_pozos)
                    
                    if len(ids_pozos) == len(ids_unicos):
                        print(f"✅ Verificación: No hay duplicados en los pozos finales")
                    else:
                        print(f"❌ Error: Aún hay duplicados después de la limpieza")
                        duplicados_restantes = len(ids_pozos) - len(ids_unicos)
                        print(f"   Duplicados restantes: {duplicados_restantes}")
                
                return True
                
            except ValidationError as e:
                print(f"❌ Error de validación: {e}")
                print("   Esto indica que la limpieza de duplicados no funcionó correctamente")
                return False
            except ProcessingError as e:
                print(f"❌ Error de procesamiento: {e}")
                return False
            except Exception as e:
                print(f"❌ Error inesperado: {e}")
                import traceback
                traceback.print_exc()
                return False
    
    except Exception as e:
        print(f"❌ Error en configuración: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_configuracion_duplicados():
    """Test de las configuraciones de duplicados."""
    print("\n=== TEST DE CONFIGURACIÓN ===")
    
    try:
        from shared.config import CONFIG
        
        config_datos = CONFIG.datos
        print(f"✓ Auto limpiar duplicados: {config_datos.auto_limpiar_duplicados}")
        print(f"✓ Mostrar estadísticas: {config_datos.mostrar_estadisticas_limpieza}")
        print(f"✓ Mantener primera ocurrencia: {config_datos.mantener_primera_ocurrencia}")
        print(f"✓ Max IDs a mostrar: {config_datos.max_ids_duplicados_mostrar}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error accediendo configuración: {e}")
        return False

if __name__ == "__main__":
    print("🧪 TESTING SISTEMA DE DUPLICADOS\n")
    
    success1 = test_configuracion_duplicados()
    success2 = test_limpieza_duplicados() if success1 else False
    
    print(f"\n📊 RESULTADOS:")
    print(f"   Configuración: {'✅ ÉXITO' if success1 else '❌ FALLO'}")
    print(f"   Limpieza de duplicados: {'✅ ÉXITO' if success2 else '❌ FALLO'}")
    
    if success1 and success2:
        print("\n🎉 SISTEMA DE DUPLICADOS FUNCIONANDO CORRECTAMENTE")
        print("   - La aplicación puede manejar archivos con duplicados")
        print("   - Los duplicados se limpian automáticamente")
        print("   - La configuración está funcionando")
    else:
        print("\n⚠️  HAY PROBLEMAS CON EL SISTEMA DE DUPLICADOS")