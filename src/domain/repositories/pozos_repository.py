"""Interfaces de repositorio para el dominio."""

from abc import ABC, abstractmethod
from typing import List, Optional, Any
from ..entities.pozo import Pozo


class IPozosRepository(ABC):
    """Interface para el repositorio de pozos."""
    
    @abstractmethod
    def cargar_desde_excel(self, archivo: Any) -> List[Pozo]:
        """
        Carga pozos desde un archivo Excel.
        
        Args:
            archivo: Archivo Excel o buffer con datos de pozos
            
        Returns:
            Lista de pozos cargados
            
        Raises:
            RepositoryError: Si hay error en la carga
        """
        pass
    
    @abstractmethod
    def filtrar_pozos(self, pozos: List[Pozo], filtros: dict) -> List[Pozo]:
        """
        Filtra pozos según criterios especificados.
        
        Args:
            pozos: Lista de pozos a filtrar
            filtros: Diccionario con criterios de filtrado
            
        Returns:
            Lista de pozos filtrados
        """
        pass
    
    @abstractmethod
    def validar_pozos(self, pozos: List[Pozo]) -> List[str]:
        """
        Valida la consistencia de los datos de pozos.
        
        Args:
            pozos: Lista de pozos a validar
            
        Returns:
            Lista de mensajes de validación (vacía si no hay errores)
        """
        pass