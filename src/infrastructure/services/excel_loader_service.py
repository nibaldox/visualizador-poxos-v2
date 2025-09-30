"""Servicio para cargar y normalizar datos desde Excel."""

import pandas as pd
import warnings
from typing import Any, Dict, List

try:
    from ...shared.config import CONFIG
    from ...shared.exceptions import ProcessingError, ValidationError
except ImportError:
    # Importaciones absolutas para cuando se ejecuta como script
    from shared.config import CONFIG
    from shared.exceptions import ProcessingError, ValidationError


class ExcelDataLoaderService:
    """Servicio responsable de cargar datos desde archivos Excel."""
    
    def __init__(self):
        self._config = CONFIG.columnas
        self._config_datos = CONFIG.datos
    
    def cargar_archivo_excel(self, archivo: Any) -> pd.DataFrame:
        """
        Carga un archivo Excel y retorna un DataFrame.
        
        Args:
            archivo: Archivo Excel o buffer
            
        Returns:
            DataFrame con los datos cargados
            
        Raises:
            ProcessingError: Si hay error al cargar el archivo
        """
        try:
            with warnings.catch_warnings():
                warnings.filterwarnings(
                    "ignore", 
                    message="Workbook contains no default style, apply openpyxl's default"
                )
                df = pd.read_excel(archivo)
            return df
        except Exception as e:
            raise ProcessingError(f"Error al cargar archivo Excel: {str(e)}")
    
    def normalizar_nombres_columnas(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Normaliza los nombres de las columnas del DataFrame.
        
        Args:
            df: DataFrame con columnas a normalizar
            
        Returns:
            DataFrame con nombres de columnas normalizados
        """
        df = df.copy()
        
        # Convertir a minúsculas y normalizar
        df.columns = [self._normalize_column_name(col) for col in df.columns]
        
        return df
    
    def mapear_columnas_estandar(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Mapea nombres de columnas a estándar interno.
        
        Args:
            df: DataFrame con columnas a mapear
            
        Returns:
            DataFrame con columnas mapeadas
        """
        df = df.copy()
        
        # Aplicar mapeo de configuración
        df = df.rename(columns=self._config.mapeo_columnas)
        
        # Mapeos específicos adicionales
        for col in df.columns:
            if col.lower() == 'kilos_cargados_real':
                df = df.rename(columns={col: 'kilos_cargados_real'})
            elif col.lower() == 'longitud_real':
                df = df.rename(columns={col: 'longitud_real'})
            elif col.lower() == 'longitud_teo' and 'longitud_real' not in df.columns:
                # Si no existe longitud_real, usar longitud_teo como longitud_real
                df = df.rename(columns={col: 'longitud_real'})
        
        return df
    
    def asignar_coordenadas_xyz(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Asigna columnas x, y, z según disponibilidad.
        
        Args:
            df: DataFrame a procesar
            
        Returns:
            DataFrame con coordenadas x, y, z asignadas
        """
        df = df.copy()
        
        # Asignar x, y, z según disponibilidad
        if 'x' not in df.columns and 'este' in df.columns:
            df['x'] = df['este']
        if 'y' not in df.columns and 'norte' in df.columns:
            df['y'] = df['norte']
        if 'z' not in df.columns and 'cota' in df.columns:
            # Verificar que 'cota' sea una serie única y no múltiples columnas
            cota_values = df['cota']
            if isinstance(cota_values, pd.DataFrame):
                # Si es DataFrame, tomar la primera columna
                cota_values = cota_values.iloc[:, 0]
            df['z'] = cota_values
        if 'z' not in df.columns and 'profundidad' in df.columns:
            # Verificar que 'profundidad' sea una serie única
            profundidad_values = df['profundidad']
            if isinstance(profundidad_values, pd.DataFrame):
                # Si es DataFrame, tomar la primera columna
                profundidad_values = profundidad_values.iloc[:, 0]
            df['z'] = profundidad_values
        
        return df
    
    def validar_columnas_requeridas(self, df: pd.DataFrame) -> None:
        """
        Valida que el DataFrame contenga las columnas requeridas.
        
        Args:
            df: DataFrame a validar
            
        Raises:
            ValidationError: Si faltan columnas requeridas
        """
        columnas_faltantes = []
        for col in self._config.columnas_requeridas:
            if col not in df.columns:
                columnas_faltantes.append(col)
        
        if columnas_faltantes:
            raise ValidationError(
                f"Columnas requeridas faltantes: {', '.join(columnas_faltantes)}"
            )
    
    def limpiar_datos_nulos(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Elimina filas con valores nulos en columnas críticas.
        
        Args:
            df: DataFrame a limpiar
            
        Returns:
            DataFrame sin valores nulos en columnas críticas
        """
        return df.dropna(subset=self._config.columnas_requeridas)
    
    def convertir_fecha_tronadura(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Convierte la columna fecha_tronadura a datetime.
        
        Args:
            df: DataFrame a procesar
            
        Returns:
            DataFrame con fecha convertida
        """
        df = df.copy()
        if 'fecha_tronadura' in df.columns:
            df['fecha_tronadura'] = pd.to_datetime(df['fecha_tronadura'], errors='coerce')
        return df
    
    def limpiar_duplicados(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Limpia duplicados del DataFrame según la configuración.
        
        Args:
            df: DataFrame a procesar
            
        Returns:
            DataFrame sin duplicados con estadísticas
        """
        # Verificar si debe limpiar automáticamente
        if not self._config_datos.auto_limpiar_duplicados:
            return df
            
        df_original = df.copy()
        
        # Identificar columna de ID de pozo
        id_column = None
        for col in ['id_pozo', 'numero', 'id', 'hole_id']:
            if col in df.columns:
                id_column = col
                break
        
        if id_column is None:
            # Si no hay columna de ID, considerar duplicados por todas las columnas
            if self._config_datos.mostrar_estadisticas_limpieza:
                print("Warning: No se encontró columna de ID específica, usando todas las columnas para detectar duplicados")
            df_clean = df.drop_duplicates()
        else:
            # Contar duplicados antes de la limpieza
            duplicados = df[df.duplicated(subset=[id_column], keep=False)]
            duplicados_count = len(duplicados)
            ids_duplicados = duplicados[id_column].unique() if duplicados_count > 0 else []
            
            # Determinar qué ocurrencia mantener
            keep_strategy = 'first' if self._config_datos.mantener_primera_ocurrencia else 'last'
            
            # Remover duplicados
            df_clean = df.drop_duplicates(subset=[id_column], keep=keep_strategy)
            
            # Mostrar estadísticas si está configurado
            if self._config_datos.mostrar_estadisticas_limpieza:
                original_count = len(df_original)
                clean_count = len(df_clean)
                removed_count = original_count - clean_count
                
                if removed_count > 0:
                    print(f"✅ Limpieza de duplicados completada:")
                    print(f"   - Filas originales: {original_count}")
                    print(f"   - Filas después de limpieza: {clean_count}")
                    print(f"   - Filas duplicadas removidas: {removed_count}")
                    print(f"   - IDs únicos duplicados: {len(ids_duplicados)}")
                    print(f"   - Estrategia utilizada: mantener {'primera' if keep_strategy == 'first' else 'última'} ocurrencia")
                    
                    max_mostrar = self._config_datos.max_ids_duplicados_mostrar
                    if len(ids_duplicados) <= max_mostrar:
                        print(f"   - IDs duplicados: {list(ids_duplicados)}")
                    else:
                        print(f"   - Primeros {max_mostrar} IDs duplicados: {list(ids_duplicados[:max_mostrar])}...")
                else:
                    print("✅ No se encontraron duplicados en el archivo")
        
        return df_clean

    def _normalize_column_name(self, name: str) -> str:
        """Normaliza el nombre de columna: minúsculas, sin espacios."""
        return name.strip().lower().replace(" ", "_").replace("-", "_")