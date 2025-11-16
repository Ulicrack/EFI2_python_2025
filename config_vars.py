# ==============================================================================
# Variables de Configuración de la Aplicación
# Este archivo centraliza las variables de configuración usadas por 'app.py' para configurar Flask, SQLAlchemy, JWT y CORS.
# ==============================================================================

# URI de conexión a la base de datos MySQL.
# Flask-SQLAlchemy usa esta variable para conectarse a la DB.
SQLALCHEMY_DATABASE_URI = (
    "mysql+pymysql://root:root2205@localhost/py_efi2_db"
)

# Indicador para desactivar el seguimiento de eventos de SQLAlchemy (buena práctica para rendimiento).
SQLALCHEMY_TRACK_NOTIFICATIONS = False

# Clave Secreta utilizada por Flask-JWT-Extended para firmar y verificar tokens.
# **¡Asegúrate de cambiar esto a un valor robusto y cargarlo desde el entorno en producción!**
JWT_SECRET_KEY = 'cualquier-cosa' 

# Origen permitido para las peticiones CORS (típicamente el dominio del frontend).
REACT_ORIGIN = "http://localhost:5173" 

# Configuración de los recursos para CORS: define qué rutas de la API 
# están accesibles desde el origen permitido (REACT_ORIGIN).
CORS_RESOURCES = {r"/app/*": {"origins": REACT_ORIGIN}}