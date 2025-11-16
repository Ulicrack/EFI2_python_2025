# Importaciones de Flask y JWT
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity # get_jwt_identity obtiene el ID del usuario del token
# Importaciones de Marshmallow, Servicios y Decoradores
from marshmallow import ValidationError
from schemas.schemas import CommentSchema
from services.comment_services import CommentService
from decorators.decorators import comment_admin_mod_myid_required # Decorador de autorización personalizado


# ==============================================================================
# Definición de Blueprints para Comentarios
# Se usan dos Blueprints para organizar rutas con prefijos de URL diferentes.
# ==============================================================================

# Blueprint para rutas ANIDADAS a posts (e.g., /posts/1/comments)
# Relación: Permite listar y crear comentarios directamente en el contexto de un post.
post_comments_bp = Blueprint(
    'post_comments_api', 
    __name__, 
    url_prefix='/posts/<int:id>/comments' # La URL base incluye el ID del post
) 
# Blueprint para rutas de comentarios a NIVEL SUPERIOR (e.g., /comments/1, /comments/active)
# Relación: Permite acceder a un comentario por su propio ID de forma directa.
comment_detail_bp = Blueprint(
    'comment_detail_api', 
    __name__, 
    url_prefix='/comments' 
) 


# --- Rutas del Blueprint post_comments_bp (/posts/<id>/comments) ---

@post_comments_bp.route('/', methods=['GET'])
def list_post_comments(id):
    """
    Ruta: GET /posts/<post_id>/comments
    Endpoint para listar todos los comentarios activos de un post específico.
    Acceso: Público.
    """
    # 1. Lógica de Negocio: Obtiene los comentarios del servicio
    comments = CommentService.get_comments_by_post(id)
    
    # 2. Serialización: Retorna la lista de comentarios serializada
    return CommentSchema(many=True).dump(comments), 200

@post_comments_bp.route('/', methods=['POST'])
@jwt_required()
def create_new_comment(id):
    """
    Ruta: POST /posts/<post_id>/comments
    Endpoint para crear un comentario en el post con ID=<post_id>.
    Acceso: Requiere autenticación (jwt_required).
    """
    try:
        # 1. Obtiene los datos JSON y el ID del usuario autenticado
        data = request.get_json()
        user_id = get_jwt_identity() # Obtiene el ID del autor
        
        # 2. Lógica de Negocio: Llama al servicio para crear el comentario
        comment = CommentService.create_comment(id, user_id, data) 
        
        # 3. Respuesta: Retorna el nuevo comentario serializado con código 201
        return CommentSchema().dump(comment), 201
    
    # Manejo de errores de validación (ej. contenido vacío)
    except ValidationError as err:
        return {"errors": err.messages}, 400


# --- Rutas del Blueprint comment_detail_bp (/comments) ---

@comment_detail_bp.route('/active', methods=['GET'])
def list_all_active_comments():
    """
    Ruta: GET /comments/active
    Endpoint para listar todos los comentarios activos de toda la aplicación.
    Acceso: Público. (Útil para feeds o moderación)
    """
    try:
        comments = CommentService.get_all_active_comments()
        
        if not comments:
            return {"message": "No se encontraron comentarios activos."}, 404
            
        return CommentSchema(many=True).dump(comments), 200
        
    except Exception as e:
        # Manejo de cualquier otro error interno
        return {"Error": str(e)}, 500
    
@comment_detail_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
# Autorización: El decorador verifica que el usuario sea Admin, Moderador o el Autor del comentario.
@comment_admin_mod_myid_required 
def update_comment_by_id(id, comment=None):
    """
    Ruta: PUT /comments/<comment_id>
    Endpoint para actualizar un comentario específico.
    Acceso: Autor, Moderador o Admin.
    """
    try:
        # 1. Deserialización: Carga solo el campo 'content' para actualización parcial
        data = CommentSchema(only=('content',), partial=True).load(request.json)        
        
        # 2. Lógica de Negocio: Llama al servicio para actualizar
        updated_comment = CommentService.update_comment(id, data) 
        
        # 3. Respuesta: Retorna el comentario actualizado
        return CommentSchema().dump(updated_comment), 200
    
    # Manejo de errores de validación
    except ValidationError as err:
        return {"errors": err.messages}, 400
    # Manejo de errores si el comentario no existe (lanzado por el repositorio)
    except ValueError as err:
        return {"error": str(err)}, 404

@comment_detail_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
# Autorización: El mismo decorador de verificación de permisos
@comment_admin_mod_myid_required
def delete_comment_by_id(id, comment=None):
    """
    Ruta: DELETE /comments/<comment_id>
    Endpoint para la eliminación lógica (soft delete) de un comentario.
    Acceso: Autor, Moderador o Admin.
    """
    try:
        # Lógica de Negocio: Llama al servicio para eliminar
        result = CommentService.delete_comment(id)
        
        # Respuesta: Retorna el resultado del servicio
        return result, 200
    
    # Manejo de errores (ej. si el comentario ya estaba eliminado)
    except ValidationError as err:
        return {"errors": err.messages}, 400