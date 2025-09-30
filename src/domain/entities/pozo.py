"""Entidades de dominio para el visualizador de pozos de tronadura."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from enum import Enum


class TipoExplosivo(Enum):
    """Tipos de explosivos utilizados en la tronadura."""
    ANFO = "ANFO"
    EMULSION = "EMULSION"
    MIXTO = "MIXTO"
    OTRO = "OTRO"


@dataclass(frozen=True)
class Coordenada:
    """Value object para coordenadas UTM."""
    este: float
    norte: float
    cota: Optional[float] = None
    zona_utm: Optional[int] = None
    letra_zona: Optional[str] = None
    
    def __post_init__(self):
        """Validaciones post-inicialización."""
        if not isinstance(self.este, (int, float)) or not isinstance(self.norte, (int, float)):
            raise ValueError("Las coordenadas Este y Norte deben ser numéricas")
        if self.este <= 0 or self.norte <= 0:
            raise ValueError("Las coordenadas deben ser positivas")


@dataclass(frozen=True)
class DatosPerforacion:
    """Value object para datos técnicos de perforación."""
    longitud_real: float
    longitud_teorica: Optional[float] = None
    diametro: float = 0.0
    inclinacion: Optional[float] = None
    azimuth: Optional[float] = None
    stemming: Optional[float] = None
    nivel_agua: Optional[bool] = None
    
    def __post_init__(self):
        """Validaciones post-inicialización."""
        if self.longitud_real <= 0:
            raise ValueError("La longitud real debe ser positiva")
        if self.diametro < 0:
            raise ValueError("El diámetro no puede ser negativo")
    
    @property
    def desviacion_longitud_porcentaje(self) -> Optional[float]:
        """Calcula la desviación porcentual entre longitud real y teórica."""
        if self.longitud_teorica is None or self.longitud_teorica == 0:
            return None
        return ((self.longitud_real - self.longitud_teorica) / self.longitud_teorica) * 100
    
    def esta_dentro_tolerancia_longitud(self, tolerancia: float = 5.0) -> Optional[bool]:
        """Verifica si la desviación está dentro de tolerancia."""
        desviacion = self.desviacion_longitud_porcentaje
        if desviacion is None:
            return None
        return abs(desviacion) <= tolerancia


@dataclass(frozen=True)
class DatosCarga:
    """Value object para datos de carga de explosivos."""
    kilos_cargados: float
    tipo_explosivo: Optional[TipoExplosivo] = None
    numero_primas: Optional[int] = None
    
    def __post_init__(self):
        """Validaciones post-inicialización."""
        if self.kilos_cargados < 0:
            raise ValueError("Los kilos cargados no pueden ser negativos")
        if self.numero_primas is not None and self.numero_primas < 0:
            raise ValueError("El número de primas no puede ser negativo")
    
    def calcular_factor_carga(self, longitud: float) -> float:
        """Calcula el factor de carga (kg/m)."""
        if longitud <= 0:
            raise ValueError("La longitud debe ser positiva para calcular el factor de carga")
        return self.kilos_cargados / longitud


@dataclass
class Pozo:
    """Entidad principal que representa un pozo de tronadura."""
    
    # Identificadores únicos
    id_pozo: str
    numero: str
    
    # Ubicación
    coordenada: Coordenada
    
    # Datos técnicos
    datos_perforacion: DatosPerforacion
    datos_carga: DatosCarga
    
    # Metadatos
    fecha_tronadura: Optional[datetime] = None
    nombre_banco: Optional[str] = None
    malla_polygon: Optional[str] = None
    camion: Optional[str] = None
    
    def __post_init__(self):
        """Validaciones post-inicialización."""
        if not self.id_pozo or not self.numero:
            raise ValueError("ID del pozo y número son obligatorios")
    
    @property
    def factor_carga(self) -> float:
        """Calcula el factor de carga del pozo."""
        return self.datos_carga.calcular_factor_carga(self.datos_perforacion.longitud_real)
    
    def esta_sub_perforado(self, tolerancia: float = 5.0) -> Optional[bool]:
        """Verifica si el pozo está sub-perforado."""
        desviacion = self.datos_perforacion.desviacion_longitud_porcentaje
        if desviacion is None:
            return None
        return desviacion < -tolerancia
    
    def esta_sobre_perforado(self, tolerancia: float = 5.0) -> Optional[bool]:
        """Verifica si el pozo está sobre-perforado."""
        desviacion = self.datos_perforacion.desviacion_longitud_porcentaje
        if desviacion is None:
            return None
        return desviacion > tolerancia
    
    def to_dict(self) -> dict:
        """Convierte el pozo a diccionario para visualización."""
        return {
            'id_pozo': self.id_pozo,
            'numero': self.numero,
            'este': self.coordenada.este,
            'norte': self.coordenada.norte,
            'cota': self.coordenada.cota,
            'longitud_real': self.datos_perforacion.longitud_real,
            'longitud_teorica': self.datos_perforacion.longitud_teorica,
            'diametro': self.datos_perforacion.diametro,
            'kilos_cargados_real': self.datos_carga.kilos_cargados,
            'factor_carga': self.factor_carga,
            'fecha_tronadura': self.fecha_tronadura,
            'nombre_banco': self.nombre_banco,
            'malla_polygon': self.malla_polygon
        }