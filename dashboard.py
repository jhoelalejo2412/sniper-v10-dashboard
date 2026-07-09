import streamlit as st
import pandas as pd
from supabase import create_client, Client
import time
import plotly.graph_objects as go

# Configuración estética en Modo Oscuro y responsive
st.set_page_config(page_title="Sniper V10.3 Ultra", layout="centered")

st.title("🛰️ Sniper Búnker - Telemetría Avanzada")
st.caption("Filtros Kalman en vivo & Inyección Institucional")

# Conexión directa a Supabase
SUPABASE_URL = "https://vzkgaopguqhwseakmmck.supabase.co"
SUPABASE_KEY = "sb_publishable_xtEt_BtilSk7iB-WrX6J_A_CP58eCqK"
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Inicializar la memoria del gráfico si no existe (Guarda los últimos 30 registros)
if "historial_velocidad" not in st.session_state:
    st.session_state.historial_velocidad = []
if "historial_sup" not in st.session_state:
    st.session_state.historial_sup = []
if "historial_inf" not in st.session_state:
    st.session_state.historial_inf = []

placeholder = st.empty()

while True:
    try:
        # 1. Traer datos de la nube
        response = supabase.table("bot_telemetria").select("*").eq("id", 1).execute()
        
        if response.data:
            metrics = response.data[0]
            vel = float(metrics['velocidad'])
            u_sup = float(metrics['umbral_superior'])
            u_inf = float(metrics['umbral_inferior'])
            
            # 2. Alimentar la memoria del gráfico dinámico
            st.session_state.historial_velocidad.append(vel)
            st.session_state.historial_sup.append(u_sup)
            st.session_state.historial_inf.append(u_inf)
            
            # Mantener solo los últimos 30 datos para que no se sature la pantalla
            if len(st.session_state.historial_velocidad) > 30:
                st.session_state.historial_velocidad.pop(0)
                st.session_state.historial_sup.pop(0)
                st.session_state.historial_inf.pop(0)
                
            with placeholder.container():
                # --- MÉTRICAS PRINCIPALES ---
                col1, col2 = st.columns(2)
                col1.metric(label="Oro Spot (XAUUSD)", value=f"${metrics['precio']:.2f}")
                col2.metric(label="Estado del Bot", value=metrics['estado_trade'])
                
                st.write("---")
                
                # --- OPCIÓN C: TERMÓMETRO DE FUERZA DE INYECCIÓN ---
                st.subheader("🚨 Fuerza de Inyección en Tiempo Real")
                
                # Normalizamos el valor para el indicador visual (-100% a 100%)
                max_ref = max(abs(u_sup), abs(u_inf), 0.001)
                porcentaje_fuerza = int((vel / max_ref) * 100)
                porcentaje_fuerza = max(-100, min(100, porcentaje_fuerza)) # Delimitar límites
                
                # Pintar el termómetro usando HTML/CSS nativo y responsive
                color_barra = "#2ecc71" if porcentaje_fuerza > 0 else "#e74c3c"
                st.markdown(f"""
                <div style="background-color: #2c3e50; border-radius: 10px; width: 100%; height: 25px; position: relative; overflow: hidden;">
                    <div style="background-color: {color_barra}; width: {abs(porcentaje_fuerza)}%; height: 100%; 
                                position: absolute; left: {50 if porcentaje_fuerza >= 0 else 50 + porcentaje_fuerza}%; transition: width 0.5s;">
                    </div>
                    <div style="position: absolute; left: 50%; width: 2px; height: 100%; background-color: white;"></div>
                </div>
                <div style="display: flex; justify-content: space-between; margin-top: 5px; font-family: monospace;">
                    <span style="color: #e74c3c;">Oso (SELL)</span>
                    <span style="color: white; font-weight: bold;">Inercia: {porcentaje_fuerza}%</span>
                    <span style="color: #2ecc71;">Toro (BUY)</span>
                </div>
                """, unsafe_allow_html=True)
                
                st.write("---")
                
                # --- OPCIÓN A: GRÁFICO DE LÍNEA DE FUEGO EN VIVO (OSCILADOR) ---
                st.subheader("📉 Oscilador Dinámico Kalman")
                
                fig = go.Figure()
                # Línea de velocidad actual
                fig.add_trace(go.Scatter(y=st.session_state.historial_velocidad, mode='lines+markers', name='Velocidad', line=dict(color='#f39c12', width=3)))
                # Bandas de trigger institucional
                fig.add_trace(go.Scatter(y=st.session_state.historial_sup, mode='lines', name='Umbral BUY', line=dict(color='#2ecc71', dash='dash')))
                fig.add_trace(go.Scatter(y=st.session_state.historial_inf, mode='lines', name='Umbral SELL', line=dict(color='#e74c3c', dash='dash')))
                
                # Configuración del layout del gráfico para modo oscuro
                fig.update_layout(
                    margin=dict(l=20, r=20, t=10, b=20),
                    height=280,
                    paper_bgcolor='rgba(0,0,0,0)',
                    plot_bgcolor='rgba(0,0,0,0)',
                    showlegend=False,
                    xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                    yaxis=dict(gridcolor='#2c3e50', zeroline=True, zerolinecolor='#7f8c8d')
                )
                st.plotly_chart(fig, use_container_width=True)
                
                # Alertas de texto rápidas
                if vel >= u_sup:
                    st.success("🚀 ¡ZONA DE DISPARO BUY DETECTADA POR VELOCIDAD!")
                elif vel <= u_inf:
                    st.error("📉 ¡ZONA DE DISPARO SELL DETECTADA POR VELOCIDAD!")
                    
    except Exception as e:
        st.caption("Refrescando flujo de datos con la nube...")
        
    time.sleep(1.0)
