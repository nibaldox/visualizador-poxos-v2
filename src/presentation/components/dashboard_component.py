"""Componente para dashboard principal."""

import streamlit as st
import plotly.express as px
import pandas as pd
from typing import List, Optional

try:
    from .base_visualization import BaseVisualizationComponent
    from ...domain.entities.pozo import Pozo
    from ...domain.entities.metricas_geotecnicas import MetricasGeotecnicas
except ImportError:
    # Importaciones absolutas para cuando se ejecuta como script
    from presentation.components.base_visualization import BaseVisualizationComponent
    from domain.entities.pozo import Pozo
    from domain.entities.metricas_geotecnicas import MetricasGeotecnicas


class DashboardComponent(BaseVisualizationComponent):
    """Componente para renderizar el dashboard principal."""
    
    def render(self, pozos: List[Pozo], metricas: Optional[MetricasGeotecnicas] = None) -> None:
        """Renderiza el dashboard con métricas e indicadores."""
        st.subheader("Dashboard de Indicadores y Gráficos")
        
        if not pozos:
            st.warning("No hay datos de pozos para mostrar")
            return
        
        # Métricas principales
        self._renderizar_metricas_principales(pozos, metricas)
        
        # Gráficos
        self._renderizar_graficos(pozos)
    
    def _renderizar_metricas_principales(self, pozos: List[Pozo], metricas: Optional[MetricasGeotecnicas]) -> None:
        """Renderiza las métricas principales en columnas con indicadores de colores."""
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "📊 Total de Pozos", 
                len(pozos),
                help="Número total de pozos cargados"
            )
        
        with col2:
            if metricas and metricas.estadisticos_factor_carga:
                promedio_fc = metricas.estadisticos_factor_carga.media
                # Color basado en el promedio (verde: bueno, amarillo: medio, rojo: alto)
                color_delta = "normal"
                if promedio_fc > 12:
                    color_delta = "inverse"
                elif promedio_fc < 8:
                    color_delta = "off"
                    
                st.metric(
                    "⚡ Factor de Carga Promedio", 
                    f"{promedio_fc:.2f} kg/m",
                    delta=f"Nivel: {'Alto' if promedio_fc > 12 else 'Medio' if promedio_fc > 8 else 'Bajo'}",
                    delta_color=color_delta,
                    help="Factor de carga promedio de todos los pozos"
                )
            else:
                st.metric("⚡ Factor de Carga Promedio", "N/A")
        
        with col3:
            if metricas and metricas.estadisticos_factor_carga:
                min_fc = metricas.estadisticos_factor_carga.minimo
                max_fc = metricas.estadisticos_factor_carga.maximo
                rango = max_fc - min_fc
                st.metric(
                    "📏 Rango Factor de Carga", 
                    f"{rango:.2f} kg/m",
                    delta=f"{min_fc:.1f} - {max_fc:.1f} kg/m",
                    help="Rango completo del factor de carga"
                )
            else:
                st.metric("📏 Rango Factor de Carga", "N/A")
        
        with col4:
            if metricas and metricas.nivel_riesgo_general:
                nivel_riesgo = metricas.nivel_riesgo_general.value
                # Emoji y color según el riesgo
                emoji_riesgo = {
                    "BAJO": "🟢",
                    "MEDIO": "🟡", 
                    "ALTO": "🟠",
                    "CRITICO": "🔴"
                }
                color_riesgo = {
                    "BAJO": "normal",
                    "MEDIO": "off",
                    "ALTO": "inverse", 
                    "CRITICO": "inverse"
                }
                st.metric(
                    "🎯 Nivel de Riesgo",
                    f"{emoji_riesgo.get(nivel_riesgo, '⚪')} {nivel_riesgo}",
                    delta="Evaluación geotécnica",
                    delta_color=color_riesgo.get(nivel_riesgo, "normal"),
                    help="Nivel de riesgo geotécnico general"
                )
            else:
                st.metric("🎯 Nivel de Riesgo", "N/A")
    
    def _renderizar_graficos(self, pozos: List[Pozo]) -> None:
        """Renderiza los gráficos del dashboard."""
        df = self.preparar_dataframe_para_visualizacion(pozos)
        
        if df.empty:
            st.warning("No hay datos válidos para graficar")
            return
        
        # Mapa principal de pozos
        self._renderizar_mapa_dashboard(df)
        
        # Fila de gráficos estadísticos
        col1, col2 = st.columns(2)
        
        with col1:
            # Histograma de factor de carga
            if 'factor_carga' in df.columns:
                self._renderizar_histograma_factor_carga(df)
        
        with col2:
            # Boxplot por cota
            if 'kilos_cargados_real' in df.columns and 'cota' in df.columns:
                self._renderizar_boxplot_cota(df)
        
        # Gráfico de torta en fila separada
        self._renderizar_grafico_torta(df)
    
    def _renderizar_mapa_dashboard(self, df) -> None:
        """Renderiza mapa principal del dashboard con colores vibrantes."""
        st.markdown("**🗺️ Mapa General de Pozos:**")
        
        # Determinar mejor columna para colorear
        color_col = None
        if 'factor_carga' in df.columns:
            color_col = 'factor_carga'
        elif 'kilos_cargados_real' in df.columns:
            color_col = 'kilos_cargados_real'
        elif 'diametro' in df.columns:
            color_col = 'diametro'
        
        if color_col:
            fig_mapa = self.crear_scatter_base(df, color_col)
            
            # Personalizar colores según la variable
            if color_col == 'factor_carga':
                colorscale = "Viridis"  # Verde-azul-púrpura
                title_color = "Factor de Carga (kg/m)"
            elif color_col == 'kilos_cargados_real':
                colorscale = "Plasma"   # Púrpura-rosa-amarillo
                title_color = "Kilos de Explosivo"
            else:
                colorscale = "Cividis"  # Azul-verde-amarillo
                title_color = color_col
            
            fig_mapa.update_traces(
                marker=dict(
                    size=8,
                    line=dict(width=1, color='rgba(255,255,255,0.8)'),
                    colorscale=colorscale,
                    showscale=True,
                    colorbar=dict(title=title_color)
                )
            )
            
            fig_mapa.update_layout(
                title=f"Distribución Espacial de Pozos - Coloreado por {title_color}",
                title_font_size=16,
                title_x=0.5,
                height=500
            )
        else:
            # Mapa simple sin color específico
            fig_mapa = self.crear_scatter_base(df)
            fig_mapa.update_traces(
                marker=dict(
                    size=8,
                    color='#FF6B6B',
                    line=dict(width=1, color='rgba(255,255,255,0.8)')
                )
            )
            fig_mapa.update_layout(
                title="Distribución Espacial de Pozos",
                title_font_size=16,
                title_x=0.5,
                height=500
            )
        
        st.plotly_chart(fig_mapa, use_container_width=True)
    
    def _renderizar_histograma_factor_carga(self, df) -> None:
        """Renderiza histograma del factor de carga con colores mejorados."""
        st.markdown("**📈 Distribución del Factor de Carga (kg/m):**")
        
        fig_hist = px.histogram(
            df, 
            x="factor_carga", 
            nbins=20, 
            title="Histograma de Factor de Carga",
            labels={"factor_carga": "Factor de Carga (kg/m)", "count": "Frecuencia"},
            color_discrete_sequence=["#FF6B6B"]  # Color rojo coral
        )
        
        # Mejorar estilo
        fig_hist.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            showlegend=False,
            title_font_size=16,
            title_x=0.5,
            xaxis=dict(gridcolor='rgba(128,128,128,0.3)'),
            yaxis=dict(gridcolor='rgba(128,128,128,0.3)')
        )
        
        fig_hist.update_traces(
            marker_line_color='rgba(255,255,255,0.6)',
            marker_line_width=1,
            opacity=0.8
        )
        
        st.plotly_chart(fig_hist, use_container_width=True)
    
    def _renderizar_boxplot_cota(self, df) -> None:
        """Renderiza boxplot de kilos por cota con colores mejorados."""
        st.markdown("**📦 Boxplot de Kilos de Explosivo por Cota:**")
        
        # Discretizar cota si hay muchos valores únicos
        if df['cota'].nunique() > 10:
            df = df.copy()
            df['cota_binned'] = pd.cut(df['cota'], bins=10).astype(str)
            x_col = 'cota_binned'
            x_label = 'Cota (binned)'
        else:
            x_col = 'cota'
            x_label = 'Cota (msnm)'
        
        fig_box = px.box(
            df, 
            x=x_col, 
            y="kilos_cargados_real",
            points="all",
            title="Boxplot de Kilos de Explosivo por Cota",
            labels={x_col: x_label, "kilos_cargados_real": "Kg Explosivo"},
            color_discrete_sequence=["#4ECDC4"]  # Color turquesa
        )
        
        # Mejorar estilo
        fig_box.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            showlegend=False,
            title_font_size=16,
            title_x=0.5,
            xaxis=dict(gridcolor='rgba(128,128,128,0.3)'),
            yaxis=dict(gridcolor='rgba(128,128,128,0.3)')
        )
        
        fig_box.update_traces(
            marker_color='#45B7B8',
            line_color='#26A085',
            fillcolor='rgba(78, 205, 196, 0.3)'
        )
        
        st.plotly_chart(fig_box, use_container_width=True)
    
    def _renderizar_grafico_torta(self, df) -> None:
        """Renderiza gráfico de torta con colores vibrantes."""
        st.markdown("**🍰 Gráfico de Torta (Pie Chart):**")
        
        # Encontrar columnas categóricas apropiadas
        columnas_categoricas = self._obtener_columnas_categoricas(df)
        
        if not columnas_categoricas:
            st.info("No hay columnas categóricas adecuadas para graficar en torta.")
            return
        
        col_pie = st.selectbox(
            "Selecciona la columna categórica para el pie chart",
            columnas_categoricas,
            key="piechart_dashboard"
        )
        
        if col_pie:
            pie_counts = df[col_pie].value_counts().reset_index()
            pie_counts.columns = [col_pie, "Cantidad"]
            
            # Colores vibrantes para el pie chart
            colores_pie = [
                "#FF6B6B", "#4ECDC4", "#45B7D1", "#96CEB4", 
                "#FFEAA7", "#DDA0DD", "#98D8C8", "#F7DC6F",
                "#BB8FCE", "#85C1E9", "#F8C471", "#82E0AA"
            ]
            
            fig_pie = px.pie(
                pie_counts,
                names=col_pie,
                values="Cantidad",
                title=f"Distribución por {col_pie}",
                hole=0.4,  # Donut chart
                color_discrete_sequence=colores_pie
            )
            
            # Mejorar estilo del pie chart
            fig_pie.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                title_font_size=16,
                title_x=0.5,
                font=dict(size=12),
                showlegend=True,
                legend=dict(
                    orientation="v",
                    yanchor="middle",
                    y=0.5,
                    xanchor="left",
                    x=1.01
                )
            )
            
            fig_pie.update_traces(
                textposition='inside',
                textinfo='percent+label',
                hovertemplate='<b>%{label}</b><br>' +
                             'Cantidad: %{value}<br>' +
                             'Porcentaje: %{percent}<br>' +
                             '<extra></extra>',
                marker=dict(line=dict(color='rgba(255,255,255,0.8)', width=2))
            )
            
            st.plotly_chart(fig_pie, use_container_width=True)
    
    def _obtener_columnas_categoricas(self, df) -> List[str]:
        """Obtiene columnas categóricas apropiadas para gráficos."""
        columnas_excluir = {
            "este", "norte", "cota", "x", "y", "z", "factor_carga",
            "kilos_cargados_real", "longitud_real", "diametro"
        }
        
        columnas_categoricas = []
        for col in df.columns:
            if (col not in columnas_excluir and 
                df[col].nunique() > 1 and 
                df[col].nunique() <= 20 and 
                not pd.api.types.is_numeric_dtype(df[col])):
                columnas_categoricas.append(col)
        
        return columnas_categoricas