"""Componente para visualizaciones 3D."""

import streamlit as st
import pandas as pd
import plotly.express as px
from typing import List

try:
    from .base_visualization import BaseVisualizationComponent
    from ...domain.entities.pozo import Pozo
except ImportError:
    # Importaciones absolutas para cuando se ejecuta como script
    from presentation.components.base_visualization import BaseVisualizationComponent
    from domain.entities.pozo import Pozo


class Visualizacion3DComponent(BaseVisualizationComponent):
    """Componente para renderizar visualizaciones 3D."""
    
    def render(self, pozos: List[Pozo]) -> None:
        """Renderiza visualizaciones 3D de pozos."""
        st.subheader("Visualización 3D de Pozos")
        
        if not pozos:
            st.warning("No hay datos de pozos para mostrar")
            return
        
        df = self.preparar_dataframe_para_visualizacion(pozos)
        
        if df.empty:
            st.warning("No hay datos válidos para graficar")
            return
        
        # Verificar columnas requeridas para 3D
        if not all(col in df.columns for col in ["este", "norte", "cota"]):
            st.info("No se puede mostrar el gráfico 3D: faltan las columnas 'este', 'norte' y/o 'cota'.")
            return
        
        self._renderizar_scatter_3d(df)
    
    def _renderizar_scatter_3d(self, df) -> None:
        """Renderiza scatter plot 3D."""
        st.markdown("**Visualización 3D de Pozos:**")
        
        # Determinar columna de color
        color_col = self._seleccionar_columna_color(df)
        
        # Preparar datos para hover
        campos_hover, _, template = self.obtener_campos_hover(df)
        
        # Columnas disponibles para hover 3D
        columnas_3d = [col for col in ["este", "norte", "cota", "factor_carga", "kilos_cargados_real"] if col in df.columns]
        
        fig_3d = px.scatter_3d(
            df,
            x="este",
            y="norte",
            z="cota",
            color=color_col,
            color_continuous_scale=self._config.color_scale_factor_carga,
            custom_data=campos_hover,
            hover_data=columnas_3d,
            title="Pozos de Tronadura en 3D (Cota)",
            labels={
                "este": "Este (UTM)", 
                "norte": "Norte (UTM)", 
                "cota": "Cota (msnm)",
                "factor_carga": "Factor de carga (kg/m)",
                "kilos_cargados_real": "Kg explosivo"
            }
        )
        
        # Configurar markers y hover
        fig_3d.update_traces(
            marker=dict(size=self._config.tamano_punto_3d),
            hovertemplate=template
        )
        
        # Configurar layout 3D con grilla fija
        scene_config = self._configurar_scene_3d_con_grilla(df)
        fig_3d.update_layout(
            scene=scene_config,
            height=600
        )
        
        st.plotly_chart(fig_3d, use_container_width=True)
        
        # Información adicional
        self._mostrar_informacion_3d(df)
    
    def _seleccionar_columna_color(self, df) -> str:
        """Selecciona la mejor columna para colorear el gráfico 3D."""
        if 'factor_carga' in df.columns:
            return 'factor_carga'
        elif 'kilos_cargados_real' in df.columns:
            return 'kilos_cargados_real'
        elif 'longitud_real' in df.columns:
            return 'longitud_real'
        else:
            return 'cota'  # Fallback
    
    def _configurar_scene_3d_con_grilla(self, df: pd.DataFrame) -> dict:
        """
        Configura la escena 3D con grilla fija de 200 metros.
        
        Args:
            df: DataFrame con datos para calcular rangos
            
        Returns:
            Configuración de escena 3D
        """
        if df.empty:
            return dict(
                xaxis_title="Este (UTM)",
                yaxis_title="Norte (UTM)",
                zaxis_title="Cota (msnm)",
                camera=dict(eye=dict(x=1.2, y=1.2, z=1.2))
            )
        
        # Calcular rangos de datos
        min_x = df['este'].min()
        max_x = df['este'].max()
        min_y = df['norte'].min()
        max_y = df['norte'].max()
        min_z = df['cota'].min() if 'cota' in df.columns and not df['cota'].isnull().all() else 0
        max_z = df['cota'].max() if 'cota' in df.columns and not df['cota'].isnull().all() else 100
        
        # Configuración de grilla
        espaciado_x = self._config.espaciado_grilla_x
        espaciado_y = self._config.espaciado_grilla_y
        
        # Redondear rangos para grilla
        grid_min_x = (min_x // espaciado_x) * espaciado_x
        grid_max_x = ((max_x // espaciado_x) + 1) * espaciado_x
        grid_min_y = (min_y // espaciado_y) * espaciado_y
        grid_max_y = ((max_y // espaciado_y) + 1) * espaciado_y
        
        # Configuración de ejes con grilla fija
        axis_config = dict(
            showgrid=self._config.mostrar_grilla,
            gridwidth=self._config.ancho_linea_grilla * 2,  # Más gruesa en 3D
            gridcolor=self._config.color_grilla,
        )
        
        return dict(
            xaxis=dict(
                title="Este (UTM)",
                dtick=espaciado_x,
                range=[grid_min_x, grid_max_x],
                **axis_config
            ),
            yaxis=dict(
                title="Norte (UTM)",
                dtick=espaciado_y,
                range=[grid_min_y, grid_max_y],
                **axis_config
            ),
            zaxis=dict(
                title="Cota (msnm)",
                dtick=50,  # Grilla cada 50 metros en altura
                **axis_config
            ),
            camera=dict(
                eye=dict(x=1.2, y=1.2, z=1.2)
            ),
            aspectmode='manual',
            aspectratio=dict(x=1, y=1, z=0.5)  # Comprimir Z para mejor visualización
        )
    
    def _mostrar_informacion_3d(self, df) -> None:
        """Muestra información adicional sobre la visualización 3D."""
        with st.expander("Información sobre la visualización 3D"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**Rangos de coordenadas:**")
                st.write(f"Este: {df['este'].min():.2f} - {df['este'].max():.2f}")
                st.write(f"Norte: {df['norte'].min():.2f} - {df['norte'].max():.2f}")
                st.write(f"Cota: {df['cota'].min():.2f} - {df['cota'].max():.2f}")
            
            with col2:
                st.markdown("**Controles:**")
                st.write("• Arrastra para rotar la vista")
                st.write("• Usa la rueda del mouse para zoom")
                st.write("• Haz clic en puntos para más información")
                st.write("• Usa la barra de herramientas para más opciones")