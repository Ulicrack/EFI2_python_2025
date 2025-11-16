# Importa el modelo Comment y la instancia de SQLAlchemy (db) desde models.py
# Relación: Dependencia directa del modelo Comment para realizar operaciones CRUD.
from models.models import Comment, db


# ==============================================================================
# Clase CommentRepository (Patrón Repository/DAO)
# Encapsula la lógica de acceso a datos para el modelo Comment.
# ==============================================================================
class CommentRepository:
    
    # Todos los métodos son estáticos
    
    @staticmethod
    def get_by_id(id):
        """
        Recupera un comentario por su ID.
        Lanza un error 404 si no existe.
        """
        return Comment.query.get_or_404(id)

    @staticmethod
    def get_active_by_post(post_id):
        """
        Consulta la DB para obtener todos los comentarios activos (is_active=True)
        asociados a un ID de post específico. Los ordena por fecha de forma descendente.
        """
        return (
            Comment.query
            # Filtra por el ID del post y el estado activo
            .filter_by(post_id=post_id, is_active=True) 
            # Ordena por la fecha de creación, del más nuevo al más antiguo
            .order_by(Comment.date_time.desc()) 
            .all()
        )

    @staticmethod
    def get_all_active():
        """
        Consulta DB para obtener todos los comentarios que están marcados como activos.
        (Útil para una vista de administración o moderación).
        """
        return Comment.query.filter_by(is_active=True).order_by(Comment.id.asc()).all()

    @staticmethod
    def create(content, user_id, post_id):
        """
        Crea, añade y persiste un nuevo comentario en la base de datos.
        Requiere el contenido, el ID del autor y el ID del post al que pertenece.
        """
        comment = Comment(content=content, user_id=user_id, post_id=post_id)
        db.session.add(comment)
        db.session.commit()
        return comment
    
    @staticmethod
    def update_comment():
        """
        Método genérico para confirmar los cambios pendientes en la sesión.
        Se usa en rutas donde el objeto Comment ya fue modificado (ej. cambio de 'content')
        antes de llamar a este repositorio.
        """
        db.session.commit()
        return True

    @staticmethod
    def soft_delete(comment):
        """
        Implementa la eliminación lógica (Soft Delete).
        En lugar de borrar el registro, solo marca 'is_active' como False.
        Esto preserva la integridad referencial y permite auditorías.
        """
        comment.is_active = False # Marca el comentario como inactivo
        db.session.commit()        # Persiste el cambio
        return comment