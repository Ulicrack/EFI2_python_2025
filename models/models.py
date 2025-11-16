# Importa la extensión para Flask que facilita el uso de SQLAlchemy
from flask_sqlalchemy import SQLAlchemy
# Importa 'datetime' y 'timezone' para manejar marcas de tiempo con zona horaria (UTC)
from datetime import datetime, timezone 

# Inicializa la instancia de SQLAlchemy. Esta variable se asociará a la aplicación Flask más tarde.
db = SQLAlchemy()


# ==============================================================================
# Modelo User: Representa a los usuarios de la aplicación
# Relación: Tabla principal con relaciones 1-a-Muchos con Post y Comment
# ==============================================================================
class User(db.Model):
    __tablename__ = 'user' # Nombre de la tabla en la base de datos
    
    # Columnas de la tabla
    id = db.Column(db.Integer, primary_key=True) # Clave primaria autoincrementable
    name = db.Column(db.String(100), nullable=False, unique = True) # Nombre de usuario, debe ser único
    email = db.Column(db.String(100), nullable=False, unique=True) # Email del usuario, debe ser único
    is_active = db.Column(db.Boolean, default=True) # Indica si el usuario está activo (Soft Delete)
    
    # Relaciones (Relación 1-a-Muchos: Un usuario puede tener muchos posts y comentarios)
    # 'backref' crea un atributo en el modelo relacionado para acceder al objeto User
    posts = db.relationship('Post', backref='author_of_posts', lazy=True)
    comments = db.relationship('Comment', backref='user_comments', lazy=True)
    
    # Método para representación en string (útil para debug)
    def __str__(self):
        return self.name

# ==============================================================================
# Modelo Post: Representa las publicaciones hechas por los usuarios
# Relación: Mucho-a-1 con User y Mucho-a-1 con Categoria
# ==============================================================================
class Post(db.Model):
    __tablename__ = 'post'
    
    # Columnas
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    content = db.Column(db.Text, nullable=False)
    # Fecha y hora de creación, se usa UTC para consistencia global
    date_time = db.Column(db.DateTime, nullable=False, default=datetime.now(timezone.utc))  
    
    # Clave Foránea a la tabla 'user' (Mucho-a-1: Muchos posts pertenecen a un User)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    # Definición de la relación: permite acceder al objeto User completo desde un Post
    user = db.relationship(
        'User',
        backref = 'posts_authored', # Crea 'posts_authored' en el modelo User
        lazy = True
    )
    is_active = db.Column(db.Boolean, default=True) # Soft Delete para posts
    
    # Clave Foránea a la tabla 'categoria' (Puede ser nula si el post no tiene categoría)
    categoria_id = db.Column(db.Integer, db.ForeignKey('categoria.id'), nullable=True)
    # Definición de la relación con Categoria
    categoria = db.relationship(
        'Categoria',
        backref = 'posts', # Crea 'posts' en el modelo Categoria
        lazy = True
    )

    def __str__(self):
        return self.title

# ==============================================================================
# Modelo Comment: Representa los comentarios en los posts
# Relación: Mucho-a-1 con User y Mucho-a-1 con Post
# ==============================================================================
class Comment(db.Model):
    __tablename__ = 'comment'
    
    # Columnas
    id = db.Column(db.Integer, primary_key=True)
    content = db.Column(db.Text, nullable=False)
    date_time = db.Column(db.DateTime, nullable=False, default=datetime.now(timezone.utc))
    
    # Claves Foráneas
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False)
    
    # Relación con User (el autor del comentario)
    user = db.relationship(
        'User', 
        backref='comments_given', 
        lazy=True,
        foreign_keys=[user_id] # Especifica la FK para evitar ambigüedades
    )
    # Relación con Post (el post comentado)
    post = db.relationship(
        'Post', 
        backref='comments', # Permite acceder a los comentarios desde el Post
        lazy=True,
        foreign_keys=[post_id] # Especifica la FK
    )
    is_active = db.Column(db.Boolean, default=True) # Soft Delete para comentarios

    def __str__(self):
        return f"Comment by {self.user.name} on post {self.post.title}"
    
# ==============================================================================
# Modelo Categoria: Para clasificar los posts
# Relación: 1-a-Muchos con Post
# ==============================================================================
class Categoria(db.Model):
    __tablename__ = 'categoria'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    # La relación con Post está definida en el modelo Post ('backref = 'posts'')
    
    def __str__(self):
        return self.name

# ==============================================================================
# Modelo UserCredentials: Almacena credenciales y roles por seguridad
# Relación: 1-a-1 con User (Separación de responsabilidades: datos públicos vs. sensibles)
# ==============================================================================
class UserCredentials(db.Model):
    __tablename__ = "user_credentials"
    
    id = db.Column(db.Integer, primary_key=True)
    # Clave Foránea ÚNICA: garantiza la relación 1-a-1 con 'user'.
    # ondelete='CASCADE' asegura que si el User es borrado, sus credenciales también lo serán.
    user_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id', ondelete='CASCADE'),
        nullable=False,
        unique=True
    )
    password_hash = db.Column(db.String(512), nullable=False) # Almacena el hash seguro de la contraseña
    role = db.Column(db.String(100), default='user') # Define el rol de seguridad del usuario ('admin', 'moderator', 'user')
    
    # Relación con User
    user = db.relationship(
        'User',
        # backref: 'credential' es el atributo en User. uselist=False indica la relación 1-a-1.
        # cascade='all, delete': Propaga operaciones, incluyendo el borrado.
        backref=db.backref('credential', uselist=False, cascade='all, delete'), 
        lazy=True,
        foreign_keys=[user_id]
    )