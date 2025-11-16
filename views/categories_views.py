# Importaciones de Flask necesarias para definir rutas y manejar solicitudes
from flask import Blueprint, request
# Importación de Flask-JWT-Extended para proteger rutas
from flask_jwt_extended import jwt_required
# Importación de Marshmallow para manejar errores de validación de esquemas
from marshmallow import ValidationError

# Importaciones de módulos locales para serialización, lógica de negocio y autorización
from schemas.schemas import CategoriaSchema
from services.categorie_services import CategoriaService
from decorators.decorators import roles_required


# ==============================================================================
# Definición del Blueprint
# Agrupa todas las rutas relacionadas con la gestión de Categorías.
# Relación: Respalda la explicación sobre la conveniencia de usar Blueprints.
# ==============================================================================
categorie_bp = Blueprint('categorie_api', __name__)


@categorie_bp.route('/', methods=['GET'])
def list_all_categories():
    """
    Ruta: GET /categories/
    Endpoint para listar todas las categorías.
    Acceso: Público (no requiere autenticación).
    """
    # 1. Lógica de Negocio: Llama al servicio para obtener todas las categorías
    categorias = CategoriaService.list_all()
    
    # 2. Serialización: Convierte la lista de objetos SQLAlchemy a JSON, 
    # utilizando CategoriaSchema con 'many=True' (lista).
    return CategoriaSchema(many=True).dump(categorias), 200

@categorie_bp.route('/', methods=['POST'])
# Seguridad 1: Requiere un token JWT válido para acceder a la ruta.
@jwt_required()
# Seguridad 2: Requiere que el token JWT tenga el rol 'admin' o 'moderator'.
@roles_required("admin", "moderator")
def create_category():
    """
    Ruta: POST /categories/
    Endpoint para crear una nueva categoría.
    Acceso: Restringido a Admin y Moderador.
    """
    try:
        # 1. Deserialización: Obtiene los datos del cuerpo de la solicitud JSON
        data = request.get_json()
        
        # 2. Lógica de Negocio: Llama al servicio para crear la categoría (incluye validación de nombre único)
        categoria = CategoriaService.create(data)
        
        # 3. Respuesta: Retorna el objeto creado serializado y un código 201 (Created)
        return CategoriaSchema().dump(categoria), 201
    
    # Manejo de errores de validación lanzados desde la capa de Servicios
    except ValidationError as err:
        # Retorna los mensajes de error de Marshmallow con código 400 (Bad Request)
        return {"errors": err.messages}, 400

@categorie_bp.route('/<int:id>', methods=['PUT'])
@jwt_required()
# Seguridad: Restringido únicamente al rol 'admin' para actualizar.
@roles_required("admin")
def update_category(id):
    """
    Ruta: PUT /categories/<id>
    Endpoint para actualizar una categoría por su ID.
    Acceso: Restringido a Admin.
    """
    try:
        # 1. Deserialización: Obtiene los datos
        data = request.get_json()
        
        # 2. Lógica de Negocio: Llama al servicio para actualizar (incluye validación de unicidad)
        categoria = CategoriaService.update(id, data)
        
        # 3. Respuesta: Retorna el objeto actualizado y un código 200 (OK)
        return CategoriaSchema().dump(categoria), 200
    
    # Manejo de errores de validación
    except ValidationError as err:
        return {"errors": err.messages}, 400

@categorie_bp.route('/<int:id>', methods=['DELETE'])
@jwt_required()
# Seguridad: Restringido únicamente al rol 'admin' para eliminar.
@roles_required("admin")
def delete_category(id):
    """
    Ruta: DELETE /categories/<id>
    Endpoint para eliminar una categoría por su ID.
    Acceso: Restringido a Admin.
    """
    # Lógica de Negocio: Llama al servicio para eliminar (lanza 404 si no existe)
    result = CategoriaService.delete(id)
    
    # Respuesta: Retorna el mensaje de éxito del servicio y un código 200 (OK)
    return result, 200