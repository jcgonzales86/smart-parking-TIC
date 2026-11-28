import os
import json
from pathlib import Path
from datetime import datetime

import pandas as pd
import streamlit as st
from dotenv import load_dotenv

# CONFIGURACIÓN
load_dotenv()
DATA_FILE = Path(os.getenv('PARKING_DATA_FILE', 'data/parking.json'))
st.set_page_config(page_title='Smart Parking TIC', page_icon='🅿️', layout='wide', initial_sidebar_state='collapsed')

# ESTILOS
st.html('''<style>
.block-container {max-width:1250px;padding-top:2rem;padding-bottom:1rem;}
header[data-testid="stHeader"] {background:transparent;}
.dashboard-header {display:flex;align-items:center;gap:16px;margin-bottom:20px;}
.logo {background:#2563EB;color:white;font-size:32px;font-weight:bold;border-radius:12px;width:58px;height:58px;display:flex;align-items:center;justify-content:center;}
.header-title {font-size:30px;font-weight:700;color:#F8FAFC;}
.header-subtitle {font-size:14px;color:#94A3B8;}
.kpi-card,.zone-card,.parking-panel,.alert-card {background:#1E293B;border:1px solid #334155;border-radius:12px;padding:18px;}
.kpi-card {min-height:125px;}
.kpi-label {color:#94A3B8;font-size:13px;font-weight:600;text-transform:uppercase;}
.kpi-value {font-size:34px;font-weight:700;margin-top:8px;}
.kpi-description {color:#94A3B8;font-size:12px;margin-top:4px;}
.status-online {color:#4ADE80;font-size:13px;font-weight:600;}
.status-offline {color:#FB7185;font-size:13px;font-weight:600;}
.parking-panel img {width:100%;max-width:720px;height:auto;display:block;margin:auto;}
.zone-card,.alert-card {margin-bottom:12px;}
.zone-title {color:#94A3B8;font-size:14px;}
.zone-value {color:#F8FAFC;font-size:28px;font-weight:bold;}
.progress-background {background:#334155;height:8px;border-radius:10px;margin-top:10px;overflow:hidden;}
.progress-fill {background:#4ADE80;height:8px;border-radius:10px;}
.footer {text-align:center;color:#94A3B8;font-size:12px;padding:15px;}
</style>''')

# LECTURA DE DATOS
def cargar_datos():
    try:
        with DATA_FILE.open('r', encoding='utf-8') as archivo:
            return json.load(archivo)
    except (OSError, json.JSONDecodeError):
        return None

# TARJETAS KPI
def mostrar_kpi(titulo, valor, descripcion, color):
    st.html(f'''<div class="kpi-card">
        <div class="kpi-label">{titulo}</div>
        <div class="kpi-value" style="color:{color}">{valor}</div>
        <div class="kpi-description">{descripcion}</div>
    </div>''')

# VEHÍCULOS SVG
def dibujar_vehiculo(x, y, invertido=False):
    transformacion = f'translate({x+90},{y+36}) rotate(180)' if invertido else f'translate({x},{y})'
    return f'''<g transform="{transformacion}">
        <rect x="2" y="3" width="90" height="36" rx="12" fill="#000000" opacity="0.25"/>
        <rect x="12" y="-2" width="15" height="6" rx="2" fill="#0F172A"/>
        <rect x="63" y="-2" width="15" height="6" rx="2" fill="#0F172A"/>
        <rect x="12" y="32" width="15" height="6" rx="2" fill="#0F172A"/>
        <rect x="63" y="32" width="15" height="6" rx="2" fill="#0F172A"/>
        <rect width="90" height="36" rx="12" fill="#CBD5E1" stroke="#94A3B8"/>
        <rect x="23" y="5" width="44" height="26" rx="6" fill="#334155"/>
        <rect x="32" y="5" width="26" height="26" rx="3" fill="#94A3B8"/>
        <path d="M58 5 L67 9 L67 27 L58 31 Z" fill="#475569"/>
        <rect x="84" y="5" width="4" height="8" rx="2" fill="#FEF3C7"/>
        <rect x="84" y="23" width="4" height="8" rx="2" fill="#FEF3C7"/>
        <rect x="2" y="5" width="4" height="8" rx="2" fill="#EF4444"/>
        <rect x="2" y="23" width="4" height="8" rx="2" fill="#EF4444"/>
    </g>'''

