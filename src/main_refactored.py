"""
Aplicación principal refactorizada con Clean Architecture.

Este módulo actúa como orquestador principal, delegando la lógica de negocio
a los servicios correspondientes y manteniendo solo la responsabilidad de 
coordinar la interfaz de usuario.
"""

import streamlit as st
import pandas as pd
from typing import List, Optional, Any

# Configuración de Streamlit
try:
    from shared.config import CONFIG
    
    # Casos de uso
    from application.use_cases.pozos_use_cases import (
        CargarDatosPozosUseCase,
        FiltrarPozosUseCase, 
        CalcularMetricasGeotecnicasUseCase
    )
    
    # Servicios de aplicación
    from application.services.calculador_metricas import CalculadorMetricas
    
    # Repositorios
    from infrastructure.repositories.pozos_repository_impl import PozosRepository
    
    # Entidades
    from domain.entities.pozo import Pozo
    from domain.entities.metricas_geotecnicas import MetricasGeotecnicas
    
    # Componentes de presentación
    from presentation.components.dashboard_component import DashboardComponent
    from presentation.components.mapa_calor_component import MapaCalorComponent
    from presentation.components.visualizacion_3d_component import Visualizacion3DComponent
    from presentation.components.analisis_geotecnico_component import AnalisisGeotecnicoComponent
    
    # Excepciones
    from shared.exceptions import ValidationError, ProcessingError, VisualizadorPozosError
except ImportError as e:
    st.error(f"Error importando módulos: {e}")
    st.error("Asegúrate de que todos los módulos estén en el PYTHONPATH")
    st.stop()


