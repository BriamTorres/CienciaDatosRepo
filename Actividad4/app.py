from pathlib import Path
import joblib
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(
    page_title="E-Commerce ML | Predictor de Estado de Órdenes",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)

MODEL_PATH = Path(__file__).resolve().parent / "modelo_taller.joblib"


@st.cache_resource
def cargar_modelo(path: Path) -> dict:
    return joblib.load(path)


artifact = cargar_modelo(MODEL_PATH)
model = artifact["model"]
scaler = artifact["scaler"]
encoder_columns = [c for c in artifact["encoder_columns"] if c != artifact["target_column"]]
scaler_cols = list(scaler.feature_names_in_)

MESES = {
    1: "Enero (1)",
    2: "Febrero (2)",
    3: "Marzo (3)",
    4: "Abril (4)",
    5: "Mayo (5)",
    6: "Junio (6)",
    7: "Julio (7)",
    8: "Agosto (8)",
    9: "Septiembre (9)",
    10: "Octubre (10)",
    11: "Noviembre (11)",
    12: "Diciembre (12)",
}

CANALES = ["Web", "Mobile", "Store"]

METODOS_PAGO = {
    "Tarjeta": "Tarjeta",
    "PSE": "PSE",
    "Efectivo": "Efectivo",
    "TC (Tarjeta de Crédito)": "TC",
    "pse (registro legado)": "pse",
    "tarjeta_credito (registro legado)": "tarjeta_credito",
}

RECOMENDACIONES = {
    "Entregada": (
        "Flujo operativo normal. Mantener seguimiento estándar de despacho y encuesta post-entrega."
    ),
    "Cancelada": (
        "Riesgo de cancelación. Validar stock inmediatamente, confirmar pago con el cliente y ofrecer despacho prioritario."
    ),
    "Devuelta": (
        "Riesgo de devolución. Verificar especificaciones del pedido (talla/color/dirección) antes del envío."
    ),
}

# ==============================================================================
# SIDEBAR INFORMATIVO
# ==============================================================================
with st.sidebar:
    st.header("Acerca del Modelo")
    st.markdown(
        f"""
        - **Algoritmo:** `{type(model).__name__}`
        - **Base de datos:** `ecommerce_taller.ordenes` (MongoDB Atlas)
        - **Registros entrenados:** 1,500 órdenes
        - **Clases objetivo:** {", ".join(model.classes_)}
        - **Autor:** Briam Stiven Torres
        """
    )
    st.divider()
    st.caption(
        "Los controles de la pantalla principal transforman automáticamente tus selecciones "
        "al formato One-Hot y escala estándar requeridos por el modelo."
    )

# ==============================================================================
# ENCABEZADO PRINCIPAL
# ==============================================================================
st.title("Predictor Inteligente del Estado de Órdenes")
st.caption(
    "Modelo Supervisado sobre MongoDB Atlas (`ecommerce_taller`) · Taller 2 · Briam Stiven Torres"
)

col_form, col_result = st.columns([1.05, 1.15], gap="large")

