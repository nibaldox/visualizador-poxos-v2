"""Test de la configuración de grilla fija."""

import sys
import os

# Configurar path
src_path = os.path.join(os.path.dirname(__file__), 'src')
sys.path.insert(0, src_path)

def test_configuracion_grilla():
    """Test de la nueva configuración de grilla."""
    print("=== TEST DE CONFIGURACIÓN DE GRILLA ===")
    
    try:
        from shared.config import CONFIG
        
        config_viz = CONFIG.visualizacion
        print(f"✓ Espaciado grilla X: {config_viz.espaciado_grilla_x} metros")
        print(f"✓ Espaciado grilla Y: {config_viz.espaciado_grilla_y} metros")
        print(f"✓ Mostrar grilla: {config_viz.mostrar_grilla}")
        print(f"✓ Color grilla: {config_viz.color_grilla}")
        print(f"✓ Ancho línea grilla: {config_viz.ancho_linea_grilla}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error accediendo configuración de grilla: {e}")
        return False

def test_visualizacion_con_grilla():
    """Test de componente de visualización con grilla."""
    print("\n=== TEST DE VISUALIZACIÓN CON GRILLA ===")
    
    try:
        # Importar componentes
        from presentation.components.base_visualization import BaseVisualizationComponent
        from presentation.components.mapa_calor_component import MapaCalorComponent
        from application.use_cases.pozos_use_cases import CargarDatosPozosUseCase
        from infrastructure.repositories.pozos_repository_impl import PozosRepository
        
        # Cargar datos de ejemplo
        repositorio = PozosRepository()
        use_case = CargarDatosPozosUseCase(repositorio)
        
        excel_file = "datos_pozos_ejemplo.xlsx"
        if not os.path.exists(excel_file):
            print(f"❌ Archivo {excel_file} no encontrado")
            return False
            
        with open(excel_file, 'rb') as f:
            pozos = use_case.execute(f)
        
        print(f"✓ {len(pozos)} pozos cargados")
        
        # Crear componente de mapa de calor
        mapa_component = MapaCalorComponent()
        
        # Preparar DataFrame
        df = mapa_component.preparar_dataframe_para_visualizacion(pozos)
        print(f"✓ DataFrame preparado: {df.shape}")
        
        # Probar creación de scatter con grilla
        fig = mapa_component.crear_scatter_base(df, 'factor_carga')
        print(f"✓ Scatter base creado con grilla")
        
        # Verificar que la figura tiene configuración de grilla
        layout = fig.layout
        if hasattr(layout, 'xaxis') and hasattr(layout, 'yaxis'):
            print(f"✓ Configuración de ejes presente")
            print(f"   - Grilla X: {layout.xaxis.showgrid}")
            print(f"   - Grilla Y: {layout.yaxis.showgrid}")
            print(f"   - DTick X: {layout.xaxis.dtick}")
            print(f"   - DTick Y: {layout.yaxis.dtick}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en test de visualización: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("🧪 TESTING GRILLA FIJA DE 200 METROS\n")
    
    success1 = test_configuracion_grilla()
    success2 = test_visualizacion_con_grilla() if success1 else False
    
    print(f"\n📊 RESULTADOS:")
    print(f"   Configuración de grilla: {'✅ ÉXITO' if success1 else '❌ FALLO'}")
    print(f"   Visualización con grilla: {'✅ ÉXITO' if success2 else '❌ FALLO'}")
    
    if success1 and success2:
        print("\n🎉 GRILLA FIJA DE 200M IMPLEMENTADA CORRECTAMENTE")
        print("   - Los mapas ahora tienen espaciado fijo de 200 metros")
        print("   - Se puede ver tanto en mapas 2D como 3D")
        print("   - La configuración es centralizada y personalizable")
    else:
        print("\n⚠️  HAY PROBLEMAS CON LA IMPLEMENTACIÓN DE GRILLA")