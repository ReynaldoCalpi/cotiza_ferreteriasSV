import streamlit as st
import pandas as pd

# Configuración de página
st.set_page_config(page_title="FerrePrice SV - Comparador General", layout="wide")

st.title("🏗️ FerrePrice El Salvador")
st.subheader("Cotizador inteligente y multi-ferretería por departamento")

# Dataset simulado ampliado para múltiples departamentos y productos
@st.cache_data
def cargar_catalogo_simulado():
    data = {
        "Departamento": ["San Salvador", "San Salvador", "La Libertad", "La Libertad", "Santa Ana", "San Miguel"],
        "Ferretería": ["Ferretería El Triunfo", "Ferretería La Económica", "Construmax", "Ferretería El Triunfo", "Ferretería Santa Ana", "Ferretería Oriental"],
        "Ubicación": ["San Salvador (Centro)", "Soyapango", "Santa Tecla", "Puerto de La Libertad", "Santa Ana (Centro)", "San Miguel (Centro)"],
        "Categoría": ["Construcción", "Pinturas", "Construcción", "Fontanería", "Construcción", "Herramientas"],
        "Producto": ["Saco de Cemento 42.5kg", "Pintura de Aceite Galón", "Varilla de Hierro 3/8\"", "Tubo PVC Hidráulico 3\"", "Saco de Cemento 42.5kg", "Taladro Percutor 1/2\""],
        "Precio": [8.75, 14.50, 6.20, 11.00, 8.90, 65.00],
        "Stock": ["Disponible", "Disponible", "Bajo pedido", "Disponible", "Disponible", "Pocas unidades"]
    }
    return pd.DataFrame(data)

df_catalogo = cargar_catalogo_simulado()

# --- Sidebar de Navegación y Filtros ---
st.sidebar.header("🔍 Criterios de Búsqueda")

# 1. Selector de Departamento
departamentos_disponibles = sorted(df_catalogo["Departamento"].unique())
depto_seleccionado = st.sidebar.selectbox("Selecciona Departamento:", departamentos_disponibles)

# Filtrar dataset por departamento seleccionado
df_depto = df_catalogo[df_catalogo["Departamento"] == depto_seleccionado]

# 2. Selector de Producto (dinámico según depto)
productos_disponibles = sorted(df_depto["Producto"].unique())
producto_seleccionado = st.sidebar.selectbox("Selecciona o busca el producto:", productos_disponibles)

# Filtrar por producto específico
df_filtrado = df_depto[df_depto["Producto"] == producto_seleccionado]

# --- Cuerpo Principal ---
st.markdown(f"### Resultados para: **{producto_seleccionado}** en **{depto_seleccionado}**")

if not df_filtrado.empty:
    # Ordenar por el mejor precio (menor a mayor)
    df_filtrado = df_filtrado.sort_values(by="Precio").reset_index(drop=True)
    
    # Mostrar tabla comparativa
    st.dataframe(
        df_filtrado[["Ferretería", "Ubicación", "Precio", "Stock"]],
        use_container_width=True,
        column_config={
            "Precio": st.column_config.NumberColumn("Precio (USD)", format="$%.2f")
        }
    )
    
    # Destacar la mejor opción
    mejor_opcion = df_filtrado.iloc[0]
    st.success(
        f"💡 **Mejor Opción:** Encontrado en **{mejor_opcion['Ferretería']}** ({mejor_opcion['Ubicación']}) "
        f"a un precio de **${mejor_opcion['Precio']:.2f}**."
    )
else:
    st.warning("No se encontraron registros exactos para este producto en el departamento seleccionado.")

# --- Módulo de Cotización / Presupuesto Personalizado ---
st.divider()
st.subheader("📋 Generador de Presupuesto por Lista")

if "lista_cotizacion" not in st.session_state:
    st.session_state.lista_cotizacion = []

col1, col2 = st.columns([2, 1])

with col1:
    prod_a_cotizar = st.selectbox("Añadir producto a lista de cotización:", df_depto["Producto"].unique(), key="select_cotiza")
    cantidad_prod = st.number_input("Cantidad requerida:", min_value=1, value=1, step=1)

with col2:
    st.write("")
    st.write("")
    if st.button("➕ Agregar a la Cotización"):
        # Buscar el precio mínimo actual de ese producto en el departamento
        item_data = df_depto[df_depto["Producto"] == prod_a_cotizar].sort_values(by="Precio").iloc[0]
        st.session_state.lista_cotizacion.append({
            "Producto": prod_a_cotizar,
            "Cantidad": cantidad_prod,
            "Ferretería Sugerida": item_data["Ferretería"],
            "Precio Unitario": item_data["Precio"],
            "Subtotal": item_data["Precio"] * cantidad_prod
        })
        st.rerun()

# Mostrar la lista acumulada si existe
if st.session_state.lista_cotizacion:
    st.write("#### Detalle de tu Cotización Actual")
    df_cotizacion = pd.DataFrame(st.session_state.lista_cotizacion)
    st.dataframe(df_cotizacion, use_container_width=True)
    
    total_presupuesto = df_cotizacion["Subtotal"].sum()
    st.metric(label="Presupuesto Estimado Total", value=f"${total_presupuesto:.2f}")
    
    if st.button("🗑️ Limpiar Cotización"):
        st.session_state.lista_cotizacion = []
        st.rerun()