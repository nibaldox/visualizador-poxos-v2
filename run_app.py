"""Script de lanzamiento para la aplicación Streamlit refactorizada."""

import sys
import os

# Configurar el path antes de importar cualquier cosa
current_dir = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.join(current_dir, 'src')
sys.path.insert(0, src_path)

# Ahora importar y ejecutar la aplicación
if __name__ == "__main__":
    # Importar el módulo principal
    try:
        import streamlit.web.cli as stcli
        import sys
        
        # Configurar argumentos para Streamlit
        sys.argv = [
            "streamlit", 
            "run", 
            os.path.join(src_path, "main_refactored.py"),
            "--server.address=localhost",
            "--server.port=8501"
        ]
        
        # Ejecutar Streamlit
        stcli.main()
        
    except Exception as e:
        print(f"Error al ejecutar Streamlit: {e}")
        
        # Fallback: ejecutar directamente
        from src.main_refactored import main
        main()