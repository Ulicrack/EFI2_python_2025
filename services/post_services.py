# Importa la clase de error de Marshmallow, aunque se usa la excepción genérica aquí.
from marshmallow import ValidationError
# Importa el Repositorio de Posts para acceder a la capa de datos.
from repository.post_repository import PostRepository 
# Importa el modelo Post para crear nuevas instancias.
from models.models import Post 


# ==============================================================================
# Clase PostService (Capa de Lógica de Negocio)
# Implementa la lógica CRUD y de validación para el recurso Post.
# ==============================================================================
class PostService: 

    # Se usa __init__ para instanciar el repositorio, aunque los métodos son simples delegaciones.
    def __init__(self):
        """Inicializa la instancia de PostRepository."""
        self.post_repo = PostRepository()
    
    def get_all_post(self):
        """Recupera absolutamente todos los posts (activos e inactivos)."""
        return self.post_repo.get_all()
    
    def get_active_post(self):
        """Recupera solo los posts marcados como activos."""
        return self.post_repo.get_all_active()
    
    def get_by_id(self, post_id):
        """Busca un post por su ID. Retorna el objeto Post o None."""
        return self.post_repo.get_by_id(post_id)
  
    def new_post(self, data, user_id):
        """
        Crea un nuevo post. Incluye validación de existencia de categoría.
        Relación: Depende del modelo Post para la instanciación y del repositorio para la persistencia.
        """
        try:
            # Validación de Negocio: La categoría es obligatoria para la creación del post.
            if not data.get("categoria_id"):
                # Lanza una excepción de Python que se captura abajo
                raise ValueError("Debe indicar una categoría.") 
                
            # Instancia el nuevo objeto Post con los datos recibidos
            new_post = Post(
                title=data.get('title'),
                content=data.get('content'),
                user_id=user_id, # ID del usuario autenticado
                categoria_id=data.get('categoria_id'),
                is_active=True
                )
            
            # Persistencia: Delega el guardado al repositorio
            return self.post_repo.add_post(new_post) 
        
        # Manejo de errores de validación (si vinieran de Marshmallow)
        except ValidationError as error:
            raise error
        # Manejo de otras excepciones (incluida la ValueError anterior)
        except Exception as error:
            raise Exception(f"Error al crear el post: {str(error)}")
    
    def update_post(self, post_id, data):
        """
        Actualiza el título o el contenido de un post existente.
        """
        # 1. Recupera el post
        post = self.get_by_id(post_id)
        
        # 2. Validación de Existencia
        if not post:
            raise ValueError("El post no existe")
            
        # 3. Actualización de campos si están presentes en 'data'
        if 'title' in data:
            post.title = data['title']
        if 'content' in data:
            post.content = data['content']
            
        # 4. Persistencia: Llama al repositorio para confirmar los cambios en la sesión
        self.post_repo.update_post() 
        return post
    
    def delete_post(self, post_id):
        """
        Implementa la eliminación lógica (soft delete) de un post.
        """
        # 1. Recupera el post
        post = self.get_by_id(post_id)
        
        # 2. Validación de Existencia
        if not post:
            raise ValueError("El Post no existe")
            
        # 3. Persistencia: Llama al repositorio para marcar 'is_active=False'
        self.post_repo.logic_delete(post)
        return True
    
    def get_posts_by_category(self, categoria_id):
        """
        Obtiene una lista de posts activos filtrados por categoria_id.
        Lógica: Delegación simple al repositorio.
        """
        return self.post_repo.get_all_catgoryfilter(categoria_id)