"""Entidades para métricas geotécnicas."""

from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from enum import Enum
import numpy as np
from .pozo import Pozo


class NivelRiesgo(Enum):
    """Niveles de riesgo geotécnico."""
    BAJO = "BAJO"
    MEDIO = "MEDIO"
    ALTO = "ALTO"
    CRITICO = "CRITICO"


@dataclass(frozen=True)
class EstadisticosFactorCarga:
    """Value object para estadísticos del factor de carga."""
    media: float
    desviacion_estandar: float
    minimo: float
    maximo: float
    mediana: float
    
    @property
    def coeficiente_variacion(self) -> float:
        """Calcula el coeficiente de variación (CV = std/mean)."""
        if self.media == 0:
            return float('inf')
        return self.desviacion_estandar / self.media
    
    @property
    def nivel_uniformidad(self) -> NivelRiesgo:
        """Determina el nivel de uniformidad basado en el CV."""
        cv = self.coeficiente_variacion
        if cv <= 0.1:
            return NivelRiesgo.BAJO
        elif cv <= 0.2:
            return NivelRiesgo.MEDIO
        elif cv <= 0.3:
            return NivelRiesgo.ALTO
        else:
            return NivelRiesgo.CRITICO


@dataclass(frozen=True)
class MetricasLongitud:
    """Value object para métricas de control de longitud."""
    total_pozos: int
    pozos_sub_perforados: int
    pozos_sobre_perforados: int
    pozos_dentro_tolerancia: int
    desviacion_estandar_longitud: float
    tolerancia_usada: float = 5.0
    
    @property
    def porcentaje_sub_perforados(self) -> float:
        """Porcentaje de pozos sub-perforados."""
        return (self.pozos_sub_perforados / self.total_pozos) * 100 if self.total_pozos > 0 else 0
    
    @property
    def porcentaje_sobre_perforados(self) -> float:
        """Porcentaje de pozos sobre-perforados."""
        return (self.pozos_sobre_perforados / self.total_pozos) * 100 if self.total_pozos > 0 else 0
    
    @property
    def porcentaje_dentro_tolerancia(self) -> float:
        """Porcentaje de pozos dentro de tolerancia."""
        return (self.pozos_dentro_tolerancia / self.total_pozos) * 100 if self.total_pozos > 0 else 0
    
    @property
    def nivel_riesgo_perforacion(self) -> NivelRiesgo:
        """Evalúa el riesgo basado en porcentajes fuera de tolerancia."""
        fuera_tolerancia = self.porcentaje_sub_perforados + self.porcentaje_sobre_perforados
        if fuera_tolerancia <= 5:
            return NivelRiesgo.BAJO
        elif fuera_tolerancia <= 15:
            return NivelRiesgo.MEDIO
        elif fuera_tolerancia <= 25:
            return NivelRiesgo.ALTO
        else:
            return NivelRiesgo.CRITICO


@dataclass(frozen=True)
class MetricasDiametro:
    """Value object para métricas de variabilidad de diámetro."""
    diametro_nominal: float
    desviacion_estandar: float
    porcentaje_fuera_tolerancia: float
    tolerancia_mm: float = 3.0
    
    @property
    def nivel_riesgo_diametro(self) -> NivelRiesgo:
        """Evalúa el riesgo basado en variabilidad de diámetro."""
        if self.porcentaje_fuera_tolerancia <= 2:
            return NivelRiesgo.BAJO
        elif self.porcentaje_fuera_tolerancia <= 5:
            return NivelRiesgo.MEDIO
        elif self.porcentaje_fuera_tolerancia <= 10:
            return NivelRiesgo.ALTO
        else:
            return NivelRiesgo.CRITICO


@dataclass(frozen=True)
class MetricasZonaCritica:
    """Value object para métricas de zonas críticas."""
    zona: str
    total_kg_explosivo: float
    total_longitud: float
    numero_pozos: int
    kg_por_metro: float
    
    @property
    def densidad_pozos(self) -> float:
        """Densidad de pozos por unidad de longitud."""
        return self.numero_pozos / self.total_longitud if self.total_longitud > 0 else 0


@dataclass
class MetricasGeotecnicas:
    """Aggregate que encapsula todas las métricas geotécnicas."""
    
    estadisticos_factor_carga: Optional[EstadisticosFactorCarga] = None
    metricas_longitud: Optional[MetricasLongitud] = None
    metricas_diametro: Optional[MetricasDiametro] = None
    metricas_zonas_criticas: Optional[List[MetricasZonaCritica]] = None
    
    @property
    def nivel_riesgo_general(self) -> NivelRiesgo:
        """Calcula el nivel de riesgo general considerando todas las métricas."""
        riesgos = []
        
        if self.estadisticos_factor_carga:
            riesgos.append(self.estadisticos_factor_carga.nivel_uniformidad)
        
        if self.metricas_longitud:
            riesgos.append(self.metricas_longitud.nivel_riesgo_perforacion)
        
        if self.metricas_diametro:
            riesgos.append(self.metricas_diametro.nivel_riesgo_diametro)
        
        if not riesgos:
            return NivelRiesgo.BAJO
        
        # Si algún riesgo es crítico, el general es crítico
        if NivelRiesgo.CRITICO in riesgos:
            return NivelRiesgo.CRITICO
        elif NivelRiesgo.ALTO in riesgos:
            return NivelRiesgo.ALTO
        elif NivelRiesgo.MEDIO in riesgos:
            return NivelRiesgo.MEDIO
        else:
            return NivelRiesgo.BAJO
    
    def generar_resumen(self) -> Dict[str, Any]:
        """Genera un resumen ejecutivo de las métricas."""
        return {
            'nivel_riesgo_general': self.nivel_riesgo_general.value,
            'factor_carga': {
                'cv': self.estadisticos_factor_carga.coeficiente_variacion if self.estadisticos_factor_carga else None,
                'nivel': self.estadisticos_factor_carga.nivel_uniformidad.value if self.estadisticos_factor_carga else None
            },
            'perforacion': {
                'pct_fuera_tolerancia': (
                    self.metricas_longitud.porcentaje_sub_perforados + self.metricas_longitud.porcentaje_sobre_perforados
                ) if self.metricas_longitud else None,
                'nivel': self.metricas_longitud.nivel_riesgo_perforacion.value if self.metricas_longitud else None
            },
            'diametro': {
                'pct_fuera_tolerancia': self.metricas_diametro.porcentaje_fuera_tolerancia if self.metricas_diametro else None,
                'nivel': self.metricas_diametro.nivel_riesgo_diametro.value if self.metricas_diametro else None
            }
        }