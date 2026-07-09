import streamlit as st
import pandas as pd
from supabase import create_client, Client
import time

# Configuración de interfaz responsive para pantallas de celulares y tablets
st.set_page_config(page_title="Sniper V10.3 Live", layout="centered")

st.title("🛰️ Sniper Búnker - En Vivo")
st.write("Monitoreo analítico multiplataforma autónomo ($0 USD)")

# Conexión directa a tu base de datos automatizada
SUPABASE_URL = "https://vzkgaopguqhwseakmmck.supabase.co"
SUPABASE_KEY = "sb_publishable_xtEt_BtilSk7iB-WrX6J_A_CP58eCqK"
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Contenedor que limpia y redibuja la pantalla en tiempo real
placeholder = st.empty()

while True:
    try:
        # Consultar la fila en vivo en Supabase
        response = supabase.table("bot_telemetria").select("*").eq("id", 1).execute()
        
        if response.data:
            metrics = response.data[0]
            
            with placeholder.container():
                # Bloques visuales grandes (Metrics) ideales para revisar en el móvil
                col1, col2 = st.columns(2)
                col1.metric(label="Oro Spot (XAUUSD)", value=f"${metrics['precio']:.2f}")
                col2.metric(label="Estado del Sistema", value=metrics['estado_trade'])
                
                st.write("---")
                
                # Datos de velocidad y bandas dinámicas
                vel = metrics['velocidad']
                u_sup = metrics['umbral_superior']
                u_inf = metrics['umbral_inferior']
                
                st.write(f"**Velocidad Micro-Kalman:** `{vel:.4f}`")
                st.write(f"Línea de Fuego Superior (BUY): `{u_sup:.4f}`")
                st.write(f"Línea de Fuego Inferior (SELL): `{u_inf:.4f}`")
                
                st.write("---")
                
                # Cuadros de alerta según la proximidad del disparo
                if vel >= u_sup:
                    st.success("🚀 ¡ZONA DE INYECCIÓN ALCISTA / DISPARO BUY DETECTADO!")
                elif vel <= u_inf:
                    st.error("📉 ¡ZONA DE INYECCIÓN BAJISTA / DISPARO SELL DETECTADO!")
                else:
                    st.info("⏳ Escaneando inercia... Filtro de Kalman dentro de zonas seguras.")
                    
    except Exception as e:
        st.caption("Sincronizando conexión con Supabase...")
        
    time.sleep(1.0)  # Frecuencia de refresco en la pantalla de tu celular