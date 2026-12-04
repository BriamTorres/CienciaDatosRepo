# Guía de Ejecución de Aplicaciones Streamlit (`Actividad4`)

Esta carpeta contiene dos aplicaciones interactivas en **Streamlit** generadas a partir de los talleres de Machine Learning sobre la base de datos `ecommerce_taller` (MongoDB Atlas):

1. **`app.py`** — Predicción del estado de órdenes (Modelos Supervisados, requiere `modelo_taller.joblib`).
2. **`dss_no_supervisado.py`** — Sistema de Soporte a la Toma de Decisiones (DSS) con K-Means, Isolation Forest y PCA conectado en vivo a MongoDB Atlas (requiere `modelo_no_supervisado.joblib`).

---

## 1. Requisitos previos

Asegúrate de tener activado el entorno virtual `.venv` del proyecto (o tener instaladas las dependencias en tu entorno de Python):

```powershell
# Desde la carpeta raíz del repositorio:
.\.venv\Scripts\Activate.ps1
```

Si falta alguna librería, instálala con:

```powershell
pip install streamlit pymongo dnspython certifi pandas numpy scikit-learn joblib plotly
```

---

## 2. Ubicarse en la carpeta `Actividad4`

Es **obligatorio** ejecutar Streamlit desde dentro de la carpeta `Actividad4` para que las aplicaciones encuentren los archivos `.joblib` en el directorio actual:

```powershell
cd .\Actividad4
```

---

## 3. Ejecutar `app.py` (Taller 2 — Modelos Supervisados)

Con el entorno `(.venv)` activado, ejecuta:

```powershell
streamlit run app.py
```

*(Si no tienes el entorno activado, usa `..\.venv\Scripts\python.exe -m streamlit run app.py`.)*

- Se abrirá automáticamente en tu navegador en `http://localhost:8501`.
- Permite ingresar las características de una orden, predecir su `estado` (`Entregada`, `Cancelada`, `Devuelta`) y visualizar las probabilidades por clase.

---

## 4. Ejecutar `dss_no_supervisado.py` (Taller 3 — DSS No Supervisado)

Con el entorno `(.venv)` activado, ejecuta:

```powershell
streamlit run dss_no_supervisado.py
```

*(Si no tienes el entorno activado, usa `..\.venv\Scripts\python.exe -m streamlit run dss_no_supervisado.py`.)*

- Se abrirá en `http://localhost:8501` (o en el siguiente puerto disponible, ej. `8502`, si `app.py` sigue abierto).
- Incluye cuatro pestañas:
  - **Mapa de Segmentación y Perfiles (PCA + K-Means)**
  - **Motor de Estrategia Prescriptiva**
  - **Auditoría de Anomalías Operativas (Isolation Forest)**
  - **Clasificador en Tiempo Real**

> **Nota:** Si deseas ejecutar ambas aplicaciones al mismo tiempo, especifica un puerto distinto para la segunda:
> ```powershell
> streamlit run dss_no_supervisado.py --server.port 8502
> ```

---

## 5. Detener la aplicación

En la terminal donde se está ejecutando Streamlit, presiona `Ctrl + C`.
