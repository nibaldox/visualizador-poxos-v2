"""Componente para mapas de calor y visualizaciones geográficas."""

import streamlit as st
import plotly.express as px
import pandas as pd
from typing import List

try:
    from .base_visualization import BaseVisualizationComponent
    from ...domain.entities.pozo import Pozo
except ImportError:
    # Importaciones absolutas para cuando se ejecuta como script
    from presentation.components.base_visualization import BaseVisualizationComponent
    from domain.entities.pozo import Pozo


class MapaCalorComponent(BaseVisualizationComponent):
    """Componente para renderizar mapas de calor."""
    
    def render(self, pozos: List[Pozo]) -> None:
        """Renderiza mapas de calor y visualizaciones geográficas."""
        st.subheader("Mapa de calor y visualización geográfica")
        
        if not pozos:
            st.warning("No hay datos de pozos para mostrar")
            return
        
        df = self.preparar_dataframe_para_visualizacion(pozos)
        
        if df.empty:
            st.warning("No hay datos válidos para graficar")
            return
        
        # Mapa principal de calor
        self._renderizar_mapa_principal(df)
        
        # Mapa por variable categórica
        self._renderizar_mapa_categorico(df)
    
    def _renderizar_mapa_principal(self, df) -> None:
        """Renderiza el mapa de calor principal."""
        st.markdown("**Mapa de calor de pozos según kilos de explosivo:**")
        
        # Determinar columna de color
        color_col = None
        if 'kilos_cargados_real' in df.columns:
            color_col = 'kilos_cargados_real'
        elif 'factor_carga' in df.columns:
            color_col = 'factor_carga'
        
        if color_col:
            fig = self.crear_scatter_base(df, color_col)
            fig.update_layout(
                title="Mapa de calor de pozos según kilos de explosivo",
                xaxis_title="Este (X)",
                yaxis_title="Norte (Y)"
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            # Mapa simple sin color
            fig = self.crear_scatter_base(df)
            fig.update_layout(
                title="Ubicación de pozos",
                xaxis_title="Este (X)",
                yaxis_title="Norte (Y)"
            )
            st.plotly_chart(fig, use_container_width=True)
    
    def _renderizar_mapa_categorico(self, df) -> None:
        """Renderiza mapa coloreado por variable categórica."""
        st.markdown("**Mapa de pozos por variable categórica:**")
        
        # Obtener columnas categóricas
        columnas_categoricas = self._obtener_columnas_categoricas_scatter(df)
        
        if not columnas_categoricas:
            st.info("No hay columnas categóricas adecuadas para colorear el mapa.")
            return
        
        col_scatter = st.selectbox(
            "Selecciona la variable para colorear el scatter",
            columnas_categoricas,
            key="scatter_categorica_mapa"
        )
        
        if col_scatter:
            campos_hover, _, template = self.obtener_campos_hover(df)
            
            # Agregar la columna seleccionada al hover si no está
            hover_data = list(set(campos_hover + [col_scatter, 'numero', 'id_pozo', 'cota', 'kilos_cargados_real', 'factor_carga']))
            hover_data = [col for col in hover_data if col in df.columns]
            
            fig_scatter = px.scatter(
                df,
                x="este",
                y="norte",
                color=col_scatter,
                hover_data=hover_data,
                title=f"Pozos coloreados por {col_scatter}",
                labels={
                    "este": "Este (X)", 
                    "norte": "Norte (Y)", 
                    col_scatter: col_scatter
                },
                color_discrete_sequence=px.colors.qualitative.Set1
            )
            
            st.plotly_chart(fig_scatter, use_container_width=True)
    
    def _obtener_columnas_categoricas_scatter(self, df) -> List[str]:
        """Obtiene columnas categóricas apropiadas para scatter."""
        columnas_excluir = {
            "este", "norte", "cota", "x", "y", "z", "factor_carga",
            "kilos_cargados_real", "longitud_real"
        }
        
        columnas_categoricas = []
        for col in df.columns:
            if (col not in columnas_excluir and 
                df[col].nunique() > 1 and 
                df[col].nunique() <= 20 and 
                not pd.api.types.is_numeric_dtype(df[col])):
                columnas_categoricas.append(col)
        
        return columnas_categoricas