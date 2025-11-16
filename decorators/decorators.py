# Importa funciones necesarias de Flask-JWT-Extended para obtener información del token JWT
from flask_jwt_extended import (
    get_jwt_identity, # Obtiene el ID del usuario (subject) del token
    get_jwt          # Obtiene los 'claims' (cargas adicionales) del token
)
# Importa 'wraps' de functools para preservar los metadatos de la función original
from functools import wraps
# Importa los modelos de la base de datos que se necesitan para verificar la propiedad de un recurso
from models.models import Comment, Post


# Decorador para verificar si el usuario tiene uno de los roles permitidos
# Relación: Se usa en las rutas de la API (ej. 'views/user_views.py')
def roles_required(*allowed_roles: str):
    """
    Decorador de función que restringe el acceso a una ruta a usuarios con
    los roles especificados. Los roles se definen en el token JWT (claims).
    """
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            # Obtiene todos los 'claims' del token JWT
            claims = get_jwt()
            # Extrae el rol del usuario de los claims
            role = claims.get("role")
            
            # Comprueba si el rol existe y si está en la lista de roles permitidos
            if not role or role not in allowed_roles:
                # Si no tiene permiso, retorna un error 403 (Acceso Prohibido)
                return {"Error": "acceso denegado, no tiene permisos"}, 403
            
            # Si el rol es válido, ejecuta la función de la ruta original
            return fn(*args, **kwargs)
        return wrapper
    return decorator

# Decorador para permitir el acceso si el usuario es 'admin' o si el 'id' solicitado en la ruta coincide con el ID del usuario autenticado (propiedad del recurso)
# Se usa típicamente para rutas de perfil de usuario (ej. GET /user/<id>, PUT /user/<id>)
def admin_or_myid_required(fn):
    """
    Restringe el acceso: solo 'admin' o el propietario del recurso (cuyo ID se pasa
    como argumento 'id' en la URL de la ruta).
    """
    @wraps (fn)
    def wrapper(*args, **kwargs):
        # Obtiene los claims del token
        claims = get_jwt()
        # Obtiene el ID del usuario actualmente autenticado (del token)
        current_user_id = int(get_jwt_identity()) 
        # Obtiene el ID del recurso (usuario) al que se intenta acceder (de los argumentos de la ruta)
        target_user_id = int(kwargs.get('id'))
        
        # Comprueba si el rol no es 'admin' Y el ID del usuario no coincide con el ID del recurso
        if claims.get("role") != "admin" and current_user_id != target_user_id:
            # Si no cumple, acceso denegado (403)
            return {"Error": "No posee permisos"}, 403
        
        # Si tiene permiso, ejecuta la función de la ruta
        return fn(*args, **kwargs)
    return wrapper

# Decorador para permitir la modificación/eliminación de un comentario
# Acceso: 'admin', 'moderator' O el autor del comentario.
# Relación: Necesita importar el modelo 'Comment' para buscar el comentario en la DB.
def comment_admin_mod_myid_required(fn):
    """
    Restringe el acceso a la gestión de un Comentario: solo 'admin', 'moderator'
    o el autor del comentario. Pasa el objeto Comment a la función de la ruta.
    """
    @wraps(fn)
    def wrapper(*args, **kwargs):
        claims = get_jwt()
        current_user_id = int(get_jwt_identity())
        comment_id = kwargs.get('id')
        
        # Busca el comentario en la base de datos por el ID de la ruta
        comment = Comment.query.get(comment_id)
        
        # Si el comentario no existe, retorna 404
        if not comment:
            return {"error": "Comentario no encontrado"}, 404
            
        # Determina los permisos
        is_admin = claims.get("role") == "admin"
        is_mod = claims.get("role") == "moderator"
        is_autor = current_user_id == comment.user_id # Compara el ID del usuario con el user_id del comentario
        
        # Si NO es administrador, NI moderador, NI el autor
        if not (is_admin or is_mod or is_autor):
            return {"error": "No posee permisos"}, 403
        
        # Si tiene permiso, ejecuta la función de la ruta, pasando el objeto 'comment'
        # esto evita que la función de la ruta tenga que buscarlo de nuevo.
        return fn(*args, comment=comment, **kwargs)
    return wrapper
                    
# Decorador para permitir la modificación/eliminación de un post
# Acceso: 'admin', 'moderator' O el autor del post.
# Relación: Similar al de comentario, pero usa el modelo 'Post'.
def post_admin_myid_required(fn):
    """
    Restringe el acceso a la gestión de un Post: solo 'admin', 'moderator'
    o el autor del post.
    """
    @wraps (fn)
    def wrapper (*args, **kwargs):
        claims = get_jwt()
        current_user_id = int(get_jwt_identity()) 
        target_post_id = int(kwargs.get('id'))
        
        # Busca el post en la base de datos
        post = Post.query.get(target_post_id)
        
        if not post:
            return {"Error": "Post no encontrado"}, 404
            
        # Determina los permisos
        user_role = claims.get("role")
        is_admin = user_role == "admin"
        is_mod = user_role == "moderator"
        is_autor = current_user_id == post.user_id # Compara el ID del usuario con el user_id del post
        
        # Si NO tiene ninguno de los permisos requeridos
        if not (is_admin or is_mod or is_autor):
            return {"Error": "No posee permisos"}, 403
        
        # Si tiene permiso, ejecuta la función de la ruta
        return fn(*args, **kwargs)
    return wrapper