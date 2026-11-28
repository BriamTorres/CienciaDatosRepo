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

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_FILES = {
    "ElasticNet": os.path.join(BASE_DIR, "modelo_elasticnet.joblib"),
    "KNeighborsRegressor": os.path.join(BASE_DIR, "modelo_knn.joblib"),
    "HistGradientBoostingRegressor": os.path.join(BASE_DIR, "modelo_histgb.joblib"),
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
    metrics_path = os.path.join(BASE_DIR, "metricas_modelos.json")
    if os.path.exists(metrics_path):
        with open(metrics_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def get_model_mae(nombre_modelo: str) -> float:
    """Obtiene el MAE de test guardado para construir bandas de confianza operativas."""
    metricas = load_metrics()
    if metricas:
        for m in metricas:
            if m.get("Modelo") == nombre_modelo:
                return float(m.get("MAE (min)", 3.5))
    return 3.5


def calcular_bloque_agenda(minutos_pred: float) -> int:
    """Redondea al bloque estándar de 5 minutos superior (mín 15, máx 50 min)."""
    bloque = int(math.ceil(minutos_pred / 5.0) * 5)
    return max(15, min(50, bloque))


def evaluar_confianza_modelo(
    predicciones: dict,
    edad: int,
    imc: float,
    presion_sistolica: float,
    nivel_glucosa: float,
):
    """Evalúa la confianza operativa según consenso entre modelos y realismo clínico."""
    valores = list(predicciones.values())
    rango_modelos = (max(valores) - min(valores)) if len(valores) > 1 else 0.0

    alertas_fuera_rango = []
    if imc < 16 or imc > 45:
        alertas_fuera_rango.append("IMC extremo fuera del rango típico de entrenamiento")
    if presion_sistolica < 85 or presion_sistolica >= 180:
        alertas_fuera_rango.append("presión sistólica en zona crítica")
    if nivel_glucosa < 65 or nivel_glucosa >= 220:
        alertas_fuera_rango.append("glucosa en nivel extremo")
    if edad < 10 or edad > 90:
        alertas_fuera_rango.append("edad en los extremos de la muestra")

    if len(valores) == 1:
        nivel = "Media (1 modelo)"
        detalle = "Se ejecutó un solo modelo; ejecuta los 3 para validar consenso entre algoritmos."
    elif rango_modelos <= 5.0 and not alertas_fuera_rango:
        nivel = "Alta"
        detalle = f"Fuerte consenso entre los 3 modelos (diferencia máx: {rango_modelos:.1f} min) y variables dentro de rangos clínicos habituales."
    elif rango_modelos <= 10.0 and len(alertas_fuera_rango) <= 1:
        nivel = "Media"
        detalle = f"Dispersión moderada entre modelos ({rango_modelos:.1f} min). Conviene respetar la holgura sugerida."
    else:
        nivel = "Baja (Validar)"
        motivo = f"alta dispersión entre modelos ({rango_modelos:.1f} min)" if rango_modelos > 10.0 else "valores clínicos atípicos"
        detalle = f"Precaución por {motivo}. Se recomienda criterio del coordinador médico antes de confirmar."

    return nivel, detalle, alertas_fuera_rango


def mostrar_recomendacion_negocio(
    predicciones: dict,
    ref_model_name: str,
    ref_min: float,
    edad: int,
    imc: float,
    presion_sistolica: float,
    nivel_glucosa: float,
    nivel_riesgo: str,
    es_telemedicina: bool,
):
    bloque = calcular_bloque_agenda(ref_min)
    holgura = max(0, bloque - round(ref_min))
    mae_ref = get_model_mae(ref_model_name)
    banda_inf = max(10.0, ref_min - mae_ref)
    banda_sup = min(60.0, ref_min + mae_ref)

    nivel_conf, detalle_conf, alertas_atipicas = evaluar_confianza_modelo(
        predicciones, edad, imc, presion_sistolica, nivel_glucosa
    )

    st.subheader("📋 Recomendación Operativa de Agenda y Confianza")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Duración Estimada (Ref.)", f"{ref_min:.1f} min", delta=f"Rango: {banda_inf:.0f}–{banda_sup:.0f} min", delta_color="off")
    c2.metric("Bloque Sugerido", f"{bloque} min")
    c3.metric("Holgura de Seguridad", f"+{holgura} min")
    c4.metric("Confianza Operativa", nivel_conf)

    st.caption(f"**Análisis de confianza ({ref_model_name}, MAE ±{mae_ref:.1f} min):** {detalle_conf}")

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

    # Factores exógenos inteligentes (lo que el modelo NO ve pero ocurre en la clínica real)
    with st.expander("🧠 Factores Exógenos y Consideraciones de la Vida Real (Fuera del Modelo)", expanded=True):
        st.markdown(
            "El modelo explica **~82% de la variabilidad (`R² = 0.8212`)** a partir de datos históricos estructurados; "
            "sin embargo, en la operación real existen variables exógenas que el agendador debe considerar:"
        )
        consideraciones = []
        if es_telemedicina:
            consideraciones.append("**Conectividad en telemedicina:** Fallas de audio/video o demora en conexión del paciente pueden añadir 3–7 min no previstos.")
        else:
            consideraciones.append("**Flujo en sala y examen físico:** Retrasos en admisión, toma de signos previos o disponibilidad de consultorio físico.")
        if edad >= 60:
            consideraciones.append("**Acompañamiento y polifarmacia (≥ 60 años):** Pacientes mayores suelen requerir explicación pausada de fórmulas médicas o presencia de familiar.")
        if presion_sistolica >= 140 or nivel_glucosa >= 180:
            consideraciones.append("**Descompensación aguda en consulta:** Signos elevados pueden requerir estabilización, toma de electrocardiograma o remisión inmediata.")
        if alertas_atipicas:
            consideraciones.append(f"**Valores poco frecuentes detectados:** {', '.join(alertas_atipicas)} — el modelo extrapola fuera de la zona más densa de datos.")
        consideraciones.append("**Motivo y tipo de cita (no incluidos en el modelo):** Una consulta de *primera vez*, entrega de resultados complejos o barrera idiomática toma más tiempo que un control rutinario.")

        for item in consideraciones:
            st.markdown(f"- {item}")


# --- Helpers de interpretación clínica en tiempo real para cada variable ---
def nota_experiencia(val: float) -> str:
    if val < 3:
        return "🟢 Médico junior (< 3 años) · Suele tomar más tiempo en revisión clínica y registro."
    if val <= 10:
        return "🟡 Experiencia intermedia (3–10 años) · Promedio habitual de consulta."
    return "🔵 Especialista senior (> 10 años) · Mayor agilidad diagnóstica y de resolución."


def nota_edad(val: int) -> str:
    if val < 18:
        return "🟡 Pediátrico/Adolescente (< 18) · Requiere tiempo adicional de entrevista con acudiente."
    if val <= 59:
        return "🟢 Adulto (18–59 años) · Rango estándar de la población clínica (promedio ~49 años)."
    return "🟠 Adulto mayor (≥ 60 años) · Mayor probabilidad de comorbilidades y educación terapéutica."


def nota_imc(val: float) -> str:
    if val < 18.5:
        return "🟡 Bajo peso (< 18.5) · Posible valoración nutricional adicional."
    if val < 25.0:
        return "🟢 Peso saludable (18.5–24.9) · Rango óptimo de referencia."
    if val < 30.0:
        return "🟡 Sobrepeso moderado (25.0–29.9) · Muy común en consulta (promedio clínica ~29.8)."
    if val < 40.0:
        return "🟠 Obesidad (30.0–39.9) · Mayor riesgo metabólico y ajuste de plan de manejo."
    return "🔴 Obesidad severa (≥ 40.0) · Caso complejo poco frecuente; exige valoración integral."


def nota_presion(val: float) -> str:
    if val < 90:
        return "🟠 Hipotensión (< 90 mmHg) · Valor bajo; descartar mareo o deshidratación."
    if val <= 120:
        return "🟢 Presión óptima/normal (90–120 mmHg) · Salud cardiovascular ideal."
    if val <= 139:
        return "🟡 Presión elevada/limítrofe (121–139 mmHg) · Moderada; refuerzo en hábitos."
    if val <= 179:
        return "🟠 Hipertensión (140–179 mmHg) · Requiere ajuste de medicación y control."
    return "🔴 Crisis hipertensiva (≥ 180 mmHg) · Valor crítico extremo; posible atención prioritaria."


def nota_glucosa(val: float) -> str:
    if val < 70:
        return "🟠 Hipoglucemia (< 70 mg/dL) · Nivel bajo; verificar síntomas de alarma."
    if val <= 99:
        return "🟢 Glucosa normal en ayunas (70–99 mg/dL) · Control metabólico saludable."
    if val <= 125:
        return "🟡 Rango moderado / prediabetes (100–125 mg/dL) · Seguimiento preventivo."
    if val <= 199:
        return "🟠 Hiperglucemia / diabetes (126–199 mg/dL) · Requiere ajuste terapéutico."
    return "🔴 Hiperglucemia severa (≥ 200 mg/dL) · Descompensación marcada; consulta más extensa."


def nota_riesgo(val: str) -> str:
    mapa = {
        "Bajo": "🟢 Riesgo Bajo · Paciente estable para control preventivo o seguimiento ágil.",
        "Medio": "🟡 Riesgo Medio · Condición crónica controlada o factores moderados.",
        "Alto": "🔴 Riesgo Alto · Múltiples comorbilidades o signos alterados; requiere bloque amplio.",
    }
    return mapa.get(val, "")


# Inicializar valores por defecto en session_state para soportar casos de prueba en vivo
DEFAULTS = {
    "anios_experiencia": 10.0,
    "es_telemedicina": False,
    "edad": 45,
    "imc": 27.5,
    "presion_sistolica": 120.0,
    "nivel_glucosa": 95.0,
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
    st.caption("Ajusta cada variable para ver en tiempo real su interpretación clínica frente a valores promedio saludables.")

    col1, col2 = st.columns(2)
    with col1:
        anios_experiencia = st.slider(
            "Años de experiencia del médico:",
            min_value=1.0,
            max_value=40.0,
            step=0.5,
            key="anios_experiencia",
        )
        st.caption(nota_experiencia(anios_experiencia))

        edad = st.number_input(
            "Edad del paciente (años):",
            min_value=0,
            max_value=110,
            step=1,
            key="edad",
        )
        st.caption(nota_edad(edad))

        imc = st.number_input(
            "Índice de Masa Corporal (IMC):",
            min_value=12.0,
            max_value=60.0,
            step=0.5,
            key="imc",
        )
        st.caption(nota_imc(imc))

        es_telemedicina = st.checkbox(
            "¿Es consulta por telemedicina?",
            key="es_telemedicina",
        )
        st.caption(
            "💻 Modalidad virtual: evita traslados, sujeta a estabilidad de conexión."
            if es_telemedicina
            else "🏥 Modalidad presencial: incluye examen físico y flujo en consultorio."
        )

    with col2:
        presion_sistolica = st.slider(
            "Presión arterial sistólica (mmHg):",
            min_value=80.0,
            max_value=240.0,
            step=1.0,
            key="presion_sistolica",
        )
        st.caption(nota_presion(presion_sistolica))

        nivel_glucosa = st.slider(
            "Nivel de glucosa (mg/dL):",
            min_value=60.0,
            max_value=350.0,
            step=1.0,
            key="nivel_glucosa",
        )
        st.caption(nota_glucosa(nivel_glucosa))

        nivel_riesgo = st.selectbox(
            "Nivel de riesgo clínico:",
            options=["Bajo", "Medio", "Alto"],
            key="nivel_riesgo",
        )
        st.caption(nota_riesgo(nivel_riesgo))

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

            if "HistGradientBoostingRegressor" in predicciones:
                ref_model_name = "HistGradientBoostingRegressor"
                ref_min = predicciones[ref_model_name]
            else:
                ref_model_name = list(predicciones.keys())[0]
                ref_min = float(np.mean(list(predicciones.values())))

            mostrar_recomendacion_negocio(
                predicciones=predicciones,
                ref_model_name=ref_model_name,
                ref_min=ref_min,
                edad=edad,
                imc=imc,
                presion_sistolica=presion_sistolica,
                nivel_glucosa=nivel_glucosa,
                nivel_riesgo=nivel_riesgo,
                es_telemedicina=es_telemedicina,
            )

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
