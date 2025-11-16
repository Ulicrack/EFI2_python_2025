# Importaciones de Flask para definir Blueprints y manejar solicitudes
from flask import Blueprint, request
# Importación de Flask-JWT-Extended para proteger rutas
from flask_jwt_extended import jwt_required
# Importaciones de Marshmallow, Esquemas, Decoradores y Servicios
from marshmallow import ValidationError
from schemas.schemas import UserSchema 
from decorators.decorators import roles_required, admin_or_myid_required # Decoradores de autorización
from services.user_services import UserService 


# ==============================================================================
# Definición del Blueprint y Servicio
# Agrupa todas las rutas relacionadas con la gestión de Usuarios.
# ==============================================================================
user_bp = Blueprint('user_api', __name__) 
user_service = UserService() 


@user_bp.route('/', methods=['GET'])
@jwt_required() # Seguridad 1: Requiere autenticación
@roles_required("admin") # Seguridad 2: Restringe la lista total solo al 'admin'
def list_all_users():
    """
    Ruta: GET /user/
    Endpoint para ver todos los usuarios.
    Acceso: Restringido a Admin.
    """
    # Lógica de Negocio: Obtiene todos los usuarios
    users = user_service.get_all_users()
    # Serialización y Respuesta
    return UserSchema(many=True).dump(users), 200

@user_bp.route('/<int:id>', methods=['GET'])
@jwt_required() # Seguridad 1: Requiere autenticación
@roles_required("moderator", "user", "admin") # Permite acceder a cualquier usuario autenticado
# Seguridad 2: Autorización granular. Permite: 
# - Al usuario actual ver su propio perfil (myid_required).
# - A un 'admin' ver cualquier perfil (admin_required).
@admin_or_myid_required 
def get_user_details(id):
    """
    Ruta: GET /user/<id>
    Endpoint para obtener los detalles de un usuario por ID.
    Acceso: Propietario del recurso, Moderador o Admin.
    """
    # Lógica de Negocio: Obtiene los detalles (lanza 404 si no existe)
    user = user_service.get_user_details(id)
    # Serialización y Respuesta
    return UserSchema().dump(user), 200

@user_bp.route('/<int:id>', methods=['PUT'])
@jwt_required() # Seguridad 1: Requiere autenticación
@roles_required("moderator", "user", "admin") # Permite a cualquier autenticado intentar la actualización
# Seguridad 2: Autorización granular. Permite la actualización al Propietario o al Admin.
@admin_or_myid_required
def update_user_profile(id):
    """
    Ruta: PUT /user/<id>
    Endpoint para actualizar el nombre o email del perfil.
    Acceso: Propietario del recurso o Admin.
    """
    try:
        # Lógica de Negocio: Actualiza el perfil (incluye validación de esquema en el servicio)
        updated_user = user_service.update_user_profile(id, request.json) 
        # Respuesta
        return UserSchema().dump(updated_user), 200      
    # Manejo de errores de validación (ej. email ya existe)
    except ValidationError as error:
        return {"errors": error.messages}, 400
    except Exception as error:
        return {"error": f"No se pudo cambiar los datos: {str(error)}"}, 400

@user_bp.route('/<int:id>/role', methods=['PUT'])
@jwt_required() # Seguridad 1: Requiere autenticación
@roles_required("admin") # Seguridad 2: Restringe el cambio de rol solo al 'admin'
def change_user_role(id):
    """
    Ruta: PUT /user/<id>/role
    Endpoint para cambiar el rol de seguridad de un usuario.
    Acceso: Restringido a Admin.
    """
    try:
        # Lógica de Negocio: Cambia el rol (incluye validación de rol válido en el servicio)
        update_user = user_service.change_role(id, request.json)
        # Respuesta: Mensaje de éxito con el nuevo rol
        return {"message": f"El rol de '{update_user.name}' actualizado a '{update_user.credential.role}'"}, 200
    except ValueError as error:
        # Manejo de error si el rol proporcionado es inválido (lanzado desde UserService)
        return {"Error": str(error)}, 400
    except Exception as error:
        return {"Error": "No se pudo asignar el role"}, 400
    
@user_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required() # Seguridad 1: Requiere autenticación
@roles_required("admin") # Seguridad 2: Restringe la eliminación lógica solo al 'admin'
def soft_delete_user(id):
    """
    Ruta: DELETE /user/<id>
    Endpoint para desactivar un usuario (Soft Delete).
    Acceso: Restringido a Admin.
    """
    try:
        # Lógica de Negocio: Realiza la eliminación lógica
        user_service.softdelete_user(id)
        # Respuesta
        return {"message": f"Usuario {id} desactivado correctamente"}, 200
    except ValueError as error:
        # Manejo de error si el usuario no existe (lanzado desde UserService)
        return {"Error": str(error)}, 404
    except Exception as error:
        return {"Error": f"Error al eliminar el usuario: {str(error)}"}, 400