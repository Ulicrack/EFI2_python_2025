# Importaciones de Flask para definir Blueprints y manejar respuestas JSON
from flask import Blueprint, jsonify
# Importaciones de Flask-JWT-Extended para seguridad y obtención de claims
from flask_jwt_extended import jwt_required, get_jwt
# Importaciones de módulos locales (Decoradores y Servicios)
from decorators.decorators import roles_required 
from services.stats_services import StatsService


# ==============================================================================
# Definición del Blueprint
# Agrupa las rutas relacionadas con las estadísticas de la aplicación.
# ==============================================================================
stats_bp = Blueprint('stats_api', __name__) 


@stats_bp.route('/', methods=['GET'])
@jwt_required() # Seguridad 1: Requiere un token JWT válido
# Seguridad 2: Autorización. Restringe el acceso a Admin o Moderador.
@roles_required("admin", "moderator") 
def get_stats():
    """
    Ruta: GET /stats/
    Endpoint principal para obtener las estadísticas del sistema.
    Obtiene estadísticas segmentadas según el rol del usuario que hace la petición.
    Acceso: Admin o Moderador.
    """
    try:
        # 1. Obtiene los 'claims' (datos personalizados) del token JWT
        claims = get_jwt()
        # 2. Extrae el rol de seguridad del usuario autenticado
        user_role = claims.get("role")        
        
        # 3. Lógica de Negocio: Llama al servicio, pasando el rol. 
        # El servicio decide qué estadísticas incluir basándose en este rol.
        stats = StatsService.get_stats_for_role(user_role)
        
        # 4. Respuesta: Retorna el diccionario de estadísticas como JSON con código 200 (OK)
        return jsonify(stats), 200
    
    # Manejo de excepciones en caso de error en el cálculo o base de datos
    except Exception as e:
        return jsonify({"error": "Error al calcular estadísticas", "details": str(e)}), 500