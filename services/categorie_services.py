# Importa el Repositorio de Categorías para acceder a la capa de datos
from repository.categorie_repository import CategoriaRepository 
# Importa la clase de error de Marshmallow para manejar errores de validación
from marshmallow import ValidationError 


# ==============================================================================
# Clase CategoriaService (Capa de Lógica de Negocio)
# Contiene la lógica necesaria para manejar las operaciones del modelo Categoria, como validaciones de unicidad y formato.
# ==============================================================================
class CategoriaService:
    
    # Todos los métodos son estáticos
    
    @staticmethod
    def list_all(): 
        """
        Recupera todas las categorías a través del repositorio.
        Lógica: Simplemente delega la consulta a la capa de datos.
        """
        return CategoriaRepository.get_all()

    @staticmethod
    def create(data):
        """
        Crea una nueva categoría aplicando validaciones de negocio.
        """
        # 1. Obtiene y limpia el nombre de los datos de entrada
        name = data.get("name", "").strip() 
        
        # 2. Validación: El nombre no puede estar vacío (validación de formato)
        if not name:
            raise ValidationError({"name": "El nombre no puede estar vacío"})
            
        # 3. Validación: El nombre debe ser único (validación de unicidad de negocio)
        if CategoriaRepository.get_by_name(name): 
            raise ValidationError({"name": "Ya existe una agrupación con ese nombre"})
            
        # 4. Persistencia: Si las validaciones son exitosas, llama al repositorio para crearla
        return CategoriaRepository.create(name)

    @staticmethod
    def update(id, data): 
        """
        Actualiza una categoría existente, aplicando validaciones.
        """
        # 1. Asegura que la categoría existe (get_by_id lanza 404 si no existe)
        categoria = CategoriaRepository.get_by_id(id) 
        
        # 2. Obtiene y limpia el nuevo nombre
        name = data.get("name", "").strip()
        
        # 3. Validación: El nombre no puede estar vacío
        if not name:
            raise ValidationError({"name": "El nombre no puede estar vacío"})
            
        # 4. Validación de unicidad para la actualización:
        # Busca si ya existe otra categoría con el nuevo nombre
        existente = CategoriaRepository.get_by_name(name)
        # Si existe OTRA categoría con ese nombre (existente.id != id), lanza error
        if existente and existente.id != id: 
            raise ValidationError({"name": "Ya existe otra agrupación con ese nombre"})
            
        # 5. Persistencia: Si es válido, llama al repositorio para actualizar
        return CategoriaRepository.update(categoria, name)

    @staticmethod
    def delete(id):
        """
        Elimina una categoría por ID.
        Lógica: Simplemente delega las operaciones al repositorio.
        """
        # 1. Busca la categoría para asegurar que existe
        categoria = CategoriaRepository.get_by_id(id)
        # 2. Llama al repositorio para la eliminación física
        CategoriaRepository.delete(categoria)
        # 3. Retorna mensaje de éxito
        return {"message": "Categoría eliminada correctamente"}