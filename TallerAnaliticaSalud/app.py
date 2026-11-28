import streamlit as st
import pandas as pd
import numpy as np
import joblib
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

st.set_page_config(page_title="Panel de Salud & ML", page_icon="🏥", layout="wide")
st.title("🏥 Plataforma de Inteligencia Clínica y Predicciones en Salud")

st.sidebar.header("Navegación del Taller")
opcion = st.sidebar.radio("Selecciona un Módulo:", [
    "1. Monitor de Citas en Vivo",
    "2. Predictor de Cancelación de Citas",
    "3. Clasificador de Riesgo de Paciente",
    "4. Calculadora de Costos de Cita"
])

# Conexión a Neon con DATABASE_URL_ESTUDIANTE
DATABASE_URL_ESTUDIANTE = os.getenv(
    "DATABASE_URL_ESTUDIANTE",
    "postgresql://estudiante:Salud2026*@ep-patient-dream-bcbryqye-pooler.c-16.us-east-1.aws.neon.tech/neondb?sslmode=require"
)

@st.cache_resource
def get_engine():
    if not DATABASE_URL_ESTUDIANTE:
        return None
    url = DATABASE_URL_ESTUDIANTE
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql+psycopg2://", 1)
    elif url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg2://", 1)
    return create_engine(url)

@st.cache_resource
def load_model(path):
    if os.path.exists(path):
        return joblib.load(path)
    return None

engine = get_engine()

if opcion == "1. Monitor de Citas en Vivo":
    st.subheader("📊 Citas Registradas en el Sistema")
    if engine:
        with engine.connect() as conn:
            df = pd.read_sql(
                """SELECT c.id_cita, c.fecha_hora, p.nombres || ' ' || p.apellidos AS paciente,
                          e.nombre AS especialidad, c.dias_anticipacion, c.es_telemedicina,
                          c.estado, c.costo_total
                   FROM citas c
                   JOIN pacientes p ON c.id_paciente = p.id_paciente
                   JOIN medicos m ON c.id_medico = m.id_medico
                   JOIN especialidades e ON m.id_especialidad = e.id_especialidad
                   ORDER BY c.fecha_hora DESC
                   LIMIT 25;""",
                conn
            )
        col1, col2, col3 = st.columns(3)
        col1.metric("Citas mostradas", len(df))
        col2.metric("Telemedicina", int(df['es_telemedicina'].sum()))
        col3.metric("Costo promedio", f"${df['costo_total'].mean():,.0f}")
        st.dataframe(df, use_container_width=True)
    else:
        st.error("DATABASE_URL_ESTUDIANTE no configurada.")

elif opcion == "2. Predictor de Cancelación de Citas":
    st.subheader("🔮 Predecir Probabilidad de Cancelación de Cita")
    col1, col2 = st.columns(2)
    with col1:
        anticipacion = st.slider("Días de anticipación:", min_value=1, max_value=60, value=15)
        hora = st.slider("Hora de la cita (formato 24h):", min_value=7, max_value=20, value=10)
        telemedicina = st.checkbox("¿Es consulta por telemedicina?")
    with col2:
        edad = st.number_input("Edad del paciente:", min_value=0, max_value=110, value=35)
        estrato = st.selectbox("Estrato socioeconómico:", [1, 2, 3, 4, 5, 6], index=2)

    if st.button("Calcular Riesgo de Cancelación", type="primary"):
        modelo_citas = load_model("modelo_citas.joblib")
        if modelo_citas is None:
            st.error("No se encontró 'modelo_citas.joblib'. Ejecuta el notebook primero.")
        else:
            X_input = pd.DataFrame([{
                'dias_anticipacion': anticipacion,
                'es_telemedicina': int(telemedicina),
                'hora_cita': hora,
                'edad': float(edad),
                'estrato': int(estrato)
            }])
            prob_cancel = modelo_citas.predict_proba(X_input)[0][1]
            pred = modelo_citas.predict(X_input)[0]
            st.metric("Probabilidad estimada de cancelación", f"{prob_cancel * 100:.1f}%")
            if pred == 1:
                st.warning("⚠️ Alta probabilidad de cancelación. Se recomienda confirmar asistencia.")
            else:
                st.success("✅ Baja probabilidad de cancelación. Cita probable de completarse.")

