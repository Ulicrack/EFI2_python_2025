# Importa la instancia de la base de datos (db) y los modelos necesarios para contar registros
from models.models import db, User, Post, Comment
# Importa datetime, timedelta y timezone para cálculos basados en el tiempo
from datetime import datetime, timedelta, timezone


# ==============================================================================
# Clase StatsRepository (Patrón Repository/DAO para Métricas)
# Implementa métodos para obtener métricas y conteos directos de la BD.
# Relación: Proporciona la capa de datos para las rutas de estadísticas (ej. dashboard de administrador).
# ==============================================================================
class StatsRepository:
    """Implementa métodos para obtener métricas y conteos directos de la BD."""

    # Todos los métodos son estáticos

    @staticmethod
    def count_users():
        """
        Cuenta el total de usuarios que están marcados como activos (is_active=True).
        """
        return User.query.filter_by(is_active=True).count()

    @staticmethod
    def count_posts():
        """
        Cuenta el total de posts que están marcados como activos (is_active=True).
        """
        return Post.query.filter_by(is_active=True).count()

    @staticmethod
    def count_comments():
        """
        Cuenta el total de comentarios que están marcados como activos (is_active=True).
        """
        return Comment.query.filter_by(is_active=True).count()

    @staticmethod
    def count_posts_last_week():
        """
        Cuenta los posts creados en los últimos 7 días.
        Utiliza 'datetime' y 'timedelta' para calcular la fecha de hace una semana,
        y filtra los posts cuya fecha de creación es igual o posterior a esa.
        """
        # Calcula la marca de tiempo exacta de hace 7 días en UTC
        one_week_ago = datetime.now(timezone.utc) - timedelta(days=7) 
        
        # Filtra los posts donde la fecha del post es mayor o igual a la fecha calculada
        return Post.query.filter(Post.date_time >= one_week_ago).count()

    @staticmethod
    def count_comments_last_week():
        """
        Cuenta los comentarios creados en los últimos 7 días.
        Similar al conteo de posts, pero aplicado al modelo Comment.
        """
        # Calcula la marca de tiempo de hace 7 días en UTC
        one_week_ago = datetime.now(timezone.utc) - timedelta(days=7) 
        
        # Filtra los comentarios cuya fecha de creación es mayor o igual a la fecha calculada
        return Comment.query.filter(Comment.date_time >= one_week_ago).count()