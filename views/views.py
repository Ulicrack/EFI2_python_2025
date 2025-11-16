# Importaciones de Flask para rutas, peticiones y respuestas JSON
from flask import Blueprint, request, jsonify
# Importación para manejo de errores de validación de esquemas
from marshmallow import ValidationError
# Importación de Flask-JWT-Extended para crear tokens de acceso
from flask_jwt_extended import create_access_token
# Importación de Passlib (bcrypt) para hasheo seguro de contraseñas
from passlib.hash import bcrypt
# Importación para gestionar la duración del token
from datetime import timedelta
# Importación de Modelos, Esquemas y la instancia de la DB
from models.models import User, UserCredentials 
from schemas.schemas import RegisterSchema, LoginSchema, UserSchema 
from app import db # Se asume que 'db' se importa desde el archivo principal 'app.py'


# ==============================================================================
# Definición del Blueprint
# Agrupa las rutas relacionadas con la autenticación (registro y login).
# ==============================================================================
auth_bp = Blueprint('auth_api', __name__)


@auth_bp.route('/register', methods=['POST'])
def register_user(): 
    """
    Ruta: POST /register
    Endpoint para el registro de nuevos usuarios.
    Lógica: Valida datos, verifica unicidad del email, hashea contraseña, crea
    los registros User y UserCredentials.
    """
    try:
        # 1. Deserialización y Validación: Carga los datos usando RegisterSchema
        data = RegisterSchema().load(request.json)
    except ValidationError as err:
        # Manejo de errores de validación (ej. formato de email incorrecto)
        return {"Error": err.messages}, 400
    
    # 2. Validación de Negocio: Verifica si el email ya está en uso
    if User.query.filter_by(email=data['email']).first():
        return {"Error": "Email en uso"}, 409 # 409 Conflict

    # 3. Seguridad: Hashea la contraseña con bcrypt antes de guardarla
    password_hash = bcrypt.hash(data['password'])

    # 4. Creación de User: Crea el registro en la tabla 'user'
    new_user = User(name=data["username"], email=data['email']) 
    db.session.add(new_user)
    db.session.flush() # Fuerza la obtención del ID autogenerado (new_user.id)

    # 5. Creación de UserCredentials: Crea el registro en la tabla 'user_credentials'
    credentials = UserCredentials(
        user_id=new_user.id,
        password_hash=password_hash,
        role=data['role'] # El rol se define en el registro (debe validarse/restringirse en producción)
    )
    db.session.add(credentials)
    db.session.commit() # Persiste ambos registros en la base de datos

    # 6. Respuesta: Retorna el ID y el objeto User serializado con código 201 (Created)
    return {"message": "Usuario creado", "user_id": new_user.id, "user_details": UserSchema().dump(new_user)}, 201

@auth_bp.route('/login', methods=['POST'])
def login_user(): 
    """
    Ruta: POST /login
    Endpoint para la autenticación y emisión de tokens JWT.
    Lógica: Valida credenciales y crea un token JWT con 'claims' de rol.
    """
    try:
        # 1. Deserialización y Validación: Carga los datos usando LoginSchema
        data = LoginSchema().load(request.json)
    except ValidationError as err:
        return {"errors": err.messages}, 400

    # 2. Búsqueda de Usuario: Busca el usuario por email
    user = User.query.filter_by(email=data["email"]).first()
    
    # 3. Validación de Existencia: Verifica si el usuario o sus credenciales existen
    if not user or not user.credential:
        return {"errors": {"credentials": ["Inválidas"]}}, 401 # 401 Unauthorized
        
    # 4. Verificación de Contraseña: Compara el hash almacenado con la contraseña ingresada
    if not bcrypt.verify(data["password"], user.credential.password_hash):
        return {"errors": {"credentials": ["Inválidas"]}}, 401 # 401 Unauthorized
        
    # 5. Configuración del Token JWT:
    identity = str(user.id) # El 'subject' o identidad principal del token
    additional_claims = {
        "id": user.id,
        "email": user.email,
        "role": user.credential.role,  # El rol se añade como 'claim' para autorización
        "username": user.name
    }
    
    # 6. Creación del Token
    token = create_access_token(
        identity=identity,
        additional_claims=additional_claims,
        # Define la expiración del token (60 minutos)
        expires_delta=timedelta(minutes=60) 
    )
    
    # 7. Respuesta: Retorna el token de acceso en formato JSON con código 200 (OK)
    return jsonify(access_token=token), 200