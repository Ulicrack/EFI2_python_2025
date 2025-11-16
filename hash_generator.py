# ==============================================================================
# Script de Utilidad: Generador de Hashes Seguros con bcrypt
# Propósito: Generar hashes de contraseñas de prueba para la inicialización segura de la base de datos (DB Seeding).
# Relación: No es parte del código de producción de la API, sino una herramienta auxiliar.
# ==============================================================================

# Importa las funciones clave de la librería bcrypt
from bcrypt import hashpw, gensalt

# Lista de contraseñas de texto plano que se quieren hashear
NEW_PASSWORDS = [
    "lautaropass", "mariapass", "sofiapass", "nicolaspass", "matiaspass", 
    "santiago123", "laura123", "paula123", 
    "franciscopass1", "tomaspass2"
]

print("\n--- Hashes Generados ---")
hashes = []
# Itera sobre cada contraseña en la lista
for p in NEW_PASSWORDS:
    # 1. Genera un "salt" (valor aleatorio) único para aumentar la seguridad del hash
    salt = gensalt()
    
    # 2. Hashea la contraseña usando el salt generado:
    #    - p.encode('utf-8'): Convierte la contraseña a bytes (necesario para bcrypt)
    #    - gensalt(): Proporciona el salt (factor aleatorio)
    #    - hashpw(...).decode('utf-8'): Realiza el hasheo y convierte el resultado a string
    hashed_password = hashpw(p.encode('utf-8'), salt).decode('utf-8')
    
    hashes.append(hashed_password)
    # Muestra el resultado por consola
    print(f"Contraseña: {p} -> Hash: {hashed_password}")
print("------------------------\n")