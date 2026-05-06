import streamlit as st
import pandas as pd

st.title("DataInsight Analytics Laboratorio 2")

@st.cache_data
def cargar(archivo):
    return pd.read_csv(archivo, encoding="latin-1", engine="python", on_bad_lines="skip")

ev  = cargar("Electric_Vehicle_Population_Data.csv")
gym = cargar("GymExerciseTracking.csv")
sg  = cargar("steam_store_data_2024.csv")
nf  = cargar("netflix_titles.csv")

# Limpiar columnas de Steam
sg["Precio_num"]    = pd.to_numeric(sg["price"].astype(str).str.replace("[$,]", "", regex=True), errors="coerce")
sg["Descuento_num"] = pd.to_numeric(sg["salePercentage"].astype(str).str.replace("%", ""), errors="coerce")

st.header("1. Lectura y Exploración Inicial")

def explorar(df, nombre):
    st.subheader(nombre)
    st.write(f"**Filas:** {df.shape[0]}  |  **Columnas:** {df.shape[1]}")
    st.write("**Columnas:**", list(df.columns))
    st.dataframe(df.head(6))
    st.dataframe(df.describe())

explorar(ev,  "Vehículos Eléctricos")
explorar(gym, "Gimnasio")
explorar(sg,  "Videojuegos (Steam)")
explorar(nf,  "Netflix")


st.header("2. Ingreso de Nuevos Datos")

st.subheader("Nuevo vehículo eléctrico")
with st.form("form_ev"):
    año   = st.number_input("Model Year",    min_value=2000, max_value=2025, value=2022)
    marca = st.text_input("Make",   value="Tesla")
    model = st.text_input("Model",  value="Model 3")
    rango = st.number_input("Electric Range", min_value=0, value=250)
    precio= st.number_input("Base MSRP",     min_value=0.0, value=40000.0)
    if st.form_submit_button("Agregar vehículo"):
        nueva_fila = {"Model Year": año, "Make": marca, "Model": model,
                      "Electric Range": rango, "Base MSRP": precio}
        ev = pd.concat([ev, pd.DataFrame([nueva_fila])], ignore_index=True)
        st.success("Vehículo agregado.")
        st.dataframe(ev.tail(3))

st.subheader("Nuevo registro de gimnasio")
with st.form("form_gym"):
    cal  = st.number_input("Calories_Burned",               min_value=0.0, value=300.0)
    dur  = st.number_input("Session_Duration (hours)",      min_value=0.0, value=1.0)
    freq = st.number_input("Workout_Frequency (days/week)", min_value=0, max_value=7, value=3)
    grasa= st.number_input("Fat_Percentage",                min_value=0.0, max_value=100.0, value=20.0)
    bmi  = st.number_input("BMI",                           min_value=0.0, value=25.0)
    exp  = st.number_input("Experience_Level",              min_value=1, max_value=3, value=1)
    if st.form_submit_button("Agregar registro"):
        nueva_fila = {"Calories_Burned": cal, "Session_Duration (hours)": dur,
                      "Workout_Frequency (days/week)": freq, "Fat_Percentage": grasa,
                      "BMI": bmi, "Experience_Level": exp}
        gym = pd.concat([gym, pd.DataFrame([nueva_fila])], ignore_index=True)
        st.success("Registro agregado.")
        st.dataframe(gym.tail(3))


st.header("3. Filtrado de Datos")

st.subheader("Vehículos Eléctricos")
año_filtro = st.number_input("Año anterior a:", min_value=2000, max_value=2025, value=2020, key="ev_año")
st.dataframe(ev[ev["Model Year"] < año_filtro])

precio_filtro = st.number_input("Precio base menor a ($):", min_value=0.0, max_value=845000.0, value=50000.0, key="ev_precio")
st.dataframe(ev[ev["Base MSRP"] < precio_filtro])

st.subheader("Gimnasio")
cal_filtro = st.number_input("Calorías quemadas ≥:", min_value=0.0, value=300.0, key="gym_cal")
st.dataframe(gym[gym["Calories_Burned"] >= cal_filtro])

grasa_filtro = st.number_input("Porcentaje de grasa ≤ (%):", min_value=0.0, max_value=100.0, value=25.0, key="gym_grasa")
st.dataframe(gym[gym["Fat_Percentage"] <= grasa_filtro])

