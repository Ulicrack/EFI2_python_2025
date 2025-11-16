# Importa el Repositorio de Usuarios para acceder a la capa de datos
from repository.user_repository import UserRepository 
# Importa el Esquema de Usuario para validación y serialización
from schemas.schemas import UserSchema 
# Importa la clase de error de Marshmallow para manejar errores de validación
from marshmallow import ValidationError 


# ==============================================================================
# Clase UserService (Capa de Lógica de Negocio)
# Implementa la lógica CRUD y de seguridad para el recurso User.
# ==============================================================================
class UserService: 

    def __init__(self):
        """Inicializa la instancia del UserRepository."""
        self.user_repository = UserRepository()

    def get_all_users(self):
        """Recupera la lista de todos los usuarios (delegación simple)."""
        return self.user_repository.get_all() 
    
    def get_user_details(self, user_id): 
        """
        Recupera los detalles de un usuario.
        Lógica: Utiliza el método que lanza 404 si el usuario no existe,
        asegurando una respuesta clara para el cliente de la API.
        """
        user = self.user_repository.get_by_id_or_404(user_id) 
        return user
    
    def update_user_profile(self, user_id, user_data): 
        """
        Actualiza el perfil de un usuario (nombre, email).
        """
        # 1. Deserialización y Validación Parcial: 
        # Carga y valida los datos de entrada usando UserSchema. 
        # 'partial=True' permite enviar solo un subconjunto de campos.
        data = UserSchema(partial=True).load(user_data) 
        
        # 2. Validación de Existencia: Asegura que el usuario existe.
        user = self.user_repository.get_by_id_or_404(user_id)
        
        # 3. Persistencia: Llama al repositorio para aplicar los cambios en la DB.
        updated_user = self.user_repository.update_user(user, data) 
        return updated_user
    
    def change_role (self, user_id, role_data):
        """
        Cambia el rol de seguridad de un usuario (solo para administradores).
        Incluye validación estricta de los roles permitidos.
        """
        new_role = role_data.get("role")
        
        # 1. Validación de Negocio: Comprueba que el rol sea uno de los permitidos
        if new_role not in ["user", "moderator", "admin"]:
            # Lanza una excepción si el rol es inválido
            raise ValueError(f"Rol inválido: '{new_role}'. Los roles permitidos son: user, moderator, admin.")
            
        # 2. Validación de Existencia: Busca el usuario.
        user = self.user_repository.get_by_id_or_404(user_id)
        
        # 3. Persistencia: Llama al repositorio para actualizar el rol en UserCredentials.
        update_user = self.user_repository.change_rol(user, new_role)
        return update_user
    
    def softdelete_user(self, user_id):
        """
        Implementa la eliminación lógica (Soft Delete) del usuario (is_active=False).
        """
        # 1. Recupera el usuario (usando get_by_id, que retorna None si no existe)
        user = self.user_repository.get_by_id(user_id)
        
        # 2. Validación de Existencia (manejo manual de la no-existencia)
        if not user:
            raise ValueError("El usuario no existe")
            
        # 3. Persistencia: Llama al repositorio para marcar como inactivo.
        self.user_repository.logic_delete(user)
        return True
    
    def delete_user(self, user_id):
        """
        Implementa la eliminación física (Hard Delete) del usuario.
        Lógica: Delegación simple al repositorio.
        """
        return self.user_repository.delete_user(user_id)