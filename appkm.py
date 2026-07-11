import streamlit as st
import pandas as pd
from datetime import datetime
import os

st.set_page_config(page_title="Libreta de Viajes", page_icon="🚌", layout="centered")

# Nombre del archivo donde se guardarán los datos permanentemente
ARCHIVO_DATOS = "viajes_guardas.csv"

# Función para cargar los datos al iniciar la app
def cargar_datos():
    if os.path.exists(ARCHIVO_DATOS):
        # Si el archivo existe, lo leemos
        df = pd.read_csv(ARCHIVO_DATOS)
        # Nos aseguramos de que la fecha tenga el formato correcto
        df['Fecha'] = pd.to_datetime(df['Fecha']).dt.date
        return df
    else:
        # Si no existe (es la primera vez), creamos una estructura vacía
        return pd.DataFrame(columns=['Fecha', 'Origen', 'Destino', 'Horas', 'Kilómetros'])

# Cargar los datos en la sesión actual
if 'viajes' not in st.session_state:
    st.session_state.viajes = cargar_datos()

st.title("🚌 Mi Libreta de Viajes")
st.write("Registro permanente de recorridos")

# --- SECCIÓN 1: FORMULARIO DE INGRESO ---
with st.form("nuevo_viaje"):
    st.subheader("Agregar Nuevo Recorrido")
    fecha = st.date_input("Fecha del viaje", datetime.now().date())
    
    col1, col2 = st.columns(2)
    with col1:
        origen = st.text_input("Origen", placeholder="Ej: Treinta y Tres")
    with col2:
        destino = st.text_input("Destino", placeholder="Ej: Maldonado")
        
    col3, col4 = st.columns(2)
    with col3:
        horas = st.number_input("Horas de viaje", min_value=0.0, step=0.5, format="%.1f")
    with col4:
        km = st.number_input("Kilómetros recorridos", min_value=0, step=1)

    submit = st.form_submit_button("Guardar Viaje", use_container_width=True)

    if submit:
        # 1. Crear el nuevo registro
        nuevo_dato = pd.DataFrame({
            'Fecha': [fecha],
            'Origen': [origen],
            'Destino': [destino],
            'Horas': [horas],
            'Kilómetros': [km]
        })
        
        # 2. Sumarlo a la tabla que estamos viendo
        st.session_state.viajes = pd.concat([st.session_state.viajes, nuevo_dato], ignore_index=True)
        
        # 3. Guardar todo en el archivo CSV para no perderlo
        st.session_state.viajes.to_csv(ARCHIVO_DATOS, index=False)
        
        st.success("¡Viaje guardado correctamente!")

st.divider()

# --- SECCIÓN 2: RESUMEN MENSUAL ---
st.subheader("📊 Resumen del Mes")

if not st.session_state.viajes.empty:
    # Hacemos una copia para no alterar los datos originales
    df_historico = st.session_state.viajes.copy()
    df_historico['Fecha'] = pd.to_datetime(df_historico['Fecha'])
    
    # Filtrar por el mes y año actual
    mes_actual = datetime.now().month
    año_actual = datetime.now().year
    
    df_mes = df_historico[
        (df_historico['Fecha'].dt.month == mes_actual) & 
        (df_historico['Fecha'].dt.year == año_actual)
    ]

    total_km = df_mes['Kilómetros'].sum()
    total_horas = df_mes['Horas'].sum()

    # Mostrar métricas 
    metrica_col1, metrica_col2 = st.columns(2)
    metrica_col1.metric(label="Total Kilómetros", value=f"{total_km} km")
    metrica_col2.metric(label="Total Horas", value=f"{total_horas} hs")

    st.write("#### Historial de viajes del mes")
    
    # Mostrar la tabla formateada
    df_mostrar = df_mes.copy()
    df_mostrar['Fecha'] = df_mostrar['Fecha'].dt.strftime('%d-%m-%Y')
    st.dataframe(df_mostrar, use_container_width=True, hide_index=True)
else:
    st.info("Aún no has registrado viajes este mes. ¡Agregá el primero arriba!")