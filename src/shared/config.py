"""Configuración centralizada de la aplicación."""

from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class ConfiguracionGeotecnica:
    """Configuración para análisis geotécnico."""
    tolerancia_longitud_porcentaje: float = 5.0
    tolerancia_diametro_mm: float = 3.0
    zona_utm_defecto: int = 18
    letra_zona_utm_defecto: str = 'S'


@dataclass(frozen=True)
class ConfiguracionVisualizacion:
    """Configuración para visualizaciones."""
    color_scale_factor_carga: str = "RdYlGn_r"
    color_scale_diametro: str = "Blues"
    tamano_punto_3d: int = 5
    tamano_punto_maximo: int = 15
    decimales_redondeo: int = 2
    # Configuración de grilla optimizada para rendimiento
    espaciado_grilla_x: int = 200  # metros - espaciado base
    espaciado_grilla_y: int = 200  # metros - espaciado base
    mostrar_grilla: bool = True
    mostrar_grilla_menor: bool = False  # Desactivar grilla menor para mejor rendimiento
    factor_grilla_principal: int = 2  # Mostrar solo cada 2da línea (400m efectivos)
    color_grilla: str = "rgba(128,128,128,0.4)"  # Gris semi-transparente para modo oscuro
    ancho_linea_grilla: float = 0.8  # Líneas un poco más gruesas para compensar menos líneas


@dataclass(frozen=True)
class ConfiguracionColumnas:
    """Configuración de mapeo de columnas."""
    
    # Columnas requeridas
    columnas_requeridas: List[str] = None
    
    # Mapeo de nombres de columnas
    mapeo_columnas: Dict[str, str] = None
    
    # Columnas a excluir de filtros
    columnas_excluir_filtros: List[str] = None
    
    def __post_init__(self):
        if self.columnas_requeridas is None:
            object.__setattr__(self, 'columnas_requeridas', ['x', 'y', 'z'])
        
        if self.mapeo_columnas is None:
            object.__setattr__(self, 'mapeo_columnas', {
                'nombre_banco': 'cota',
                'latitud_geo': 'este',
                'longitud_geo': 'norte',
                'longitud_real': 'longitud_real',
                'kilos_cargados_real': 'kilos_cargados_real'
            })
        
        if self.columnas_excluir_filtros is None:
            object.__setattr__(self, 'columnas_excluir_filtros', [
                "x", "y", "z", "holes_dateupdated", "camion", "longitud_teo", 
                "uniqid", "fecha_tronadura", "numero", "id_pozo", "este", 
                "norte", "kilos_cargados_real", "nombre", "inclinacion_real", 
                "azimuth_real", "diametro", "stemming_real", "water_level", 
                "number_primes"
            ])


@dataclass(frozen=True)
class ConfiguracionStreamlit:
    """Configuración específica de Streamlit."""
    titulo_pagina: str = "Visualizador de Pozos"
    layout: str = "wide"
    titulo_app: str = "Visualizador de Pozos de Tronadura"


@dataclass(frozen=True)
class ConfiguracionDatos:
    """Configuración para procesamiento de datos."""
    auto_limpiar_duplicados: bool = True
    mostrar_estadisticas_limpieza: bool = True
    mantener_primera_ocurrencia: bool = True
    max_ids_duplicados_mostrar: int = 10


@dataclass(frozen=True)
class ConfiguracionApp:
    """Configuración principal de la aplicación."""
    geotecnica: ConfiguracionGeotecnica = ConfiguracionGeotecnica()
    visualizacion: ConfiguracionVisualizacion = ConfiguracionVisualizacion()
    columnas: ConfiguracionColumnas = ConfiguracionColumnas()
    streamlit: ConfiguracionStreamlit = ConfiguracionStreamlit()
    datos: ConfiguracionDatos = ConfiguracionDatos()


# Instancia global de configuración
CONFIG = ConfiguracionApp()