# Importa la instancia de la base de datos (db) y el modelo Post desde models.py
# Relación: Dependencia directa del modelo Post para todas las operaciones.
from models.models import db, Post


# ==============================================================================
# Clase PostRepository (Patrón Repository/DAO)
# Encapsula la lógica de acceso a datos (CRUD) para el modelo Post.
# ==============================================================================
class PostRepository:

    # Todos los métodos son estáticos
    
    @staticmethod
    def get_all():
        """
        Recupera absolutamente todos los posts de la base de datos, 
        incluyendo aquellos marcados como inactivos (is_active=False).
        Ordena por ID ascendente.
        """
        return Post.query.order_by(Post.id.asc()).all()
    
    @staticmethod
    def get_all_active():
        """
        Recupera todos los posts que están marcados como activos (is_active=True).
        Esto es lo que se mostraría a los usuarios finales normalmente.
        """
        return Post.query.filter_by(is_active=True).all()
    
    @staticmethod
    def get_all_catgoryfilter(categoria_id):
        """
        Recupera posts activos, filtrados por un ID de categoría específico.
        Permite mostrar posts dentro de una categoría concreta.
        """
        return Post.query.filter_by(is_active=True, categoria_id=categoria_id).all()
    
    @staticmethod
    def get_by_id(id):
        """
        Recupera un post por su ID. No lanza 404 automáticamente (retorna None si no existe).
        """
        return Post.query.get(id)
    
    @staticmethod
    def add_post(new_post):
        """
        Añade un nuevo objeto Post (ya instanciado) a la sesión y lo persiste en la DB.
        """
        db.session.add(new_post)
        db.session.commit()
        return new_post
    
    @staticmethod
    def update_post():
        """
        Método genérico para confirmar cualquier cambio pendiente en un objeto Post 
        que ya ha sido modificado en la sesión (ej. cambio de título o contenido).
        """
        db.session.commit()

    @staticmethod
    def logic_delete (post):
        """
        Implementa la eliminación lógica (Soft Delete). 
        Marca el post como inactivo sin borrar el registro de la DB.
        """
        post.is_active = False # Cambia el estado a inactivo
        db.session.commit()
        return post
    
    @staticmethod
    def delete(post):
        """
        Implementa la eliminación física (Hard Delete). 
        Borra permanentemente el post de la base de datos.
        """
        db.session.delete(post)
        db.session.commit()
        return True