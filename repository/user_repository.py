# Importa la instancia de la base de datos (db) y los modelos User y UserCredentials
from models.models import db, User, UserCredentials 


# ==============================================================================
# Clase UserRepository (Patrón Repository/DAO)
# Encapsula la lógica de acceso a datos (CRUD) para el modelo User y sus credenciales.
# ==============================================================================
class UserRepository:

    # Todos los métodos son estáticos
    
    @staticmethod
    def get_all():
        """
        Recupera todos los usuarios de la base de datos, ordenados por ID ascendente.
        """
        return User.query.order_by(User.id.asc()).all()
    
    @staticmethod
    def get_by_id(user_id):
        """
        Recupera un usuario por su ID. Retorna None si no se encuentra.
        """
        return User.query.get(user_id)

    @staticmethod
    def get_by_id_or_404(user_id):
        """
        Busca un usuario por ID. Si no existe, lanza automáticamente una excepción 
        que Flask manejará como respuesta HTTP 404 (Not Found).
        """
        return User.query.get_or_404(user_id)
    
    @staticmethod
    def update_user(user, data):
        """
        Actualiza los campos 'name' (username) y 'email' de un objeto User existente.
        Solo actualiza los campos que están presentes en el diccionario 'data'.
        """
        if "username" in data:
            user.name = data["username"]
        if "email" in data:
            user.email = data["email"]
            
        db.session.commit() # Persiste los cambios en la DB
        return user
    
    @staticmethod
    def change_rol(user, new_role):
        """
        Modifica el rol de seguridad del usuario.
        Accede al modelo UserCredentials a través de la relación 'credential' 
        definida en el modelo User (User.credential.role).
        """
        # Accede a la columna 'role' del objeto UserCredentials relacionado
        user.credential.role = new_role 
        db.session.commit()
        return user
    
    @staticmethod
    def delete_user(user_id):
        """
        Implementa la eliminación física (Hard Delete) de un usuario.
        Borra el registro de UserCredentials y luego el registro de User.
        Nota: La relación con `ondelete='CASCADE'` en el modelo podría manejar esto
        automáticamente, pero aquí se fuerza la eliminación de ambos objetos.
        """
        user = User.query.get_or_404(user_id) # Asegura que el usuario existe
        
        # Elimina primero las credenciales (si no se usa CASCADE)
        db.session.delete(user.credential) 
        # Elimina el objeto User
        db.session.delete(user)
        
        db.session.commit() # Ejecuta las eliminaciones
        return True
    
    @staticmethod
    def logic_delete (user):
        """
        Implementa la eliminación lógica (Soft Delete) de un usuario.
        Marca 'is_active' como False, manteniendo el registro y su historial.
        """
        user.is_active = False
        db.session.commit()
        return user