# MAPA DEL ESTACIONAMIENTO
def generar_mapa(espacios):
    elementos = []
    for zona in ('A', 'B'):
        for numero in range(1, 7):
            sensor = f'{zona}{numero:02d}'
            estado = espacios.get(sensor)
            x = 25 if zona == 'A' else 435
            y = 65 + (numero - 1) * 60
            fondo, borde, texto = {
                0: ('#164E3A', '#4ADE80', 'LIBRE'),
                1: ('#4C2534', '#FB7185', 'OCUPADO'),
            }.get(estado, ('#334155', '#94A3B8', 'SIN DATOS'))
            elementos.append(f'''<rect x="{x}" y="{y}" width="240" height="54" rx="5" fill="{fondo}" stroke="{borde}" stroke-width="1.5"/>
                <text x="{x+28}" y="{y+32}" fill="#F8FAFC" font-size="13" font-weight="bold" text-anchor="middle">{sensor}</text>''')
            if estado == 1:
                elementos.append(dibujar_vehiculo(x+85, y+9, invertido=(zona == 'B')))
                elementos.append(f'<text x="{x+207}" y="{y+31}" fill="{borde}" font-size="9" text-anchor="middle">{texto}</text>')
            else:
                elementos.append(f'<text x="{x+145}" y="{y+32}" fill="{borde}" font-size="15" font-weight="bold" text-anchor="middle">{texto}</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 700 480" width="700" height="480" role="img" aria-label="Mapa de los doce espacios">
        <rect x="10" y="40" width="680" height="390" rx="10" fill="#374151"/>
        <rect x="280" y="40" width="140" height="390" fill="#202733"/>
        <line x1="350" y1="45" x2="350" y2="425" stroke="#FCD34D" stroke-width="3" stroke-dasharray="14 12"/>
        <path d="M280 40 V430 M420 40 V430" stroke="#CBD5E1" stroke-width="2"/>
        <text x="145" y="25" text-anchor="middle" font-size="16" font-weight="bold" fill="#CBD5E1">ZONA A</text>
        <text x="555" y="25" text-anchor="middle" font-size="16" font-weight="bold" fill="#CBD5E1">ZONA B</text>
        <text x="350" y="25" text-anchor="middle" font-size="12" fill="#94A3B8">ENTRADA / SALIDA</text>
        {''.join(elementos)}
        <path d="M315 170 V110 M303 125 L315 110 L327 125 M385 290 V350 M373 335 L385 350 L397 335" fill="none" stroke="#F8FAFC" stroke-width="4"/>
        <circle cx="180" cy="455" r="6" fill="#4ADE80"/><text x="194" y="460" fill="#CBD5E1" font-size="12">Libre</text>
        <circle cx="310" cy="455" r="6" fill="#FB7185"/><text x="324" y="460" fill="#CBD5E1" font-size="12">Ocupado</text>
        <circle cx="455" cy="455" r="6" fill="#94A3B8"/><text x="469" y="460" fill="#CBD5E1" font-size="12">Sin datos</text>
    </svg>'''

# DISPONIBILIDAD POR ZONA
def mostrar_zona(zona, disponibles):
    porcentaje = disponibles / 6 * 100
    st.html(f'''<div class="zone-card">
        <div class="zone-title">DISPONIBILIDAD ZONA {zona}</div>
        <div class="zone-value">{disponibles} / 6</div>
        <div class="progress-background"><div class="progress-fill" style="width:{porcentaje}%"></div></div>
        <div class="kpi-description">{porcentaje:.1f}% disponible</div>
    </div>''')

# ALERTAS Y RECOMENDACIONES
def mostrar_alerta(datos, actualizado):
    nivel = datos['nivel']
    color, mensaje = {
        'NORMAL': ('#4ADE80', 'Funcionamiento normal.'),
        'ELEVADO': ('#FBBF24', 'La ocupación del estacionamiento es elevada.'),
        'CRITICO': ('#FB923C', 'Capacidad próxima al límite.'),
        'LLENO': ('#FB7185', 'No existen espacios disponibles.'),
    }.get(nivel, ('#94A3B8', 'Esperando información.'))
    if not actualizado:
        color, nivel, mensaje = '#94A3B8', 'DATOS DESACTUALIZADOS', 'Verificar simulador y monitor.'
    st.html(f'''<div class="alert-card" style="border-left:5px solid {color}">
        <div style="color:{color};font-size:18px;font-weight:bold;">● {nivel}</div>
        <div style="color:#CBD5E1;font-size:13px;margin-top:8px;">{mensaje}</div>
    </div>''')


def obtener_recomendacion(datos, actualizado):
    if not actualizado:
        return 'Verificar la actualización de los sensores.'
    if datos['desconocidos'] > 0:
        return 'Esperar información completa de los sensores.'
    if datos['disponibles'] == 0:
        return 'Restringir temporalmente el ingreso de vehículos.'
    a, b = datos['zona_a_disponibles'], datos['zona_b_disponibles']
    if a > b:
        return 'Dirigir los vehículos hacia la zona A.'
    if b > a:
        return 'Dirigir los vehículos hacia la zona B.'
    return 'Ambas zonas tienen la misma disponibilidad.'

# ENCABEZADO
st.html('''<div class="dashboard-header">
    <div class="logo">P</div>
    <div><div class="header-title">Smart Parking</div>
    <div class="header-subtitle">Centro de monitoreo inteligente | IoT &amp; Automation</div></div>
</div>''')

# DASHBOARD PRINCIPAL
@st.fragment(run_every='2s')
def dashboard():
    datos = cargar_datos()
    if datos is None:
        st.warning('Esperando información del monitor IoT...')
        return
    ultima = datetime.fromisoformat(datos['ultima_actualizacion'])
    segundos = (datetime.now() - ultima).total_seconds()
    actualizado = 0 <= segundos <= 15
    st.html('<span class="status-online">● DATOS ACTUALIZADOS</span>' if actualizado else '<span class="status-offline">● SIN ACTUALIZACIÓN RECIENTE</span>')
    st.caption('Última actualización: ' + ultima.strftime('%d/%m/%Y %H:%M:%S'))
    porcentaje = datos['porcentaje_ocupacion']
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        mostrar_kpi('Capacidad total', datos['capacidad_total'], 'Espacios habilitados', '#F8FAFC')
    with c2:
        mostrar_kpi('Disponibles', datos['disponibles'], 'Espacios libres', '#4ADE80')
    with c3:
        mostrar_kpi('Ocupados', datos['ocupados'], 'Vehículos estacionados', '#FB7185')
    with c4:
        mostrar_kpi('Ocupación', f'{porcentaje:.1f}%' if porcentaje is not None else '--', 'Utilización de capacidad', '#60A5FA')
    st.write('')
    mapa, panel = st.columns([2.2, 1])
    with mapa:
        st.subheader('Mapa del estacionamiento')
        # Streamlit admite SVG directamente como imagen; evita el parser Markdown.
        with st.container(border=True):
            st.image(generar_mapa(datos['espacios']), use_container_width=True)
    with panel:
        st.subheader('Disponibilidad')
        mostrar_zona('A', datos['zona_a_disponibles'])
        mostrar_zona('B', datos['zona_b_disponibles'])
        st.subheader('Nivel de alerta')
        mostrar_alerta(datos, actualizado)
        st.subheader('Recomendación')
        st.info(obtener_recomendacion(datos, actualizado))
    with st.expander('Detalle de sensores IoT'):
        registros = []
        for sensor, estado in datos['espacios'].items():
            descripcion = 'LIBRE' if estado == 0 else 'OCUPADO' if estado == 1 else 'SIN DATOS'
            registros.append({'Sensor': sensor, 'Zona': sensor[0], 'Estado': descripcion})
        st.dataframe(pd.DataFrame(registros), hide_index=True, use_container_width=True)


dashboard()
st.html('<div class="footer">SMART PARKING TIC | Proyecto Final | Ingeniería de Software - UTP</div>')
