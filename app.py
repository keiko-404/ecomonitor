import os
import streamlit as st
from dotenv import load_dotenv
from openai import OpenAI
from datos import generar_datos

load_dotenv()  # En local: carga OPENAI_API_KEY desde .env

# En Streamlit Cloud la clave viene de st.secrets; en local, del .env
try:
    if "OPENAI_API_KEY" in st.secrets:
        os.environ["OPENAI_API_KEY"] = st.secrets["OPENAI_API_KEY"]
except Exception:
    pass

MODELO = "gpt-6-luna"  # si falla, cambia a "gpt-4o-mini"

SYSTEM_PROMPT = """Eres un ingeniero ambiental experto. Analizas datos de sensores IoT.
Responde SIEMPRE en español con este formato:
1. Semáforo general: 🟢 normal, 🟡 precaución o 🔴 crítico
2. Resumen (2 líneas)
3. Alertas (si CO2 > 1000 ppm, temperatura > 30 °C o humedad < 40 %)
4. Recomendaciones (máximo 3, accionables)
Sé preciso y no inventes datos."""

REPORTE_DEMO = """1. Semáforo general: 🟡 precaución
2. Resumen: valores dentro de lo esperado con picos puntuales de CO2.
3. Alertas: CO2 sobre 1000 ppm en varias lecturas.
4. Recomendaciones: ventilar el ambiente, revisar ocupación, repetir medición en 30 min."""

st.set_page_config(page_title="EcoMonitor IA", layout="wide")
st.title("🌱 EcoMonitor IA – Monitoreo ambiental")

if "df" not in st.session_state:
    st.session_state.df = generar_datos()

if st.button("📡 Nueva lectura de sensores"):
    st.session_state.df = generar_datos()

df = st.session_state.df
ultima = df.iloc[-1]

c1, c2, c3 = st.columns(3)
c1.metric("🌡️ Temperatura (°C)", ultima["temperatura"])
c2.metric("💧 Humedad (%)", ultima["humedad"])
c3.metric("🏭 CO₂ (ppm)", int(ultima["co2"]))

st.subheader("Temperatura y humedad")
st.line_chart(df.set_index("hora")[["temperatura", "humedad"]])
st.subheader("CO₂")
st.line_chart(df.set_index("hora")[["co2"]])

if st.button("🤖 Generar reporte con IA"):
    resumen = df[["temperatura", "humedad", "co2"]].describe().round(1).to_string()
    with st.spinner("Analizando..."):
        try:
            client = OpenAI()
            r = client.responses.create(
                model=MODELO,
                instructions=SYSTEM_PROMPT,
                input=(
                    f"Estadísticas de los últimos 30 min:\n{resumen}\n\n"
                    f"Última lectura: temperatura={ultima['temperatura']}, "
                    f"humedad={ultima['humedad']}, co2={int(ultima['co2'])}"
                ),
            )
            reporte = r.output_text
        except Exception as e:
            st.warning(f"API no disponible ({type(e).__name__}). Mostrando reporte de ejemplo.")
            reporte = REPORTE_DEMO
    st.markdown(reporte)
    st.download_button("⬇️ Descargar reporte", reporte, file_name="reporte.txt")