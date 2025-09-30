"""Test simple para verificar que los componentes se cargan correctamente."""

import sys
import os

# Configurar path
src_path = os.path.join(os.path.dirname(__file__), 'src')
sys.path.insert(0, src_path)

def test_importaciones():
    """Test de importaciones de componentes."""
    print("=== TEST DE IMPORTACIONES ===")
    
    try:
        print("1. Importando configuración...")
        from shared.config import CONFIG
        print("   ✓ Configuración cargada")
        
        print("2. Importando componente base...")
        from presentation.components.base_visualization import BaseVisualizationComponent
        print("   ✓ Componente base cargado")
        
        print("3. Importando componente de mapa de calor...")
        from presentation.components.mapa_calor_component import MapaCalorComponent
        print("   ✓ Componente de mapa de calor cargado")
        
        print("4. Importando componente de visualización 3D...")
        from presentation.components.visualizacion_3d_component import Visualizacion3DComponent
        print("   ✓ Componente de visualización 3D cargado")
        
        print("5. Verificando configuración de grilla...")
        config_viz = CONFIG.visualizacion
        print(f"   ✓ Espaciado X: {config_viz.espaciado_grilla_x}m")
        print(f"   ✓ Espaciado Y: {config_viz.espaciado_grilla_y}m")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en importaciones: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🧪 TESTING IMPORTACIONES DESPUÉS DE CAMBIOS DE GRILLA\n")
    
    success = test_importaciones()
    
    print(f"\n📊 RESULTADO:")
    print(f"   Importaciones: {'✅ ÉXITO' if success else '❌ FALLO'}")
    
    if success:
        print("\n🎉 TODOS LOS COMPONENTES SE CARGAN CORRECTAMENTE")
    else:
        print("\n⚠️  HAY PROBLEMAS CON LAS IMPORTACIONES")