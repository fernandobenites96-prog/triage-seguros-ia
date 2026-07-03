import streamlit as st
import sqlite3
from groq import Groq
import json

# 1. Configuración del "Panel Frontal"
st.set_page_config(page_title="Triage Automático - Rimac", page_icon="🛡️", layout="centered")

st.title("🛡️ Portal de Emergencias Vehiculares")
st.subheader("Evaluación automatizada mediante Inteligencia Artificial")

# Extrayendo la llave desde la caja fuerte de la nube
API_KEY = st.secrets["GROQ_API_KEY"]

# 2. Creación del Formulario (Los sensores de entrada)
with st.form("formulario_siniestro"):
    st.markdown("**Ingrese los datos del reporte:**")
    telefono_input = st.text_input("Número de Teléfono Registrado (Ej: 999123456):")
    mensaje_input = st.text_area("Describa el siniestro (¿Qué ocurrió?):", height=100)
    
    # Botón de encendido del circuito
    boton_enviar = st.form_submit_button("Evaluar Siniestro", type="primary")

# 3. Lógica que se ejecuta al presionar el botón
if boton_enviar:
    if not telefono_input or not mensaje_input:
        st.warning("⚠️ Por favor, complete ambos campos para iniciar la evaluación.")
    else:
        with st.spinner("📡 Consultando base de datos y procesando con IA..."):
            
           # Conexión a nuestra memoria física
            conexion = sqlite3.connect("aseguradora.db")
            cursor = conexion.cursor()
            
            # --- CIRCUITO DE AUTO-ARRANQUE PARA LA NUBE ---
            # Fabricar las tablas si el servidor es nuevo
            cursor.execute('CREATE TABLE IF NOT EXISTS polizas (telefono TEXT, nombre TEXT, estado TEXT, cobertura TEXT)')
            cursor.execute('CREATE TABLE IF NOT EXISTS auditoria (id INTEGER PRIMARY KEY AUTOINCREMENT, telefono_cliente TEXT, mensaje_siniestro TEXT, veredicto_ia TEXT)')
            
            # Inyectar al cliente de prueba si la memoria está vacía
            cursor.execute("SELECT COUNT(*) FROM polizas")
            if cursor.fetchone()[0] == 0:
                cursor.execute("INSERT INTO polizas VALUES ('999123456', 'Juan Pérez', 'ACTIVA', 'TODO_RIESGO')")
                conexion.commit()
            # ----------------------------------------------
            
            # Buscar cliente
            cursor.execute("SELECT nombre, estado, cobertura FROM polizas WHERE telefono = ?", (telefono_input,))
            resultado_db = cursor.fetchone()
            
            if not resultado_db:
                st.error("❌ Cliente no encontrado en el sistema operativo.")
            else:
                # Cliente encontrado, preparamos datos
                datos_cliente = {
                    "nombre": resultado_db[0],
                    "estado": resultado_db[1],
                    "cobertura": resultado_db[2]
                }
                
                # El Prompt para el procesador
                instrucciones = f"""
                Eres un Agente Experto en Triage de Seguros para la empresa Rimac.
                Información de BD corporativa: {json.dumps(datos_cliente)}
                Mensaje del cliente: "{mensaje_input}"
                Reglas:
                1. Si Póliza es INACTIVA, rechaza el caso.
                2. Si es ACTIVA:
                   - Daño menor (rasguños, abolladuras leves): Aprueba 'Fast-Track'.
                   - Daño mayor (motor, heridos, destrucción): Deriva a 'Perito Humano'.
                Escribe tu veredicto final, acción y justificación.
                """
                
                try:
                    # Enviar a Groq
                    cliente_ia = Groq(api_key=API_KEY)
                    respuesta = cliente_ia.chat.completions.create(
                        messages=[{"role": "user", "content": instrucciones}],
                        model="llama-3.1-8b-instant",
                    )
                    veredicto_final = respuesta.choices[0].message.content
                    
                    # Imprimir el resultado en la pantalla web
                    st.success("✅ Evaluación completada con éxito.")
                    st.info(f"**Cliente:** {datos_cliente['nombre']} | **Póliza:** {datos_cliente['estado']}")
                    st.markdown(veredicto_final)
                    
                    # Guardar auditoría permanentemente
                    cursor.execute('''
                    INSERT INTO auditoria (telefono_cliente, mensaje_siniestro, veredicto_ia) 
                    VALUES (?, ?, ?)
                    ''', (telefono_input, mensaje_input, veredicto_final))
                    conexion.commit()
                    
                except Exception as e:
                    st.error(f"Error de comunicación con el procesador de IA: {e}")
            
            conexion.close()