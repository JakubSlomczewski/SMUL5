import streamlit as st
import pandas as pd
import requests
import matplotlib.pyplot as plt

API_URL = "http://backend:8000"


st.set_page_config(
    page_title="Regresja liniowa",
    page_icon="📈"
)

st.title("Regresja liniowa - FastAPI + Streamlit")
st.write("Aplikacja umożliwia predykcję wartości y dla podanego x oraz dotrenowanie modelu nowym punktem.")


st.header("Predykcja wartości y")

x_predict = st.number_input(
    "Podaj wartość x do predykcji",
    value=1.0
)

if st.button("Oblicz predykcję"):
    response = requests.post(
        f"{API_URL}/model/predict",
        json={
            "x": x_predict,
            "y": None
        }
    )

    if response.status_code == 200:
        result = response.json()

        st.success(f"Dla x = {result['x']} przewidywane y = {result['y']:.4f}")
    else:
        st.error("Wystąpił błąd podczas predykcji.")


st.header("Dotrenowanie modelu")

x_train = st.number_input(
    "Podaj nowe x",
    value=11.0
)

y_train = st.number_input(
    "Podaj nowe y",
    value=21.0
)

if st.button("Dodaj punkt i dotrenuj model"):
    response = requests.post(
        f"{API_URL}/model/train",
        json={
            "x": x_train,
            "y": y_train
        }
    )

    if response.status_code == 200:
        st.success("Punkt został dodany, a model został ponownie wytrenowany.")
    else:
        st.error("Wystąpił błąd podczas dotrenowywania modelu.")


st.header("Aktualne dane treningowe i wykres")

data_response = requests.get(f"{API_URL}/model/data")
params_response = requests.get(f"{API_URL}/model/params")

if data_response.status_code == 200 and params_response.status_code == 200:
    data = data_response.json()
    params = params_response.json()

    df = pd.DataFrame(data)

    st.subheader("Tabela danych treningowych")
    st.dataframe(df)

    coef = params["coef"]
    intercept = params["intercept"]

    st.subheader("Parametry modelu")
    st.write(f"Współczynnik kierunkowy: **{coef:.4f}**")
    st.write(f"Wyraz wolny: **{intercept:.4f}**")
    st.write(f"Równanie regresji: **y = {coef:.4f}x + {intercept:.4f}**")

    st.subheader("Wykres punktowy z linią regresji")

    fig, ax = plt.subplots()

    ax.scatter(df["x"], df["y"], label="Dane treningowe")

    x_line = df["x"].sort_values()
    y_line = coef * x_line + intercept

    ax.plot(x_line, y_line, label="Linia regresji")

    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.legend()

    st.pyplot(fig)

else:
    st.error("Nie udało się pobrać danych z backendu.")