import streamlit as st
import pandas as pd
import json
import time
import sys

# Configuración de la página
st.set_page_config(page_title="FlashCart Pro", layout="wide", page_icon="⚡")

st.title("⚡ FlashCart Pro: Motor NoSQL en Memoria")
st.markdown("""
Simulador de base de datos **Clave-Valor** de alto rendimiento.
* **Caso de Uso:** Gestión de sesiones y carritos de compra.
* **Tecnología:** Almacenamiento en RAM (Session State) con TTL (Time To Live).
""")

# --- 1. Inicialización del Almacén (Prompt 1) ---
if 'kv_store' not in st.session_state:
    st.session_state['kv_store'] = {}

# Función auxiliar para calcular tamaño en bytes (Prompt 3)
def get_size(obj):
    return sys.getsizeof(json.dumps(obj))

# --- Sidebar: Controles y Limpieza (Prompt 2) ---
with st.sidebar:
    st.header("⚙️ Panel de Control")
    
    # Botón de Limpieza TTL
    if st.button("🧹 Ejecutar Limpieza TTL (>60s)", type="primary"):
        current_time = time.time()
        keys_to_delete = []
        
        # Identificar claves expiradas
        for key, data in st.session_state['kv_store'].items():
            if current_time - data['timestamp'] > 60:
                keys_to_delete.append(key)
        
        # Borrar claves
        for key in keys_to_delete:
            del st.session_state['kv_store'][key]
            
        if keys_to_delete:
            st.success(f"Se eliminaron {len(keys_to_delete)} sesiones expiradas.")
        else:
            st.info("No hay sesiones expiradas para limpiar.")

# --- Área Principal: Operaciones SET y GET ---
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📝 Guardar Datos (SET)")
    with st.form("set_form"):
        key_input = st.text_input("Clave (ID Cliente)", placeholder="user_123")
        
        # JSON de ejemplo para facilitar la carga
        default_json = {
            "items": [
                {"id": "prod_1", "nombre": "Zapatillas", "precio": 50},
                {"id": "prod_2", "nombre": "Calcetines", "precio": 5}
            ],
            "total": 55,
            "currency": "EUR"
        }
        
        value_input = st.text_area("Valor (JSON del Carrito)", 
                                   value=json.dumps(default_json, indent=2), 
                                   height=200)
        
        submitted = st.form_submit_button("Guardar en Memoria")
        
        if submitted and key_input:
            try:
                json_value = json.loads(value_input)
                # Guardamos: Valor + Timestamp actual (Prompt 2)
                st.session_state['kv_store'][key_input] = {
                    "value": json_value,
                    "timestamp": time.time()
                }
                st.toast(f"✅ Clave '{key_input}' guardada exitosamente!")
            except json.JSONDecodeError:
                st.error("❌ Error: El formato del valor no es un JSON válido.")

with col2:
    st.subheader("🔍 Recuperar Datos (GET)")
    search_key = st.text_input("Buscar por Clave", placeholder="Ej: user_123")
    
    if search_key:
        if search_key in st.session_state['kv_store']:
            data = st.session_state['kv_store'][search_key]
            st.success(f"Datos encontrados para: **{search_key}**")
            st.json(data['value'])
            
            # Mostrar antigüedad
            age = time.time() - data['timestamp']
            st.caption(f"⏱️ Creado hace: {age:.2f} segundos")
        else:
            st.warning("⚠️ Clave no encontrada.")

# --- Sección de Analítica e Infraestructura (Prompt 3) ---
st.divider()
st.subheader("📊 Analítica de Infraestructura (RAM)")

if st.session_state['kv_store']:
    # Preparar datos para el DataFrame
    analytics_data = []
    current_time = time.time()
    total_memory = 0
    
    for key, data in st.session_state['kv_store'].items():
        # Calcular edad y estado
        age = current_time - data['timestamp']
        status = "🔴 Expirada" if age > 60 else "🟢 Activa"
        
        # Calcular peso en bytes
        size_bytes = get_size(data['value'])
        total_memory += size_bytes
        
        analytics_data.append({
            "ID Cliente (Key)": key,
            "Estado": status,
            "Antigüedad (s)": round(age, 1),
            "Consumo RAM (Bytes)": size_bytes
        })
    
    df_analytics = pd.DataFrame(analytics_data)
    
    # Métricas Globales
    m1, m2, m3 = st.columns(3)
    m1.metric("Sesiones Activas", len(df_analytics))
    m2.metric("Memoria Total Usada", f"{total_memory} Bytes")
    m3.metric("Límite TTL", "60 Segundos")

    # Gráficos y Tablas
    col_chart, col_table = st.columns([2, 1])
    
    with col_chart:
        st.write("**Consumo de Memoria por Cliente**")
        # Gráfico de barras (Prompt 3)
        st.bar_chart(df_analytics.set_index("ID Cliente (Key)")["Consumo RAM (Bytes)"])
        
    with col_table:
        st.write("**Estado del Clúster**")
        st.dataframe(df_analytics[["ID Cliente (Key)", "Estado", "Antigüedad (s)"]], hide_index=True)

else:
    st.info("El almacén está vacío. Añade claves arriba para ver las métricas.")