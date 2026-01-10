import streamlit as st
import pandas as pd
import plotly.express as px
import wbdata
import datetime

# ---------------------------
# Configuração da página
# ---------------------------
st.set_page_config(page_title="GDP Dashboard", layout="wide")

st.title("🌎 GDP Dashboard")
st.markdown("Explore o PIB de diferentes países do mundo com dados do World Bank.")

# ---------------------------
# Seleção de países
# ---------------------------
countries = wbdata.get_country(display=False)
country_names = [c['name'] for c in countries]

selected_countries = st.multiselect(
    "Selecione os países que deseja visualizar:",
    country_names
)

# ---------------------------
# Seleção de anos
# ---------------------------
start_year, end_year = st.slider(
    "Escolha o intervalo de anos",
    1960, 2022, (2000, 2022)
)
dates = (datetime.datetime(start_year, 1, 1), datetime.datetime(end_year, 1, 1))

# ---------------------------
# Buscar e mostrar dados
# ---------------------------
if selected_countries:
    codes = [c['id'] for c in countries if c['name'] in selected_countries]
    data = wbdata.get_dataframe({"NY.GDP.MKTP.CD": "GDP"}, country=codes, data_date=dates)
    data.reset_index(inplace=True)

    st.subheader("Dados do PIB")
    st.dataframe(data)

    # ---------------------------
    # Gráfico interativo
    # ---------------------------
    fig = px.line(
        data, x="date", y="GDP", color="country",
        markers=True, title="Evolução do PIB por País"
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Selecione pelo menos um país para visualizar os dados.")
