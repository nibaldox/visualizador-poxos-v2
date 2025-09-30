"""Componente para análisis geotécnico."""

import streamlit as st
import plotly.express as px
import pandas as pd
from typing import List, Optional

try:
    from .base_visualization import BaseVisualizationComponent
    from ...domain.entities.pozo import Pozo
    from ...domain.entities.metricas_geotecnicas import MetricasGeotecnicas, NivelRiesgo
except ImportError:
    # Importaciones absolutas para cuando se ejecuta como script
    from presentation.components.base_visualization import BaseVisualizationComponent
    from domain.entities.pozo import Pozo
    from domain.entities.metricas_geotecnicas import MetricasGeotecnicas, NivelRiesgo


class AnalisisGeotecnicoComponent(BaseVisualizationComponent):
    """Componente para renderizar análisis geotécnico."""
    
    def render(self, pozos: List[Pozo], metricas: Optional[MetricasGeotecnicas] = None) -> None:
        """Renderiza análisis geotécnico completo."""
        st.header("Análisis Geotécnico para Estabilidad de Taludes")
        
        if not pozos:
            st.warning("No hay datos de pozos para análisis")
            return
        
        if metricas:
            self._renderizar_resumen_riesgo(metricas)
        
        # Análisis específicos
        self._renderizar_analisis_factor_carga(pozos, metricas)
        self._renderizar_analisis_longitud(pozos, metricas)
        self._renderizar_analisis_diametro(pozos, metricas)
        self._renderizar_analisis_zonas_criticas(pozos, metricas)
    
    def _renderizar_resumen_riesgo(self, metricas: MetricasGeotecnicas) -> None:
        """Renderiza resumen de nivel de riesgo general."""
        nivel_riesgo = metricas.nivel_riesgo_general
        
        # Color según nivel de riesgo
        color_map = {
            NivelRiesgo.BAJO: "🟢",
            NivelRiesgo.MEDIO: "🟡", 
            NivelRiesgo.ALTO: "🟠",
            NivelRiesgo.CRITICO: "🔴"
        }
        
        st.markdown(f"### {color_map[nivel_riesgo]} Nivel de Riesgo General: {nivel_riesgo.value}")
        
        # Mostrar resumen detallado
        resumen = metricas.generar_resumen()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if resumen['factor_carga']['nivel']:
                st.metric(
                    "Factor de Carga",
                    resumen['factor_carga']['nivel'],
                    f"CV: {resumen['factor_carga']['cv']:.3f}" if resumen['factor_carga']['cv'] else "N/A"
                )
        
        with col2:
            if resumen['perforacion']['nivel']:
                st.metric(
                    "Perforación",
                    resumen['perforacion']['nivel'],
                    f"{resumen['perforacion']['pct_fuera_tolerancia']:.1f}% fuera tolerancia"
                )
        
        with col3:
            if resumen['diametro']['nivel']:
                st.metric(
                    "Diámetro",
                    resumen['diametro']['nivel'],
                    f"{resumen['diametro']['pct_fuera_tolerancia']:.1f}% fuera tolerancia"
                )
    
    def _renderizar_analisis_factor_carga(self, pozos: List[Pozo], metricas: Optional[MetricasGeotecnicas]) -> None:
        """Renderiza análisis de uniformidad del factor de carga."""
        st.subheader("Uniformidad del factor de carga (kg/m)")
        
        # Preparar datos
        df = self.preparar_dataframe_para_visualizacion(pozos)
        df_factor = df[df['factor_carga'].notna() & (df['factor_carga'] > 0)].copy()
        
        if df_factor.empty:
            st.info("No hay datos válidos de factor de carga para analizar.")
            return
        
        # Estadísticos
        if metricas and metricas.estadisticos_factor_carga:
            stats = metricas.estadisticos_factor_carga
            st.markdown("**Estadísticos del factor de carga:**")
            
            cols = st.columns(4)
            with cols[0]:
                st.metric("Media", f"{stats.media:.2f} kg/m")
            with cols[1]:
                st.metric("Desv. Est.", f"{stats.desviacion_estandar:.2f}")
            with cols[2]:
                st.metric("Mínimo", f"{stats.minimo:.2f} kg/m")
            with cols[3]:
                st.metric("Máximo", f"{stats.maximo:.2f} kg/m")
            
            st.markdown(f"**Coeficiente de Variación:** {stats.coeficiente_variacion:.3f}")
            st.markdown("- Un bajo coeficiente de variación (< 0.1) indica buena uniformidad de carga.")
        
        # Mapa de calor espacial
        st.markdown("**Distribución espacial del factor de carga (kg/m):**")
        
        if df_factor['factor_carga'].nunique() > 1:
            fig_factor = self.crear_scatter_base(df_factor, 'factor_carga')
            fig_factor.update_traces(marker=dict(size=8))
            fig_factor.update_layout(
                title="Mapa de calor espacial del factor de carga (kg/m)",
                xaxis_title="Este (X)",
                yaxis_title="Norte (Y)"
            )
            st.plotly_chart(fig_factor, use_container_width=True)
            st.markdown("- Este gráfico muestra la variación espacial del factor de carga, permitiendo detectar zonas con sobrecarga o subcarga.")
        else:
            st.info("Todos los pozos tienen el mismo factor de carga. El color será uniforme.")
    
    def _renderizar_analisis_longitud(self, pozos: List[Pozo], metricas: Optional[MetricasGeotecnicas]) -> None:
        """Renderiza análisis de control de longitud."""
        st.subheader("Control de longitud real vs teórica de pozos")
        
        # Filtrar pozos con longitud teórica
        pozos_con_teorica = [p for p in pozos if p.datos_perforacion.longitud_teorica is not None]
        
        if not pozos_con_teorica:
            st.info("No hay datos de longitud teórica para análisis.")
            return
        
        # Mostrar métricas
        if metricas and metricas.metricas_longitud:
            metrics = metricas.metricas_longitud
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("% Sub-perforados", f"{metrics.porcentaje_sub_perforados:.1f}%")
            with col2:
                st.metric("% Sobre-perforados", f"{metrics.porcentaje_sobre_perforados:.1f}%")
            with col3:
                st.metric("% Dentro tolerancia", f"{metrics.porcentaje_dentro_tolerancia:.1f}%")
        
        # Crear DataFrame para visualización
        data_longitud = []
        for pozo in pozos_con_teorica:
            desviacion = pozo.datos_perforacion.desviacion_longitud_porcentaje or 0
            clasificacion = "Dentro de tolerancia"
            if desviacion < -5:
                clasificacion = "Sub-perforado (<-5%)"
            elif desviacion > 5:
                clasificacion = "Sobre-perforado (>+5%)"
            
            data_longitud.append({
                'numero': pozo.numero,
                'este': pozo.coordenada.este,
                'norte': pozo.coordenada.norte,
                'longitud_real': pozo.datos_perforacion.longitud_real,
                'longitud_teorica': pozo.datos_perforacion.longitud_teorica,
                'desviacion_%': desviacion,
                'clasificacion': clasificacion
            })
        
        df_long = pd.DataFrame(data_longitud)
        
        # Visualización espacial
        fig_long = px.scatter(
            df_long,
            x="este",
            y="norte",
            color="clasificacion",
            custom_data=["numero", "longitud_real", "longitud_teorica", "desviacion_%", "clasificacion"],
            title="Distribución espacial de pozos según desviación de longitud",
            labels={"este": "Este (X)", "norte": "Norte (Y)", "clasificacion": "Clasificación"}
        )
        
        hover_template = (
            "Pozo: <b>%{customdata[0]}</b><br>"
            "Long. real: <b>%{customdata[1]} m</b><br>"
            "Long. teórica: <b>%{customdata[2]} m</b><br>"
            "Desviación: <b>%{customdata[3]:.2f}%</b><br>"
            "Estado: <b>%{customdata[4]}</b><extra></extra>"
        )
        
        fig_long.update_traces(hovertemplate=hover_template)
        st.plotly_chart(fig_long, use_container_width=True)
    
    def _renderizar_analisis_diametro(self, pozos: List[Pozo], metricas: Optional[MetricasGeotecnicas]) -> None:
        """Renderiza análisis de variabilidad de diámetro."""
        st.subheader("Variabilidad de diámetro de pozos")
        
        df = self.preparar_dataframe_para_visualizacion(pozos)
        df_diam = df[df['diametro'] > 0].copy()
        
        if df_diam.empty:
            st.info("No hay datos válidos de diámetro para analizar.")
            return
        
        # Mostrar métricas
        if metricas and metricas.metricas_diametro:
            metrics = metricas.metricas_diametro
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Diámetro Nominal", f"{metrics.diametro_nominal:.1f} mm")
                st.metric("Desviación Estándar", f"{metrics.desviacion_estandar:.2f} mm")
            with col2:
                st.metric("% Fuera de Tolerancia", f"{metrics.porcentaje_fuera_tolerancia:.1f}%")
                st.metric("Tolerancia", f"±{metrics.tolerancia_mm} mm")
        
        # Mapa de variabilidad
        fig_diam = self.crear_scatter_base(df_diam, 'diametro')
        fig_diam.update_layout(
            title="Mapa de variabilidad de diámetro de pozos",
            coloraxis_colorscale=self._config.color_scale_diametro
        )
        st.plotly_chart(fig_diam, use_container_width=True)
    
    def _renderizar_analisis_zonas_criticas(self, pozos: List[Pozo], metricas: Optional[MetricasGeotecnicas]) -> None:
        """Renderiza análisis de zonas críticas."""
        st.subheader("Carga total y específica en zonas críticas")
        
        if not metricas or not metricas.metricas_zonas_criticas:
            st.info("No se encontraron datos de zonas críticas para análisis.")
            return
        
        # Tabla resumen por zona
        zona_data = []
        for zona_metrica in metricas.metricas_zonas_criticas:
            zona_data.append({
                'Zona': zona_metrica.zona,
                'Total Kg': zona_metrica.total_kg_explosivo,
                'Total Long (m)': zona_metrica.total_longitud,
                'N° Pozos': zona_metrica.numero_pozos,
                'Kg/m': zona_metrica.kg_por_metro,
                'Densidad pozos': zona_metrica.densidad_pozos
            })
        
        df_zonas = pd.DataFrame(zona_data)
        st.markdown("**Resumen por zona crítica:**")
        st.dataframe(df_zonas.round(2))
        
        # Visualización por zonas
        df = self.preparar_dataframe_para_visualizacion(pozos)
        if 'malla_polygon' in df.columns:
            fig_zona = px.scatter(
                df,
                x="este",
                y="norte", 
                color="malla_polygon",
                size="kilos_cargados_real",
                title="Distribución de carga de explosivo por zona",
                labels={
                    "este": "Este (X)", 
                    "norte": "Norte (Y)",
                    "malla_polygon": "Zona",
                    "kilos_cargados_real": "Kg Explosivo"
                }
            )
            st.plotly_chart(fig_zona, use_container_width=True)