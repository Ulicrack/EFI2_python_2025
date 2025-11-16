# Importaciones de Flask y manejo de peticiones
from flask import Blueprint, request
# Importación para manejo de errores de validación de esquemas
from marshmallow import ValidationError
# Importaciones de Flask-JWT-Extended para seguridad
from flask_jwt_extended import (
    jwt_required,         # Requiere token JWT
    get_jwt_identity,     # Obtiene el ID del usuario del token
)

# Importaciones de módulos locales (Esquemas, Decoradores y Servicios)
from schemas.schemas import PostSchema
from decorators.decorators import post_admin_myid_required # Decorador de autorización para Post
from services.post_services import PostService 


# ==============================================================================
# Definición del Blueprint y Servicio
# Agrupa todas las rutas relacionadas con la gestión de Posts.
# ==============================================================================
post_bp = Blueprint('post_api', __name__) 
# Instancia del servicio (se usa una instancia ya que PostService usa __init__)
post_service = PostService() 


@post_bp.route('/', methods=['GET'])
def list_all_posts():
    """
    Ruta: GET /post/
    Endpoint para listar ABSOLUTAMENTE todos los posts (activos e inactivos).
    Acceso: Público.
    """
    # Lógica de Negocio: Llama al servicio para obtener todos los posts
    posts = post_service.get_all_post()
    # Serialización y Respuesta: Convierte a JSON la lista de posts
    return PostSchema(many=True).dump(posts), 200

@post_bp.route('/active', methods=['GET'])
def list_all_active_posts():
    """
    Ruta: GET /post/active
    Endpoint para listar solo los posts marcados como activos (visibles al público).
    Acceso: Público.
    """
    try:
        # Lógica de Negocio: Llama al servicio para obtener solo los activos
        posts = post_service.get_active_post()        
        
        # Manejo de la no-existencia de posts activos
        if not posts:
            return {"message": "No se encontraron posts activos."}, 404
            
        # Serialización y Respuesta
        return PostSchema(many=True).dump(posts), 200        
    except Exception as e:
        return {"Error": str(e)}, 500

@post_bp.route('/', methods=['POST'])
@jwt_required() # Seguridad: Requiere token válido
def create_new_post():
    """
    Ruta: POST /post/
    Endpoint para crear un nuevo post.
    Acceso: Usuario autenticado (cualquier rol).
    """
    try:
        # 1. Deserialización y Validación: Carga y valida el JSON de entrada
        data = PostSchema().load(request.json)
        
        # 2. Obtiene el ID del autor
        user_id = get_jwt_identity()
        
        # 3. Lógica de Negocio: Crea el post (incluye validación de categoría)
        new_post = post_service.new_post(data, user_id)
        
        # 4. Respuesta: Retorna un mensaje de éxito con el post serializado
        return {"message" :f"post publicado con exito. Post: {PostSchema().dump(new_post)}"}, 200
    
    # Manejo de errores de validación (de Marshmallow)
    except ValidationError as error:
        return {"Error": error.messages}, 400
    # Manejo de errores de negocio (ej. ValueError de categoría faltante)
    except Exception as error:
        return {"Error": str(error)}, 500       

@post_bp.route('/category/<int:categoria_id>', methods=['GET'])
def get_posts_by_category(categoria_id):
    """
    Ruta: GET /post/category/<categoria_id>
    Endpoint para obtener posts activos filtrados por ID de Categoría.
    Acceso: Público.
    """
    try:
        # Lógica de Negocio: Llama al servicio para filtrar
        posts = post_service.get_posts_by_category(categoria_id)
        
        if not posts:
            return {"message": f"No se encontraron posts para la categoría ID: {categoria_id}"}, 404            
            
        return PostSchema(many=True).dump(posts), 200    
    except Exception as e:
        return {"message": "Error al listar posts por categoría", "error": str(e)}, 500

@post_bp.route('/<int:id>', methods=['GET'])
def get_post_detail(id):
    """
    Ruta: GET /post/<id>
    Endpoint para ver un post específico por ID.
    Acceso: Público.
    """
    # Lógica de Negocio: Llama al servicio para obtener el post
    post = post_service.get_by_id(id)
    
    # Validación de Existencia y Estado Activo
    if not post or not post.is_active: 
        return {"error": "El post que busca ya no está disponible"}, 404
        
    # Serialización y Respuesta
    return PostSchema().dump(post), 200
    
@post_bp.route('/<int:id>', methods=['PUT'])
@jwt_required() # Seguridad 1: Requiere autenticación
# Seguridad 2: Autorización. Permite al Autor, Moderador o Admin modificar el post.
@post_admin_myid_required 
def update_existing_post(id):
    """
    Ruta: PUT /post/<id>
    Endpoint para actualizar un post existente.
    Acceso: Autor, Moderador o Admin.
    """
    try:
        # Deserialización y Validación Parcial: solo se reciben los campos a modificar
        data = PostSchema(partial=True).load(request.json)
        
        # Lógica de Negocio: Actualiza el post
        post = post_service.update_post(id, data)
        
        # Respuesta
        return PostSchema().dump(post), 200
    except ValidationError as error:
        return {"Error": error.messages}, 400

@post_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required() # Seguridad 1: Requiere autenticación
# Seguridad 2: Autorización. Permite al Autor, Moderador o Admin eliminar (lógicamente) el post.
@post_admin_myid_required
def delete_existing_post(id):
    """
    Ruta: DELETE /post/<id>
    Endpoint para eliminar lógicamente un post.
    Acceso: Autor, Moderador o Admin.
    """
    try:
        # Lógica de Negocio: Llama al servicio para la eliminación lógica
        post_service.delete_post(id)
        
        # Respuesta
        return {"message": "Post eliminado"}, 200
    except Exception as error:
        return {"error": str(error)}, 400