st.subheader("Videojuegos (Steam)")
precio_sg = st.number_input("Precio mayor a ($):", min_value=0.0, value=10.0, key="sg_precio")
st.dataframe(sg[sg["Precio_num"] > precio_sg])

desc_sg = st.number_input("Descuento menor a (%):", min_value=0.0, max_value=100.0, value=50.0, key="sg_desc")
st.dataframe(sg[sg["Descuento_num"] < desc_sg])

st.subheader("Netflix")
nf["duration_min"] = pd.to_numeric(nf["duration"].astype(str).str.extract(r"(\d+)")[0], errors="coerce")

dur_nf = st.number_input("Duración mayor a (min):", min_value=0, value=90, key="nf_dur")
st.dataframe(nf[(nf["type"] == "Movie") & (nf["duration_min"] > dur_nf)])

año_nf = st.number_input("Año de lanzamiento antes de:", min_value=2000, max_value=2025, value=2020, key="nf_año")
st.dataframe(nf[nf["release_year"] < año_nf])


st.header("4. Exploración Avanzada")

def categorizar_rango(r):
    if r < 100:    return "Bajo"
    elif r <= 250: return "Medio"
    else:          return "Alto"

def categorizar_frecuencia(f):
    if f < 3:      return "Baja"
    elif f <= 5:   return "Moderada"
    else:          return "Alta"

def categorizar_precio_sg(p):
    if p < 10:     return "Baja"
    elif p <= 24:  return "Media"
    else:          return "Alta"

def categorizar_audiencia(r):
    ninos = ["G", "TV-Y", "TV-G", "TV-Y7", "TV-Y7-FV"]
    adol  = ["PG", "TV-PG"]
    aj    = ["PG-13", "TV-14"]
    adult = ["R", "TV-MA", "NC-17"]
    if r in ninos:   return "Niños"
    elif r in adol:  return "Adolescentes"
    elif r in aj:    return "Adultos Jóvenes"
    elif r in adult: return "Adultos"
    else:            return "Sin clasificar"

ev["RangoCategoria"]   = ev["Electric Range"].apply(categorizar_rango)
gym["NivelFrecuencia"] = gym["Workout_Frequency (days/week)"].apply(categorizar_frecuencia)
sg["GamaJuego"]        = sg["Precio_num"].apply(categorizar_precio_sg)
nf["TipoAudiencia"]    = nf["rating"].apply(categorizar_audiencia)

st.subheader("Conteo por Categoría")
col1, col2 = st.columns(2)
with col1:
    st.write("**Vehículos – RangoCategoria**")
    st.dataframe(ev["RangoCategoria"].value_counts().reset_index())
    st.write("**Gimnasio – NivelFrecuencia**")
    st.dataframe(gym["NivelFrecuencia"].value_counts().reset_index())
with col2:
    st.write("**Videojuegos – GamaJuego**")
    st.dataframe(sg["GamaJuego"].value_counts().reset_index())
    st.write("**Netflix – TipoAudiencia**")
    st.dataframe(nf["TipoAudiencia"].value_counts().reset_index())

st.subheader("Análisis Agrupado")

st.write("**Vehículos Eléctricos**")
st.dataframe(ev.groupby("RangoCategoria").agg(
    Media_MSRP=("Base MSRP", "mean"),
    Media_Year=("Model Year", "mean"),
    Std_Range=("Electric Range", "std")
).reset_index())

st.write("**Gimnasio**")
st.dataframe(gym.groupby("NivelFrecuencia").agg(
    Media_Duracion=("Session_Duration (hours)", "mean"),
    Media_Experiencia=("Experience_Level", "mean"),
    Std_BMI=("BMI", "std")
).reset_index())

st.write("**Videojuegos**")
st.dataframe(sg.groupby("GamaJuego").agg(
    Media_Precio=("Precio_num", "mean"),
    Media_Descuento=("Descuento_num", "mean"),
    Std_Precio=("Precio_num", "std")
).reset_index())

st.write("**Netflix**")
st.dataframe(nf.groupby("TipoAudiencia").agg(
    Tipo_comun=("type", lambda x: x.mode()[0] if len(x) > 0 else "N/A"),
    Duracion_promedio=("duration_min", "mean")
).reset_index())