with col_form:
    st.subheader("Características de la Orden")

    # Presets rápidos para facilitar pruebas
    preset = st.radio(
        "Cargar escenario rápido (opcional):",
        ["Personalizado", "Compra Web Estándar", "Alto Valor + Demora", "Compra Rápida en Tienda"],
        horizontal=True,
    )

    if preset == "Compra Web Estándar":
        def_canal, def_pago, def_total, def_dias, def_items, def_mes, def_resena = (
            "Web", "Tarjeta", 420.0, 5, 2, 3, True
        )
    elif preset == "Alto Valor + Demora":
        def_canal, def_pago, def_total, def_dias, def_items, def_mes, def_resena = (
            "Web", "PSE", 3800.0, 45, 6, 11, False
        )
    elif preset == "Compra Rápida en Tienda":
        def_canal, def_pago, def_total, def_dias, def_items, def_mes, def_resena = (
            "Store", "Efectivo", 150.0, 1, 1, 6, True
        )
    else:
        def_canal, def_pago, def_total, def_dias, def_items, def_mes, def_resena = (
            "Web", "Tarjeta", 500.0, 7, 2, 3, True
        )

    c1, c2 = st.columns(2)
    canal = c1.selectbox("Canal de venta", CANALES, index=CANALES.index(def_canal))
    metodo_label = c2.selectbox(
        "Método de pago",
        list(METODOS_PAGO.keys()),
        index=list(METODOS_PAGO.values()).index(def_pago),
    )
    metodo = METODOS_PAGO[metodo_label]

    c3, c4 = st.columns(2)
    total_orden = c3.number_input(
        "Total de la orden (USD $)", min_value=0.0, max_value=50000.0, value=def_total, step=50.0
    )
    tiempo_entrega = c4.slider(
        "Tiempo estimado de entrega (días)", min_value=0, max_value=120, value=def_dias
    )

    c5, c6 = st.columns(2)
    cantidad_items = c5.slider("Cantidad de ítems distintos", min_value=1, max_value=15, value=def_items)
    mes_orden = c6.selectbox(
        "Mes de la orden", options=list(MESES.keys()), format_func=lambda m: MESES[m], index=def_mes - 1
    )

    tiene_resena = st.toggle("¿El cliente dejó reseña?", value=def_resena)

# Construir vector exacto esperado por el modelo
row = {col: 0.0 for col in encoder_columns}
row["tiempo_entrega_dias"] = float(tiempo_entrega)
row["total_orden"] = float(total_orden)
row["mes_orden"] = float(mes_orden)
row["cantidad_items"] = float(cantidad_items)
row["tiene_resena"] = 1.0 if tiene_resena else 0.0

if f"canal_venta_{canal}" in row:
    row[f"canal_venta_{canal}"] = 1.0
if f"metodo_pago_{metodo}" in row:
    row[f"metodo_pago_{metodo}"] = 1.0

df_input = pd.DataFrame([row])[encoder_columns]
df_scaled = df_input.copy()
df_scaled[scaler_cols] = scaler.transform(df_scaled[scaler_cols])

pred = model.predict(df_scaled)[0]
probs = model.predict_proba(df_scaled)[0]
df_probs = pd.DataFrame(
    {"Estado": model.classes_, "Probabilidad": probs * 100}
).sort_values("Probabilidad", ascending=True)
confianza = float(probs.max() * 100)

with col_result:
    st.subheader("Resultado de la Predicción")

    k1, k2, k3 = st.columns(3)
    k1.metric("Estado Predicho", pred)
    k2.metric("Confianza del Modelo", f"{confianza:.1f}%")
    k3.metric("Ticket Evaluado", f"${total_orden:,.2f}")

    if pred == "Entregada":
        st.success(f"**Acción sugerida:** {RECOMENDACIONES[pred]}")
    elif pred == "Cancelada":
        st.error(f"**Acción sugerida:** {RECOMENDACIONES[pred]}")
    else:
        st.warning(f"**Acción sugerida:** {RECOMENDACIONES[pred]}")

    fig = px.bar(
        df_probs,
        x="Probabilidad",
        y="Estado",
        orientation="h",
        text=df_probs["Probabilidad"].map(lambda v: f"{v:.1f}%"),
        color="Estado",
        color_discrete_map={
            "Entregada": "#059669",
            "Devuelta": "#d97706",
            "Cancelada": "#dc2626",
        },
        title="Distribución de Probabilidades por Clase",
        height=300,
    )
    fig.update_layout(
        showlegend=False,
        xaxis_title="Probabilidad (%)",
        yaxis_title="",
        xaxis_range=[0, 100],
        margin=dict(l=10, r=20, t=45, b=20),
    )
    fig.update_traces(textposition="outside")
    st.plotly_chart(fig, use_container_width=True)

    with st.expander("Ver detalle técnico del vector codificado"):
        st.dataframe(df_input, use_container_width=True)
