class DataError(Exception):
    """Clase base para excepciones del proyecto."""
    pass

class DataLoadError(DataError):
    """Error al cargar el archivo CSV."""
    pass

class PreprocessingError(DataError):
    """Error durante la limpieza o transformación de datos."""
    pass