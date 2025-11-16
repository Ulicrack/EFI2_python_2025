# Importa el modelo Categoria y la instancia de SQLAlchemy (db) desde models.py
# Relación: Dependencia directa del modelo Categoria para realizar operaciones CRUD.
from models.models import Categoria, db


# ==============================================================================
# Clase CategoriaRepository (Patrón Repository/DAO)
# Encapsula toda la lógica de acceso a datos para el modelo Categoria.
# Esto separa las preocupaciones (Separation of Concerns): la lógica de negocio (en las vistas) no necesita saber cómo se consultan los datos.
# ==============================================================================
class CategoriaRepository:
    
    # Todos los métodos son estáticos (no requieren una instancia de la clase)
    
    @staticmethod
    def get_all():
        """
        Recupera todas las categorías de la base de datos, ordenadas por ID ascendente.
        """
        # Utiliza el objeto 'Categoria.query' proporcionado por SQLAlchemy
        return Categoria.query.order_by(Categoria.id.asc()).all()

    @staticmethod
    def get_by_id(id):
        """
        Recupera una categoría por su ID.
        Si la categoría no existe, automáticamente lanza un error 404 (Not Found).
        """
        return Categoria.query.get_or_404(id)

    @staticmethod
    def get_by_name(name):
        """
        Busca una categoría por su nombre. Retorna el primer resultado encontrado.
        """
        return Categoria.query.filter_by(name=name).first()

    @staticmethod
    def create(name):
        """
        Crea un nuevo objeto Categoria, lo añade a la sesión y lo persiste en la DB.
        """
        categoria = Categoria(name=name)
        db.session.add(categoria) # Añade la nueva instancia a la sesión
        db.session.commit()      # Guarda los cambios en la base de datos
        return categoria         # Retorna el objeto creado

    @staticmethod
    def update(categoria, name):
        """
        Actualiza el nombre de un objeto Categoria existente y persiste el cambio.
        Nota: Recibe el objeto 'categoria' ya cargado/existente como argumento.
        """
        categoria.name = name
        db.session.commit() # Persiste la modificación
        return categoria

    @staticmethod
    def delete(categoria):
        """
        Elimina un objeto Categoria de la base de datos.
        """
        db.session.delete(categoria) # Marca el objeto para ser eliminado
        db.session.commit()          # Ejecuta la eliminación en la base de datos