import streamlit as st
import pandas as pd
import unicodedata

# --- CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(
    page_title="La Dolorosa", 
    page_icon="💸",
    layout="centered"
)

# --- FUNCIONES DE UTILIDAD ---

def normalizar_nombre(texto):
    """
    Recibe un texto y devuelve su versión estandarizada:
    - Elimina tildes (NFD normalization).
    - Elimina espacios sobrantes al inicio/final.
    - Convierte a formato Título (Ej: '  maría ' -> 'Maria').
    """
    if not texto: return ""
    texto_limpio = unicodedata.normalize('NFKD', texto).encode('ASCII', 'ignore').decode('utf-8')
    return texto_limpio.strip().title()

def actualizar_participantes():
    """
    Callback de Streamlit. Se ejecuta automáticamente cuando el usuario modifica
    el campo '¿Quién pagó?'. Si el campo de participantes está vacío,
    lo rellena con el nombre del pagador por comodidad.
    """
    if not st.session_state.get('participantes_val', ''):
        st.session_state.participantes_val = st.session_state.pagador_val

def calcular_reparto(gastos):
    """
    Algoritmo de optimización de deudas (Greedy Algorithm).
    Calcula el balance neto de cada persona y cruza a los mayores deudores
    con los mayores acreedores para minimizar el número de transacciones.
    """
    balances = {}
    
    # 1. Calcular Balance Neto Global (Lo que pagué - Lo que gasté)
    for gasto in gastos:
        if not gasto['involucrados']: continue
        
        pagador = normalizar_nombre(gasto['pagador'])
        lista_involucrados = [normalizar_nombre(x) for x in gasto['involucrados']]
        
        division = gasto['monto'] / len(lista_involucrados)
        
        # El pagador recibe saldo positivo (+)
        balances[pagador] = balances.get(pagador, 0) + gasto['monto']
        # Los consumidores generan saldo negativo (-)
        for persona in lista_involucrados:
            balances[persona] = balances.get(persona, 0) - division

    # 2. Separar usuarios en Deudores (negativo) y Acreedores (positivo)
    deudores = []
    acreedores = []
    for p, c in balances.items():
        # Usamos 0.01 para evitar problemas de precisión flotante
        if c < -0.01: deudores.append({'persona': p, 'monto': c})
        elif c > 0.01: acreedores.append({'persona': p, 'monto': c})

    # Ordenamos por magnitud para priorizar las deudas más grandes
    deudores.sort(key=lambda x: x['monto'])               # Más negativo primero
    acreedores.sort(key=lambda x: x['monto'], reverse=True) # Más positivo primero

    # 3. Emparejamiento iterativo (Algoritmo Greedy)
    transacciones = []
    i_d, i_a = 0, 0
    
    while i_d < len(deudores) and i_a < len(acreedores):
        d = deudores[i_d]
        a = acreedores[i_a]
        
        # El monto a transferir es el mínimo entre la deuda total y el crédito total
        monto = min(abs(d['monto']), a['monto'])
        
        transacciones.append(f"🔴 **{d['persona']}** paga a 🟢 **{a['persona']}**: {monto:.2f} €")
        
        # Ajustamos los balances restantes tras la transacción simulada
        d['monto'] += monto
        a['monto'] -= monto
        
        # Si la persona ha saldado su cuenta (aprox 0), pasamos a la siguiente
        if abs(d['monto']) < 0.01: i_d += 1
        if a['monto'] < 0.01: i_a += 1
            
    return transacciones

# --- INTERFAZ DE USUARIO (UI) ---

st.title("💸 La Dolorosa")
st.write("Añade los gastos abajo y calcula quién debe a quién.")

# Inicialización del estado de la sesión para persistencia de datos
if 'lista_gastos' not in st.session_state:
    st.session_state.lista_gastos = []

# --- SECCIÓN DE ENTRADA DE DATOS ---

col1, col2 = st.columns([1, 1])

with col1:
    # Vinculamos este input con el callback 'on_change' para efectos visuales
    pagador_input = st.text_input(
        "¿Quién pagó?", 
        placeholder="Ej: Nacho", 
        key="pagador_val",
        on_change=actualizar_participantes
    )

with col2:
    # 'value=None' permite que el campo empiece vacío para facilitar la escritura rápida
    monto_input = st.number_input(
        "¿Cuánto (€)?", 
        min_value=0.0, 
        step=1.0, 
        value=None, 
        placeholder="0.00"
    )

otros_txt = st.text_input(
    "¿Quiénes participaron? (separados por coma)", 
    placeholder="Ej: Nacho, María, Pablo",
    key="participantes_val" 
)

# Botón para procesar y añadir el gasto
if st.button("Añadir Gasto", type="primary"):
    
    # Validaciones básicas de campos requeridos
    if pagador_input and otros_txt and monto_input:
        
        pagador_norm = normalizar_nombre(pagador_input)
        
        # Procesamiento de la lista de participantes:
        # Separar por comas, normalizar y eliminar entradas vacías
        lista_final = []
        for nombre in otros_txt.split(','):
            nombre_limpio = normalizar_nombre(nombre)
            if nombre_limpio: # Solo añadir si el nombre no está vacío
                lista_final.append(nombre_limpio)
        
        if not lista_final:
             st.warning("⚠️ No has introducido ningún participante válido.")
        else:
            # Guardar en la sesión
            st.session_state.lista_gastos.append({
                "pagador": pagador_norm,
                "monto": monto_input,
                "involucrados": lista_final
            })
            st.success(f"✅ Gasto de {pagador_norm} ({monto_input:.2f} €) añadido.")
    
    # Gestión de errores de validación
    elif not monto_input:
        st.warning("⚠️ Por favor, introduce una cantidad.")
    elif not pagador_input:
        st.warning("⚠️ Falta indicar quién pagó.")

# --- SECCIÓN DE VISUALIZACIÓN Y RESULTADOS ---

if st.session_state.lista_gastos:
    st.divider()
    
    # Encabezado con opción de borrado total
    col_head1, col_head2 = st.columns([4, 1])
    col_head1.subheader(f"📝 Lista de Gastos ({len(st.session_state.lista_gastos)})")
    
    if col_head2.button("Borrar Todo"):
        st.session_state.lista_gastos = []
        st.rerun()
    
    # Renderizado de la lista de gastos (Tarjetas individuales)
    # Usamos enumerate para obtener el índice y permitir el borrado individual
    for i, gasto in enumerate(st.session_state.lista_gastos):
        with st.container(border=True):
            c1, c2 = st.columns([5, 1])
            
            with c1:
                st.markdown(f"**{gasto['pagador']}** pagó **{gasto['monto']:.2f} €**")
                st.caption(f"Participantes: {', '.join(gasto['involucrados'])}")
            
            with c2:
                if st.button("❌", key=f"borrar_{i}", help="Eliminar este gasto"):
                    st.session_state.lista_gastos.pop(i)
                    st.rerun()

    # Botón principal de cálculo
    st.divider()
    if st.button("🚀 CALCULAR QUIÉN DEBE A QUIÉN", type="primary", use_container_width=True):
        st.subheader("💰 Resultado Final")
        resultado = calcular_reparto(st.session_state.lista_gastos)
        
        if not resultado:
            st.balloons()
            st.success("¡Todo cuadrado! Nadie debe nada.")
        else:
            for linea in resultado:
                st.info(linea)