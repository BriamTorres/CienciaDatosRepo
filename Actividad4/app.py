from pathlib import Path
import streamlit as st
import joblib
import pandas as pd

# Cargar modelo y pre-procesamiento
MODEL_PATH = Path(__file__).resolve().parent / 'modelo_taller.joblib'
artifact = joblib.load(MODEL_PATH)
model = artifact['model']
scaler = artifact['scaler']
encoder_columns = artifact['encoder_columns']
target_column = artifact['target_column']

st.title('Predicción Inteligente del Estado de Órdenes (E-Commerce)')
st.write('Ingresa los valores numéricos (usa 0 o 1 para las variables categóricas codificadas):')

# Generar inputs dinámicos basados en las columnas esperadas (excepto la columna objetivo)
input_data = {}
for col in encoder_columns:
    if col == target_column:
        continue
    val = st.number_input(f'Valor para {col}', value=0.0)
    input_data[col] = val

if st.button('Predecir'):
    try:
        df_input = pd.DataFrame([input_data])
        num_cols = list(scaler.feature_names_in_)
        df_input[num_cols] = scaler.transform(df_input[num_cols])
        pred = model.predict(df_input)
        st.success(f'Predicción del estado: {pred[0]}')
        if hasattr(model, 'predict_proba'):
            probs = pd.DataFrame(model.predict_proba(df_input), columns=model.classes_).T
            probs.columns = ['Probabilidad']
            st.subheader('Probabilidades por clase')
            st.bar_chart(probs)
    except Exception as e:
        st.error(f'Error al predecir: {e}')
