# resource_path.py
"""
Utilidad para manejar rutas de recursos en PyInstaller.
Este archivo debe ser importado en todos los módulos que usen imágenes u otros recursos.
"""

import sys
import os

def resource_path(relative_path):
    """
    Obtiene la ruta absoluta del recurso.
    Funciona tanto en desarrollo como en el ejecutable compilado con PyInstaller.
    
    Args:
        relative_path (str): Ruta relativa del recurso (ej: "images/casa.png")
    
    Returns:
        str: Ruta absoluta del recurso
    """
    try:
        # PyInstaller crea una carpeta temporal y almacena la ruta en _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        # Si no está compilado, usar el directorio actual
        base_path = os.path.abspath(".")
    
    return os.path.join(base_path, relative_path)

def verificar_imagen(ruta_relativa):
    """
    Verifica si una imagen existe antes de cargarla.
    
    Args:
        ruta_relativa (str): Ruta relativa de la imagen
    
    Returns:
        str or None: Ruta completa si existe, None si no existe
    """
    ruta_completa = resource_path(ruta_relativa)
    if os.path.exists(ruta_completa):
        return ruta_completa
    else:
        print(f"⚠️ Advertencia: No se encontró la imagen: {ruta_relativa}")
        return None