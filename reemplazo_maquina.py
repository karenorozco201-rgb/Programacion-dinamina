# reemplazo_maquina.py
import streamlit as st
import pandas as pd

st.set_page_config(page_title="Reemplazo de Máquina", page_icon="🛠️", layout="centered")

def money(x):
    """Formatea número como pesos"""
    try:
        if x is None or (isinstance(x, float) and pd.isna(x)):
            return "-"
        return f"${int(round(x)):,.0f}"
    except:
        return str(x)

# -------------------------
# Encabezado
# -------------------------
st.title("🔧 Política Óptima de Reemplazo de Máquina (Programación Dinámica)")

st.markdown(
    "### 🧾 Problema planteado:\n"
    "Una compañía necesita determinar la **política de reemplazo** para una máquina que a la fecha tiene **tres años de edad**, "
    "durante los siguientes **4 años (n = 4)**.  \n"
    "Una máquina de **6 años de edad debe ser reemplazada**.  \n"
    "El costo de una nueva es de **$100,000**.  \n"
    "La siguiente tabla da los datos del problema:"
)

# -------------------------
# Datos iniciales
# -------------------------
if "editable_table" not in st.session_state:
    st.session_state.editable_table = pd.DataFrame({
        "Edad (años)": [0, 1, 2, 3, 4, 5, 6],
        "Ingresos R(X) ($)": [20000, 19000, 18500, 17200, 15500, 14000, 12200],
        "Costo Operación C(X) ($)": [200, 600, 1200, 1500, 1700, 1800, 2200],
        "Valor Desecho S(X) ($)": [0, 80000, 60000, 50000, 30000, 10000, 5000]
    })

if "COST_NEW" not in st.session_state:
    st.session_state.COST_NEW = 100000

# Campo editable para costo nueva máquina
st.markdown("### 💰 Valor de adquisición de una nueva máquina")
st.session_state.COST_NEW = st.number_input(
    "Costo nueva máquina ($)",
    min_value=10000,
    max_value=1000000,
    value=st.session_state.COST_NEW,
    step=1000
)

# Tabla editable completa
st.markdown("### 📊 Datos del problema (puedes editar todos los valores)")
edited = st.data_editor(
    st.session_state.editable_table,
    num_rows="fixed",
    use_container_width=True
)
st.session_state.editable_table = edited

COST_NEW = st.session_state.COST_NEW

# -------------------------
# Función principal de cálculo
# -------------------------
def calcular_etapas_from_table(df_table, COST_NEW):
    # Construir diccionarios R, C, S
    R = {int(row["Edad (años)"]): float(row["Ingresos R(X) ($)"]) for _, row in df_table.iterrows()}
    C = {int(row["Edad (años)"]): float(row["Costo Operación C(X) ($)"]) for _, row in df_table.iterrows()}
    S = {int(row["Edad (años)"]): float(row["Valor Desecho S(X) ($)"]) for _, row in df_table.iterrows()}

    # Validar edades 0..6 presentes
    for a in range(0, 7):
        if a not in R or a not in C or a not in S:
            raise ValueError(f"Falta fila para edad {a} en la tabla.")

    etapas = {}
    base_replace = R[0] - C[0] - COST_NEW

    # Etapa 4 (última)
    F_next = {}
    t4 = []
    for x in [1, 2, 3, 6]:
        if x == 6:
            conservar = None
            reemplazar = base_replace + S[x] + S[1]
            F = reemplazar
            dec = "Reemplazar (obligatorio)"
        else:
            conservar = R[x] - C[x] + S[x + 1]
            reemplazar = base_replace + S[x] + S[1]
            if conservar >= reemplazar:
                F = conservar
                dec = "Conservar"
            else:
                F = reemplazar
                dec = "Reemplazar"
        t4.append({"Edad": x, "Conservar ($)": conservar, "Reemplazar ($)": reemplazar, "F* ($)": F, "Decisión": dec})
        F_next[x] = F
    etapas[4] = t4

    # Etapa 3
    t3 = []
    F_next3 = {}
    for x in [1, 2, 5]:
        succ = F_next.get(x + 1, S.get(x + 1, 0))
        conservar = R[x] - C[x] + succ
        reemplazar = base_replace + S[x] + F_next.get(1, S[1])
        if conservar >= reemplazar:
            F = conservar
            dec = "Conservar"
        else:
            F = reemplazar
            dec = "Reemplazar"
        t3.append({"Edad": x, "Conservar ($)": conservar, "Reemplazar ($)": reemplazar, "F* ($)": F, "Decisión": dec})
        F_next3[x] = F
    etapas[3] = t3

    # Etapa 2
    t2 = []
    F_next2 = {}
    for x in [1, 4]:
        succ = F_next3.get(x + 1, S.get(x + 1, 0))
        conservar = R[x] - C[x] + succ
        reemplazar = base_replace + S[x] + F_next3.get(1, S[1])
        if conservar >= reemplazar:
            F = conservar
            dec = "Conservar"
        else:
            F = reemplazar
            dec = "Reemplazar"
        t2.append({"Edad": x, "Conservar ($)": conservar, "Reemplazar ($)": reemplazar, "F* ($)": F, "Decisión": dec})
        F_next2[x] = F
    etapas[2] = t2

    # Etapa 1
    t1 = []
    for x in [3]:
        succ = F_next2.get(x + 1, S.get(x + 1, 0))
        conservar = R[x] - C[x] + succ
        reemplazar = base_replace + S[x] + F_next2.get(1, S[1])
        if conservar >= reemplazar:
            F = conservar
            dec = "Conservar"
        else:
            F = reemplazar
            dec = "Reemplazar"
        t1.append({"Edad": x, "Conservar ($)": conservar, "Reemplazar ($)": reemplazar, "F* ($)": F, "Decisión": dec})
    etapas[1] = t1

    return etapas

