import json
import math
import os
import joblib
import numpy as np
import pandas as pd
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine

load_dotenv()

st.set_page_config(
    page_title="Planificador de Agenda Médica | Grupo 6",
    page_icon="⏱️",
    layout="wide",
)

st.title("⏱️ Planificador de Agenda Médica — Estimación de Duración Real de Consulta")
st.caption(
    "Grupo 6 · Regresión de Agenda | Decisión: Personalizar bloques de agenda médica según la complejidad del paciente para evitar retrasos en cadena."
)

DATABASE_URL_ESTUDIANTE = os.getenv(
    "DATABASE_URL_ESTUDIANTE",
    "postgresql://estudiante:Salud2026*@ep-patient-dream-bcbryqye-pooler.c-16.us-east-1.aws.neon.tech/neondb?sslmode=require",
)

MODEL_FILES = {
    "ElasticNet": "modelo_elasticnet.joblib",
    "KNeighborsRegressor": "modelo_knn.joblib",
    "HistGradientBoostingRegressor": "modelo_histgb.joblib",
}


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
def load_model(path: str):
    if os.path.exists(path):
        return joblib.load(path)
    return None


def load_metrics():
    if os.path.exists("metricas_modelos.json"):
        with open("metricas_modelos.json", "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def calcular_bloque_agenda(minutos_pred: float) -> int:
    """Redondea al bloque estándar de 5 minutos superior (mín 15, máx 50 min)."""
    bloque = int(math.ceil(minutos_pred / 5.0) * 5)
    return max(15, min(50, bloque))


def mostrar_recomendacion_negocio(minutos_ref: float, nivel_riesgo: str, es_telemedicina: bool):
    bloque = calcular_bloque_agenda(minutos_ref)
    holgura = max(0, bloque - round(minutos_ref))

    st.subheader("📋 Recomendación Operativa de Agenda")
    c1, c2, c3 = st.columns(3)
    c1.metric("Duración Estimada (Referencia)", f"{minutos_ref:.1f} min")
    c2.metric("Bloque de Agenda Sugerido", f"{bloque} min")
    c3.metric("Holgura de Seguridad", f"+{holgura} min")

    if bloque <= 20:
        st.success(
            f"✅ **Bloque Corto ({bloque} min):** Consulta de baja complejidad. "
            "Se recomienda agendar en franja estándar rápida para maximizar la capacidad de atención sin riesgo de retrasos."
        )
    elif bloque <= 30:
        st.info(
            f"ℹ️ **Bloque Estándar ({bloque} min):** Complejidad moderada. "
            "Asignar bloque convencional de agenda y confirmar asistencia 24h antes."
        )
    else:
        modalidad_txt = "telemedicina" if es_telemedicina else "consulta presencial"
        st.warning(
            f"⚠️ **Bloque Extendido ({bloque} min) — Alerta de Congestión:** "
            f"Paciente con perfil clínico de mayor demanda (Riesgo: **{nivel_riesgo}**, modalidad: {modalidad_txt}). "
            "Reservar bloque amplio antes de confirmar la cita y evitar programar pacientes complejos consecutivos para prevenir retrasos en cadena."
        )


# Inicializar valores por defecto en session_state para soportar casos de prueba en vivo
DEFAULTS = {
    "anios_experiencia": 10.0,
    "es_telemedicina": False,
    "edad": 45,
    "imc": 27.5,
    "presion_sistolica": 125.0,
    "nivel_glucosa": 100.0,
    "nivel_riesgo": "Medio",
}
for k, v in DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

st.sidebar.header("Navegación del Taller")
modulo = st.sidebar.radio(
    "Selecciona un Módulo:",
    [
        "1. Planificador de Agenda (Inferencia ML)",
        "2. Monitor de Citas y Duración (Neon DB)",
        "3. Comparativa de Modelos (Métricas)",
    ],
)

st.sidebar.divider()
st.sidebar.subheader("🧪 Casos de Decisión (Demo en Vivo)")
if st.sidebar.button("Caso 1: Paciente Estable (Bloque Corto)", use_container_width=True):
    st.session_state.update({
        "anios_experiencia": 15.0,
        "es_telemedicina": True,
        "edad": 28,
        "imc": 22.5,
        "presion_sistolica": 112.0,
        "nivel_glucosa": 85.0,
        "nivel_riesgo": "Bajo",
    })
if st.sidebar.button("Caso 2: Paciente Complejo (Bloque Extendido)", use_container_width=True):
    st.session_state.update({
        "anios_experiencia": 4.0,
        "es_telemedicina": False,
        "edad": 72,
        "imc": 36.0,
        "presion_sistolica": 175.0,
        "nivel_glucosa": 220.0,
        "nivel_riesgo": "Alto",
    })

st.sidebar.divider()
st.sidebar.caption(
    "**Grupo 6 · Especialización en IA**\n\n"
    "Integrantes: Yerson Bautista, Oscar David Perilla, Briam Stiven Torres\n\n"
    "Docente: Jairo Enrique Alba Talero"
)

if modulo == "1. Planificador de Agenda (Inferencia ML)":
    st.subheader("🗓️ Parámetros de la Cita y Perfil Clínico del Paciente")

    col1, col2 = st.columns(2)
    with col1:
        anios_experiencia = st.slider(
            "Años de experiencia del médico:",
            min_value=1.0,
            max_value=40.0,
            step=0.5,
            key="anios_experiencia",
        )
        edad = st.number_input(
            "Edad del paciente (años):",
            min_value=0,
            max_value=110,
            step=1,
            key="edad",
        )
        imc = st.number_input(
            "Índice de Masa Corporal (IMC):",
            min_value=12.0,
            max_value=60.0,
            step=0.5,
            key="imc",
        )
        es_telemedicina = st.checkbox(
            "¿Es consulta por telemedicina?",
            key="es_telemedicina",
        )

    with col2:
        presion_sistolica = st.number_input(
            "Presión arterial sistólica (mmHg):",
            min_value=80.0,
            max_value=240.0,
            step=1.0,
            key="presion_sistolica",
        )
        nivel_glucosa = st.number_input(
            "Nivel de glucosa (mg/dL):",
            min_value=60.0,
            max_value=350.0,
            step=1.0,
            key="nivel_glucosa",
        )
        nivel_riesgo = st.selectbox(
            "Nivel de riesgo clínico:",
            options=["Bajo", "Medio", "Alto"],
            key="nivel_riesgo",
        )

    X_input = pd.DataFrame([{
        "anios_experiencia": float(anios_experiencia),
        "es_telemedicina": int(es_telemedicina),
        "edad": float(edad),
        "imc": float(imc),
        "presion_sistolica": float(presion_sistolica),
        "nivel_glucosa": float(nivel_glucosa),
        "nivel_riesgo": str(nivel_riesgo),
    }])

    st.divider()
    col_btn_all, col_b1, col_b2, col_b3 = st.columns([1.4, 1, 1, 1])
    run_all = col_btn_all.button("🔮 Estimar con los 3 Modelos", type="primary", use_container_width=True)
    run_en = col_b1.button("ElasticNet", use_container_width=True)
    run_knn = col_b2.button("KNeighbors", use_container_width=True)
    run_hgb = col_b3.button("HistGradientBoosting", use_container_width=True)

    modelos_a_ejecutar = []
    if run_all:
        modelos_a_ejecutar = list(MODEL_FILES.keys())
    elif run_en:
        modelos_a_ejecutar = ["ElasticNet"]
    elif run_knn:
        modelos_a_ejecutar = ["KNeighborsRegressor"]
    elif run_hgb:
        modelos_a_ejecutar = ["HistGradientBoostingRegressor"]

    if modelos_a_ejecutar:
        predicciones = {}
        faltantes = []
        for nombre in modelos_a_ejecutar:
            modelo = load_model(MODEL_FILES[nombre])
            if modelo is None:
                faltantes.append(MODEL_FILES[nombre])
            else:
                predicciones[nombre] = float(modelo.predict(X_input)[0])

        if faltantes:
            st.error(
                f"No se encontraron los archivos de modelo: {', '.join(faltantes)}. "
                "Ejecuta primero el cuaderno `taller_salud.ipynb`."
            )
        elif predicciones:
            cols_pred = st.columns(len(predicciones))
            for idx, (nombre, valor) in enumerate(predicciones.items()):
                bloque_m = calcular_bloque_agenda(valor)
                cols_pred[idx].metric(
                    label=nombre,
                    value=f"{valor:.1f} min",
                    delta=f"Bloque: {bloque_m} min",
                    delta_color="off",
                )

            # Tomar HistGradientBoostingRegressor como referencia principal si está disponible, o el promedio
            if "HistGradientBoostingRegressor" in predicciones:
                ref_min = predicciones["HistGradientBoostingRegressor"]
            else:
                ref_min = float(np.mean(list(predicciones.values())))

            mostrar_recomendacion_negocio(ref_min, nivel_riesgo, es_telemedicina)

elif modulo == "2. Monitor de Citas y Duración (Neon DB)":
    st.subheader("📊 Citas Clínicas y Duración Registrada en Neon")
    engine = get_engine()
    if engine:
        with engine.connect() as conn:
            df = pd.read_sql(
                """
                SELECT
                    c.id_cita,
                    c.fecha_hora,
                    e.nombre AS especialidad,
                    m.anios_experiencia,
                    c.es_telemedicina,
                    p.imc,
                    h.presion_sistolica,
                    h.nivel_glucosa,
                    h.nivel_riesgo,
                    c.duracion_min
                FROM citas c
                JOIN medicos m ON c.id_medico = m.id_medico
                JOIN especialidades e ON m.id_especialidad = e.id_especialidad
                JOIN pacientes p ON c.id_paciente = p.id_paciente
                INNER JOIN historiales_clinicos h ON c.id_cita = h.id_cita
                ORDER BY c.fecha_hora DESC
                LIMIT 50;
                """,
                conn,
            )
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Registros mostrados", len(df))
        c2.metric("Duración promedio", f"{df['duracion_min'].mean():.1f} min")
        c3.metric("Telemedicina", f"{df['es_telemedicina'].mean() * 100:.1f}%")
        c4.metric("Consultas ≥ 35 min", int((df["duracion_min"] >= 35).sum()))
        st.dataframe(df, use_container_width=True)
    else:
        st.error("DATABASE_URL_ESTUDIANTE no configurada.")

elif modulo == "3. Comparativa de Modelos (Métricas)":
    st.subheader("📈 Evaluación Comparativa de los 3 Modelos de Regresión (Grupo 6)")
    metricas = load_metrics()
    if metricas:
        df_m = pd.DataFrame(metricas).sort_values(by="RMSE (min)")
        st.dataframe(df_m, use_container_width=True, hide_index=True)

        col_c1, col_c2 = st.columns(2)
        with col_c1:
            st.markdown("**RMSE por Modelo (minutos — menor es mejor)**")
            st.bar_chart(df_m.set_index("Modelo")["RMSE (min)"])
        with col_c2:
            st.markdown("**MAE por Modelo (minutos — menor es mejor)**")
            st.bar_chart(df_m.set_index("Modelo")["MAE (min)"])
    else:
        st.warning("No se encontró `metricas_modelos.json`. Ejecuta `taller_salud.ipynb` primero.")
