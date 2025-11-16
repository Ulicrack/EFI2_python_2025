# Importa las clases base y tipos de campo de Marshmallow
from marshmallow import Schema, fields
# Importa los modelos (aunque no se usan directamente aquí, se importan para referencia)
from models.models import User 


# ==============================================================================
# Esquemas de Serialización (Marshmallow)
# Definen cómo los datos se ven al ser enviados (dump) y recibidos (load) por las rutas de la API.
# ==============================================================================

class PostSchema(Schema):
    """
    Esquema para serializar/deserializar objetos Post.
    Define la estructura de un Post al ser devuelto como JSON.
    """
    # Campos que solo se incluyen al enviar datos (dump_only=True)
    id = fields.Int(dump_only=True)
    date_time = fields.DateTime(dump_only=True)
    is_active = fields.Bool(dump_only=True)

    # Campos requeridos para la creación/actualización (por defecto para carga y descarga)
    title = fields.Str(required=True)
    content = fields.Str(required=True)
    
    # Campos que solo se incluyen al recibir datos (load_only=True, ej. IDs para relaciones)
    user_id = fields.Int(load_only=True) 
    categoria_id = fields.Int(load_only=True)
    
    # Serialización de relaciones (Campos Anidados):
    # 'autor' es un objeto User anidado, pero solo se incluye su 'username' y es solo de envío.
    autor = fields.Nested("UserSchema", only=["username"], dump_only=True) 
    # 'categoria' es un objeto Categoria anidado, solo se incluye su 'name'.
    categoria = fields.Nested("CategoriaSchema", only=["name"], dump_only=True) 

class CommentSchema(Schema):
    """
    Esquema para serializar/deserializar objetos Comment.
    """
    id = fields.Int(dump_only=True)
    content = fields.Str(required=True)
    date_time = fields.DateTime(dump_only=True)
    is_active = fields.Bool(dump_only=True)
    
    # IDs de relación que se esperan en la entrada (load_only)
    user_id = fields.Int(load_only=True)
    post_id = fields.Int(load_only=True)
    
    # Serialización de relaciones anidadas para la salida (dump_only)
    autor = fields.Nested("UserSchema", only=["username"], dump_only=True)
    post = fields.Nested("PostSchema", only=["title"], dump_only=True)
    
class UserSchema(Schema):
    """
    Esquema para serializar objetos User.
    """
    id = fields.Int(dump_only=True)
    # 'attribute="name"' mapea el campo 'username' del esquema a la columna 'name' del modelo User.
    username = fields.Str(attribute="name", required=True) 
    email = fields.Email(required=True)
    is_active = fields.Bool(attribute="is_active")
    
    # Campo personalizado que se calcula mediante un método (get_rol)
    rol = fields.Method("get_rol") 

    # Método para obtener el rol del usuario, accediendo al objeto UserCredentials relacionado
    def get_rol(self, obj: User):
        """
        Obtiene el rol de seguridad del objeto User a través de su relación
        con el modelo UserCredentials (obj.credential.role).
        """
        return obj.credential.role
    
class RegisterSchema(Schema):
    """
    Esquema de validación para la entrada de datos al registrar un nuevo usuario.
    """
    username = fields.Str(required=True)
    email = fields.Email(required=True)
    # La contraseña solo se recibe (load_only) y nunca se incluye en la respuesta JSON.
    password = fields.Str(required=True, load_only=True) 
    # El rol solo se recibe (load_only) para ser configurado en el backend, no se devuelve.
    role = fields.Str(load_only=True)

class LoginSchema(Schema):
    """
    Esquema de validación para la entrada de datos al iniciar sesión.
    """
    email = fields.Email(required=True)
    # La contraseña solo se recibe (load_only).
    password = fields.Str(required=True, load_only=True)

class CategoriaSchema(Schema):
    """
    Esquema para serializar/deserializar objetos Categoria.
    """
    id = fields.Int(dump_only=True)
    name = fields.Str(required=True)
    
    # Relación anidada: incluye una lista de Posts que pertenecen a esta categoría.
    # 'many=True' indica que es una lista.
    # 'exclude=("categoria",)' previene recursión infinita (Post.categoria --> Categoria.posts --> Post.categoria...)
    posts = fields.Nested("PostSchema", many=True, exclude=("categoria",), dump_only=True)