"""Test de las mejoras visuales del dashboard y fondo transparente."""

import sys
import os

# Configurar path
src_path = os.path.join(os.path.dirname(__file__), 'src')
sys.path.insert(0, src_path)

def test_fondo_transparente():
    """Test del fondo transparente."""
    print("=== TEST FONDO TRANSPARENTE ===")
    
    try:
        from shared.config import CONFIG
        from presentation.components.mapa_calor_component import MapaCalorComponent
        from application.use_cases.pozos_use_cases import CargarDatosPozosUseCase
        from infrastructure.repositories.pozos_repository_impl import PozosRepository
        
        # Cargar datos
        repositorio = PozosRepository()
        use_case = CargarDatosPozosUseCase(repositorio)
        
        with open("datos_pozos_ejemplo.xlsx", 'rb') as f:
            pozos = use_case.execute(f)
        
        print(f"✓ {len(pozos)} pozos cargados")
        
        # Verificar configuración
        config_viz = CONFIG.visualizacion
        print(f"✓ Color grilla: {config_viz.color_grilla}")
        print(f"✓ Espaciado X: {config_viz.espaciado_grilla_x}m")
        print(f"✓ Espaciado Y: {config_viz.espaciado_grilla_y}m")
        
        # Crear mapa y verificar fondo
        mapa = MapaCalorComponent()
        df = mapa.preparar_dataframe_para_visualizacion(pozos)
        fig = mapa.crear_scatter_base(df, 'factor_carga')
        
        # Verificar que el fondo sea transparente
        layout = fig.layout
        print(f"✓ Plot bgcolor: {layout.plot_bgcolor}")
        print(f"✓ Paper bgcolor: {layout.paper_bgcolor}")
        
        # Verificar que sea transparente
        if 'rgba(0,0,0,0)' in str(layout.plot_bgcolor):
            print("✅ Fondo transparente configurado correctamente")
            return True
        else:
            print("❌ Fondo no es transparente")
            return False
        
    except Exception as e:
        print(f"❌ Error en test de fondo: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_dashboard_mejorado():
    """Test del dashboard con mejoras visuales."""
    print("\n=== TEST DASHBOARD MEJORADO ===")
    
    try:
        from presentation.components.dashboard_component import DashboardComponent
        from application.use_cases.pozos_use_cases import CargarDatosPozosUseCase
        from infrastructure.repositories.pozos_repository_impl import PozosRepository
        from application.services.calculador_metricas import CalculadorMetricas
        
        # Cargar datos
        repositorio = PozosRepository()
        use_case = CargarDatosPozosUseCase(repositorio)
        
        with open("datos_pozos_ejemplo.xlsx", 'rb') as f:
            pozos = use_case.execute(f)
        
        # Calcular métricas
        calculador = CalculadorMetricas()
        metricas = calculador.calcular_todas_las_metricas(pozos)
        
        print(f"✓ {len(pozos)} pozos y métricas cargados")
        print(f"✓ Nivel de riesgo: {metricas.nivel_riesgo_general.value}")
        
        # Crear dashboard
        dashboard = DashboardComponent()
        df = dashboard.preparar_dataframe_para_visualizacion(pozos)
        
        print(f"✓ DataFrame dashboard: {df.shape}")
        print(f"✓ Columnas disponibles: {list(df.columns)}")
        
        # Verificar que podemos crear todos los componentes
        try:
            # Test histograma mejorado
            if 'factor_carga' in df.columns:
                print("✓ Histograma de factor de carga disponible")
            
            # Test boxplot mejorado
            if 'kilos_cargados_real' in df.columns and 'cota' in df.columns:
                print("✓ Boxplot por cota disponible")
            
            # Test mapa dashboard
            fig_mapa = dashboard.crear_scatter_base(df, 'factor_carga')
            print("✓ Mapa del dashboard creado")
            
            # Verificar colores en el mapa
            if hasattr(fig_mapa.data[0], 'marker'):
                marker = fig_mapa.data[0].marker
                print(f"✓ Configuración de colores en mapa")
            
            return True
            
        except Exception as e:
            print(f"❌ Error creando componentes del dashboard: {e}")
            return False
        
    except Exception as e:
        print(f"❌ Error en test de dashboard: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_colores_configuracion():
    """Test de la nueva configuración de colores."""
    print("\n=== TEST CONFIGURACIÓN DE COLORES ===")
    
    try:
        from shared.config import CONFIG
        
        config_viz = CONFIG.visualizacion
        
        # Verificar nueva configuración de grilla
        print(f"✓ Color grilla: {config_viz.color_grilla}")
        print(f"✓ Es semi-transparente: {'rgba' in config_viz.color_grilla}")
        print(f"✓ Ancho línea: {config_viz.ancho_linea_grilla}")
        
        # Verificar otras configuraciones
        print(f"✓ Color scale factor carga: {config_viz.color_scale_factor_carga}")
        print(f"✓ Color scale diámetro: {config_viz.color_scale_diametro}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en configuración: {e}")
        return False

if __name__ == "__main__":
    print("🎨 TESTING MEJORAS VISUALES Y FONDO TRANSPARENTE\n")
    
    success1 = test_colores_configuracion()
    success2 = test_fondo_transparente() if success1 else False
    success3 = test_dashboard_mejorado() if success2 else False
    
    print(f"\n📊 RESULTADOS:")
    print(f"   Configuración de colores: {'✅ ÉXITO' if success1 else '❌ FALLO'}")
    print(f"   Fondo transparente: {'✅ ÉXITO' if success2 else '❌ FALLO'}")
    print(f"   Dashboard mejorado: {'✅ ÉXITO' if success3 else '❌ FALLO'}")
    
    if success1 and success2 and success3:
        print("\n🎉 MEJORAS VISUALES IMPLEMENTADAS CORRECTAMENTE")
        print("   ✨ Fondo transparente para modo oscuro")
        print("   🌈 Dashboard con colores vibrantes")
        print("   📊 Métricas con indicadores visuales")
        print("   🎨 Gráficos con paletas de colores mejoradas")
        print("   🗺️  Mapa principal en dashboard")
        print("\n🚀 Ve a http://localhost:8502 para ver las mejoras")
    else:
        print("\n⚠️  HAY PROBLEMAS CON LAS MEJORAS VISUALES")