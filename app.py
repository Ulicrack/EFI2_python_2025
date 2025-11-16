# ==============================================================================
# 1. Importaciones de Librerías y Extensiones
# ==============================================================================
from flask import Flask
from flask_cors import CORS # Extensión para manejar el Intercambio de Recursos de Origen Cruzado (CORS)
from flask_jwt_extended import JWTManager # Extensión para manejar la autenticación con Tokens JWT
from models.models import (
    db,    # Instancia de SQLAlchemy importada (la variable global de la base de datos)
    User,  # Importación de modelos (a menudo necesaria para Flask-Migrate)
    Post,
)
from flask_migrate import Migrate # Extensión para gestionar las migraciones de la base de datos (cambios de esquema)
# Importación de todos los Blueprints (Vistas) definidos en la carpeta views/
from views.views import auth_bp
from views.user_view import user_bp
from views.stats_views import stats_bp
from views.post_views import post_bp
from views.categories_views import categorie_bp
from views.comments_views import post_comments_bp, comment_detail_bp 


# ==============================================================================
# 2. Inicialización de la Aplicación y Extensiones
# ==============================================================================
# Crea la instancia principal de la aplicación Flask
app = Flask(__name__)


# Configuración del Origen Permitido para peticiones CORS
REACT_ORIGIN = "http://localhost:5173" 

# Configuración de CORS: Permite peticiones desde el frontend (React) a la API
CORS(app, resources={r"/app/*": {"origins": REACT_ORIGIN}})

# ==============================================================================
# 3. Configuración de la Aplicación (Variables de Entorno/Config)
# NOTA: La carga de estas variables debería hacerse idealmente desde un módulo 
# de configuración (ej. el próximo archivo config_vars.py) para mayor seguridad y flexibilidad.
# ==============================================================================

# URI de conexión a la base de datos MySQL
app.config['SQLALCHEMY_DATABASE_URI'] = (
    "mysql+pymysql://root:root2205@localhost/py_efi2_db"
)
# Desactiva una característica de seguimiento de eventos, mejorando el rendimiento
app.config['SQLALCHEMY_TRACK_NOTIFICATIONS'] = False
# Clave Secreta para firmar los Tokens JWT (DEBE ser secreta en producción)
app.config['JWT_SECRET_KEY'] = 'cualquier-cosa'


# Inicialización y Asociación de las Extensiones
jwt = JWTManager(app)       # Inicializa JWTManager
db.init_app(app)            # Asocia la instancia de SQLAlchemy con la aplicación
migrate = Migrate(app, db)  # Inicializa Flask-Migrate


# ==============================================================================
# 4. Registro de Blueprints (Módulos de Rutas)
# Esto carga todos los endpoints definidos en las vistas dentro de la aplicación.
# ==============================================================================

# Rutas de Autenticación (/register, /login)
app.register_blueprint(auth_bp) 

# Rutas de Usuarios, con prefijo /users
app.register_blueprint(user_bp, url_prefix='/users') 

# Rutas de Estadísticas, con prefijo /stats
app.register_blueprint(stats_bp, url_prefix='/stats') 

# Rutas de Posts, con prefijo /posts
app.register_blueprint(post_bp, url_prefix='/posts')

# Rutas de Categorías, con prefijo /categories
app.register_blueprint(categorie_bp, url_prefix='/categories')

# Rutas de Comentarios Anidadas (ej. /posts/1/comments)
app.register_blueprint(post_comments_bp)

# Rutas de Comentarios de Detalle (ej. /comments/1)
app.register_blueprint(comment_detail_bp)


# ==============================================================================
# 5. Punto de Entrada
# ==============================================================================
if __name__ == '__main__':
    # Ejecuta la aplicación si el script se llama directamente
    app.run(debug=True)