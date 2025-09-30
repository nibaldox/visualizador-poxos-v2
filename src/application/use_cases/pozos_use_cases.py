"""Casos de uso para cargar y procesar datos de pozos."""

from typing import List, Any, Dict

try:
    from ..services.calculador_metricas import CalculadorMetricas
    from ...domain.repositories.pozos_repository import IPozosRepository
    from ...domain.entities.pozo import Pozo
    from ...domain.entities.metricas_geotecnicas import MetricasGeotecnicas
    from ...shared.exceptions import ValidationError, ProcessingError
except ImportError:
    # Importaciones absolutas para cuando se ejecuta como script
    from application.services.calculador_metricas import CalculadorMetricas
    from domain.repositories.pozos_repository import IPozosRepository
    from domain.entities.pozo import Pozo
    from domain.entities.metricas_geotecnicas import MetricasGeotecnicas
    from shared.exceptions import ValidationError, ProcessingError


class CargarDatosPozosUseCase:
    """Caso de uso para cargar datos de pozos desde Excel."""
    
    def __init__(self, pozos_repository: IPozosRepository):
        self._pozos_repository = pozos_repository
    
    def execute(self, archivo: Any) -> List[Pozo]:
        """
        Ejecuta la carga de datos de pozos.
        
        Args:
            archivo: Archivo Excel con datos de pozos
            
        Returns:
            Lista de pozos cargados y validados
            
        Raises:
            ValidationError: Si los datos no son válidos
            ProcessingError: Si hay error en el procesamiento
        """
        try:
            # Cargar pozos desde el archivo
            pozos = self._pozos_repository.cargar_desde_excel(archivo)
            
            # Validar pozos
            errores_validacion = self._pozos_repository.validar_pozos(pozos)
            if errores_validacion:
                raise ValidationError(f"Errores de validación: {'; '.join(errores_validacion)}")
            
            return pozos
            
        except Exception as e:
            if isinstance(e, (ValidationError, ProcessingError)):
                raise
            raise ProcessingError(f"Error inesperado al cargar datos: {str(e)}")


class FiltrarPozosUseCase:
    """Caso de uso para filtrar pozos según criterios."""
    
    def __init__(self, pozos_repository: IPozosRepository):
        self._pozos_repository = pozos_repository
    
    def execute(self, pozos: List[Pozo], filtros: Dict) -> List[Pozo]:
        """
        Ejecuta el filtrado de pozos.
        
        Args:
            pozos: Lista de pozos a filtrar
            filtros: Criterios de filtrado
            
        Returns:
            Lista de pozos filtrados
        """
        try:
            return self._pozos_repository.filtrar_pozos(pozos, filtros)
        except Exception as e:
            raise ProcessingError(f"Error al filtrar pozos: {str(e)}")


class CalcularMetricasGeotecnicasUseCase:
    """Caso de uso para calcular métricas geotécnicas."""
    
    def __init__(self, calculador_metricas: CalculadorMetricas):
        self._calculador_metricas = calculador_metricas
    
    def execute(self, pozos: List[Pozo]) -> MetricasGeotecnicas:
        """
        Ejecuta el cálculo de métricas geotécnicas.
        
        Args:
            pozos: Lista de pozos para calcular métricas
            
        Returns:
            Métricas geotécnicas calculadas
        """
        try:
            return self._calculador_metricas.calcular_todas_las_metricas(pozos)
        except Exception as e:
            raise ProcessingError(f"Error al calcular métricas: {str(e)}")