"""Tests comprehensivos para la arquitectura completa."""

import unittest
import sys
import os
import pandas as pd
from io import BytesIO

# Agregar el directorio src al path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from domain.entities.pozo import Pozo, Coordenada, DatosPerforacion, DatosCarga, TipoExplosivo
from domain.entities.metricas_geotecnicas import MetricasGeotecnicas, NivelRiesgo
from application.services.calculador_metricas import CalculadorMetricas
from infrastructure.services.excel_loader_service import ExcelDataLoaderService
from infrastructure.repositories.pozos_repository_impl import PozosRepository
from shared.config import CONFIG
from shared.exceptions import ValidationError, ProcessingError


class TestArquitecturaCompleta(unittest.TestCase):
    """Tests para la arquitectura completa."""
    
    def setUp(self):
        """Configuración para tests."""
        self.repositorio = PozosRepository()
        self.calculador = CalculadorMetricas()
        self.excel_service = ExcelDataLoaderService()
    
    def test_flujo_completo_analisis(self):
        """Test del flujo completo de análisis."""
        # Crear datos de prueba
        pozos = self._crear_pozos_prueba()
        
        # Calcular métricas
        metricas = self.calculador.calcular_todas_las_metricas(pozos)
        
        # Verificar métricas
        self.assertIsNotNone(metricas)
        self.assertIsNotNone(metricas.estadisticos_factor_carga)
        self.assertIsNotNone(metricas.metricas_longitud)
        self.assertIsNotNone(metricas.metricas_diametro)
        
        # Verificar nivel de riesgo
        nivel_riesgo = metricas.nivel_riesgo_general
        self.assertIsInstance(nivel_riesgo, NivelRiesgo)
        
        # Verificar resumen
        resumen = metricas.generar_resumen()
        self.assertIn('nivel_riesgo_general', resumen)
        self.assertIn('factor_carga', resumen)
        self.assertIn('perforacion', resumen)
    
    def test_configuracion_centralizada(self):
        """Test de configuración centralizada."""
        # Verificar que la configuración está disponible
        self.assertIsNotNone(CONFIG)
        self.assertIsNotNone(CONFIG.geotecnica)
        self.assertIsNotNone(CONFIG.visualizacion)
        self.assertIsNotNone(CONFIG.columnas)
        
        # Verificar valores por defecto
        self.assertEqual(CONFIG.geotecnica.tolerancia_longitud_porcentaje, 5.0)
        self.assertEqual(CONFIG.geotecnica.tolerancia_diametro_mm, 3.0)
        self.assertEqual(CONFIG.visualizacion.decimales_redondeo, 2)
    
    def test_excel_loader_service(self):
        """Test del servicio de carga de Excel."""
        # Crear DataFrame de prueba
        data = {
            'id_pozo': ['P001', 'P002', 'P003'],
            'numero': ['1', '2', '3'],
            'este': [500000, 500010, 500020],
            'norte': [7000000, 7000010, 7000020],
            'cota': [2000, 2005, 2010],
            'longitud_real': [15.0, 16.0, 14.5],
            'longitud_teo': [15.0, 15.0, 15.0],
            'diametro': [165.0, 165.0, 165.0],
            'kilos_cargados_real': [150.0, 160.0, 145.0]
        }
        df = pd.DataFrame(data)
        
        # Test normalización de columnas
        df_normalizado = self.excel_service.normalizar_nombres_columnas(df)
        self.assertTrue(all(col.islower() for col in df_normalizado.columns))
        
        # Test mapeo de columnas
        df_mapeado = self.excel_service.mapear_columnas_estandar(df_normalizado)
        
        # Test asignación de coordenadas
        df_coords = self.excel_service.asignar_coordenadas_xyz(df_mapeado)
        self.assertIn('x', df_coords.columns)
        self.assertIn('y', df_coords.columns)
        
        # Test validación
        try:
            self.excel_service.validar_columnas_requeridas(df_coords)
        except ValidationError:
            self.fail("La validación falló cuando debería pasar")
    
    def test_repositorio_pozos(self):
        """Test del repositorio de pozos."""
        pozos = self._crear_pozos_prueba()
        
        # Test validación
        errores = self.repositorio.validar_pozos(pozos)
        self.assertEqual(len(errores), 0, f"Se encontraron errores de validación: {errores}")
        
        # Test filtrado
        filtros = {'nombre_banco': ['Banco_1']}
        pozos_filtrados = self.repositorio.filtrar_pozos(pozos, filtros)
        self.assertLessEqual(len(pozos_filtrados), len(pozos))
    
    def test_metricas_geotecnicas_niveles_riesgo(self):
        """Test de evaluación de niveles de riesgo."""
        # Pozos con alta variabilidad (riesgo alto)
        pozos_variables = self._crear_pozos_con_variabilidad()
        metricas_variables = self.calculador.calcular_todas_las_metricas(pozos_variables)
        
        # Pozos uniformes (riesgo bajo)
        pozos_uniformes = self._crear_pozos_uniformes()
        metricas_uniformes = self.calculador.calcular_todas_las_metricas(pozos_uniformes)
        
        # Los pozos uniformes deberían tener menor riesgo
        self.assertLessEqual(
            metricas_uniformes.estadisticos_factor_carga.coeficiente_variacion,
            metricas_variables.estadisticos_factor_carga.coeficiente_variacion
        )
    
    def test_inmutabilidad_value_objects(self):
        """Test de inmutabilidad de value objects."""
        coordenada = Coordenada(este=500000, norte=7000000, cota=2000)
        datos_perforacion = DatosPerforacion(longitud_real=15.0, diametro=165.0)
        datos_carga = DatosCarga(kilos_cargados=150.0)
        
        # Verificar que son frozen (inmutables)
        with self.assertRaises(AttributeError):
            coordenada.este = 500001  # Esto debe fallar
        
        with self.assertRaises(AttributeError):
            datos_perforacion.longitud_real = 16.0  # Esto debe fallar
        
        with self.assertRaises(AttributeError):
            datos_carga.kilos_cargados = 160.0  # Esto debe fallar
    
    def test_calculos_matematicos_precisos(self):
        """Test de precisión en cálculos matemáticos."""
        datos_carga = DatosCarga(kilos_cargados=150.0)
        
        # Test factor de carga
        factor = datos_carga.calcular_factor_carga(15.0)
        self.assertEqual(factor, 10.0)
        
        # Test con decimales
        factor_decimal = datos_carga.calcular_factor_carga(12.5)
        self.assertEqual(factor_decimal, 12.0)
        
        # Test desviación de longitud
        datos_perf = DatosPerforacion(longitud_real=15.5, longitud_teorica=15.0)
        desviacion = datos_perf.desviacion_longitud_porcentaje
        esperada = ((15.5 - 15.0) / 15.0) * 100  # 3.33%
        self.assertAlmostEqual(desviacion, esperada, places=2)
    
    def _crear_pozos_prueba(self):
        """Crea pozos de prueba para testing."""
        pozos = []
        for i in range(5):
            coordenada = Coordenada(
                este=500000 + i*10, 
                norte=7000000 + i*10, 
                cota=2000 + i*5
            )
            datos_perforacion = DatosPerforacion(
                longitud_real=15.0 + i*0.5,
                longitud_teorica=15.0,
                diametro=165.0
            )
            datos_carga = DatosCarga(
                kilos_cargados=150.0 + i*10,
                tipo_explosivo=TipoExplosivo.ANFO
            )
            
            pozo = Pozo(
                id_pozo=f"P{i:03d}",
                numero=str(i),
                coordenada=coordenada,
                datos_perforacion=datos_perforacion,
                datos_carga=datos_carga,
                nombre_banco=f"Banco_{i % 2}"
            )
            pozos.append(pozo)
        
        return pozos
    
    def _crear_pozos_con_variabilidad(self):
        """Crea pozos con alta variabilidad para test de riesgo."""
        pozos = []
        factores = [5.0, 15.0, 8.0, 20.0, 12.0]  # Alta variabilidad
        
        for i, factor_target in enumerate(factores):
            longitud = 15.0
            kilos = factor_target * longitud
            
            coordenada = Coordenada(este=500000 + i*10, norte=7000000 + i*10, cota=2000)
            datos_perforacion = DatosPerforacion(longitud_real=longitud, diametro=165.0)
            datos_carga = DatosCarga(kilos_cargados=kilos)
            
            pozo = Pozo(
                id_pozo=f"V{i:03d}",
                numero=str(i),
                coordenada=coordenada,
                datos_perforacion=datos_perforacion,
                datos_carga=datos_carga
            )
            pozos.append(pozo)
        
        return pozos
    
    def _crear_pozos_uniformes(self):
        """Crea pozos uniformes para test de riesgo bajo."""
        pozos = []
        
        for i in range(5):
            coordenada = Coordenada(este=500000 + i*10, norte=7000000 + i*10, cota=2000)
            datos_perforacion = DatosPerforacion(longitud_real=15.0, diametro=165.0)  # Uniformes
            datos_carga = DatosCarga(kilos_cargados=150.0)  # Uniformes
            
            pozo = Pozo(
                id_pozo=f"U{i:03d}",
                numero=str(i),
                coordenada=coordenada,
                datos_perforacion=datos_perforacion,
                datos_carga=datos_carga
            )
            pozos.append(pozo)
        
        return pozos


if __name__ == '__main__':
    # Ejecutar tests con verbose
    unittest.main(verbosity=2)