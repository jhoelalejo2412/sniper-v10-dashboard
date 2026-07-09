import streamlit as st
import pandas as pd
from supabase import create_client, Client
import time
import datetime
import plotly.graph_objects as go

# Configuración de interfaz responsive para pantallas móviles
st.set_page_config(page_title="Sniper Búnker Premium", layout="centered")

# Conexión directa a Supabase
SUPABASE_URL = "https://vzkgaopguqhwseakmmck.supabase.co"
SUPABASE_KEY = "sb_publishable_xtEt_BtilSk7iB-WrX6J_A_CP58eCqK"
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Inicializar memorias volátiles del oscilador gráfico
if "historial_velocidad" not in st.session_state: st.session_state.historial_velocidad = []
if "historial_sup" not in st.session_state: st.session_state.historial_sup = []
if "historial_inf" not in st.session_state: st.session_state.historial_inf = []

placeholder = st.empty()

while True:
    try:
        # Descargar última fila de telemetría de la nube
        response = supabase.table("bot_telemetria").select("*").eq("id", 1).execute()
        
        if response.data:
            metrics = response.data[0]
            vel = float(metrics['velocidad'])
            u_sup = float(metrics['umbral_superior'])
            u_inf = float(metrics['umbral_inferior'])
            
            # Control de zonas horarias para el Latido del Servidor (Heartbeat)
            updated_at_utc = pd.to_datetime(metrics['updated_at'])
            if updated_at_utc.tzinfo is None:
                updated_at_utc = updated_at_utc.tz_localize('UTC')
            else:
                updated_at_utc = updated_at_utc.tz_convert('UTC')
                
            ahora_utc = pd.Timestamp.now(tz='UTC')
            diferencia_segundos = (ahora_utc - updated_at_utc).total_seconds()
            
            # Alimentar memoria del gráfico
            st.session_state.historial_velocidad.append(vel)
            st.session_state.historial_sup.append(u_sup)
            st.session_state.historial_inf.append(u_inf)
            if len(st.session_state.historial_velocidad) > 30:
                st.session_state.historial_velocidad.pop(0)
                st.session_state.historial_sup.pop(0)
                st.session_state.historial_inf.pop(0)
                
            with placeholder.container():
                # ENCABEZADO CON PUNTO DE LATIDO EN VIVO
                col_t1, col_t2 = st.columns([3, 2])
                col_t1.title("🛰️ Sniper Búnker")
                
                if diferencia_segundos <= 15:
                    col_t2.markdown(f"<div style='text-align: right; margin-top: 15px;'><span style='color: #2ecc71; font-weight: bold;'>🟢 Servidor: ONLINE</span><br><span style='color: #7f8c8d; font-size: 11px;'>Latencia: {max(0.1, diferencia_segundos):.1f}s</span></div>", unsafe_allow_html=True)
                else:
                    col_t2.markdown("<div style='text-align: right; margin-top: 15px;'><span style='color: #e74c3c; font-weight: bold;'>🔴 SIN DATOS NUEVOS</span><br><span style='color: #e74c3c; font-size: 11px;'>Esperando tick...</span></div>", unsafe_allow_html=True)
                
                st.caption("Filtros Kalman en vivo & Inyección Institucional")
                st.write("---")
                
                # COLUMNAS ESTRATÉGICAS (Precio, Bias Macro, Reloj de Vela)
                c1, c2, c3 = st.columns(3)
                c1.metric(label="Oro Spot (XAUUSD)", value=f"${metrics['precio']:.2f}")
                
                bias = metrics.get('bias_macro', 'SOLO VENTAS')
                c2.metric(label="Bias Macro (1H)", value=bias)
                
                tiempo_gmt = datetime.datetime.utcnow()
                minutos_cierre = 14 - (tiempo_gmt.minute % 15)
                segundos_cierre = 59 - tiempo_gmt.second
                c3.metric(label="Cierre de Vela", value=f"{minutos_cierre:02d}:{segundos_cierre:02d}")
                
                st.write("---")
                
                # SECCIÓN DEL FILTRO ATR (Estado del Mercado)
                est_vol = metrics.get('estado_volatilidad', 'SANA')
                if est_vol == "COMPRIMIDO":
                    st.markdown("<div style='background-color: #34495e; padding: 10px; border-radius: 8px; text-align: center;'>💤 <b>Estado del Mercado:</b> <span style='color: #bdc3c7;'>MERCADO COMPRIMIDO (Sin Operar)</span></div>", unsafe_allow_html=True)
                elif est_vol == "EXTREMA":
                    st.markdown("<div style='background-color: #7f8c8d; padding: 10px; border-radius: 8px; text-align: center;'>🔥 <b>Estado del Mercado:</b> <span style='color: #e67e22; font-weight: bold;'>VOLATILIDAD EXTREMA (Alto Riesgo)</span></div>", unsafe_allow_html=True)
                else:
                    st.markdown("<div style='background-color: #2c3e50; padding: 10px; border-radius: 8px; text-align: center;'>💎 <b>Estado del Mercado:</b> <span style='color: #3498db; font-weight: bold;'>VOLATILIDAD SANA (Zonas Óptimas)</span></div>", unsafe_allow_html=True)
                
                # TERMÓMETRO DE FUERZA DE INYECCIÓN
                st.write("")
                max_ref = max(abs(u_sup), abs(u_inf), 0.001)
                porcentaje_fuerza = int((vel / max_ref) * 100)
                porcentaje_fuerza = max(-100, min(100, porcentaje_fuerza))
                color_barra = "#2ecc71" if porcentaje_fuerza > 0 else "#e74c3c"
                
                st.markdown(f"""
                <div style="background-color: #1a252f; border-radius: 10px; width: 100%; height: 20px; position: relative; overflow: hidden; margin-top: 10px;">
                    <div style="background-color: {color_barra}; width: {abs(porcentaje_fuerza)}%; height: 100%; 
                                position: absolute; left: {50 if porcentaje_fuerza >= 0 else 50 + porcentaje_fuerza}%; transition: width 0.3s;">
                    </div>
                    <div style="position: absolute; left: 50%; width: 2px; height: 100%; background-color: white;"></div>
                </div>
                <div style="display: flex; justify-content: space-between; margin-top: 5px; font-family: monospace; font-size: 12px;">
                    <span style="color: #e74c3c;">Oso (SELL)</span>
                    <span style="color: white; font-weight: bold;">Inercia: {porcentaje_fuerza}%</span>
                    <span style="color: #2ecc71;">Toro (BUY)</span>
                </div>
                """, unsafe_allow_html=True)
                
                st.write("---")
                
                # OSCILADOR DINÁMICO KALMAN
                st.subheader("📉 Oscilador Dinámico Kalman")
                fig = go.Figure()
                fig.add_trace(go.Scatter(y=st.session_state.historial_velocidad, mode='lines+markers', name='Velocidad', line=dict(color='#f39c12', width=3)))
                fig.add_trace(go.Scatter(y=st.session_state.historial_sup, mode='lines', name='Umbral BUY', line=dict(color='#2ecc71', dash='dash')))
                fig.add_trace(go.Scatter(y=st.session_state.historial_inf, mode='lines', name='Umbral SELL', line=dict(color='#e74c3c', dash='dash')))
                fig.update_layout(
                    margin=dict(l=20, r=20, t=10, b=10), height=250,
                    paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
                    showlegend=False, xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                    yaxis=dict(gridcolor='#2c3e50', zeroline=True, zerolinecolor='#7f8c8d')
                )
                st.plotly_chart(fig, use_container_width=True)
                
                # CORRECCIÓN DE BANNER EN VIVO (Usa los datos de Supabase limpios)
                estado_actual = metrics.get('estado_trade', 'ESCANEANDO')
                if "TRADEO" in estado_actual:
                    st.info(f"🚀 Estado del Sistema: {estado_actual}")
                    
        except Exception as e:
            pass  # Se eliminan los prints en cascada para no arruinar la UX
            
    time.sleep(1.0)
