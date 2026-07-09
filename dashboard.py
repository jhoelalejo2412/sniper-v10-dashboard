import streamlit as st
import pandas as pd
from supabase import create_client, Client
import time
import datetime
import plotly.graph_objects as go

# Configuración estética en Modo Oscuro y responsive
st.set_page_config(page_title="Sniper Búnker Pro", layout="centered")

# Conexión directa a Supabase
SUPABASE_URL = "https://vzkgaopguqhwseakmmck.supabase.co"
SUPABASE_KEY = "sb_publishable_xtEt_BtilSk7iB-WrX6J_A_CP58eCqK"
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Inicializar las memorias del gráfico en el estado de la sesión
if "historial_velocidad" not in st.session_state: st.session_state.historial_velocidad = []
if "historial_sup" not in st.session_state: st.session_state.historial_sup = []
if "historial_inf" not in st.session_state: st.session_state.historial_inf = []

try:
    # Traer el último registro de la base de datos
    response = supabase.table("bot_telemetria").select("*").eq("id", 1).execute()
    
    if response.data:
        metrics = response.data[0]
        vel = float(metrics['velocidad'])
        u_sup = float(metrics['umbral_superior'])
        u_inf = float(metrics['umbral_inferior'])
        precio = float(metrics['precio'])
        bias = metrics.get('bias_macro', 'SOLO VENTAS')
        est_vol = metrics.get('estado_volatilidad', 'SANA')
        estado_trade = metrics.get('estado_trade', 'ESCANEANDO')
        
        # Guardar en memoria para el oscilador
        st.session_state.historial_velocidad.append(vel)
        st.session_state.historial_sup.append(u_sup)
        st.session_state.historial_inf.append(u_inf)
        
        if len(st.session_state.historial_velocidad) > 30:
            st.session_state.historial_velocidad.pop(0)
            st.session_state.historial_sup.pop(0)
            st.session_state.historial_inf.pop(0)
            
        # --- ENCABEZADO MODERNO ---
        st.markdown(f"""
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: -10px;">
            <h2 style="margin: 0; font-weight: bold; color: white;">🛰️ Sniper Búnker</h2>
            <div><span style="color: #2ecc71; font-weight: bold; font-size: 14px;">🟢 SERVIDOR: ONLINE</span></div>
        </div>
        <p style="color: #7f8c8d; font-size: 13px; margin-top: 5px;">Filtros Micro-Kalman en vivo</p>
        <hr style="margin-top: 5px; margin-bottom: 20px; border-color: #2c3e50;">
        """, unsafe_allow_html=True)
        
        # --- FILA DE TARJETAS (Sin cortes de texto) ---
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(f"""
            <div style="background-color: #1a252f; padding: 12px; border-radius: 10px; text-align: center; border: 1px solid #2c3e50;">
                <span style="color: #7f8c8d; font-size: 11px; font-weight: bold;">ORO SPOT</span><br>
                <b style="font-size: 18px; color: white;">${precio:.2f}</b>
            </div>
            """, unsafe_allow_html=True)
            
        with col2:
            color_bias = "#2ecc71" if "COMPRAS" in bias else "#e74c3c"
            st.markdown(f"""
            <div style="background-color: #1a252f; padding: 12px; border-radius: 10px; text-align: center; border: 1px solid #2c3e50; min-height: 68px; display: flex; flex-direction: column; justify-content: center;">
                <span style="color: #7f8c8d; font-size: 11px; font-weight: bold;">BIAS MACRO (1H)</span>
                <b style="font-size: 13px; color: {color_bias}; margin-top: 2px;">{bias}</b>
            </div>
            """, unsafe_allow_html=True)
            
        with col3:
            tiempo_gmt = datetime.datetime.utcnow()
            minutos_cierre = 14 - (tiempo_gmt.minute % 15)
            segundos_cierre = 59 - tiempo_gmt.second
            st.markdown(f"""
            <div style="background-color: #1a252f; padding: 12px; border-radius: 10px; text-align: center; border: 1px solid #2c3e50;">
                <span style="color: #7f8c8d; font-size: 11px; font-weight: bold;">CIERRE VELA</span><br>
                <b style="font-size: 18px; color: #f39c12;">{minutos_cierre:02d}:{segundos_cierre:02d}</b>
            </div>
            """, unsafe_allow_html=True)
            
        st.write("")
        
        # --- ESTADO DE VOLATILIDAD ATR ---
        if est_vol == "COMPRIMIDO":
            st.markdown("<div style='background-color: #2c3e50; padding: 8px; border-radius: 8px; text-align: center; font-size: 13px; color: #bdc3c7;'>💤 <b>Mercado Comprimido</b> (Estrategia en pausa)</div>", unsafe_allow_html=True)
        elif est_vol == "EXTREMA":
            st.markdown("<div style='background-color: #78281f; padding: 8px; border-radius: 8px; text-align: center; font-size: 13px; color: #f5b041;'>🔥 <b>Volatilidad Extrema</b> (Evitar amagos institucionales)</div>", unsafe_allow_html=True)
        else:
            st.markdown("<div style='background-color: #1b4f72; padding: 8px; border-radius: 8px; text-align: center; font-size: 13px; color: #5dade2;'>💎 <b>Volatilidad Sana</b> (Zonas de alta probabilidad)</div>", unsafe_allow_html=True)
            
        # --- TERMÓMETRO DE INYECCIÓN ---
        max_ref = max(abs(u_sup), abs(u_inf), 0.001)
        porcentaje_fuerza = int((vel / max_ref) * 100)
        porcentaje_fuerza = max(-100, min(100, porcentaje_fuerza))
        color_barra = "#2ecc71" if porcentaje_fuerza > 0 else "#e74c3c"
        
        st.markdown(f"""
        <div style="background-color: #11171d; border-radius: 10px; width: 100%; height: 18px; position: relative; overflow: hidden; margin-top: 15px; border: 1px solid #2c3e50;">
            <div style="background-color: {color_barra}; width: {abs(porcentaje_fuerza)}%; height: 100%; 
                        position: absolute; left: {50 if porcentaje_fuerza >= 0 else 50 + porcentaje_fuerza}%; transition: width 0.3s;">
            </div>
            <div style="position: absolute; left: 50%; width: 2px; height: 100%; background-color: white;"></div>
        </div>
        <div style="display: flex; justify-content: space-between; margin-top: 4px; font-family: monospace; font-size: 11px;">
            <span style="color: #e74c3c;">Oso (SELL)</span>
            <span style="color: #aba7a7;">Inercia del Impulso: {porcentaje_fuerza}%</span>
            <span style="color: #2ecc71;">Toro (BUY)</span>
        </div>
        """, unsafe_allow_html=True)
        
        st.write("---")
        
        # --- OSCILADOR DINÁMICO ---
        st.subheader("📉 Oscilador Dinámico Kalman")
        fig = go.Figure()
        fig.add_trace(go.Scatter(y=list(st.session_state.historial_velocidad), mode='lines+markers', name='Velocidad', line=dict(color='#f39c12', width=2.5)))
        fig.add_trace(go.Scatter(y=list(st.session_state.historial_sup), mode='lines', name='Umbral BUY', line=dict(color='#2ecc71', dash='dash')))
        fig.add_trace(go.Scatter(y=list(st.session_state.historial_inf), mode='lines', name='Umbral SELL', line=dict(color='#e74c3c', dash='dash')))
        
        fig.update_layout(
            margin=dict(l=10, r=10, t=5, b=5), height=200,
            paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
            showlegend=False, xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(gridcolor='#2c3e50', zeroline=True, zerolinecolor='#7f8c8d')
        )
        st.plotly_chart(fig, use_container_width=True)
        
        if "TRADEO" in estado_trade:
            st.info(f"🚀 {estado_trade}")

except Exception as e:
    st.caption("Sincronizando ticks con Supabase...")

# Ciclo nativo de Streamlit: Duerme 1.5s y limpia la pantalla completa antes del siguiente render
time.sleep(1.5)
st.rerun()
