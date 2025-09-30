# Visualizador de Pozos de Tronadura - Refactorizado con Clean Architecture

## 🏗️ **Arquitectura**

Este proyecto ha sido completamente refactorizado siguiendo los principios de **Clean Architecture** y **Clean Code**, lo que garantiza:

- ✅ **Separación de responsabilidades** por capas
- ✅ **Código mantenible y escalable**  
- ✅ **Fácil testing unitario**
- ✅ **Inyección de dependencias**
- ✅ **Principios SOLID**

## 📁 **Estructura del Proyecto**

```
src/
├── domain/                    # Capa de dominio (reglas de negocio)
│   ├── entities/             # Entidades de negocio
│   │   ├── pozo.py          # Entidad Pozo con datos técnicos
│   │   └── metricas_geotecnicas.py  # Value Objects de métricas
│   └── repositories/         # Interfaces de repositorio
│       └── pozos_repository.py
├── application/              # Capa de aplicación (casos de uso)
│   ├── services/            # Servicios de dominio
│   │   └── calculador_metricas.py   # Cálculo de métricas geotécnicas
│   └── use_cases/           # Casos de uso
│       └── pozos_use_cases.py       # Cargar, filtrar, calcular métricas
├── infrastructure/          # Capa de infraestructura (detalles técnicos)
│   ├── repositories/        # Implementaciones de repositorio
│   │   └── pozos_repository_impl.py  # Repositorio concreto
│   └── services/           # Servicios de infraestructura
│       └── excel_loader_service.py   # Servicio de carga Excel
├── presentation/           # Capa de presentación (UI)
│   └── components/        # Componentes de Streamlit
│       ├── base_visualization.py     # Componente base
│       ├── dashboard_component.py    # Dashboard principal
│       ├── mapa_calor_component.py   # Mapas de calor
│       ├── visualizacion_3d_component.py  # Visualización 3D
│       └── analisis_geotecnico_component.py  # Análisis geotécnico
├── shared/                # Utilidades compartidas
│   ├── config.py         # Configuración centralizada
│   └── exceptions.py     # Excepciones personalizadas
├── main_refactored.py    # Aplicación principal (orquestador)
└── main.py              # Aplicación original (legacy)
```

## 🚀 **Mejoras Implementadas**

### **1. Entidades de Dominio Robustas**
- `Pozo`: Entidad principal con validaciones y cálculos encapsulados
- `Coordenada`, `DatosPerforacion`, `DatosCarga`: Value Objects inmutables
- `MetricasGeotecnicas`: Aggregate con lógica de evaluación de riesgo

### **2. Servicios de Negocio**
- `CalculadorMetricas`: Servicio especializado en cálculos geotécnicos
- `ExcelLoaderService`: Servicio de carga y normalización de datos
- Separación clara entre lógica de negocio e infraestructura

### **3. Componentes de UI Modulares**
- Cada tipo de visualización en su propio componente
- Reutilización de código común en `BaseVisualizationComponent`
- Separación entre lógica de presentación y procesamiento

### **4. Configuración Centralizada**
- Todas las constantes y configuraciones en `config.py`
- Configuración por tipos (geotécnica, visualización, columnas)
- Fácil modificación sin tocar código

### **5. Manejo de Errores Robusto**
- Excepciones personalizadas por tipo de error
- Propagación controlada de errores
- Mensajes informativos para el usuario

## ⚡ **Características Técnicas**

### **Principios SOLID Aplicados:**
- **S** - Single Responsibility: Cada clase tiene una sola responsabilidad
- **O** - Open/Closed: Extensible sin modificar código existente
- **L** - Liskov Substitution: Interfaces bien definidas
- **I** - Interface Segregation: Interfaces específicas y cohesivas
- **D** - Dependency Inversion: Dependencia de abstracciones, no implementaciones

### **Patrones de Diseño:**
- **Repository Pattern**: Abstracción de acceso a datos
- **Service Layer**: Lógica de negocio encapsulada
- **Dependency Injection**: Inyección manual de dependencias
- **Value Objects**: Objetos inmutables para datos cohesivos

## 🛠️ **Instalación y Ejecución**

### **Opción 1: Aplicación Refactorizada (Recomendada)**
```bash
# Instalar dependencias
pip install -r requirements.txt

# Ejecutar aplicación refactorizada
streamlit run src/main_refactored.py
```

### **Opción 2: Aplicación Original (Legacy)**
```bash
# Ejecutar aplicación original
streamlit run src/main.py
```

## 🧪 **Testing**

La nueva arquitectura facilita enormemente el testing:

```python
# Ejemplo de test unitario
def test_calcular_factor_carga():
    datos_carga = DatosCarga(kilos_cargados=100)
    factor = datos_carga.calcular_factor_carga(longitud=10)
    assert factor == 10.0
```

## 🔄 **Migración Gradual**

Ambas versiones coexisten para permitir migración gradual:
- `main.py`: Aplicación original (sin cambios)
- `main_refactored.py`: Nueva aplicación refactorizada

## 📈 **Beneficios de la Refactorización**

### **Para Desarrolladores:**
- ✅ Código más legible y mantenible
- ✅ Fácil agregado de nuevas funcionalidades
- ✅ Testing unitario simple y efectivo
- ✅ Separación clara de responsabilidades

### **Para el Negocio:**
- ✅ Mayor confiabilidad en cálculos geotécnicos
- ✅ Validaciones robustas de datos
- ✅ Extensibilidad para nuevos análisis
- ✅ Menor tiempo de desarrollo de nuevas features

## 🎯 **Próximos Pasos Sugeridos**

1. **Testing Automatizado**: Implementar suite de tests unitarios
2. **Logging Estructurado**: Agregar logging para auditoría
3. **Validaciones Avanzadas**: Expandir validaciones de datos
4. **Exportación de Reportes**: Módulo de generación de reportes
5. **Integración IA**: Agregar agentes de IA para análisis predictivo

## 🤝 **Contribución**

La nueva arquitectura facilita las contribuciones:

1. **Nuevas Visualizaciones**: Extender `BaseVisualizationComponent`
2. **Nuevas Métricas**: Agregar en `CalculadorMetricas`
3. **Nuevos Análisis**: Crear nuevos casos de uso
4. **Nuevas Fuentes**: Implementar nuevos repositorios

## 📞 **Soporte**

Para dudas sobre la nueva arquitectura o migración, contactar al equipo de desarrollo.

---

*Este proyecto demuestra cómo aplicar Clean Architecture en aplicaciones de ingeniería, resultando en código profesional, mantenible y escalable.*