class VisualizadorPozosApp:
    """Aplicación principal del visualizador de pozos."""
    
    def __init__(self):
        """Inicializa la aplicación con sus dependencias."""
        self._configurar_streamlit()
        self._inicializar_dependencias()
        self._inicializar_componentes()
    
    def _configurar_streamlit(self) -> None:
        """Configura la página de Streamlit."""
        st.set_page_config(
            page_title=CONFIG.streamlit.titulo_pagina,
            layout=CONFIG.streamlit.layout
        )
        st.title(CONFIG.streamlit.titulo_app)
    
    def _inicializar_dependencias(self) -> None:
        """Inicializa las dependencias siguiendo el patrón de inyección."""
        # Repositorios
        self._pozos_repository = PozosRepository()
        
        # Servicios
        self._calculador_metricas = CalculadorMetricas()
        
        # Casos de uso
        self._cargar_datos_use_case = CargarDatosPozosUseCase(self._pozos_repository)
        self._filtrar_pozos_use_case = FiltrarPozosUseCase(self._pozos_repository)
        self._calcular_metricas_use_case = CalcularMetricasGeotecnicasUseCase(self._calculador_metricas)
    
    def _inicializar_componentes(self) -> None:
        """Inicializa los componentes de presentación."""
        self._dashboard_component = DashboardComponent()
        self._mapa_calor_component = MapaCalorComponent()
        self._visualizacion_3d_component = Visualizacion3DComponent()
        self._analisis_geotecnico_component = AnalisisGeotecnicoComponent()
    
    def ejecutar(self) -> None:
        """Ejecuta la aplicación principal."""
        try:
            # Sidebar para carga de datos
            pozos = self._renderizar_sidebar_carga_datos()
            
            if not pozos:
                st.warning("Por favor sube un archivo Excel válido para comenzar.")
                return
            
            # Aplicar filtros
            pozos_filtrados = self._aplicar_filtros(pozos)
            
            if not pozos_filtrados:
                st.warning("No hay pozos que cumplan los criterios de filtrado.")
                return
            
            # Calcular métricas
            metricas = self._calcular_metricas(pozos_filtrados)
            
            # Mostrar datos básicos
            self._mostrar_datos_basicos(pozos_filtrados)
            
            # Renderizar pestañas principales
            self._renderizar_pestanas_principales(pozos_filtrados, metricas)
            
        except VisualizadorPozosError as e:
            st.error(f"Error en la aplicación: {str(e)}")
        except Exception as e:
            st.error(f"Error inesperado: {str(e)}")
            st.error("Por favor, revisa los logs para más detalles.")
    
    def _renderizar_sidebar_carga_datos(self) -> Optional[List[Pozo]]:
        """Renderiza la sidebar para carga de datos."""
        with st.sidebar:
            st.header("Cargar datos")
            archivo = st.file_uploader("Subir archivo Excel", type=["xlsx"])
            
            if archivo is not None:
                try:
                    with st.spinner("Cargando y procesando datos..."):
                        # Capturar output de la limpieza de duplicados
                        import io
                        import sys
                        
                        # Capturar prints
                        old_stdout = sys.stdout
                        sys.stdout = captured_output = io.StringIO()
                        
                        try:
                            pozos = self._cargar_datos_use_case.execute(archivo)
                        finally:
                            sys.stdout = old_stdout
                        
                        # Obtener el output capturado
                        output_text = captured_output.getvalue()
                    
                    # Mostrar resultados
                    st.success(f"✅ {len(pozos)} pozos cargados exitosamente")
                    
                    # Mostrar información de limpieza de duplicados si existe
                    if output_text.strip():
                        with st.expander("📊 Detalles del procesamiento", expanded=False):
                            st.text(output_text)
                    
                    return pozos
                    
                except ValidationError as e:
                    st.error(f"Error de validación: {str(e)}")
                    # Mostrar información detallada sobre duplicados si es ese el error
                    error_msg = str(e)
                    if "ID de pozo duplicado" in error_msg:
                        st.warning("💡 **Sugerencia**: El archivo contiene pozos con IDs duplicados. "
                                 "La aplicación ahora limpia automáticamente los duplicados, "
                                 "pero parece que el proceso no funcionó correctamente. "
                                 "Por favor, revisa el archivo Excel.")
                except ProcessingError as e:
                    st.error(f"Error de procesamiento: {str(e)}")
                except Exception as e:
                    st.error(f"Error inesperado al cargar datos: {str(e)}")
            
            return None
    
    def _aplicar_filtros(self, pozos: List[Pozo]) -> List[Pozo]:
        """Aplica filtros dinámicos a los pozos."""
        with st.sidebar:
            st.subheader("Filtros")
            
            # Construir filtros dinámicamente
            filtros = {}
            
            # Filtro de fecha
            pozos_con_fecha = [p for p in pozos if p.fecha_tronadura is not None]
            if pozos_con_fecha:
                fechas = [p.fecha_tronadura.date() for p in pozos_con_fecha]
                min_fecha = min(fechas)
                max_fecha = max(fechas)
                
                if min_fecha != max_fecha:
                    rango_fecha = st.date_input(
                        "Filtrar por fecha de tronadura",
                        value=(min_fecha, max_fecha),
                        min_value=min_fecha,
                        max_value=max_fecha
                    )
                    
                    if isinstance(rango_fecha, tuple) and len(rango_fecha) == 2:
                        filtros['fecha_inicio'] = rango_fecha[0]
                        filtros['fecha_fin'] = rango_fecha[1]
            
            # Filtros por atributos categóricos
            self._agregar_filtros_categoricos(pozos, filtros)
            
            # Aplicar filtros
            if filtros:
                return self._filtrar_pozos_use_case.execute(pozos, filtros)
            
            return pozos
    
    def _agregar_filtros_categoricos(self, pozos: List[Pozo], filtros: dict) -> None:
        """Agrega filtros para atributos categóricos."""
        # Filtro por banco
        bancos = list(set(p.nombre_banco for p in pozos if p.nombre_banco))
        if len(bancos) > 1:
            bancos_seleccionados = st.multiselect("Banco", sorted(bancos))
            if bancos_seleccionados:
                filtros['nombre_banco'] = bancos_seleccionados
        
        # Filtro por malla/polígono
        mallas = list(set(p.malla_polygon for p in pozos if p.malla_polygon))
        if len(mallas) > 1:
            mallas_seleccionadas = st.multiselect("Malla/Polígono", sorted(mallas))
            if mallas_seleccionadas:
                filtros['holes_polygon'] = mallas_seleccionadas
        
        # Filtro por camión
        camiones = list(set(p.camion for p in pozos if p.camion))
        if len(camiones) > 1:
            camiones_seleccionados = st.multiselect("Camión", sorted(camiones))
            if camiones_seleccionados:
                filtros['camion'] = camiones_seleccionados
    
    def _calcular_metricas(self, pozos: List[Pozo]) -> Optional[MetricasGeotecnicas]:
        """Calcula métricas geotécnicas."""
        try:
            return self._calcular_metricas_use_case.execute(pozos)
        except Exception as e:
            st.warning(f"No se pudieron calcular todas las métricas: {str(e)}")
            return None
    
    def _mostrar_datos_basicos(self, pozos: List[Pozo]) -> None:
        """Muestra información básica de los datos."""
        st.subheader("Datos de Pozos")
        
        # Convertir algunos pozos a DataFrame para vista previa
        pozos_muestra = pozos[:100]  # Limitar para rendimiento
        data_muestra = []
        
        for pozo in pozos_muestra:
            data_muestra.append({
                'Número': pozo.numero,
                'Este': round(pozo.coordenada.este, 2),
                'Norte': round(pozo.coordenada.norte, 2),
                'Cota': round(pozo.coordenada.cota, 2) if pozo.coordenada.cota else None,
                'Longitud (m)': round(pozo.datos_perforacion.longitud_real, 2),
                'Diámetro (mm)': round(pozo.datos_perforacion.diametro, 1),
                'Kg Explosivo': round(pozo.datos_carga.kilos_cargados, 2),
                'Factor Carga': round(pozo.factor_carga, 2),
                'Banco': pozo.nombre_banco,
                'Fecha': pozo.fecha_tronadura.strftime("%d/%m/%Y") if pozo.fecha_tronadura else None
            })
        
        df_muestra = pd.DataFrame(data_muestra)
        st.dataframe(df_muestra, use_container_width=True)
        
        if len(pozos) > 100:
            st.info(f"Mostrando primeros 100 pozos de {len(pozos)} total.")
    
    def _renderizar_pestanas_principales(self, pozos: List[Pozo], metricas: Optional[MetricasGeotecnicas]) -> None:
        """Renderiza las pestañas principales de la aplicación."""
        tab_dashboard, tab_mapa, tab_3d, tab_geotecnia = st.tabs([
            "Dashboard", "Mapa de calor", "3D", "Análisis Geotécnico"
        ])
        
        with tab_dashboard:
            self._dashboard_component.render(pozos, metricas)
        
        with tab_mapa:
            self._mapa_calor_component.render(pozos)
        
        with tab_3d:
            self._visualizacion_3d_component.render(pozos)
        
        with tab_geotecnia:
            self._analisis_geotecnico_component.render(pozos, metricas)


def main():
    """Función principal de entrada."""
    app = VisualizadorPozosApp()
    app.ejecutar()


if __name__ == "__main__":
    main()