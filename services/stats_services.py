# Importa el Repositorio de Estadísticas para acceder a la capa de datos
from repository.stats_repository import StatsRepository


# ==============================================================================
# Clase StatsService (Capa de Lógica de Negocio/Agregación)
# Contiene la lógica para calcular y agrupar las estadísticas de la aplicación basándose en los roles de usuario.
# ==============================================================================
class StatsService: 
    
    # Todos los métodos son estáticos
    
    @staticmethod
    def get_general_stats():
        """
        Calcula las estadísticas básicas disponibles para todos (moderadores y admins).
        Lógica: Simplemente delega los conteos a la capa del repositorio y los estructura.
        """
        return {
            "total_users": StatsRepository.count_users(),      # Llama al repositorio para el conteo de usuarios activos
            "total_posts": StatsRepository.count_posts(),      # Llama al repositorio para el conteo de posts activos
            "total_comments": StatsRepository.count_comments(),# Llama al repositorio para el conteo de comentarios activos
        }

    @staticmethod
    def get_admin_only_stats():
        """
        Calcula estadísticas avanzadas o sensibles, restringidas al rol 'admin'.
        Lógica: Delega los conteos basados en tiempo al repositorio.
        """
        return {
            "posts_last_week": StatsRepository.count_posts_last_week(),   # Conteo de posts en los últimos 7 días
            "comments_last_week": StatsRepository.count_comments_last_week(), # Conteo de comentarios en los últimos 7 días
        }

    @staticmethod
    def get_stats_for_role(role): 
        """
        Método de coordinación principal: Recopila y combina las estadísticas
        basándose en el rol de seguridad del usuario autenticado.
        """
        # 1. Obtiene siempre las estadísticas generales
        stats = StatsService.get_general_stats()
        
        # 2. Lógica de Negocio/Autorización: Si el rol es 'admin', añade las estadísticas avanzadas.
        if role == "admin":
            # Usa el método 'update' del diccionario para añadir las claves y valores adicionales
            stats.update(StatsService.get_admin_only_stats())
            
        # 3. Retorna el diccionario de estadísticas final
        return stats