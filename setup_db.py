import sqlite3

print("⚙️ Iniciando formateo de la memoria local...")

# 1. Crear conexión (Si el archivo no existe, Python lo fabrica automáticamente)
conexion = sqlite3.connect("aseguradora.db")
cursor = conexion.cursor()

# 2. Fabricar la Tabla de Pólizas (El reemplazo de nuestro Diccionario)
cursor.execute('''
CREATE TABLE IF NOT EXISTS polizas (
    telefono TEXT PRIMARY KEY,
    nombre TEXT,
    estado TEXT,
    cobertura TEXT
)
''')

# 3. Fabricar la Tabla de Auditoría (Para guardar las decisiones de la IA)
cursor.execute('''
CREATE TABLE IF NOT EXISTS auditoria (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    telefono_cliente TEXT,
    mensaje_siniestro TEXT,
    veredicto_ia TEXT,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
''')

# 4. Limpiar datos antiguos e inyectar los clientes de prueba
cursor.execute('DELETE FROM polizas')
cursor.execute("INSERT INTO polizas VALUES ('999123456', 'Juan Pérez', 'ACTIVA', 'TODO_RIESGO')")
cursor.execute("INSERT INTO polizas VALUES ('999888777', 'Carlos Mendoza', 'INACTIVA', 'TERCEROS')")

# 5. Guardar los cambios (Soldar) y cerrar la conexión
conexion.commit()
conexion.close()

print("✅ Base de datos 'aseguradora.db' creada y cargada con éxito.")