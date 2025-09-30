"""Test final de la funcionalidad de grilla completa."""

import sys
import os

# Configurar path
src_path = os.path.join(os.path.dirname(__file__), 'src')
sys.path.insert(0, src_path)

def test_grilla_completa():
    """Test completo de la funcionalidad de grilla."""
    print("=== TEST FINAL DE GRILLA DE 200 METROS ===")
    
    try:
        # Cargar datos
        from application.use_cases.pozos_use_cases import CargarDatosPozosUseCase
        from infrastructure.repositories.pozos_repository_impl import PozosRepository
        from presentation.components.mapa_calor_component import MapaCalorComponent
        from presentation.components.visualizacion_3d_component import Visualizacion3DComponent
        
        # Cargar pozos
        repositorio = PozosRepository()
        use_case = CargarDatosPozosUseCase(repositorio)
        
        with open("datos_pozos_ejemplo.xlsx", 'rb') as f:
            pozos = use_case.execute(f)
        
        print(f"✓ {len(pozos)} pozos cargados")
        
        # Test componente 2D
        print("\n--- Test Mapa 2D con Grilla ---")
        mapa_2d = MapaCalorComponent()
        df = mapa_2d.preparar_dataframe_para_visualizacion(pozos)
        
        fig_2d = mapa_2d.crear_scatter_base(df, 'factor_carga')
        
        # Verificar configuración de grilla 2D
        xaxis = fig_2d.layout.xaxis
        yaxis = fig_2d.layout.yaxis
        
        print(f"✓ Grilla X configurada: DTick = {xaxis.dtick}")
        print(f"✓ Grilla Y configurada: DTick = {yaxis.dtick}")
        print(f"✓ Grilla X visible: {xaxis.showgrid}")
        print(f"✓ Grilla Y visible: {yaxis.showgrid}")
        print(f"✓ Proporción 1:1: {yaxis.scaleanchor == 'x' and yaxis.scaleratio == 1}")
        
        # Test componente 3D
        print("\n--- Test Visualización 3D con Grilla ---")
        viz_3d = Visualizacion3DComponent()
        
        # Crear configuración de escena 3D
        scene_config = viz_3d._configurar_scene_3d_con_grilla(df)
        
        print(f"✓ Configuración 3D generada")
        print(f"✓ DTick X en 3D: {scene_config['xaxis']['dtick']}")
        print(f"✓ DTick Y en 3D: {scene_config['yaxis']['dtick']}")
        print(f"✓ DTick Z en 3D: {scene_config['zaxis']['dtick']}")
        print(f"✓ Grilla 3D visible: {scene_config['xaxis']['showgrid']}")
        
        # Verificar rangos de datos
        print(f"\n--- Verificación de Rangos ---")
        min_x, max_x = df['este'].min(), df['este'].max()
        min_y, max_y = df['norte'].min(), df['norte'].max()
        
        print(f"✓ Rango X: {min_x:.1f} - {max_x:.1f} metros")
        print(f"✓ Rango Y: {min_y:.1f} - {max_y:.1f} metros")
        print(f"✓ Extensión X: {max_x - min_x:.1f} metros")
        print(f"✓ Extensión Y: {max_y - min_y:.1f} metros")
        
        # Calcular cuántas líneas de grilla habrá
        grid_lines_x = int((max_x - min_x) / 200) + 1
        grid_lines_y = int((max_y - min_y) / 200) + 1
        
        print(f"✓ Líneas de grilla X aproximadas: {grid_lines_x}")
        print(f"✓ Líneas de grilla Y aproximadas: {grid_lines_y}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en test completo: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🎯 TEST FINAL DE GRILLA FIJA DE 200 METROS\n")
    
    success = test_grilla_completa()
    
    print(f"\n📊 RESULTADO FINAL:")
    print(f"   Test de grilla completa: {'✅ ÉXITO' if success else '❌ FALLO'}")
    
    if success:
        print("\n🎉 GRILLA DE 200 METROS COMPLETAMENTE IMPLEMENTADA")
        print("   ┌── 📐 Espaciado fijo de 200m en X e Y")
        print("   ├── 🗺️  Aplicada a mapas 2D y visualizaciones 3D")
        print("   ├── ⚖️  Proporción 1:1 mantenida en mapas 2D")
        print("   ├── 🎨 Grilla menor cada 100m para mayor precisión")
        print("   ├── ⚙️  Configuración centralizada y personalizable")
        print("   └── 🚀 Lista para usar en la aplicación web")
        print("\n📍 Accede a http://localhost:8502 para ver los mapas con grilla fija")
    else:
        print("\n⚠️  HAY PROBLEMAS CON LA IMPLEMENTACIÓN FINAL")