import streamlit as st
import json
import os
import pandas as pd
import folium
from streamlit_folium import st_folium
from folium.plugins import MarkerCluster
import branca.colormap as cm
import plotly.express as px

# Configuración de la página
st.set_page_config(
    page_title="Geopolítica y Seguridad de Ecuador",
    page_icon="🇪🇨",
    layout="wide"
)

# Título y descripción
st.title('Geopolítica y Seguridad del Ecuador 🇪🇨')
st.markdown('''
Explora de forma interactiva la estructura geopolítica del Ecuador, 
incluyendo índices de riesgo por provincia y puntos de interés estratégico.
''')

# Cargar datos de los archivos JSON
@st.cache_data
def load_json(file_name):
    ruta = os.path.join("datos", file_name)
    with open(ruta, encoding="utf-8") as f:
        data = json.load(f)
    return data

# Cargar datos geopolíticos de Ecuador
ecuador_data = load_json("ecuador.json")
geo_data = load_json("datos_geopoliticos.json")

# Instalar las dependencias necesarias
import sys
import subprocess

def install_packages():
    packages = ["folium", "streamlit-folium", "branca"]
    for package in packages:
        if package not in sys.modules:
            st.write(f"Instalando {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])
            st.write(f"{package} instalado correctamente.")

# Solo ejecutar la instalación si es necesario
try:
    import folium
    from streamlit_folium import st_folium
    from folium.plugins import MarkerCluster
    import branca.colormap as cm
except ImportError:
    install_packages()
    import folium
    from streamlit_folium import st_folium
    from folium.plugins import MarkerCluster
    import branca.colormap as cm

# Coordenadas centrales de Ecuador
ECUADOR_CENTER = [-1.8312, -78.1834]

# Configuración del diseño de la interfaz
st.sidebar.title("Filtros y Opciones")
st.sidebar.markdown("---")

# Filtros en la barra lateral
st.sidebar.subheader("Navegación Geopolítica")

# Mostrar estructura geopolítica de forma dinámica con opción "Todas"
regiones = ["Todas"] + [r["nombre"] for r in ecuador_data["regiones"]]
region_sel = st.sidebar.selectbox("Selecciona una región:", regiones)

if region_sel == "Todas":
    # En modo "Todas", no mostrar selector de provincia
    # Usar la primera provincia de la primera región para referencia
    region = ecuador_data["regiones"][0]
    provincia = region["provincias"][0]
    prov_sel = "Todas"  # Mantener consistencia con la lógica
    st.sidebar.info("Seleccione una región para visualizar las provincias")
else:
    # Si se seleccionó una región específica
    region = next(r for r in ecuador_data["regiones"] if r["nombre"] == region_sel)
    provincias = [p["nombre"] for p in region["provincias"]]
    prov_sel = st.sidebar.selectbox("Selecciona una provincia:", provincias)
    provincia = next(p for p in region["provincias"] if p["nombre"] == prov_sel)

# Filtro para puntos de interés
st.sidebar.markdown("---")
st.sidebar.subheader("Puntos de Interés Estratégicos")
tipos_puntos = ["Todos"] + list(set(punto["tipo"] for punto in geo_data["puntos_geopoliticos"]))
tipo_seleccionado = st.sidebar.selectbox("Filtrar por tipo:", tipos_puntos)

# Filtro para índice de riesgo
st.sidebar.markdown("---")
st.sidebar.subheader("Índice de Riesgo")
min_riesgo, max_riesgo = st.sidebar.slider(
    "Rango de índice de riesgo:", 
    min_value=0.0, 
    max_value=10.0, 
    value=(0.0, 10.0),
    step=0.5
)

# Mostrar información de la provincia seleccionada en la barra lateral
st.sidebar.markdown("---")
if region_sel != "Todas" or prov_sel != "Todas":
    st.sidebar.subheader(f"Provincia: {provincia['nombre']}")
    st.sidebar.write(f"Capital: {provincia['capital']}")

    # Indicador de riesgo en la barra lateral
    indice_provincia = next((i for i in geo_data["indicadores_seguridad"] if i["provincia"] == provincia["nombre"]), None)
    if indice_provincia:
        st.sidebar.markdown(f"**Índice de riesgo:** {indice_provincia['indice_riesgo']}/10")
        
        # Usar colores para representar el nivel de riesgo
        color = "green"
        if indice_provincia["indice_riesgo"] >= 8:
            color = "red"
        elif indice_provincia["indice_riesgo"] >= 6:
            color = "orange"
        elif indice_provincia["indice_riesgo"] >= 4:
            color = "yellow"
            
        st.sidebar.markdown(f"<div style='background-color: {color}; padding: 5px; border-radius: 5px;'>Nivel de riesgo: {'Alto' if indice_provincia['indice_riesgo'] >= 8 else 'Medio' if indice_provincia['indice_riesgo'] >= 4 else 'Bajo'}</div>", unsafe_allow_html=True)

    # Información de cantones en la barra lateral (solo si no está en modo "Todas" para región)
    if region_sel != "Todas" and prov_sel != "Todas" and provincia["cantones"]:
        cantones = [c["nombre"] for c in provincia["cantones"]]
        canton_sel = st.sidebar.selectbox("Cantones:", cantones)
        canton = next(c for c in provincia["cantones"] if c["nombre"] == canton_sel)
        
        # Información de parroquias en la barra lateral
        if canton["parroquias"]:
            st.sidebar.markdown("**Parroquias:**")
            for parroquia in canton["parroquias"]:
                st.sidebar.write(f"- {parroquia}")
        else:
            st.sidebar.info("Este cantón no tiene parroquias registradas.")
    elif region_sel == "Todas":
        st.sidebar.info("Selecciona una región específica para ver provincias, cantones y parroquias.")
else:
    st.sidebar.info("Seleccione una región y provincia para visualizar los cantones")

# Columna para visualización
# Coordenadas aproximadas de las capitales provinciales (para el mapa coroplético)
CAPITALES_PROVINCIALES = {
    "Guayaquil": [-2.1962, -79.8862],
    "Quito": [-0.2299, -78.5249],
    "Cuenca": [-2.9001, -79.0059],
    "Portoviejo": [-1.0546, -80.4544],
    "Machala": [-3.2586, -79.9605],
    "Loja": [-3.9913, -79.2056],
    "Tena": [-0.9837, -77.8152],
    "Puyo": [-1.4925, -77.9965],
    "Puerto Baquerizo Moreno": [-0.9037, -89.6094],
    "Ambato": [-1.2389, -78.6207],
    "Riobamba": [-1.6635, -78.6541],
    "Tulcán": [0.8111, -77.7173],
    "Esmeraldas": [0.9592, -79.6548],
    "Babahoyo": [-1.8016, -79.5035],
    "Guaranda": [-1.5906, -78.9997],
    "Latacunga": [-0.9354, -78.6124],
    "Ibarra": [0.3517, -78.1223],
    "Nueva Loja": [0.0911, -76.8930],
    "Macas": [-2.3039, -78.1192],
    "Francisco de Orellana": [-0.4683, -76.9871],
    "Azogues": [-2.7397, -78.8471],
    "Zamora": [-4.0691, -78.9531],
    "Santa Elena": [-2.2267, -80.8583],
    "Santo Domingo": [-0.2539, -79.1733]
}

# Función para crear el mapa coroplético
def crear_mapa():
    # Crear el mapa base centrado en Ecuador
    m = folium.Map(location=ECUADOR_CENTER, zoom_start=7, tiles='CartoDB positron')
    
    # Añadir marcadores para los puntos de interés
    marker_cluster = MarkerCluster().add_to(m)
    
    # Filtrar puntos por tipo seleccionado
    puntos_filtrados = geo_data["puntos_geopoliticos"]
    if tipo_seleccionado != "Todos":
        puntos_filtrados = [p for p in puntos_filtrados if p["tipo"] == tipo_seleccionado]
    
    # Crear iconos personalizados por tipo
    iconos = {
        "Puerto Comercial": "ship",
        "Puerto de Carga": "ship",
        "Refinería": "industry",
        "Extracción Petrolera": "tint",
        "Extracción Minera": "gem",
        "Centro de Poder Político": "landmark",
        "Base Militar": "flag",
        "Infraestructura Aeroespacial / Militar": "plane",
        "Frontera Estratégica": "exchange",
        "Activo Estratégico": "shield-alt",
        "Estación Científica": "flask",
        "Infraestructura Energética": "bolt"
    }
    
    colores = {
        "Puerto Comercial": "blue",
        "Puerto de Carga": "lightblue",
        "Refinería": "red",
        "Extracción Petrolera": "black",
        "Extracción Minera": "darkpurple",
        "Centro de Poder Político": "darkred",
        "Base Militar": "darkgreen",
        "Infraestructura Aeroespacial / Militar": "cadetblue",
        "Frontera Estratégica": "purple",
        "Activo Estratégico": "green",
        "Estación Científica": "orange",
        "Infraestructura Energética": "lightred"
    }
    
    # Añadir marcadores para puntos de interés
    for punto in puntos_filtrados:
        icono = iconos.get(punto["tipo"], "info-sign")
        color = colores.get(punto["tipo"], "gray")
        
        # Crear HTML para el popup
        popup_html = f"""
        <div style="width: 250px">
            <h4>{punto["nombre"]}</h4>
            <b>Tipo:</b> {punto["tipo"]}<br>
            <b>Importancia:</b> {punto["importancia"]}<br><br>
            <p>{punto["descripcion"]}</p>
        </div>
        """
        
        iframe = folium.IFrame(html=popup_html, width=300, height=180)
        popup = folium.Popup(iframe, max_width=300)
        
        folium.Marker(
            location=[punto["ubicacion"]["lat"], punto["ubicacion"]["lon"]],
            popup=popup,
            tooltip=punto["nombre"],
            icon=folium.Icon(color=color, icon=icono, prefix='fa')
        ).add_to(marker_cluster)
    
    # Añadir provincias con coloración por índice de riesgo
    # En una implementación real, aquí se añadirían las capas GeoJSON de las provincias
    # Para este ejemplo, usamos marcadores circulares para representar el índice de riesgo
    
    # Filtrar por rango de riesgo
    indices_filtrados = [i for i in geo_data["indicadores_seguridad"] 
                        if min_riesgo <= i["indice_riesgo"] <= max_riesgo]
    
    # Crear escala de colores para el índice de riesgo
    colormap = cm.LinearColormap(
        colors=['green', 'yellow', 'orange', 'red'],
        vmin=1, vmax=10,
        caption='Índice de Riesgo de Seguridad (1-10)'
    )
    # Configurar la escala con posición específica
    colormap = colormap.to_step(index=[1, 3, 6, 8, 10])
    m.add_child(colormap)
    
    # Añadir marcadores de riesgo para cada provincia
    # Mostrar solo círculos para todas las provincias si estamos en modo "Todas" y no hay provincia seleccionada
    # o mostrar solo el círculo de la provincia seleccionada
    for indice in indices_filtrados:
        # Buscar la provincia en los datos de ecuador para obtener capital
        provincia_found = False
        capital = None
        
        # Decidir qué provincias mostrar basado en la selección
        if region_sel != "Todas":
            # Si hay una región específica seleccionada, mostrar solo la provincia específica
            if indice["provincia"] != prov_sel:
                continue
        else:
            # Si estamos en el modo "Todas" para región
            if prov_sel != "Todas" and indice["provincia"] != prov_sel:
                # Si se seleccionó una provincia específica en el modo "Todas", mostrar solo esa
                continue
        
        for region in ecuador_data["regiones"]:
            for prov in region["provincias"]:
                if prov["nombre"] == indice["provincia"]:
                    capital = prov["capital"]
                    provincia_found = True
                    break
            if provincia_found:
                break
        
        if capital and capital in CAPITALES_PROVINCIALES:
            ubicacion = CAPITALES_PROVINCIALES[capital]
            
            # Crear HTML para el popup de riesgo
            factores_riesgo = "<br>".join([f"- {factor}" for factor in indice["factores"]])
            popup_html = f"""
            <div style="width: 250px">
                <h4>Provincia: {indice["provincia"]}</h4>
                <b>Índice de Riesgo:</b> {indice["indice_riesgo"]}/10<br>
                <b>Capital:</b> {capital}<br><br>
                <b>Factores de Riesgo:</b><br>
                {factores_riesgo}
            </div>
            """
            
            iframe = folium.IFrame(html=popup_html, width=300, height=200)
            popup = folium.Popup(iframe, max_width=300)
            
            # Usar el color según el índice de riesgo
            color = colormap(indice["indice_riesgo"])
        
            # Crear círculo con tamaño proporcional al riesgo
            radio = indice["indice_riesgo"] * 7000  # Radio en metros
            folium.Circle(
                radius=radio,
                location=ubicacion,  # Usamos la ubicación real de la capital
                popup=popup,
                tooltip=f"{indice['provincia']}: {indice['indice_riesgo']}/10",
                color=color,
                fill=True,
                fill_opacity=0.4
            ).add_to(m)
    
    return m

# Crear columnas para la interfaz principal
col1, col2 = st.columns([2, 1])

with col1:
    st.header("Mapa Geopolítico de Ecuador")
    
    # Crear y mostrar el mapa
    try:
        mapa = crear_mapa()
        st_folium(mapa, width=800, height=600)
    except Exception as e:
        st.error(f"Error al cargar el mapa: {e}")
        st.info("Es necesario instalar las bibliotecas: folium, streamlit-folium y branca.")
        st.code("pip install folium streamlit-folium branca")

# Mostrar información detallada en la columna derecha
with col2:
    st.header("Información Detallada")
    
    # Mostrar información de la provincia seleccionada
    if region_sel != "Todas" or prov_sel != "Todas":
        provincia_info = next((i for i in geo_data["indicadores_seguridad"] if i["provincia"] == prov_sel), None)
        
        if provincia_info:
            st.subheader(f"Índice de Riesgo: {provincia_info['provincia']}")
            
            # Determinar el color específico basado en el índice de riesgo
            indice_valor = provincia_info["indice_riesgo"]
            if indice_valor >= 8:
                color_barra = "#ff0000"  # Rojo para alto riesgo
            elif indice_valor >= 6:
                color_barra = "#ff8c00"  # Naranja para riesgo medio-alto
            elif indice_valor >= 4:
                color_barra = "#ffff00"  # Amarillo para riesgo medio
            else:
                color_barra = "#00ff00"  # Verde para riesgo bajo
            
            # Crear un medidor visual del índice de riesgo con colores específicos
            fig = px.bar(
                x=[indice_valor],
                y=["Índice de Riesgo"],
                orientation="h",
                range_x=[0, 10],
                labels={"x": "Nivel de Riesgo (1-10)", "y": ""},
                text=[f"{indice_valor}/10"]
            )
            fig.update_traces(
                marker_color=color_barra,
                textposition="outside", 
                textfont_size=16, 
                textfont_color="white"
            )
            fig.update_layout(
                height=120, 
                margin=dict(l=0, r=30, t=0, b=0),
                showlegend=False
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Mostrar factores de riesgo
            st.subheader("Factores de Riesgo:")
            for factor in provincia_info["factores"]:
                st.write(f"• {factor}")
    else:
        st.info("Selecciona una provincia específica para ver su índice de riesgo detallado.")
    
    # Mostrar puntos de interés según el filtro seleccionado
    st.markdown("---")
    st.subheader("Puntos de Interés Estratégico")
    
    # Solo mostrar puntos si se ha seleccionado un tipo específico (no "Todos")
    if tipo_seleccionado != "Todos":
        # Filtrar puntos de interés por tipo seleccionado
        puntos_filtrados = [punto for punto in geo_data["puntos_geopoliticos"] if punto["tipo"] == tipo_seleccionado]
        
        if puntos_filtrados:
            for punto in puntos_filtrados:
                st.markdown(f"**{punto['nombre']}**")
                st.write(f"Tipo: {punto['tipo']} | Importancia: {punto['importancia']}")
                with st.expander("Ver detalles"):
                    st.write(punto["descripcion"])
                    st.write(f"Ubicación: {punto['ubicacion']['lat']}, {punto['ubicacion']['lon']}")
        else:
            st.info(f"No hay puntos de interés del tipo '{tipo_seleccionado}'.")
    else:
        st.info("Selecciona un tipo específico de punto de interés en el filtro para ver sus detalles.")

# Mostrar análisis geopolítico
st.markdown("---")
st.subheader("Análisis Geopolítico Nacional")

# Crear tablas y gráficos de resumen
tab1, tab2 = st.tabs(["Índices de Seguridad", "Puntos Estratégicos"])

with tab1:
    # Crear gráfico de barras para índices de riesgo por provincia
    indices_df = pd.DataFrame(geo_data["indicadores_seguridad"])
    
    # Ordenar por índice de riesgo
    indices_df = indices_df.sort_values("indice_riesgo", ascending=False)
    
    # Crear gráfico de barras
    fig = px.bar(
        indices_df, 
        x="provincia", 
        y="indice_riesgo",
        color="indice_riesgo",
        color_continuous_scale=["green", "yellow", "orange", "red"],
        title="Índice de Riesgo de Seguridad por Provincia",
        labels={"provincia": "Provincia", "indice_riesgo": "Índice de Riesgo (1-10)"}
    )
    fig.update_layout(
        xaxis={'categoryorder':'total descending', 'tickangle': 45},
        height=500
    )
    st.plotly_chart(fig, use_container_width=True)
    
with tab2:
    # Crear gráfico circular por tipo de punto estratégico
    puntos_df = pd.DataFrame(geo_data["puntos_geopoliticos"])
    conteo_tipos = puntos_df["tipo"].value_counts().reset_index()
    conteo_tipos.columns = ["Tipo", "Cantidad"]
    
    fig = px.pie(
        conteo_tipos, 
        values="Cantidad", 
        names="Tipo",
        title="Distribución de Puntos Estratégicos por Tipo",
        hole=0.4,  # Hacer un donut chart para mejor visualización
        color_discrete_sequence=px.colors.qualitative.Bold  # Usar una paleta de colores más distintos
    )
    fig.update_layout(height=500, legend=dict(orientation="h", y=-0.1))
    fig.update_traces(textposition='inside', textinfo='percent')  # Solo mostrar porcentaje
    st.plotly_chart(fig, use_container_width=True)
    
    # Añadir tabla de puntos por importancia (mejorada)
    # Ordenar los niveles de importancia para una mejor visualización
    importancia_order = ["Extrema", "Alta", "Media", "Media-Alta", "Baja"]
    puntos_df["importancia"] = pd.Categorical(
        puntos_df["importancia"], 
        categories=importancia_order, 
        ordered=True
    )
    importancia_df = puntos_df.groupby(["tipo", "importancia"], observed=True).size().reset_index(name="cantidad")
    importancia_df = importancia_df.sort_values(["importancia", "tipo"])
    
    fig = px.bar(
        importancia_df,
        x="tipo",
        y="cantidad",
        color="importancia",
        title="Puntos Estratégicos por Importancia",
        labels={"tipo": "Tipo", "cantidad": "Cantidad", "importancia": "Nivel de Importancia"},
        color_discrete_sequence=px.colors.sequential.Viridis,
        category_orders={"importancia": importancia_order}
    )
    fig.update_layout(legend=dict(orientation="h", y=-0.15))
    st.plotly_chart(fig, use_container_width=True)

# Información adicional al final
st.divider()
st.markdown("""
### Acerca de la Geopolítica del Ecuador

Ecuador es un país estratégicamente ubicado en América del Sur, con una posición privilegiada que incluye territorio continental, insular (Galápagos) y proyección a la Antártida. Está dividido en 4 regiones (Costa, Sierra, Amazonía e Insular), con 24 provincias, cada una con su propia capital y múltiples cantones y parroquias.

#### Elementos de la geopolítica ecuatoriana:

1. **Posición geográfica:** Ecuador se encuentra en la costa pacífica de Sudamérica, en la línea ecuatorial, lo que le otorga una posición estratégica para el comercio marítimo y aéreo.

2. **Recursos naturales:** El país posee importantes recursos naturales, incluyendo petróleo en la región amazónica, minerales en la Sierra, y una extraordinaria biodiversidad en todo su territorio.

3. **Fronteras:** Comparte fronteras con Colombia y Perú, con los que ha tenido conflictos históricos y actuales desafíos de seguridad.

4. **Proyección marítima:** A través de las Islas Galápagos, Ecuador tiene una importante proyección en el Océano Pacífico y control de una extensa zona económica exclusiva.

**Notas metodológicas:**
- El índice de riesgo se calcula en una escala del 1 al 10, donde 10 representa el máximo riesgo de seguridad.
- Los factores de riesgo incluyen variables como delincuencia organizada, narcotráfico, conflictos fronterizos y disputas territoriales.
- Los puntos estratégicos se clasifican según su importancia geopolítica para el país en: Alta, Media, Baja o Extrema.
""")