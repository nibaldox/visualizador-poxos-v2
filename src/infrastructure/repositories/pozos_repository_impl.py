"""Implementación del repositorio de pozos."""

import pandas as pd
from typing import List, Optional, Any, Dict
from datetime import datetime

try:
    from ...domain.repositories.pozos_repository import IPozosRepository
    from ...domain.entities.pozo import Pozo, Coordenada, DatosPerforacion, DatosCarga, TipoExplosivo
    from ...shared.exceptions import RepositoryError, ValidationError
    from ...shared.config import CONFIG
    from ..services.excel_loader_service import ExcelDataLoaderService
except ImportError:
    # Importaciones absolutas para cuando se ejecuta como script
    from domain.repositories.pozos_repository import IPozosRepository
    from domain.entities.pozo import Pozo, Coordenada, DatosPerforacion, DatosCarga, TipoExplosivo
    from shared.exceptions import RepositoryError, ValidationError
    from shared.config import CONFIG
    from infrastructure.services.excel_loader_service import ExcelDataLoaderService


class PozosRepository(IPozosRepository):
    """Implementación concreta del repositorio de pozos."""
    
    def __init__(self):
        self._excel_service = ExcelDataLoaderService()
        self._config = CONFIG.geotecnica
    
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
        try:
            # Cargar archivo
            df = self._excel_service.cargar_archivo_excel(archivo)
            
            # Procesar DataFrame
            df = self._procesar_dataframe(df)
            
            # Convertir a entidades Pozo
            pozos = self._convertir_a_pozos(df)
            
            return pozos
            
        except Exception as e:
            if isinstance(e, (ValidationError, RepositoryError)):
                raise
            raise RepositoryError(f"Error inesperado al cargar pozos: {str(e)}")
    
    def filtrar_pozos(self, pozos: List[Pozo], filtros: dict) -> List[Pozo]:
        """
        Filtra pozos según criterios especificados.
        
        Args:
            pozos: Lista de pozos a filtrar
            filtros: Diccionario con criterios de filtrado
            
        Returns:
            Lista de pozos filtrados
        """
        pozos_filtrados = pozos.copy()
        
        # Filtro por fecha
        if 'fecha_inicio' in filtros and 'fecha_fin' in filtros:
            pozos_filtrados = [
                p for p in pozos_filtrados 
                if p.fecha_tronadura and 
                filtros['fecha_inicio'] <= p.fecha_tronadura.date() <= filtros['fecha_fin']
            ]
        
        # Filtros por atributos específicos
        for campo, valores in filtros.items():
            if campo in ['fecha_inicio', 'fecha_fin'] or not valores:
                continue
                
            pozos_filtrados = [
                p for p in pozos_filtrados
                if self._pozo_cumple_filtro(p, campo, valores)
            ]
        
        return pozos_filtrados
    
    def validar_pozos(self, pozos: List[Pozo]) -> List[str]:
        """
        Valida la consistencia de los datos de pozos.
        
        Args:
            pozos: Lista de pozos a validar
            
        Returns:
            Lista de mensajes de validación (vacía si no hay errores)
        """
        errores = []
        
        if not pozos:
            errores.append("No se encontraron pozos válidos")
            return errores
        
        # Validar duplicados
        ids_vistos = set()
        for pozo in pozos:
            if pozo.id_pozo in ids_vistos:
                errores.append(f"ID de pozo duplicado: {pozo.id_pozo}")
            ids_vistos.add(pozo.id_pozo)
        
        # Validar coordenadas
        for i, pozo in enumerate(pozos):
            try:
                # Validar que las coordenadas estén en rango razonable
                if not (0 < pozo.coordenada.este < 1000000):
                    errores.append(f"Pozo {i+1}: Coordenada Este fuera de rango")
                if not (0 < pozo.coordenada.norte < 10000000):
                    errores.append(f"Pozo {i+1}: Coordenada Norte fuera de rango")
            except Exception as e:
                errores.append(f"Pozo {i+1}: Error en validación - {str(e)}")
        
        return errores
    
    def _procesar_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """Procesa el DataFrame aplicando todas las transformaciones necesarias."""
        # Normalizar nombres de columnas
        df = self._excel_service.normalizar_nombres_columnas(df)
        
        # Mapear columnas a estándar
        df = self._excel_service.mapear_columnas_estandar(df)
        
        # Limpiar duplicados antes de procesar
        df = self._excel_service.limpiar_duplicados(df)
        
        # Asignar coordenadas x, y, z
        df = self._excel_service.asignar_coordenadas_xyz(df)
        
        # Validar columnas requeridas
        self._excel_service.validar_columnas_requeridas(df)
        
        # Limpiar datos nulos
        df = self._excel_service.limpiar_datos_nulos(df)
        
        # Convertir fecha
        df = self._excel_service.convertir_fecha_tronadura(df)
        
        return df
    
    def _convertir_a_pozos(self, df: pd.DataFrame) -> List[Pozo]:
        """Convierte DataFrame a lista de entidades Pozo."""
        pozos = []
        
        for index, row in df.iterrows():
            try:
                pozo = self._crear_pozo_desde_fila(row, index)
                pozos.append(pozo)
            except Exception as e:
                # Log del error pero continuar con otros pozos
                print(f"Warning: Error creando pozo en fila {index}: {str(e)}")
                continue
        
        return pozos
    
    def _crear_pozo_desde_fila(self, row: pd.Series, index: int) -> Pozo:
        """Crea una entidad Pozo desde una fila del DataFrame."""
        # Crear coordenada
        coordenada = Coordenada(
            este=float(row.get('x', row.get('este', 0))),
            norte=float(row.get('y', row.get('norte', 0))),
            cota=float(row.get('z', row.get('cota'))) if pd.notna(row.get('z', row.get('cota'))) else None,
            zona_utm=self._config.zona_utm_defecto,
            letra_zona=self._config.letra_zona_utm_defecto
        )
        
        # Crear datos de perforación
        datos_perforacion = DatosPerforacion(
            longitud_real=float(row.get('longitud_real', 0)),
            longitud_teorica=float(row.get('longitud_teo')) if pd.notna(row.get('longitud_teo')) else None,
            diametro=float(row.get('diametro', 0)),
            inclinacion=float(row.get('inclinacion_real')) if pd.notna(row.get('inclinacion_real')) else None,
            azimuth=float(row.get('azimuth_real')) if pd.notna(row.get('azimuth_real')) else None,
            stemming=float(row.get('stemming_real')) if pd.notna(row.get('stemming_real')) else None,
            nivel_agua=bool(row.get('water_level')) if pd.notna(row.get('water_level')) else None
        )
        
        # Crear datos de carga
        tipo_explosivo = None
        if pd.notna(row.get('nombre')):
            tipo_str = str(row.get('nombre')).upper()
            try:
                tipo_explosivo = TipoExplosivo(tipo_str)
            except ValueError:
                tipo_explosivo = TipoExplosivo.OTRO
        
        datos_carga = DatosCarga(
            kilos_cargados=float(row.get('kilos_cargados_real', 0)),
            tipo_explosivo=tipo_explosivo,
            numero_primas=int(row.get('number_primes')) if pd.notna(row.get('number_primes')) else None
        )
        
        # Crear pozo
        pozo = Pozo(
            id_pozo=str(row.get('id_pozo', f'pozo_{index}')),
            numero=str(row.get('numero', index)),
            coordenada=coordenada,
            datos_perforacion=datos_perforacion,
            datos_carga=datos_carga,
            fecha_tronadura=row.get('fecha_tronadura') if pd.notna(row.get('fecha_tronadura')) else None,
            nombre_banco=str(row.get('nombre_banco')) if pd.notna(row.get('nombre_banco')) else None,
            malla_polygon=str(row.get('holes_polygon')) if pd.notna(row.get('holes_polygon')) else None,
            camion=str(row.get('camion')) if pd.notna(row.get('camion')) else None
        )
        
        return pozo
    
    def _pozo_cumple_filtro(self, pozo: Pozo, campo: str, valores: List) -> bool:
        """Verifica si un pozo cumple con un filtro específico."""
        if campo == 'nombre_banco':
            return pozo.nombre_banco in valores
        elif campo == 'holes_polygon':
            return pozo.malla_polygon in valores
        elif campo == 'camion':
            return pozo.camion in valores
        # Agregar más filtros según necesidad
        return True