elif opcion == "3. Clasificador de Riesgo de Paciente":
    st.subheader("🩺 Estratificación de Riesgo Clínico (Bajo / Medio / Alto)")
    col1, col2 = st.columns(2)
    with col1:
        edad_r = st.number_input("Edad del paciente:", min_value=0, max_value=110, value=45)
        imc = st.number_input("Índice de Masa Corporal (IMC):", min_value=12.0, max_value=60.0, value=25.0)
        presion_sistolica = st.number_input("Presión Sistólica (mmHg):", min_value=80.0, max_value=240.0, value=120.0)
    with col2:
        glucosa = st.number_input("Nivel de Glucosa (mg/dL):", min_value=60.0, max_value=350.0, value=95.0)
        tiene_hipertension = st.checkbox("Diagnóstico de Hipertensión")
        tiene_diabetes = st.checkbox("Diagnóstico de Diabetes")

    if st.button("Clasificar Nivel de Riesgo", type="primary"):
        modelo_riesgo = load_model("modelo_riesgo.joblib")
        if modelo_riesgo is None:
            st.error("No se encontró 'modelo_riesgo.joblib'. Ejecuta el notebook primero.")
        else:
            X_input = pd.DataFrame([{
                'edad': float(edad_r),
                'imc': float(imc),
                'hipertension': int(tiene_hipertension),
                'diabetes': int(tiene_diabetes),
                'presion_sistolica': float(presion_sistolica),
                'nivel_glucosa': float(glucosa)
            }])
            pred_riesgo = modelo_riesgo.predict(X_input)[0]
            probs = modelo_riesgo.predict_proba(X_input)[0]
            clases = modelo_riesgo.classes_
            if pred_riesgo == 'Alto':
                st.error(f"🚨 Nivel de Riesgo Predicho: **{pred_riesgo}**")
            elif pred_riesgo == 'Medio':
                st.warning(f"⚠️ Nivel de Riesgo Predicho: **{pred_riesgo}**")
            else:
                st.success(f"✅ Nivel de Riesgo Predicho: **{pred_riesgo}**")
            prob_df = pd.DataFrame({"Nivel de Riesgo": clases, "Probabilidad (%)": np.round(probs * 100, 1)})
            st.dataframe(prob_df, hide_index=True)

elif opcion == "4. Calculadora de Costos de Cita":
    st.subheader("💰 Estimador de Costo Total de la Consulta Médica")
    col1, col2 = st.columns(2)
    with col1:
        tarifa_base = st.number_input("Tarifa base de la especialidad ($):", min_value=30000.0, max_value=300000.0, value=80000.0, step=5000.0)
        duracion = st.slider("Duración estimada (minutos):", min_value=10, max_value=120, value=30)
    with col2:
        experiencia = st.slider("Años de experiencia del especialista:", min_value=1, max_value=40, value=10)
        estrato_c = st.selectbox("Estrato socioeconómico:", [1, 2, 3, 4, 5, 6], index=2)
        telemedicina_c = st.checkbox("Consulta por telemedicina")

    if st.button("Estimar Costo", type="primary"):
        modelo_costo = load_model("modelo_costo.joblib")
        if modelo_costo is None:
            st.error("No se encontró 'modelo_costo.joblib'. Ejecuta el notebook primero.")
        else:
            X_input = pd.DataFrame([{
                'tarifa_base': float(tarifa_base),
                'duracion_min': int(duracion),
                'anios_experiencia': int(experiencia),
                'estrato': int(estrato_c),
                'es_telemedicina': int(telemedicina_c)
            }])
            costo_est = modelo_costo.predict(X_input)[0]
            st.metric("Costo Total Estimado de la Consulta", f"${costo_est:,.2f}")
