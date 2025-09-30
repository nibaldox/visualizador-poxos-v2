"""Excepciones personalizadas para la aplicación."""


class VisualizadorPozosError(Exception):
    """Excepción base para la aplicación."""
    pass


class ValidationError(VisualizadorPozosError):
    """Error de validación de datos."""
    pass


class ProcessingError(VisualizadorPozosError):
    """Error en el procesamiento de datos."""
    pass


class RepositoryError(VisualizadorPozosError):
    """Error en operaciones de repositorio."""
    pass


class ConfigurationError(VisualizadorPozosError):
    """Error de configuración."""
    pass


class VisualizationError(VisualizadorPozosError):
    """Error en la generación de visualizaciones."""
    pass