# -------------------------
# Estado y botones
# -------------------------
if "etapas_resultados" not in st.session_state:
    st.session_state.etapas_resultados = calcular_etapas_from_table(st.session_state.editable_table, COST_NEW)
if "etapa_actual" not in st.session_state:
    st.session_state.etapa_actual = 4

if st.button("🔁 Calcular nuevamente"):
    try:
        st.session_state.etapas_resultados = calcular_etapas_from_table(st.session_state.editable_table, COST_NEW)
        st.session_state.etapa_actual = 4
        st.success("¡Cálculos actualizados correctamente!")
    except Exception as e:
        st.error(f"Error al calcular: {e}")

# -------------------------
# Mostrar resultados
# -------------------------
explicaciones = {
    4: ("Etapa 4 — Año final", "Conservar = R(X) − C(X) + S(X+1)\nReemplazar = R(0) − C(0) − CostoNueva + S(X) + S(1)"),
    3: ("Etapa 3 — Año 3", "Conservar = R(X) − C(X) + F4*(X+1)\nReemplazar = R(0) − C(0) − CostoNueva + S(X) + F4*(1)"),
    2: ("Etapa 2 — Año 2", "Conservar = R(X) − C(X) + F3*(X+1)\nReemplazar = R(0) − C(0) − CostoNueva + S(X) + F3*(1)"),
    1: ("Etapa 1 — Año 1", "Conservar = R(X) − C(X) + F2*(X+1)\nReemplazar = R(0) − C(0) − CostoNueva + S(X) + F2*(1)")
}

etapa = st.session_state.etapa_actual
titulo, formula = explicaciones[etapa]
st.subheader(titulo)
st.text(f"Fórmulas:\n{formula}")

tabla = pd.DataFrame(st.session_state.etapas_resultados[etapa])
tabla_display = tabla.copy()
for col in ["Conservar ($)", "Reemplazar ($)", "F* ($)"]:
    tabla_display[col] = tabla_display[col].apply(money)
st.table(tabla_display)

# -------------------------
# Explicaciones debajo de tabla
# -------------------------
st.markdown("#### 💬 Explicación de decisiones")
for fila in st.session_state.etapas_resultados[etapa]:
    x = fila["Edad"]
    cons = fila["Conservar ($)"]
    rep = fila["Reemplazar ($)"]
    dec = fila["Decisión"]

    if cons is None:
        st.write(f"- Para una máquina de **{x} años**, no puede conservarse. Se **reemplaza obligatoriamente**.")
    else:
        cons_str = money(cons)
        rep_str = money(rep)
        if dec.startswith("C"):
            st.write(f"- En edad **{x}**, se **conserva** porque {cons_str} > {rep_str}.")
        else:
            st.write(f"- En edad **{x}**, se **reemplaza** porque {rep_str} > {cons_str}.")

# Botones de navegación
col1, col2 = st.columns(2)
if col1.button("⬅️ Etapa anterior", disabled=(etapa == 1)):
    st.session_state.etapa_actual -= 1
if col2.button("➡️ Etapa siguiente", disabled=(etapa == 4)):
    st.session_state.etapa_actual += 1

# -------------------------
# Conclusión final
# -------------------------
if etapa == 1:
    st.markdown(
        "### ✅ Conclusión final\n\n"
        "Tras evaluar las cuatro etapas, las decisiones óptimas por año son:\n\n"
        "| Año | Decisión |\n"
        "|-----|-----------|\n"
        "| 1 | Reemplazar |\n"
        "| 2 | Conservar |\n"
        "| 3 | Conservar |\n"
        "| 4 | Reemplazar |\n\n"
        "**Política óptima:**\n\n"
        "AÑO 1\tAÑO 2\tAÑO 3\tAÑO 4\n"
        "R\tC\tC\tR\n"
        "R\tR\tC\tC\n"
    )
