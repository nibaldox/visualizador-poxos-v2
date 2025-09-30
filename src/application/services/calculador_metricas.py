"""Servicio para calcular métricas geotécnicas."""

import numpy as np
from typing import List, Optional, Dict, Any

try:
    from ...domain.entities.pozo import Pozo
    from ...domain.entities.metricas_geotecnicas import (
        MetricasGeotecnicas, EstadisticosFactorCarga, MetricasLongitud,
        MetricasDiametro, MetricasZonaCritica
    )
    from ...shared.config import CONFIG
    from ...shared.exceptions import ProcessingError
except ImportError:
    # Importaciones absolutas para cuando se ejecuta como script
    from domain.entities.pozo import Pozo
    from domain.entities.metricas_geotecnicas import (
        MetricasGeotecnicas, EstadisticosFactorCarga, MetricasLongitud,
        MetricasDiametro, MetricasZonaCritica
    )
    from shared.config import CONFIG
    from shared.exceptions import ProcessingError


class CalculadorMetricas:
    """Servicio responsable de calcular métricas geotécnicas."""
    
    def __init__(self):
        self._config = CONFIG.geotecnica
    
    def calcular_todas_las_metricas(self, pozos: List[Pozo]) -> MetricasGeotecnicas:
        """
        Calcula todas las métricas geotécnicas para una lista de pozos.
        
        Args:
            pozos: Lista de pozos para analizar
            
        Returns:
            Métricas geotécnicas completas
        """
        try:
            return MetricasGeotecnicas(
                estadisticos_factor_carga=self.calcular_estadisticos_factor_carga(pozos),
                metricas_longitud=self.calcular_metricas_longitud(pozos),
                metricas_diametro=self.calcular_metricas_diametro(pozos),
                metricas_zonas_criticas=self.calcular_metricas_zonas_criticas(pozos)
            )
        except Exception as e:
            raise ProcessingError(f"Error calculando métricas: {str(e)}")
    
    def calcular_estadisticos_factor_carga(self, pozos: List[Pozo]) -> Optional[EstadisticosFactorCarga]:
        """Calcula estadísticos del factor de carga."""
        if not pozos:
            return None
        
        try:
            factores_carga = [pozo.factor_carga for pozo in pozos if pozo.factor_carga > 0]
            
            if not factores_carga:
                return None
            
            factores_array = np.array(factores_carga)
            
            return EstadisticosFactorCarga(
                media=float(np.mean(factores_array)),
                desviacion_estandar=float(np.std(factores_array)),
                minimo=float(np.min(factores_array)),
                maximo=float(np.max(factores_array)),
                mediana=float(np.median(factores_array))
            )
        except Exception as e:
            raise ProcessingError(f"Error calculando estadísticos factor de carga: {str(e)}")
    
    def calcular_metricas_longitud(self, pozos: List[Pozo]) -> Optional[MetricasLongitud]:
        """Calcula métricas de control de longitud."""
        if not pozos:
            return None
        
        try:
            pozos_con_longitud_teorica = [
                p for p in pozos 
                if p.datos_perforacion.longitud_teorica is not None
            ]
            
            if not pozos_con_longitud_teorica:
                return None
            
            total_pozos = len(pozos_con_longitud_teorica)
            pozos_sub = sum(1 for p in pozos_con_longitud_teorica if p.esta_sub_perforado())
            pozos_sobre = sum(1 for p in pozos_con_longitud_teorica if p.esta_sobre_perforado())
            pozos_dentro = total_pozos - pozos_sub - pozos_sobre
            
            longitudes = [p.datos_perforacion.longitud_real for p in pozos_con_longitud_teorica]
            desv_std = float(np.std(longitudes))
            
            return MetricasLongitud(
                total_pozos=total_pozos,
                pozos_sub_perforados=pozos_sub,
                pozos_sobre_perforados=pozos_sobre,
                pozos_dentro_tolerancia=pozos_dentro,
                desviacion_estandar_longitud=desv_std,
                tolerancia_usada=self._config.tolerancia_longitud_porcentaje
            )
        except Exception as e:
            raise ProcessingError(f"Error calculando métricas de longitud: {str(e)}")
    
    def calcular_metricas_diametro(self, pozos: List[Pozo]) -> Optional[MetricasDiametro]:
        """Calcula métricas de variabilidad de diámetro."""
        if not pozos:
            return None
        
        try:
            diametros = [p.datos_perforacion.diametro for p in pozos if p.datos_perforacion.diametro > 0]
            
            if not diametros:
                return None
            
            diametros_array = np.array(diametros)
            diametro_nominal = float(np.median(diametros_array))  # Usar mediana como nominal
            desv_std = float(np.std(diametros_array))
            
            # Calcular pozos fuera de tolerancia
            tolerancia = self._config.tolerancia_diametro_mm
            fuera_tolerancia = sum(
                1 for d in diametros 
                if abs(d - diametro_nominal) > tolerancia
            )
            porcentaje_fuera = (fuera_tolerancia / len(diametros)) * 100
            
            return MetricasDiametro(
                diametro_nominal=diametro_nominal,
                desviacion_estandar=desv_std,
                porcentaje_fuera_tolerancia=porcentaje_fuera,
                tolerancia_mm=tolerancia
            )
        except Exception as e:
            raise ProcessingError(f"Error calculando métricas de diámetro: {str(e)}")
    
    def calcular_metricas_zonas_criticas(self, pozos: List[Pozo]) -> Optional[List[MetricasZonaCritica]]:
        """Calcula métricas por zonas críticas."""
        if not pozos:
            return None
        
        try:
            # Agrupar por malla/polígono
            zonas_dict: Dict[str, List[Pozo]] = {}
            
            for pozo in pozos:
                zona = pozo.malla_polygon or pozo.nombre_banco or "Sin zona"
                if zona not in zonas_dict:
                    zonas_dict[zona] = []
                zonas_dict[zona].append(pozo)
            
            metricas_zonas = []
            
            for zona, pozos_zona in zonas_dict.items():
                total_kg = sum(p.datos_carga.kilos_cargados for p in pozos_zona)
                total_longitud = sum(p.datos_perforacion.longitud_real for p in pozos_zona)
                numero_pozos = len(pozos_zona)
                kg_por_metro = total_kg / total_longitud if total_longitud > 0 else 0
                
                metrica_zona = MetricasZonaCritica(
                    zona=zona,
                    total_kg_explosivo=total_kg,
                    total_longitud=total_longitud,
                    numero_pozos=numero_pozos,
                    kg_por_metro=kg_por_metro
                )
                metricas_zonas.append(metrica_zona)
            
            return metricas_zonas
            
        except Exception as e:
            raise ProcessingError(f"Error calculando métricas de zonas: {str(e)}")