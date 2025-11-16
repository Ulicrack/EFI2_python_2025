# Importa la clase de error de Marshmallow para manejar errores de validación
from marshmallow import ValidationError
# Importa los repositorios necesarios para interactuar con la capa de datos
from repository.comment_repository import CommentRepository
from repository.post_repository import PostRepository 


# ==============================================================================
# Clase CommentService (Capa de Lógica de Negocio)
# Contiene la lógica para gestionar los comentarios, incluyendo validación y coordinación con el repositorio de Posts.
# ==============================================================================
class CommentService:
     
    # Todos los métodos son estáticos
     
    @staticmethod
    def get_comments_by_post(post_id):
        """
        Recupera todos los comentarios activos de un post específico.
        """
        # 1. Validación de Existencia: Comprueba que el post exista. 
        # Si no existe, PostRepository.get_by_id lanza un 404 (si está implementado con get_or_404).
        PostRepository.get_by_id(post_id) 
        
        # 2. Delegación: Llama al repositorio para obtener los comentarios activos.
        return CommentRepository.get_active_by_post(post_id)

    @staticmethod
    def get_all_active_comments():
        """
        Obtiene una lista de todos los comentarios activos (usado para moderación o estadísticas).
        Lógica: Delegación simple al repositorio.
        """
        return CommentRepository.get_all_active()
    
    @staticmethod
    def create_comment(post_id, user_id, data):
        """
        Crea un nuevo comentario para un post. Incluye validación del contenido.
        """
        # 1. Validación de Existencia: Asegura que el post de destino exista.
        PostRepository.get_by_id(post_id)
        
        # 2. Obtiene y limpia el contenido
        content = data.get("content", "").strip()
        
        # 3. Validación de Contenido: El comentario no puede estar vacío.
        if not content:
            raise ValidationError({"content": "El comentario no puede estar vacío"})
            
        # 4. Persistencia: Llama al repositorio para crear y guardar el comentario.
        comment = CommentRepository.create(content, user_id, post_id)
        return comment

    @staticmethod
    def update_comment(id, data):
        """
        Actualiza el contenido de un comentario.
        """
        # 1. Validación de Existencia: Busca el comentario (get_by_id puede lanzar 404).
        comment = CommentRepository.get_by_id(id) 
        
        # 2. Obtiene y limpia el nuevo contenido
        content = data.get("content", "").strip()
        
        # 3. Validación de Contenido: El comentario no puede estar vacío.
        if not content:
            raise ValidationError({"content": "El comentario no puede estar vacío"})
            
        # 4. Actualización del objeto: Modifica el objeto Python.
        comment.content = content       
        
        # 5. Persistencia: Llama al repositorio para guardar los cambios en la DB.
        CommentRepository.update_comment() 
        return comment 
        
    @staticmethod
    def delete_comment(id):
        """
        Implementa la eliminación lógica (soft delete) de un comentario.
        Incluye validación para evitar doble eliminación.
        """
        # 1. Validación de Existencia: Busca el comentario.
        comment = CommentRepository.get_by_id(id)
        
        # 2. Validación de Negocio: Evita eliminar si ya está inactivo.
        if not comment.is_active:
            raise ValidationError({"error": "El comentario ya fue eliminado"})
            
        # 3. Persistencia: Llama al repositorio para marcar como inactivo.
        CommentRepository.soft_delete(comment)
        
        # 4. Retorna mensaje de éxito.
        return {"message": "Comentario eliminado correctamente"}