st.header("5. Gráficas de Barras")

st.subheader("Vehículos Eléctricos")
st.write("**Cantidad por categoría de rango**")
st.bar_chart(ev["RangoCategoria"].value_counts())

st.write("**Top 10 marcas más comunes**")
st.bar_chart(ev["Make"].value_counts().head(10))

st.write("**Vehículos por año de modelo**")
st.bar_chart(ev["Model Year"].value_counts().sort_index())

st.subheader("Gimnasio")
st.write("**Cantidad por nivel de frecuencia**")
st.bar_chart(gym["NivelFrecuencia"].value_counts())

st.write("**Cantidad por nivel de experiencia**")
st.bar_chart(gym["Experience_Level"].value_counts().sort_index())

st.write("**Promedio de calorías por nivel de experiencia**")
st.bar_chart(gym.groupby("Experience_Level")["Calories_Burned"].mean())

st.subheader("Videojuegos (Steam)")
st.write("**Cantidad por gama de precio**")
st.bar_chart(sg["GamaJuego"].value_counts())

st.write("**Distribución de reseñas recientes**")
st.bar_chart(sg["recentReviews"].value_counts().head(10))

st.write("**Promedio de descuento por gama**")
st.bar_chart(sg.groupby("GamaJuego")["Descuento_num"].mean())

st.subheader("Netflix")
st.write("**Cantidad por tipo de audiencia**")
st.bar_chart(nf["TipoAudiencia"].value_counts())

st.write("**Películas vs Series**")
st.bar_chart(nf["type"].value_counts())

st.write("**Top 10 países con más producciones**")
paises = nf["country"].dropna().str.split(", ").explode()
st.bar_chart(paises.value_counts().head(10))


st.header("6. Preguntas Clave")

st.subheader("Vehículos Eléctricos")
corr_ev = ev[["Electric Range", "Model Year"]].corr().loc["Electric Range", "Model Year"]
st.write(f"**¿Mayor rango = modelo más reciente?** Correlación: **{corr_ev:.3f}**")
st.dataframe(ev.nlargest(50, "Electric Range")[["Model Year", "Electric Range"]].describe())

corr_precio = ev[["Base MSRP", "Electric Range"]].corr().loc["Base MSRP", "Electric Range"]
st.write(f"**¿Más caro = mayor rango?** Correlación: **{corr_precio:.3f}**")
st.dataframe(ev.groupby("RangoCategoria")["Base MSRP"].mean().reset_index())

st.subheader("Gimnasio")
corr_gym1 = gym[["Calories_Burned", "Session_Duration (hours)"]].corr().loc["Calories_Burned", "Session_Duration (hours)"]
st.write(f"**¿Más calorías = sesión más larga?** Correlación: **{corr_gym1:.3f}**")
st.dataframe(gym.groupby("NivelFrecuencia")[["Calories_Burned", "Session_Duration (hours)"]].mean().reset_index())

corr_gym2 = gym[["Fat_Percentage", "Experience_Level"]].corr().loc["Fat_Percentage", "Experience_Level"]
st.write(f"**¿Menos grasa = más experiencia?** Correlación: **{corr_gym2:.3f}**")
st.dataframe(gym.groupby("Experience_Level")["Fat_Percentage"].mean().reset_index())

st.subheader("Videojuegos")
st.write("**¿Juegos de gama alta tienen mejores reseñas?**")
st.dataframe(sg.groupby("GamaJuego")["recentReviews"].value_counts().unstack(fill_value=0))

st.subheader("Netflix")
st.write("**Top 10 títulos más recientes**")
st.dataframe(nf.sort_values("release_year", ascending=False)[["title", "type", "release_year"]].head(10))

st.write("**Países con más producciones**")
st.dataframe(paises.value_counts().head(10).reset_index())

st.header("7. Guardado de Resultados")

if st.button("Guardar los 4 archivos CSV actualizados"):
    ev.to_csv("Electric_Vehicle_Population_Actualizado.csv",  index=False)
    gym.to_csv("GymExerciseTracking_Actualizado.csv",          index=False)
    sg.to_csv("steam_store_data_2024_Actualizado.csv",         index=False)
    nf.to_csv("netflix_titles_Actualizado.csv",                index=False)
    st.success("Archivos guardados correctamente.")