"""Componente base para visualizaciones."""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional
from fractions import Fraction

try:
    from ...domain.entities.pozo import Pozo
    from ...shared.config import CONFIG
    from ...shared.exceptions import VisualizationError
except ImportError:
    # Importaciones absolutas para cuando se ejecuta como script
    from domain.entities.pozo import Pozo
    from shared.config import CONFIG
    from shared.exceptions import VisualizationError


class BaseVisualizationComponent(ABC):
    """Clase base para componentes de visualización."""
    
    def __init__(self):
        self._config = CONFIG.visualizacion
    
    @abstractmethod
    def render(self, pozos: List[Pozo], **kwargs) -> None:
        """Renderiza la visualización en Streamlit."""
        pass
    
    def preparar_dataframe_para_visualizacion(self, pozos: List[Pozo]) -> pd.DataFrame:
        """
        Prepara un DataFrame optimizado para visualización.
        
        Args:
            pozos: Lista de pozos
            
        Returns:
            DataFrame preparado con columnas auxiliares
        """
        try:
            # Convertir pozos a diccionarios
            data = [pozo.to_dict() for pozo in pozos]
            df = pd.DataFrame(data)
            
            if df.empty:
                return df
            
            # Redondear valores numéricos
            for col in df.select_dtypes(include=['float64', 'int64']).columns:
                df[col] = df[col].round(self._config.decimales_redondeo)
            
            # Agregar columnas auxiliares
            df = self._agregar_columnas_auxiliares(df)
            
            return df
            
        except Exception as e:
            raise VisualizationError(f"Error preparando DataFrame: {str(e)}")
    
    def _agregar_columnas_auxiliares(self, df: pd.DataFrame) -> pd.DataFrame:
        """Agrega columnas auxiliares para visualización."""
        # Formato de fecha para hover
        if 'fecha_tronadura' in df.columns:
            df['fecha_tronadura_str'] = df['fecha_tronadura'].dt.strftime("%d-%m-%Y")
        
        # Diámetro en pulgadas
        if 'diametro' in df.columns:
            df['diametro_pulgadas'] = df['diametro'] / 25.4
            df['diametro_pulgadas_str'] = df['diametro_pulgadas'].apply(self._convertir_a_pulgadas_mixto)
        
        return df
    
    def _convertir_a_pulgadas_mixto(self, valor: float) -> str:
        """Convierte decimal a formato mixto de pulgadas."""
        try:
            entero = int(valor)
            fraccion = valor - entero
            fraccion_str = ""
            
            if fraccion > 0:
                frac = Fraction(fraccion).limit_denominator(16)
                if frac.numerator != 0:
                    fraccion_str = f" {frac.numerator}/{frac.denominator}"
            
            return f"{entero}{fraccion_str}" if fraccion_str else f"{entero}"
        except:
            return str(valor)
    
    def obtener_campos_hover(self, df: pd.DataFrame) -> tuple:
        """
        Obtiene campos y etiquetas para hover personalizado.
        
        Returns:
            Tupla (campos, etiquetas, template)
        """
        campos = []
        etiquetas = {}
        
        # Mapeo de campos disponibles
        mapeo_campos = {
            'numero': 'Pozo',
            'nombre_banco': 'Banco',
            'kilos_cargados_real': 'Kg',
            'longitud_real': 'L(m)',
            'factor_carga': 'FC',
            'fecha_tronadura_str': 'Fecha',
            'malla_polygon': 'Malla',
            'diametro_pulgadas_str': 'Ø (pulg)'
        }
        
        # Agregar campos disponibles
        for campo, etiqueta in mapeo_campos.items():
            if campo in df.columns:
                campos.append(campo)
                etiquetas[campo] = etiqueta
        
        # Crear template de hover
        template = "<br>".join([
            f"{etiquetas[campo]}: <b>%{{customdata[{i}]}}</b>" 
            for i, campo in enumerate(campos)
        ]) + "<extra></extra>"
        
        return campos, etiquetas, template
    
    def crear_scatter_base(self, df: pd.DataFrame, color_col: Optional[str] = None) -> go.Figure:
        """
        Crea un gráfico scatter base con configuración estándar y grilla fija.
        
        Args:
            df: DataFrame con datos
            color_col: Columna para colorear puntos
            
        Returns:
            Figura de Plotly configurada con grilla de 200m
        """
        try:
            campos_hover, etiquetas, template = self.obtener_campos_hover(df)
            
            kwargs = {
                'data_frame': df,
                'x': 'este',
                'y': 'norte',
                'custom_data': campos_hover,
                'labels': {'este': 'Este (X)', 'norte': 'Norte (Y)'}
            }
            
            if color_col and color_col in df.columns:
                kwargs['color'] = color_col
                kwargs['color_continuous_scale'] = self._config.color_scale_factor_carga
                kwargs['labels'][color_col] = self._obtener_etiqueta_columna(color_col)
            
            fig = px.scatter(**kwargs)
            fig.update_traces(hovertemplate=template)
            
            # Configurar grilla fija de 200 metros
            self._configurar_grilla_fija(fig, df)
            
            return fig
            
        except Exception as e:
            raise VisualizationError(f"Error creando scatter: {str(e)}")
    
    def _configurar_grilla_fija(self, fig: go.Figure, df: pd.DataFrame) -> None:
        """
        Configura una grilla fija de 200 metros en X e Y.
        
        Args:
            fig: Figura de Plotly a configurar
            df: DataFrame con datos para calcular rangos
        """
        if df.empty:
            return
            
        # Calcular rangos de datos
        min_x = df['este'].min()
        max_x = df['este'].max()
        min_y = df['norte'].min()
        max_y = df['norte'].max()
        
        # Espaciado efectivo (más amplio para mejor rendimiento)
        espaciado_base_x = self._config.espaciado_grilla_x
        espaciado_base_y = self._config.espaciado_grilla_y
        factor_grilla = self._config.factor_grilla_principal
        
        # Espaciado real más amplio
        espaciado_x = espaciado_base_x * factor_grilla  # 400m efectivos
        espaciado_y = espaciado_base_y * factor_grilla  # 400m efectivos
        
        # Redondear hacia abajo para min y hacia arriba para max
        grid_min_x = (min_x // espaciado_x) * espaciado_x
        grid_max_x = ((max_x // espaciado_x) + 1) * espaciado_x
        grid_min_y = (min_y // espaciado_y) * espaciado_y
        grid_max_y = ((max_y // espaciado_y) + 1) * espaciado_y
        
        # Configurar ejes con grilla optimizada (sin generar arrays grandes)
        xaxis_config = dict(
            tickmode='linear',
            tick0=grid_min_x,
            dtick=espaciado_x,  # Espaciado amplio
            showgrid=self._config.mostrar_grilla,
            gridwidth=self._config.ancho_linea_grilla,
            gridcolor=self._config.color_grilla,
            tickformat='.0f'  # Sin decimales para mejor legibilidad
        )
        
        yaxis_config = dict(
            tickmode='linear',
            tick0=grid_min_y,
            dtick=espaciado_y,  # Espaciado amplio
            showgrid=self._config.mostrar_grilla,
            gridwidth=self._config.ancho_linea_grilla,
            gridcolor=self._config.color_grilla,
            scaleanchor="x",  # Mantener proporción 1:1
            scaleratio=1,
            tickformat='.0f'  # Sin decimales para mejor legibilidad
        )
        
        # Solo agregar grilla menor si está habilitada
        if hasattr(self._config, 'mostrar_grilla_menor') and self._config.mostrar_grilla_menor:
            xaxis_config['minor'] = dict(
                showgrid=True,
                gridwidth=self._config.ancho_linea_grilla * 0.3,
                gridcolor=self._config.color_grilla,
                dtick=espaciado_x / 2
            )
            yaxis_config['minor'] = dict(
                showgrid=True,
                gridwidth=self._config.ancho_linea_grilla * 0.3,
                gridcolor=self._config.color_grilla,
                dtick=espaciado_y / 2
            )
        
        fig.update_layout(
            xaxis=xaxis_config,
            yaxis=yaxis_config,
            # Fondo transparente para respetar modo oscuro
            plot_bgcolor='rgba(0,0,0,0)',  # Transparente
            paper_bgcolor='rgba(0,0,0,0)'  # Transparente
        )
    
    def _obtener_etiqueta_columna(self, columna: str) -> str:
        """Obtiene etiqueta legible para una columna."""
        etiquetas = {
            'factor_carga': 'Factor de Carga (kg/m)',
            'kilos_cargados_real': 'Kg Explosivo',
            'diametro': 'Diámetro (mm)',
            'longitud_real': 'Longitud (m)'
        }
        return etiquetas.get(columna, columna.title())