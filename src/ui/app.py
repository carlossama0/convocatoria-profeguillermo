import streamlit as st
import pandas as pd
from src.main import bootstrap
from src.domain.exceptions import DomainError, ClienteInvalidoError, DatosNoEncontradosError

# Configuración de la página
st.set_page_config(
    page_title="TeleSistema Central - Gestión de Clientes",
    page_icon="📺",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Inyectar estilos CSS para lograr una interfaz premium y moderna (Estilo Glassmorphic / Dark Mode Adaptado)
st.markdown("""
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');
        
        /* Modificar fuente global */
        html, body, [class*="css"], .stApp {
            font-family: 'Outfit', sans-serif;
        }

        /* Banner de cabecera */
        .header-container {
            background: linear-gradient(135deg, #1e0b36 0%, #3b1566 50%, #6312a9 100%);
            padding: 2.5rem;
            border-radius: 20px;
            color: white;
            margin-bottom: 2rem;
            box-shadow: 0 10px 30px rgba(99, 18, 169, 0.25);
            position: relative;
            overflow: hidden;
        }
        
        .header-title {
            font-size: 2.5rem;
            font-weight: 700;
            margin: 0;
            letter-spacing: -0.5px;
        }
        
        .header-subtitle {
            font-size: 1.1rem;
            opacity: 0.85;
            margin-top: 0.5rem;
            font-weight: 300;
        }

        /* Tarjetas de KPI */
        .kpi-card {
            background: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.1);
            backdrop-filter: blur(10px);
            border-radius: 16px;
            padding: 1.5rem;
            text-align: center;
            box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.15);
            transition: all 0.3s ease;
        }
        
        .kpi-card:hover {
            transform: translateY(-5px);
            border-color: rgba(99, 18, 169, 0.4);
            box-shadow: 0 12px 40px 0 rgba(99, 18, 169, 0.15);
        }
        
        .kpi-value {
            font-size: 2.2rem;
            font-weight: 700;
            color: #9d4edd;
            margin-bottom: 0.2rem;
        }
        
        .kpi-label {
            font-size: 0.9rem;
            text-transform: uppercase;
            letter-spacing: 1px;
            opacity: 0.7;
        }

        /* Insignia de conexión */
        .badge {
            display: inline-flex;
            align-items: center;
            padding: 0.4rem 1rem;
            border-radius: 50px;
            font-size: 0.9rem;
            font-weight: 600;
            margin-top: 1rem;
        }
        
        .badge-online {
            background-color: rgba(46, 204, 113, 0.15);
            color: #2ecc71;
            border: 1px solid rgba(46, 204, 113, 0.3);
            animation: pulse 2s infinite;
        }
        
        .badge-offline {
            background-color: rgba(241, 196, 15, 0.15);
            color: #f1c40f;
            border: 1px solid rgba(241, 196, 15, 0.3);
        }

        @keyframes pulse {
            0% {
                box-shadow: 0 0 0 0 rgba(46, 204, 113, 0.4);
            }
            70% {
                box-shadow: 0 0 0 10px rgba(46, 204, 113, 0);
            }
            100% {
                box-shadow: 0 0 0 0 rgba(46, 204, 113, 0);
            }
        }
    </style>
""", unsafe_allow_html=True)

# Iniciar contenedor de dependencias
@st.cache_resource
def get_container():
    return bootstrap(api_url="http://localhost:8000", db_path="clientes_local.db")

container = get_container()

# Cabecera principal de la televisora
api_online = container.fallback_repo.api_online

status_badge = f"""
<div class="badge badge-online">🟢 Servidor Central (API) - Conexión Activa</div>
""" if api_online else """
<div class="badge badge-offline">⚠️ Modo Contingencia (SQLite Local) - Desconectado</div>
"""

st.markdown(f"""
    <div class="header-container">
        <h1 class="header-title">TELESISTEMA CENTRAL</h1>
        <div class="header-subtitle">Sistema de Control de Contratos de Publicidad y Producción</div>
        {status_badge}
    </div>
""", unsafe_allow_html=True)

# Layout de Streamlit: Formulario (izquierda) y Visualización (derecha)
col_form, col_visual = st.columns([1, 2], gap="large")

with col_form:
    st.markdown("### 📝 Registrar Solicitud de Servicio")
    
    with st.form("registro_cliente_form", clear_on_submit=True):
        nombre = st.text_input("Nombre del Cliente / Representante*", placeholder="Ej. Juan Pérez")
        empresa = st.text_input("Empresa o Razón Social (Opcional)", placeholder="Ej. Distribuidora del Sur")
        email = st.text_input("Correo Electrónico*", placeholder="Ej. jperez@empresa.com")
        telefono = st.text_input("Teléfono*", placeholder="Ej. +502 5555-1234")
        
        servicio = st.selectbox(
            "Servicio a Contratar*",
            [
                "Publicidad Primetime",
                "Patrocinio de Noticiero",
                "Producción de Spot",
                "Cobertura de Evento",
                "Menciones en Vivo"
            ]
        )
        
        presupuesto = st.number_input("Presupuesto en USD*", min_value=0.0, step=500.0, format="%.2f")
        notas = st.text_area("Notas o Requerimientos Especiales", placeholder="Ej. Spot de 30 segundos durante la transmisión deportiva.")
        
        submit_btn = st.form_submit_form_button = st.form_submit_button("Registrar Contrato", use_container_width=True)
        
        if submit_btn:
            try:
                # LLAMADA AL CASO DE USO (UI llama a casos de uso, sin lógica de negocio)
                nuevo_cliente = container.registrar_cliente_use_case.ejecutar(
                    nombre=nombre,
                    email=email,
                    telefono=telefono,
                    servicio=servicio,
                    presupuesto=presupuesto,
                    empresa=empresa if empresa.strip() else None,
                    notas=notas if notas.strip() else None
                )
                st.success(f"✅ ¡Contrato registrado exitosamente con ID {nuevo_cliente.id[:8]}...!")
                st.balloons()
            except ClienteInvalidoError as err:
                st.error(f"❌ Error de Validación de Datos:\n{err}")
            except DomainError as err:
                st.error(f"❌ Error en el Sistema:\n{err}")
            except Exception as err:
                st.error(f"❌ Ocurrió un error inesperado: {err}")

# Obtener los clientes para la visualización y KPIs
try:
    clientes = container.listar_clientes_use_case.ejecutar()
except DomainError as err:
    st.error(f"⚠️ Error al listar clientes: {err}")
    clientes = []

# Calcular KPIs
total_clientes = len(clientes)
presupuesto_total = sum(c.presupuesto for c in clientes)
servicios_solicitados = {}
for c in clientes:
    servicios_solicitados[c.servicio] = servicios_solicitados.get(c.servicio, 0) + 1
servicio_popular = max(servicios_solicitados, key=servicios_solicitados.get) if servicios_solicitados else "N/A"

with col_visual:
    # Fila de KPIs
    st.markdown("### 📊 Indicadores Clave (KPIs)")
    kpi_col1, kpi_col2, kpi_col3 = st.columns(3)
    
    with kpi_col1:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-value">{total_clientes}</div>
                <div class="kpi-label">Contratos Totales</div>
            </div>
        """, unsafe_allow_html=True)
        
    with kpi_col2:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-value">${presupuesto_total:,.2f}</div>
                <div class="kpi-label">Presupuesto Acumulado (USD)</div>
            </div>
        """, unsafe_allow_html=True)
        
    with kpi_col3:
        st.markdown(f"""
            <div class="kpi-card">
                <div class="kpi-value" style="font-size: 1.4rem; padding: 0.5rem 0;">{servicio_popular}</div>
                <div class="kpi-label">Servicio Más Solicitado</div>
            </div>
        """, unsafe_allow_html=True)
        
    st.markdown("---")
    
    # Buscador y listado
    st.markdown("### 🔎 Listado de Contratos")
    
    search_query = st.text_input("Buscar cliente por nombre o empresa", placeholder="Escribe para buscar...")
    
    # Filtrar clientes según búsqueda
    if search_query:
        clientes_filtrados = [
            c for c in clientes if 
            search_query.lower() in c.nombre.lower() or 
            (c.empresa and search_query.lower() in c.empresa.lower())
        ]
    else:
        clientes_filtrados = clientes

    if not clientes_filtrados:
        st.info("No se encontraron contratos registrados que coincidan con la búsqueda.")
    else:
        # Convertir a DataFrame para mostrarlo ordenadamente en Streamlit
        data = []
        for c in clientes_filtrados:
            data.append({
                "ID": c.id,
                "Cliente": c.nombre,
                "Empresa": c.empresa or "N/A",
                "Email": c.email,
                "Teléfono": c.telefono,
                "Servicio": c.servicio,
                "Presupuesto (USD)": f"${c.presupuesto:,.2f}",
                "Fecha Registro": c.fecha_registro,
                "Estado": c.estado
            })
            
        df = pd.DataFrame(data)
        
        # Mostrar tabla interactiva de Streamlit
        st.dataframe(
            df.drop(columns=["ID"]), 
            use_container_width=True,
            hide_index=True
        )

        # Acciones sobre clientes (Ver Detalle y Eliminar)
        st.markdown("#### Acciones Rápidas")
        action_col1, action_col2 = st.columns(2)
        
        with action_col1:
            cliente_seleccionado_id = st.selectbox(
                "Seleccionar Contrato por ID",
                options=[c.id for c in clientes_filtrados],
                format_func=lambda cid: f"{next(c.nombre for c in clientes_filtrados if c.id == cid)} ({next(c.servicio for c in clientes_filtrados if c.id == cid)})"
            )
            
        with action_col2:
            st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
            eliminar_btn = st.button("🗑️ Eliminar Contrato Seleccionado", use_container_width=True, type="secondary")
            
            if eliminar_btn and cliente_seleccionado_id:
                try:
                    container.eliminar_cliente_use_case.ejecutar(cliente_seleccionado_id)
                    st.success("El contrato ha sido eliminado.")
                    st.rerun()
                except DatosNoEncontradosError as err:
                    st.error(f"No se pudo eliminar el cliente: {err}")
                except DomainError as err:
                    st.error(f"Error al eliminar: {err}")

# Barra lateral informativa
with st.sidebar:
    st.markdown("## 📺 Acerca del Sistema")
    st.info("""
        Este sistema gestiona los contratos comerciales de la televisora aplicando **Arquitectura Hexagonal**.
        
        El flujo principal guarda en un **Servidor API Central (Remoto)**. 
        Si el servidor falla, el **Mecanismo de Fallback** redirige la persistencia en tiempo real a una base de datos **SQLite local**, de forma transparente para el usuario.
        
        Cuando el servidor vuelve a estar disponible, la base de datos local se sincroniza automáticamente con el servidor central.
    """)
    
    st.markdown("### 🧪 Panel de Pruebas")
    st.markdown("""
        **Para probar el Fallback:**
        1. Levanta la API: `python3 src/mock_api.py`
        2. La app Streamlit mostrará **Conexión Activa** 🟢
        3. Apaga la API (Ctrl+C en la consola de la API)
        4. Recarga la app: cambiará a **Modo Contingencia** ⚠️ sin romperse.
        5. Vuelve a levantar la API: la app sincronizará los datos registrados localmente y volverá a **Conexión Activa** 🟢.
    """)
