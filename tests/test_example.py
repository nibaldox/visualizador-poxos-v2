"""Tests unitarios de ejemplo para demostrar la arquitectura."""

import unittest
import sys
import os
from datetime import datetime

# Agregar el directorio src al path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from domain.entities.pozo import Pozo, Coordenada, DatosPerforacion, DatosCarga, TipoExplosivo
from domain.entities.metricas_geotecnicas import EstadisticosFactorCarga, NivelRiesgo
from application.services.calculador_metricas import CalculadorMetricas
from shared.exceptions import ValidationError


class TestEntidadPozo(unittest.TestCase):
    """Tests para la entidad Pozo."""
    
    def setUp(self):
        """Configuración para tests."""
        self.coordenada = Coordenada(este=500000, norte=7000000, cota=2000)
        self.datos_perforacion = DatosPerforacion(
            longitud_real=15.0,
            longitud_teorica=14.5,
            diametro=165.0
        )
        self.datos_carga = DatosCarga(
            kilos_cargados=150.0,
            tipo_explosivo=TipoExplosivo.ANFO
        )
    
    def test_crear_pozo_valido(self):
        """Test crear pozo con datos válidos."""
        pozo = Pozo(
            id_pozo="P001",
            numero="1",
            coordenada=self.coordenada,
            datos_perforacion=self.datos_perforacion,
            datos_carga=self.datos_carga
        )
        
        self.assertEqual(pozo.id_pozo, "P001")
        self.assertEqual(pozo.numero, "1")
        self.assertEqual(pozo.factor_carga, 10.0)  # 150/15
    
    def test_calcular_factor_carga(self):
        """Test cálculo de factor de carga."""
        pozo = Pozo(
            id_pozo="P001",
            numero="1",
            coordenada=self.coordenada,
            datos_perforacion=self.datos_perforacion,
            datos_carga=self.datos_carga
        )
        
        factor_esperado = 150.0 / 15.0  # kg/m
        self.assertEqual(pozo.factor_carga, factor_esperado)
    
    def test_validacion_coordenadas_invalidas(self):
        """Test validación de coordenadas inválidas."""
        with self.assertRaises(ValueError):
            Coordenada(este=-100, norte=7000000)  # Este negativo
        
        with self.assertRaises(ValueError):
            Coordenada(este=500000, norte=-100)   # Norte negativo
    
    def test_desviacion_longitud(self):
        """Test cálculo de desviación de longitud."""
        desviacion = self.datos_perforacion.desviacion_longitud_porcentaje
        esperada = ((15.0 - 14.5) / 14.5) * 100  # ~3.45%
        self.assertAlmostEqual(desviacion, esperada, places=2)
    
    def test_clasificacion_perforacion(self):
        """Test clasificación de perforación."""
        pozo = Pozo(
            id_pozo="P001",
            numero="1",
            coordenada=self.coordenada,
            datos_perforacion=self.datos_perforacion,
            datos_carga=self.datos_carga
        )
        
        # Con desviación ~3.45%, debe estar dentro de tolerancia
        self.assertFalse(pozo.esta_sub_perforado())
        self.assertFalse(pozo.esta_sobre_perforado())


class TestCalculadorMetricas(unittest.TestCase):
    """Tests para el calculador de métricas."""
    
    def setUp(self):
        """Configuración para tests."""
        self.calculador = CalculadorMetricas()
        
        # Crear pozos de ejemplo
        self.pozos = []
        for i in range(5):
            coordenada = Coordenada(este=500000 + i*10, norte=7000000 + i*10, cota=2000)
            datos_perforacion = DatosPerforacion(
                longitud_real=15.0 + i,
                longitud_teorica=15.0,
                diametro=165.0
            )
            datos_carga = DatosCarga(kilos_cargados=150.0 + i*10)
            
            pozo = Pozo(
                id_pozo=f"P{i:03d}",
                numero=str(i),
                coordenada=coordenada,
                datos_perforacion=datos_perforacion,
                datos_carga=datos_carga
            )
            self.pozos.append(pozo)
    
    def test_calcular_estadisticos_factor_carga(self):
        """Test cálculo de estadísticos de factor de carga."""
        estadisticos = self.calculador.calcular_estadisticos_factor_carga(self.pozos)
        
        self.assertIsNotNone(estadisticos)
        self.assertIsInstance(estadisticos, EstadisticosFactorCarga)
        self.assertGreater(estadisticos.media, 0)
        self.assertGreaterEqual(estadisticos.desviacion_estandar, 0)
    
    def test_calcular_metricas_longitud(self):
        """Test cálculo de métricas de longitud."""
        metricas = self.calculador.calcular_metricas_longitud(self.pozos)
        
        self.assertIsNotNone(metricas)
        self.assertEqual(metricas.total_pozos, 5)
        self.assertGreaterEqual(metricas.pozos_dentro_tolerancia, 0)
    
    def test_nivel_uniformidad_factor_carga(self):
        """Test evaluación de nivel de uniformidad."""
        # Crear pozos con factor de carga muy uniforme
        pozos_uniformes = []
        for i in range(3):
            coordenada = Coordenada(este=500000, norte=7000000, cota=2000)
            datos_perforacion = DatosPerforacion(longitud_real=15.0, diametro=165.0)
            datos_carga = DatosCarga(kilos_cargados=150.0)  # Mismo valor
            
            pozo = Pozo(
                id_pozo=f"P{i:03d}",
                numero=str(i),
                coordenada=coordenada,
                datos_perforacion=datos_perforacion,
                datos_carga=datos_carga
            )
            pozos_uniformes.append(pozo)
        
        estadisticos = self.calculador.calcular_estadisticos_factor_carga(pozos_uniformes)
        
        # Con valores idénticos, el CV debe ser 0 (riesgo bajo)
        self.assertEqual(estadisticos.coeficiente_variacion, 0.0)
        self.assertEqual(estadisticos.nivel_uniformidad, NivelRiesgo.BAJO)


class TestExcepciones(unittest.TestCase):
    """Tests para manejo de excepciones."""
    
    def test_validacion_datos_carga_negativos(self):
        """Test validación de datos de carga negativos."""
        with self.assertRaises(ValueError):
            DatosCarga(kilos_cargados=-10.0)  # Kilos negativos
    
    def test_validacion_longitud_negativa(self):
        """Test validación de longitud negativa."""
        with self.assertRaises(ValueError):
            DatosPerforacion(longitud_real=-5.0)  # Longitud negativa


if __name__ == '__main__':
    # Ejecutar tests
    unittest.main(verbosity=2)