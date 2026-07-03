import sqlite3
from groq import Groq
import json

# 1. Autenticación con el procesador LPU
API_KEY = "LLAVE_FALSA_DE_SEGURIDAD"
cliente_ia = Groq(api_key=API_KEY)

# 2. Señales de entrada
telefono_ingresado = "999123456"
mensaje_siniestro = "Hola, acabo de raspar mi parachoques estacionando el auto. Mi teléfono es 999123456."

# 3. Conexión a la Base de Datos Local
conexion = sqlite3.connect("aseguradora.db")
cursor = conexion.cursor()

print("🔍 Buscando cliente en la base de datos física...")
# Buscar al cliente usando SQL (Lenguaje de Consulta Estructurado)
cursor.execute("SELECT nombre, estado, cobertura FROM polizas WHERE telefono = ?", (telefono_ingresado,))
resultado_db = cursor.fetchone()

# Lógica de ruteo si el cliente existe o no
if resultado_db:
    # Transformamos la fila de la base de datos a un formato legible para la IA
    datos_cliente = {
        "nombre": resultado_db[0],
        "estado": resultado_db[1],
        "cobertura": resultado_db[2]
    }
else:
    datos_cliente = "Cliente no encontrado en el sistema."

# 4. El Prompt (Reglas de Negocio)
instrucciones = f"""
Eres un Agente Experto en Triage de Seguros para la empresa Rimac.
Aquí tienes la información extraída de la base de datos corporativa: {json.dumps(datos_cliente)}

Mensaje de emergencia del cliente: "{mensaje_siniestro}"

Tus reglas de negocio son estrictas:
1. Verifica el estado de la póliza. Si está INACTIVA, rechaza el caso educadamente.
2. Si la póliza está ACTIVA, evalúa la gravedad:
   - Daño menor (rasguños, parachoques): Aprueba automáticamente vía 'Fast-Track'.
   - Daño mayor (motor, heridos): Deriva a un 'Perito Humano'.

Escribe tu veredicto final, la acción a tomar y una breve justificación.
"""

print("⚡ Enviando trama de datos a Groq (LLaMA 3.1)...")
# 5. La llamada al Endpoint
respuesta = cliente_ia.chat.completions.create(
    messages=[{"role": "user", "content": instrucciones}],
    model="llama-3.1-8b-instant",
)

veredicto_final = respuesta.choices[0].message.content

print("\n--------------------------------------------------")
print("🤖 Veredicto del Agente IA:")
print(veredicto_final)
print("--------------------------------------------------")

# 6. Trazabilidad: Guardar el veredicto en el Log de Auditoría
print("\n💾 Guardando registro de auditoría en la base de datos...")
cursor.execute('''
INSERT INTO auditoria (telefono_cliente, mensaje_siniestro, veredicto_ia)
VALUES (?, ?, ?)
''', (telefono_ingresado, mensaje_siniestro, veredicto_final))

conexion.commit()
conexion.close()
print("✅ Caso cerrado y auditado correctamente.")