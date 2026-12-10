import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from io import BytesIO

st.set_page_config(
    page_title="Panel Unificado · HAINTECH",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── ESTILOS ───────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Work+Sans:wght@300;400;500;600&family=Barlow+Condensed:wght@600;700&display=swap');
html, body, [class*="css"] { font-family: 'Work Sans', sans-serif; }
.stApp { background-color: #07070F; }
section[data-testid="stSidebar"] { background-color: #0C0C18; border-right: 1px solid #1C1C2C; }
#MainMenu, footer { visibility: hidden; }
header { visibility: hidden; min-height: 2.5rem; }
button[data-testid="stSidebarCollapseButton"],
[data-testid="collapsedControl"],
button[aria-label="Collapse sidebar"],
button[aria-label="Expand sidebar"],
button[aria-label="Open sidebar"],
section[data-testid="stSidebar"] button[kind="header"] { visibility: visible !important; }
.block-container { padding: 0 1rem 1rem 1rem !important; }
.dash-header {
    background: #0A0A16; padding: 14px 20px;
    display: flex; align-items: center; gap: 20px;
    margin: 0 -1rem 1.2rem -1rem;
}
.logo-box {
    padding: 6px 16px;
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 22px; font-weight: 700; color: white; letter-spacing: 1px;
}
.header-title {
    font-family: 'Barlow Condensed', sans-serif;
    font-size: 22px; font-weight: 700; color: white; letter-spacing: 1px;
}
.header-sub { font-size: 11px; color: #6A6A85; margin-top: 2px; }
.kpi-grid { display: flex; gap: 8px; margin-bottom: 14px; }
.kpi-card {
    flex: 1; background: #0D0D1A;
    border: 1px solid #1C1C2C; border-top: 3px solid; border-left: 3px solid;
    padding: 12px 14px 10px; position: relative;
}
.kpi-value { font-family: 'Barlow Condensed', sans-serif; font-size: 38px; font-weight: 700; line-height: 1; margin-bottom: 4px; }
.kpi-label { font-size: 10px; color: #6A6A85; letter-spacing: 0.08em; text-transform: uppercase; }
.kpi-dot { width: 8px; height: 8px; border-radius: 50%; position: absolute; bottom: 8px; right: 8px; }
.panel {
    background: #0D0D1A; border: 1px solid #1C1C2C;
    border-top: 3px solid; border-left: 3px solid;
    padding: 14px 16px; margin-bottom: 10px;
}
.panel-title { font-family: 'Barlow Condensed', sans-serif; font-size: 13px; font-weight: 600; color: white; letter-spacing: 0.08em; text-transform: uppercase; margin-bottom: 2px; }
.panel-sub { font-size: 10px; color: #353545; margin-bottom: 10px; }
.sidebar-section { font-family: 'Barlow Condensed', sans-serif; font-size: 12px; font-weight: 600; letter-spacing: 0.1em; text-transform: uppercase; padding: 8px 0 4px; border-bottom: 1px solid #1C1C2C; margin-bottom: 8px; }
.dash-footer { background: #090914; border-top: 2px solid; padding: 8px 20px; font-size: 9px; color: #2E2E40; display: flex; justify-content: space-between; margin: 1rem -1rem 0; }
.rank-panel { background: #0D0D1A; border: 1px solid #1C1C2C; border-top: 3px solid; border-left: 3px solid; padding: 14px 16px; margin-bottom: 10px; }
.rank-row { display: flex; align-items: center; gap: 10px; padding: 7px 10px; margin-bottom: 4px; border-radius: 4px; background: #0A0A16; border: 1px solid #1C1C2C; }
.rank-pos { font-family: 'Barlow Condensed', sans-serif; font-size: 15px; font-weight: 700; min-width: 28px; text-align: center; }
.rank-name { flex: 1; font-size: 12px; color: #D0D0E0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.rank-bar-wrap { width: 60px; height: 5px; background: #1C1C2C; border-radius: 3px; overflow: hidden; }
.rank-bar-fill { height: 100%; border-radius: 3px; }
.rank-metric { font-family: 'Barlow Condensed', sans-serif; font-size: 13px; font-weight: 700; min-width: 42px; text-align: right; }
.rank-metric-sm { font-size: 10px; color: #4A4A6A; min-width: 38px; text-align: right; }
</style>
""", unsafe_allow_html=True)

# ── SHARED HELPERS ────────────────────────────────────────────────────────────
CHART_BG    = "#0D0D1A"
GRID_COLOR  = "#1C1C2C"
TEXT_COLOR  = "#8A8A9A"
FONT_FAMILY = "Work Sans"

def chart_layout(fig, height=260):
    fig.update_layout(
        paper_bgcolor=CHART_BG, plot_bgcolor=CHART_BG,
        font=dict(color=TEXT_COLOR, family=FONT_FAMILY, size=11),
        margin=dict(l=8, r=8, t=14, b=8), height=height,
        legend=dict(bgcolor=CHART_BG, bordercolor=GRID_COLOR, borderwidth=1,
                    font=dict(size=10), orientation="h",
                    yanchor="bottom", y=-0.28, xanchor="left", x=0),
        xaxis=dict(gridcolor=GRID_COLOR, linecolor=GRID_COLOR, tickfont=dict(size=10)),
        yaxis=dict(gridcolor=GRID_COLOR, linecolor=GRID_COLOR, tickfont=dict(size=10)),
    )
    return fig

def rank_color(pct):
    if pct >= 60: return "#0F9B8E"
    if pct >= 40: return "#BA7517"
    return "#C83050"

def rank_pos_html(pos):
    if pos == 1: return '<span class="rank-pos" style="color:#FFD700">🥇</span>'
    if pos == 2: return '<span class="rank-pos" style="color:#C0C0C0">🥈</span>'
    if pos == 3: return '<span class="rank-pos" style="color:#CD7F32">🥉</span>'
    return f'<span class="rank-pos" style="color:#353550">{pos}</span>'

def groupby_comp(df, group_col, comp_col):
    result = pd.DataFrame({"Total": df.groupby(group_col).size()}).reset_index()
    comp_counts = df.groupby(group_col)[comp_col].apply(lambda x: (x == "Si").sum()).reset_index()
    comp_counts.columns = [group_col, "Completadas"]
    result = result.merge(comp_counts, on=group_col, how="left")
    result["No_Comp"]  = result["Total"] - result["Completadas"]
    result["Pct_Comp"] = (result["Completadas"] / result["Total"] * 100).round(1)
    return result.fillna(0)

AGENT_PALETTE = [
    "#1D6FE8","#0F9B8E","#BA7517","#C83050","#7F77DD","#D85A30",
    "#378ADD","#14b8a6","#a78bfa","#6A6A85","#888780","#4A4A5A",
]

def render_agente_dist(df, agent_col, accent, panel_key):
    """Panel torta + lista de gestiones por agente/técnico."""
    if df.empty or agent_col not in df.columns:
        return
    ag = df[agent_col].fillna("Sin asignar").value_counts().reset_index()
    ag.columns = ["Agente","Total"]
    ag["Pct"] = (ag["Total"] / ag["Total"].sum() * 100).round(1)
    colors = [AGENT_PALETTE[i % len(AGENT_PALETTE)] for i in range(len(ag))]

    st.markdown(f'<div class="panel" style="border-color:{accent}">', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">Gestiones por agente</div>', unsafe_allow_html=True)
    st.markdown('<div class="panel-sub">Distribución de órdenes/casos atendidos</div>', unsafe_allow_html=True)

    tab_donut, tab_lista = st.tabs(["Torta", "Lista"])

    with tab_donut:
        fig = go.Figure(go.Pie(
            labels=ag["Agente"], values=ag["Total"], hole=0.52,
            marker_colors=colors,
            textfont=dict(size=10), textinfo="percent",
            hovertemplate="<b>%{label}</b><br>%{value} casos · %{percent}<extra></extra>",
        ))
        fig.add_annotation(
            text=f"<b>{ag['Total'].sum()}</b><br><span style='font-size:9px'>total</span>",
            x=0.5, y=0.5, showarrow=False,
            font=dict(size=14, color="white", family="Barlow Condensed"),
        )
        fig.update_layout(
            paper_bgcolor=CHART_BG, font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
            margin=dict(l=0, r=0, t=4, b=30), height=300,
            legend=dict(bgcolor=CHART_BG, bordercolor=GRID_COLOR, font=dict(size=9),
                        orientation="h", yanchor="bottom", y=-0.35, xanchor="center", x=0.5),
        )
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})

    with tab_lista:
        rows_html = ""
        for i, row in ag.iterrows():
            color = AGENT_PALETTE[i % len(AGENT_PALETTE)]
            bar_w = min(int(row["Pct"]), 100)
            rows_html += f"""<div class="rank-row">
                <span class="rank-pos" style="color:{color};font-size:12px">{i+1}</span>
                <span class="rank-name">{row['Agente']}</span>
                <div class="rank-bar-wrap" style="width:80px"><div class="rank-bar-fill" style="width:{bar_w}%;background:{color}"></div></div>
                <span class="rank-metric" style="color:{color}">{int(row['Total'])}</span>
                <span class="rank-metric-sm">{row['Pct']}%</span>
            </div>"""
        st.markdown(f'<div style="max-height:280px;overflow-y:auto">{rows_html}</div>', unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# MÓDULO 1 · GESTIÓN NPS · CLARO
# ══════════════════════════════════════════════════════════════════════════════
NPS_URL = "https://docs.google.com/spreadsheets/d/10Gkvo98fO-aLa5FKLdDNR9Iv0OLm3r6POejykHdkGkM/export?format=csv&gid=1940977728"
NPS_ACCENT = "#C8102E"

NPS_AREA_COLORS = {
    "Tecnico": "#0F9B8E", "Cliente": "#7F77DD", "Soporte Tecnico": "#BA7517",
    "Comercial": "#C83050", "Redes": "#378ADD", "Sistema": "#888780",
    "No se Puede determinar": "#4A4A5A", "Tecnico / Comercial": "#D85A30",
}
NPS_CONTACT_COLORS = {"Contactado": "#0F9B8E", "No Contactado": "#C83050", "Intento 3": "#BA7517"}

@st.cache_data(ttl=60, show_spinner="Cargando datos NPS…")
def load_nps():
    df = pd.read_csv(NPS_URL)
    rename_map = {}
    for col in df.columns:
        s = col.strip()
        if s == "Unnamed: 0":       rename_map[col] = "Fecha"
        elif s == "Unnamed: 2":     rename_map[col] = "Asignación"
        elif s.startswith("Asignaci"): rename_map[col] = "Soporte"
    if rename_map:
        df = df.rename(columns=rename_map)
    df.columns = [c.strip() if c not in ["Fecha","Asignación","Soporte"] else c for c in df.columns]
    for col in ["Contactado","Asignación","Soporte","Tipo_Red","Zona"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
    df["Fecha"] = pd.to_datetime(df["Fecha"], dayfirst=True, errors="coerce")
    df["Dia"] = df["Fecha"].dt.day
    if "Semana_Actual" in df.columns:
        df["Semana_Actual"] = pd.to_numeric(df["Semana_Actual"], errors="coerce")
    return df

def soporte_metrics_nps(df):
    grp = df.groupby("Soporte")
    result = pd.DataFrame({"Total": grp.size()}).reset_index()
    for estado, col_name in [("Contactado","Contactados"),("No Contactado","No_Contactados"),("Intento 3","Intento3")]:
        counts = grp["Contactado"].apply(lambda x: (x == estado).sum()).reset_index()
        counts.columns = ["Soporte", col_name]
        result = result.merge(counts, on="Soporte", how="left")
    result["Pct_Efect"]  = (result["Contactados"]    / result["Total"] * 100).round(1)
    result["Pct_NoCont"] = (result["No_Contactados"] / result["Total"] * 100).round(1)
    result["Pct_Int3"]   = (result["Intento3"]        / result["Total"] * 100).round(1)
    return result.fillna(0)

def render_nps(df):
    kp = "nps"

    # ── Cross-filter setup ────────────────────────────────────────────────────
    seg_init_xf(kp)
    _col_map = {
        "sop":  "Soporte",
        "area": "Area",
        "cont": "Contactado",
    }
    _dim_labels = {"sop": "Agente", "area": "Área", "cont": "Contactado"}

    # ── Process all chart selection events BEFORE computing df_xf ───────────
    for _dim, _sfx, _vk in [
        ("sop",  "sop_bar",  "y"),
        ("area", "area_bar", "y"),
    ]:
        _seg_proc_event(st.session_state.get(f"{kp}_{_sfx}"), kp, _dim, _vk, key_suffix=_sfx)

    # df_xf = full cross-filter applied → used for KPIs, reactive charts, table
    df_xf = seg_apply_xf(df, kp, _col_map)

    # ── KPI metrics (from cross-filtered data) ────────────────────────────────
    total       = len(df_xf)
    contactados = (df_xf["Contactado"] == "Contactado").sum() if "Contactado" in df_xf.columns else 0
    no_contact  = (df_xf["Contactado"] == "No Contactado").sum() if "Contactado" in df_xf.columns else 0
    intento3    = (df_xf["Contactado"] == "Intento 3").sum() if "Contactado" in df_xf.columns else 0
    pct_efect   = round(contactados / total * 100, 1) if total else 0

    st.markdown(f"""
    <div class="dash-header" style="border-bottom:3px solid {NPS_ACCENT}">
      <div class="logo-box" style="background:{NPS_ACCENT}">Claro</div>
      <div>
        <div class="header-title">GESTIÓN NPS</div>
        <div class="header-sub">PANEL DE CONTROL · MAYO 2026 · {total} casos filtrados</div>
      </div>
    </div>""", unsafe_allow_html=True)

    kpi_color = rank_color(pct_efect)
    st.markdown(f"""
    <div class="kpi-grid">
      <div class="kpi-card" style="border-color:{NPS_ACCENT}"><div class="kpi-value" style="color:{NPS_ACCENT}">{total}</div><div class="kpi-label">Total asignados</div><div class="kpi-dot" style="background:{NPS_ACCENT}"></div></div>
      <div class="kpi-card" style="border-color:#0F9B8E"><div class="kpi-value" style="color:#0F9B8E">{contactados}</div><div class="kpi-label">Contactados</div><div class="kpi-dot" style="background:#0F9B8E"></div></div>
      <div class="kpi-card" style="border-color:#C83050"><div class="kpi-value" style="color:#C83050">{no_contact}</div><div class="kpi-label">No contactados</div><div class="kpi-dot" style="background:#C83050"></div></div>
      <div class="kpi-card" style="border-color:{kpi_color}"><div class="kpi-value" style="color:{kpi_color}">{pct_efect}%</div><div class="kpi-label">% Efectividad</div><div class="kpi-dot" style="background:{kpi_color}"></div></div>
      <div class="kpi-card" style="border-color:#BA7517"><div class="kpi-value" style="color:#BA7517">{intento3}</div><div class="kpi-label">Intento 3</div><div class="kpi-dot" style="background:#BA7517"></div></div>
    </div>""", unsafe_allow_html=True)

    # ── Active cross-filters bar ──────────────────────────────────────────────
    xf_state = seg_get_xf(kp)
    act_xf   = [(d, v) for d, v in xf_state.items() if v]
    if act_xf:
        pills = "".join(
            f'<span style="background:#111827;color:#93C5FD;font-size:10px;padding:2px 10px;'
            f'border-radius:10px;border:1px solid #1E3A5F;margin-right:4px">'
            f'<b style="color:#60A5FA">{_dim_labels.get(d,"?")}:</b> {" · ".join(str(x) for x in v)}'
            f'</span>'
            for d, v in act_xf
        )
        st.markdown(
            f'<div style="display:flex;align-items:center;flex-wrap:wrap;gap:5px;'
            f'margin-bottom:8px;padding:8px 14px;background:#070B14;'
            f'border:1px solid #1A2A3A;border-left:3px solid {NPS_ACCENT};border-radius:4px">'
            f'<span style="font-size:9px;color:#334155;text-transform:uppercase;'
            f'letter-spacing:.1em;margin-right:6px">FILTROS ACTIVOS</span>'
            f'{pills}'
            f'<span style="font-size:10px;color:#334155;margin-left:auto">'
            f'{total} de {len(df)} registros</span>'
            f'</div>',
            unsafe_allow_html=True,
        )
        _bc = st.columns([2, 8])
        with _bc[0]:
            if st.button("🗑 Limpiar filtros", key=f"clr_{kp}", use_container_width=True):
                seg_clear_xf(kp)
                st.rerun()

    col1, col2, col3 = st.columns([1.6, 1.4, 1.0])
    p_style = f'style="border-color:{NPS_ACCENT}"'

    with col1:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Registro semanal</div>', unsafe_allow_html=True)
        if not df_xf.empty and "Semana_Actual" in df_xf.columns and "Contactado" in df_xf.columns:
            MESES_ES_RS = {1:"Enero",2:"Febrero",3:"Marzo",4:"Abril",5:"Mayo",6:"Junio",
                           7:"Julio",8:"Agosto",9:"Septiembre",10:"Octubre",11:"Noviembre",12:"Diciembre"}
            _fc, _sc = st.columns([1, 1])
            with _fc:
                if "Fecha" in df_xf.columns:
                    _meses_num = sorted(df_xf["Fecha"].dt.month.dropna().unique().tolist())
                    _meses_disp = [MESES_ES_RS[m] for m in _meses_num]
                    mes_sel_rs = st.selectbox("Mes", _meses_disp, key="nps_rs_mes", label_visibility="collapsed")
                    _mes_num = next(k for k,v in MESES_ES_RS.items() if v == mes_sel_rs)
                    # Si cambió el mes, resetear selección de semanas
                    if st.session_state.get("nps_rs_prev_mes") != mes_sel_rs:
                        st.session_state["nps_rs_prev_mes"] = mes_sel_rs
                        st.session_state.pop("nps_rs_sem", None)
                        st.rerun()
                    df_mes_rs = df_xf[df_xf["Fecha"].dt.month == _mes_num].copy()
                else:
                    df_mes_rs = df_xf.copy()
            with _sc:
                semanas_disp_rs = sorted(df_mes_rs["Semana_Actual"].dropna().unique().tolist())
                semanas_sel_rs  = st.multiselect("Semanas", semanas_disp_rs, default=semanas_disp_rs,
                                                 key="nps_rs_sem", label_visibility="collapsed")
            df_rs = df_mes_rs[df_mes_rs["Semana_Actual"].isin(semanas_sel_rs)].copy() if semanas_sel_rs else df_mes_rs.copy()

            # Pivot: filas = semana, cols = categoría
            pvt = df_rs.groupby(["Semana_Actual","Contactado"]).size().unstack(fill_value=0)
            for c in ["Contactado","No Contactado","Intento 3"]:
                if c not in pvt.columns: pvt[c] = 0
            pvt = pvt[["Contactado","No Contactado","Intento 3"]]
            week_cols = pvt.index.tolist()

            # Transponer: filas = categoría, cols = semana
            tbl = pvt.T.copy()
            tbl["Total"] = tbl[week_cols].sum(axis=1)

            # Fila Total
            t_row = tbl[week_cols].sum(axis=0)
            t_row["Total"] = t_row.sum()
            tbl = pd.concat([tbl, pd.DataFrame([t_row], index=["Total"])])

            # Columna %
            grand = tbl.loc["Total", "Total"]
            tbl["%"] = tbl["Total"].apply(lambda v: f"{v/grand*100:.1f}%" if grand else "—")
            tbl.loc["Total", "%"] = "100%"

            # Renombrar cols de semana
            tbl.columns = [f"S{int(c)}" if c in week_cols else c for c in tbl.columns]
            sem_renamed = [f"S{int(c)}" for c in week_cols]
            tbl.index.name = None

            # Estilo condicional por fila
            def _color_row(row):
                colors = {
                    "Contactado":    "color:#0F9B8E",
                    "No Contactado": "color:#C83050",
                    "Intento 3":     "color:#BA7517",
                    "Total":         "color:#111111;font-weight:600",
                }
                s = colors.get(row.name, "")
                return [s] * len(row)

            _col_cfg = {c: st.column_config.NumberColumn(c, width=60) for c in sem_renamed}
            _col_cfg["Total"] = st.column_config.NumberColumn("Total", width=65)
            _col_cfg["%"]     = st.column_config.TextColumn("%", width=58)

            st.dataframe(
                tbl.style.apply(_color_row, axis=1),
                column_config=_col_cfg,
                height=210, use_container_width=True,
            )
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">CR · Cliente</div>', unsafe_allow_html=True)
        if not df_xf.empty and "Contactado" in df_xf.columns:
            MESES_ES_CR = {1:"Enero",2:"Febrero",3:"Marzo",4:"Abril",5:"Mayo",6:"Junio",
                           7:"Julio",8:"Agosto",9:"Septiembre",10:"Octubre",11:"Noviembre",12:"Diciembre"}
            _cr_fc, _cr_sc = st.columns([1, 1])
            with _cr_fc:
                if "Fecha" in df_xf.columns:
                    _cr_meses_num = sorted(df_xf["Fecha"].dt.month.dropna().unique().tolist())
                    _cr_meses_disp = [MESES_ES_CR[m] for m in _cr_meses_num]
                    cr_mes_sel = st.selectbox("Mes", _cr_meses_disp, key="nps_cr_mes", label_visibility="collapsed")
                    _cr_mes_num = next(k for k,v in MESES_ES_CR.items() if v == cr_mes_sel)
                    if st.session_state.get("nps_cr_prev_mes") != cr_mes_sel:
                        st.session_state["nps_cr_prev_mes"] = cr_mes_sel
                        st.session_state.pop("nps_cr_sem", None)
                        st.rerun()
                    df_cr_mes = df_xf[df_xf["Fecha"].dt.month == _cr_mes_num].copy()
                else:
                    df_cr_mes = df_xf.copy()
            with _cr_sc:
                if "Semana_Actual" in df_cr_mes.columns:
                    _cr_sems = sorted(df_cr_mes["Semana_Actual"].dropna().unique().tolist())
                    cr_sems_sel = st.multiselect("Semanas", _cr_sems, default=_cr_sems,
                                                 key="nps_cr_sem", label_visibility="collapsed")
                    df_cr = df_cr_mes[df_cr_mes["Semana_Actual"].isin(cr_sems_sel)].copy() if cr_sems_sel else df_cr_mes.copy()
                else:
                    df_cr = df_cr_mes.copy()

            grand_total = len(df_cr)
            df_cont_cr = df_cr[df_cr["Contactado"] == "Contactado"]
            no_cont_cr  = (df_cr["Contactado"] == "No Contactado").sum()
            int3_cr     = (df_cr["Contactado"] == "Intento 3").sum()

            rows_cr = []
            if "Area" in df_cont_cr.columns and not df_cont_cr.empty:
                area_cnt = df_cont_cr["Area"].fillna("Sin área").value_counts().reset_index()
                area_cnt.columns = ["Area","Total"]
                area_cnt["%"] = (area_cnt["Total"] / grand_total * 100).round(1).astype(str) + "%"
                area_cnt["Categoría"] = "Contactado"
                rows_cr = area_cnt[["Categoría","Area","Total","%"]].values.tolist()

            if no_cont_cr:
                pct_nc = round(no_cont_cr / grand_total * 100, 1) if grand_total else 0
                rows_cr.append(["No Contactado", "—", no_cont_cr, f"{pct_nc}%"])
            if int3_cr:
                pct_i3 = round(int3_cr / grand_total * 100, 1) if grand_total else 0
                rows_cr.append(["Intento 3", "—", int3_cr, f"{pct_i3}%"])
            rows_cr.append(["Total general", "—", grand_total, "100%"])

            df_cr_tbl = pd.DataFrame(rows_cr, columns=["Categoría","Area","Total","%"])

            def _cr_color(row):
                c_map = {"Contactado":"color:#0F9B8E","No Contactado":"color:#C83050",
                         "Intento 3":"color:#BA7517","Total general":"color:#111111;font-weight:600"}
                s = c_map.get(row["Categoría"], "")
                return [s] * len(row)

            st.dataframe(df_cr_tbl.style.apply(_cr_color, axis=1),
                         width="stretch", height=310, use_container_width=True, hide_index=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col3:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Árbol de causas · contactados</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Distribución por área y etapas</div>', unsafe_allow_html=True)
        df_area = seg_apply_xf(df, kp, _col_map, exclude_dim="area")
        df_cont_area = df_area[df_area["Contactado"] == "Contactado"].copy() if "Contactado" in df_area.columns else pd.DataFrame()
        tab_bar, tab_sun = st.tabs(["Por área", "Por etapa 1→2→3"])
        with tab_bar:
            if not df_cont_area.empty and "Area" in df_cont_area.columns:
                sel_area = seg_get_xf(kp).get("area", [])
                ac = df_cont_area["Area"].fillna("Sin área").value_counts().reset_index()
                ac.columns = ["Area","Casos"]
                ac["Pct"] = (ac["Casos"]/ac["Casos"].sum()*100).round(1)
                ac["BaseColor"] = ac["Area"].map(NPS_AREA_COLORS).fillna("#888")
                ac["Color"] = ac.apply(lambda r: r["BaseColor"] if (not sel_area or r["Area"] in sel_area) else _hex_rgba(r["BaseColor"], 0.22), axis=1)
                fig = go.Figure(go.Bar(x=ac["Casos"], y=ac["Area"], orientation="h",
                    marker_color=ac["Color"].tolist(),
                    text=ac.apply(lambda r: f"{r['Casos']}  {r['Pct']}%", axis=1),
                    textposition="outside", textfont=dict(size=10, color=TEXT_COLOR)))
                chart_layout(fig, height=310); fig.update_yaxes(autorange="reversed")
                fig.update_layout(showlegend=False, margin=dict(l=8,r=80,t=14,b=8))
                st.plotly_chart(fig, on_select="rerun", key="nps_area_bar", width="stretch", config={"displayModeBar": False})
        with tab_sun:
            df_cont_xf = df_xf[df_xf["Contactado"] == "Contactado"].copy() if "Contactado" in df_xf.columns else pd.DataFrame()
            if not df_cont_xf.empty and "Etapa1" in df_cont_xf.columns:
                ed = df_cont_xf.groupby(["Etapa1","Etapa2","Etapa3"]).size().reset_index(name="Casos").dropna(subset=["Etapa1"]).sort_values("Casos",ascending=False).head(20)
                if not ed.empty:
                    fig = px.sunburst(ed, path=["Etapa1","Etapa2","Etapa3"], values="Casos",
                        color="Etapa1", color_discrete_sequence=px.colors.qualitative.Dark24)
                    fig.update_traces(textfont_size=10)
                    fig.update_layout(paper_bgcolor=CHART_BG, font=dict(color=TEXT_COLOR), margin=dict(l=0,r=0,t=0,b=0), height=280)
                    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    col4, col5, col6 = st.columns([1.1, 1.3, 1.6])

    with col4:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Efectividad por agente</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">% contactado sobre asignados</div>', unsafe_allow_html=True)
        df_sop = seg_apply_xf(df, kp, _col_map, exclude_dim="sop")
        if not df_sop.empty and "Soporte" in df_sop.columns:
            sel_sop = seg_get_xf(kp).get("sop", [])
            ag = soporte_metrics_nps(df_sop).sort_values("Pct_Efect", ascending=True)
            fig = go.Figure()
            for _, row in ag.iterrows():
                base_c = "#0F9B8E" if row["Pct_Efect"] >= 50 else "#C83050"
                c = base_c if (not sel_sop or row["Soporte"] in sel_sop) else _hex_rgba(base_c, 0.22)
                fig.add_trace(go.Bar(x=[row["Pct_Efect"]], y=[row["Soporte"]], orientation="h",
                    marker_color=c,
                    text=f"{row['Pct_Efect']}%  ({int(row['Contactados'])}/{int(row['Total'])})",
                    textposition="outside", textfont=dict(size=10, color=TEXT_COLOR), showlegend=False))
            fig.add_vline(x=50, line_dash="dash", line_color="#353545", line_width=1,
                annotation_text="meta 50%", annotation_font=dict(color="#353545",size=9), annotation_position="top")
            chart_layout(fig, height=220); fig.update_xaxes(range=[0,100], fixedrange=True, title_text="%")
            fig.update_layout(margin=dict(l=8,r=90,t=14,b=8))
            st.plotly_chart(fig, on_select="rerun", key="nps_sop_bar", width="stretch", config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    with col5:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Cumplimiento de visita</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Resultado del agendamiento técnico</div>', unsafe_allow_html=True)
        col_cumpl = "cumplimiento_fecha_inicial_agendamiento"
        if col_cumpl in df_xf.columns:
            df_c = df_xf[df_xf[col_cumpl].notna()].copy()
            if not df_c.empty:
                cumpl_map = {
                    "Sí se cumplió, el Técnico llego el día y la hora acordadas": "Cumplió · día y hora",
                    "Sí se cumplió, llego el día acordado pero en un horario diferente": "Cumplió · horario diferente",
                    "No se cumplió, se tuvo que reagendar": "No cumplió · reagendado",
                    "No se cumplió y no se ha reagendado": "No cumplió · sin reagendar",
                }
                df_c["Resultado"] = df_c[col_cumpl].map(cumpl_map).fillna("Otro")
                cg = df_c["Resultado"].value_counts().reset_index(); cg.columns = ["Resultado","Casos"]
                CUMPL_C = {"Cumplió · día y hora":"#0F9B8E","Cumplió · horario diferente":"#BA7517","No cumplió · reagendado":"#C83050","No cumplió · sin reagendar":"#7F3040"}
                fig = go.Figure(go.Pie(labels=cg["Resultado"], values=cg["Casos"], hole=0.55,
                    marker_colors=[CUMPL_C.get(r,"#888") for r in cg["Resultado"]],
                    textfont=dict(size=10), textinfo="percent",
                    hovertemplate="<b>%{label}</b><br>%{value} · %{percent}<extra></extra>"))
                fig.add_annotation(text=f"<b>{len(df_c)}</b><br><span style='font-size:9px'>casos</span>",
                    x=0.5, y=0.5, showarrow=False, font=dict(size=14, color="white", family="Barlow Condensed"))
                fig.update_layout(paper_bgcolor=CHART_BG, font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
                    margin=dict(l=0,r=0,t=0,b=30), height=220,
                    legend=dict(bgcolor=CHART_BG, bordercolor=GRID_COLOR, font=dict(size=9),
                                orientation="h", yanchor="bottom", y=-0.25, xanchor="center", x=0.5))
                st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    with col6:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Asignación por semana</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Atendida vs Gestión</div>', unsafe_allow_html=True)
        if not df_xf.empty and "Semana_Actual" in df_xf.columns and "Asignación" in df_xf.columns:
            asig = df_xf.groupby(["Semana_Actual","Asignación"]).size().unstack(fill_value=0).reset_index()
            fig = go.Figure()
            for cn in [c for c in ["Atendida","Gestión"] if c in asig.columns]:
                fig.add_trace(go.Bar(x=asig["Semana_Actual"].astype(str), y=asig[cn], name=cn,
                    marker_color="#0F9B8E" if cn=="Atendida" else "#BA7517",
                    text=asig[cn], textposition="inside", textfont=dict(size=10, color="white")))
            chart_layout(fig, height=220); fig.update_layout(barmode="group"); fig.update_xaxes(title_text="Semana")
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    # ── % Contactado por día ──────────────────────────────────────────────────
    col_cr, col_cr2 = st.columns([1.2, 1.8])
    with col_cr:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">% Contactado por día</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Atendidas · tendencia diaria</div>', unsafe_allow_html=True)
        df_at = df_xf[df_xf["Asignación"] == "Atendida"].copy() if "Asignación" in df_xf.columns else pd.DataFrame()
        if not df_at.empty and "Dia" in df_at.columns and "Contactado" in df_at.columns:
            dg = df_at.groupby(["Dia","Contactado"]).size().unstack(fill_value=0).reset_index()
            for c in ["Contactado","No Contactado"]:
                if c not in dg.columns: dg[c] = 0
            dg["Total"] = dg["Contactado"] + dg["No Contactado"]
            dg["Pct_C"]  = (dg["Contactado"]    / dg["Total"] * 100).round(1)
            dg["Pct_NC"] = (dg["No Contactado"]  / dg["Total"] * 100).round(1)
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=dg["Dia"], y=dg["Pct_C"], name="% Contactado",
                mode="lines+markers", line=dict(color="#0F9B8E", width=2),
                marker=dict(size=5), fill="tozeroy", fillcolor="rgba(15,155,142,0.08)"))
            fig.add_trace(go.Scatter(x=dg["Dia"], y=dg["Pct_NC"], name="% No contactado",
                mode="lines+markers", line=dict(color="#C83050", width=2, dash="dot"), marker=dict(size=4)))
            fig.add_hline(y=50, line_dash="dash", line_color="#353545", line_width=1,
                annotation_text="50%", annotation_font=dict(color="#353545", size=9))
            chart_layout(fig, height=310); fig.update_xaxes(title_text="Día", dtick=1); fig.update_yaxes(title_text="%", range=[0,105])
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    with col_cr2:
        pass

    # Ranking NPS
    st.markdown(f'<div class="panel-title" style="color:white;font-family:\'Barlow Condensed\',sans-serif;font-size:15px;font-weight:700;letter-spacing:0.1em;text-transform:uppercase;margin:18px 0 10px;">🏆 RANKING · SOPORTES</div>', unsafe_allow_html=True)
    if not df_xf.empty and "Soporte" in df_xf.columns:
        rank_df = soporte_metrics_nps(df_xf)
        sort_opts = {"% Efectividad":("Pct_Efect",False),"Total asignados":("Total",False),"% No contactado":("Pct_NoCont",False),"% Intento 3":("Pct_Int3",False)}
        cs1, cs2 = st.columns([2,1])
        with cs1: sort_label = st.selectbox("Ordenar por", list(sort_opts.keys()), key="nps_sort")
        with cs2: min_ord = st.slider("Mín. casos", 1, 20, 1, key="nps_min")
        sc, sa = sort_opts[sort_label]
        rank_df = rank_df[rank_df["Total"] >= min_ord].sort_values(sc, ascending=sa).reset_index(drop=True)
        rows_html = ""
        for i, row in rank_df.iterrows():
            pos = i+1; pct_e = row["Pct_Efect"]; color = rank_color(pct_e); bar_w = min(int(pct_e),100)
            rows_html += f"""<div class="rank-row">{rank_pos_html(pos)}<span class="rank-name">{row['Soporte']}</span><div class="rank-bar-wrap"><div class="rank-bar-fill" style="width:{bar_w}%;background:{color}"></div></div><span class="rank-metric" style="color:{color}">{pct_e}%</span><span class="rank-metric-sm" style="color:#C83050">NC:{row['Pct_NoCont']:.0f}%</span><span class="rank-metric-sm" style="color:#BA7517">I3:{row['Pct_Int3']:.0f}%</span><span class="rank-metric-sm">{int(row['Total'])} casos</span></div>"""
        st.markdown(f'<div class="rank-panel" style="border-color:{NPS_ACCENT}">{rows_html}</div>', unsafe_allow_html=True)
        st.caption("🟢 ≥60% efectividad   🟡 40–60%   🔴 <40%   |   NC: % No contactado   I3: % Intento 3")
        with st.expander("Ver tabla completa", expanded=False):
            tbl = rank_df[["Soporte","Total","Contactados","No_Contactados","Intento3","Pct_Efect","Pct_NoCont","Pct_Int3"]].rename(columns={"Soporte":"Agente","Pct_Efect":"% Efect.","Pct_NoCont":"% No Cont.","Pct_Int3":"% Int.3","No_Contactados":"No Cont.","Intento3":"Intento 3"})
            tbl.index = range(1, len(tbl)+1)
            st.dataframe(tbl, width="stretch", height=min(400, len(tbl)*35+40))
            st.download_button("⬇ Exportar CSV", tbl.to_csv().encode("utf-8"), "ranking_nps.csv", "text/csv", key="dl_nps")

    render_agente_dist(df_xf, "Soporte", NPS_ACCENT, "nps")

    # Tabla detalle NPS
    st.markdown(f'<div class="panel" style="border-color:{NPS_ACCENT}">', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">Detalle de registros</div>', unsafe_allow_html=True)
    st.markdown('<div class="panel-sub">Todos los casos según filtros</div>', unsafe_allow_html=True)
    cols_show = [c for c in ["Fecha","Soporte","Asignación","Contactado","nombre_cliente","Zona","Tipo_Red","Area","Etapa1","Semana_Actual","Observacion contacto telefonico cliente."] if c in df_xf.columns]
    df_show = df_xf[cols_show].copy()
    df_show["Fecha"] = df_show["Fecha"].dt.strftime("%d/%m/%Y")
    if "Observacion contacto telefonico cliente." in df_show.columns:
        df_show["Observacion contacto telefonico cliente."] = df_show["Observacion contacto telefonico cliente."].fillna("").astype(str).str[:80]
    df_show = df_show.fillna("—")
    df_show.columns = [c.replace("Observacion contacto telefonico cliente.","Observación").replace("nombre_cliente","Cliente").replace("Semana_Actual","Sem.") for c in df_show.columns]
    st.dataframe(df_show, width="stretch", height=280, hide_index=True)
    st.download_button("⬇ Exportar CSV filtrado", df_xf[cols_show].assign(Fecha=df_xf["Fecha"].dt.strftime("%d/%m/%Y")).to_csv(index=False).encode("utf-8"), "nps_filtrado.csv", "text/csv", key="dl_nps_det")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f'<div class="dash-footer" style="border-color:{NPS_ACCENT}"><span>Fuente: Google Sheets · Gestión NPS · Actualización automática</span><span>Claro Colombia · {datetime.now().strftime("%d/%m/%Y %H:%M")}</span></div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# MÓDULO 2 · QA MIGRACIÓN JUN–JUL
# ══════════════════════════════════════════════════════════════════════════════
HAINTECH_SHEET = "1xH0flWB44fl0qrqCnoVQ53ZkDgMEkJtBHjxKwhLSuU8"
QA_ACCENT      = "#1D6FE8"

QA_ESTADO_COLORS = {
    "Ejecución normal":"#0F9B8E","Sin Moradores":"#BA7517","Cliente desiste":"#C83050",
    "Cliente reagenda":"#378ADD","Orden no asistida":"#7F77DD","NAP Problema ubicación":"#D85A30",
    "Ductos tapados":"#888780","Sin acceso a vivienda":"#4A4A5A","Solicita Suspender":"#14b8a6",
    "Falta de dotación":"#a78bfa","Orden Cancelada Siebel":"#6A6A85",
}

COL_INTERV = "¿Se requiere intervenir al tecnico?"
COL_COMP   = "¿Se logra completar la migración?"

@st.cache_data(ttl=300, show_spinner="Cargando datos QA Migración…")
def load_qa():
    url = f"https://docs.google.com/spreadsheets/d/{HAINTECH_SHEET}/export?format=csv&gid=879767691"
    df = pd.read_csv(url, encoding="utf-8", on_bad_lines="skip")
    df.columns = df.columns.str.strip()
    date_col = "SF"
    if date_col in df.columns:
        df.rename(columns={date_col: "Fecha"}, inplace=True)
    # Corregir años mal digitados (ej: 32026 → 2026)
    df["Fecha"] = df["Fecha"].astype(str).str.replace(r'\b3(2026)\b', r'\1', regex=True)
    df["Fecha"] = pd.to_datetime(df["Fecha"], dayfirst=True, errors="coerce")
    df = df.dropna(subset=["Fecha"])
    df["Semana"] = df["Fecha"].dt.isocalendar().week.astype(int)
    for col in [COL_INTERV, COL_COMP]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
    return df

def render_qa(df, source_name="QA Migración"):
    kp = "qa"

    # ── Detect dynamic columns at top level ──────────────────────────────────
    tec_col = next((c for c in ["Tecnico Auditado","tecnico","Técnico"] if c in df.columns), None)

    # ── Cross-filter setup ────────────────────────────────────────────────────
    seg_init_xf(kp)
    COL_DERIV_QA = "¿Por que Tecnico Quiso Derivar?"
    _col_map = {
        "est": "Estado Solicitud Inicial",
        "der": COL_DERIV_QA,
        "sop": "Soporte HAINTECH",
        "int": COL_INTERV,
        "tec": tec_col,
    }
    _dim_labels = {"est": "Estado inicial", "der": "Motivo derivación", "sop": "Soporte", "int": "Intervención", "tec": "Técnico"}

    # ── Process all chart selection events BEFORE computing df_xf ───────────
    for _dim, _sfx, _vk in [
        ("est", "est_bar", "y"), ("est", "est_pie", "label"),
        ("der", "der_bar", "y"), ("der", "der_pie", "label"),
        ("sop", "sop_bar", "y"), ("int", "int_pie", "label"), ("tec", "tec_bar", "y"),
    ]:
        _seg_proc_event(st.session_state.get(f"{kp}_{_sfx}"), kp, _dim, _vk, key_suffix=_sfx)

    # df_xf = full cross-filter applied → used for KPIs, reactive charts, table
    df_xf = seg_apply_xf(df, kp, _col_map)

    # ── KPI metrics (from cross-filtered data) ────────────────────────────────
    total       = len(df_xf)
    completadas = (df_xf[COL_COMP] == "Si").sum() if COL_COMP in df_xf.columns else 0
    no_comp     = (df_xf[COL_COMP] == "No").sum() if COL_COMP in df_xf.columns else 0
    requieren   = (df_xf[COL_INTERV] == "Si").sum() if COL_INTERV in df_xf.columns else 0
    sin_asist   = (df_xf[COL_INTERV] == "Sin Asistencia").sum() if COL_INTERV in df_xf.columns else 0
    pct_comp    = round(completadas / total * 100, 1) if total else 0
    kpi_color   = rank_color(pct_comp)

    st.markdown(f"""
    <div class="dash-header" style="border-bottom:3px solid {QA_ACCENT}">
      <div class="logo-box" style="background:{QA_ACCENT}">HAINTECH</div>
      <div>
        <div class="header-title">PILOTO TÉCNICOS · QA MIGRACIÓN</div>
        <div class="header-sub">PANEL DE CONTROL · {source_name.upper()} · {total} órdenes filtradas</div>
      </div>
    </div>""", unsafe_allow_html=True)

    st.markdown(f"""
    <div class="kpi-grid">
      <div class="kpi-card" style="border-color:{QA_ACCENT}"><div class="kpi-value" style="color:{QA_ACCENT}">{total}</div><div class="kpi-label">Total órdenes</div><div class="kpi-dot" style="background:{QA_ACCENT}"></div></div>
      <div class="kpi-card" style="border-color:#0F9B8E"><div class="kpi-value" style="color:#0F9B8E">{completadas}</div><div class="kpi-label">Completadas</div><div class="kpi-dot" style="background:#0F9B8E"></div></div>
      <div class="kpi-card" style="border-color:#C83050"><div class="kpi-value" style="color:#C83050">{no_comp}</div><div class="kpi-label">No completadas</div><div class="kpi-dot" style="background:#C83050"></div></div>
      <div class="kpi-card" style="border-color:{kpi_color}"><div class="kpi-value" style="color:{kpi_color}">{pct_comp}%</div><div class="kpi-label">% Completitud</div><div class="kpi-dot" style="background:{kpi_color}"></div></div>
      <div class="kpi-card" style="border-color:#BA7517"><div class="kpi-value" style="color:#BA7517">{requieren}</div><div class="kpi-label">Requieren intervención</div><div class="kpi-dot" style="background:#BA7517"></div></div>
      <div class="kpi-card" style="border-color:#C83050"><div class="kpi-value" style="color:#C83050">{sin_asist}</div><div class="kpi-label">Sin asistencia</div><div class="kpi-dot" style="background:#C83050"></div></div>
    </div>""", unsafe_allow_html=True)

    # ── Active cross-filters bar ──────────────────────────────────────────────
    xf_state = seg_get_xf(kp)
    act_xf   = [(d, v) for d, v in xf_state.items() if v]
    if act_xf:
        pills = "".join(
            f'<span style="background:#111827;color:#93C5FD;font-size:10px;padding:2px 10px;'
            f'border-radius:10px;border:1px solid #1E3A5F;margin-right:4px">'
            f'<b style="color:#60A5FA">{_dim_labels.get(d,"?")}:</b> {" · ".join(str(x) for x in v)}'
            f'</span>'
            for d, v in act_xf
        )
        st.markdown(
            f'<div style="display:flex;align-items:center;flex-wrap:wrap;gap:5px;'
            f'margin-bottom:8px;padding:8px 14px;background:#070B14;'
            f'border:1px solid #1A2A3A;border-left:3px solid {QA_ACCENT};border-radius:4px">'
            f'<span style="font-size:9px;color:#334155;text-transform:uppercase;'
            f'letter-spacing:.1em;margin-right:6px">FILTROS ACTIVOS</span>'
            f'{pills}'
            f'<span style="font-size:10px;color:#334155;margin-left:auto">'
            f'{total} de {len(df)} registros</span>'
            f'</div>',
            unsafe_allow_html=True,
        )
        _bc = st.columns([2, 8])
        with _bc[0]:
            if st.button("🗑 Limpiar filtros", key=f"clr_{kp}", use_container_width=True):
                seg_clear_xf(kp)
                st.rerun()

    p_style = f'style="border-color:{QA_ACCENT}"'
    col1, col2, col2b, col3 = st.columns([1.0, 1.4, 1.4, 1.2])

    with col1:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Registro semanal</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Completadas vs No completadas por semana</div>', unsafe_allow_html=True)
        if not df_xf.empty and COL_COMP in df_xf.columns:
            pivot = df_xf.groupby(["Semana", COL_COMP]).size().unstack(fill_value=0).reset_index().sort_values("Semana")
            for c in ["Si","No"]:
                if c not in pivot.columns: pivot[c] = 0
            pivot["Total"] = pivot["Si"] + pivot["No"]
            fig = go.Figure()
            fig.add_trace(go.Bar(name="Completada", x=pivot["Semana"].astype(str), y=pivot["Si"], marker_color="#0F9B8E", text=pivot["Si"], textposition="inside", textfont=dict(size=10,color="white")))
            fig.add_trace(go.Bar(name="No completada", x=pivot["Semana"].astype(str), y=pivot["No"], marker_color="#C83050", text=pivot["No"], textposition="inside", textfont=dict(size=10,color="white")))
            fig.update_layout(barmode="stack"); chart_layout(fig, height=230); fig.update_xaxes(title_text="Semana ISO")
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
            tbl = pivot[["Semana","Si","No","Total"]].copy(); tbl.columns = ["Sem.","Complet.","No comp.","Total"]
            st.dataframe(tbl.set_index("Sem."), width="stretch", height=110)
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Estado solicitud inicial</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Distribución de motivos de apertura</div>', unsafe_allow_html=True)
        df_est = seg_apply_xf(df, kp, _col_map, exclude_dim="est")
        if not df_est.empty and "Estado Solicitud Inicial" in df_est.columns:
            sel_est = seg_get_xf(kp).get("est", [])
            tb, tp = st.tabs(["Barras","Donut"])
            cnt = df_est["Estado Solicitud Inicial"].value_counts().reset_index(); cnt.columns = ["Estado","Cantidad"]
            cnt["Pct"] = (cnt["Cantidad"]/cnt["Cantidad"].sum()*100).round(1)
            cnt["Color"] = cnt["Estado"].map(QA_ESTADO_COLORS).fillna("#64748b")
            if sel_est:
                cnt["Color"] = cnt.apply(lambda r: r["Color"] if r["Estado"] in sel_est else _hex_rgba(r["Color"], 0.22), axis=1)
            cnt = cnt.sort_values("Cantidad", ascending=True)
            with tb:
                fig = go.Figure(go.Bar(x=cnt["Cantidad"], y=cnt["Estado"], orientation="h", marker_color=cnt["Color"].tolist(),
                    text=cnt.apply(lambda r: f"{r['Cantidad']}  {r['Pct']}%", axis=1), textposition="outside", textfont=dict(size=10,color=TEXT_COLOR)))
                chart_layout(fig, height=310); fig.update_layout(showlegend=False, margin=dict(l=8,r=90,t=14,b=8))
                st.plotly_chart(fig, on_select="rerun", key="qa_est_bar", width="stretch", config={"displayModeBar": False})
            with tp:
                fig = go.Figure(go.Pie(labels=cnt["Estado"], values=cnt["Cantidad"], hole=0.55, marker_colors=cnt["Color"].tolist(), textfont=dict(size=10), textinfo="percent"))
                fig.add_annotation(text=f"<b>{df_est['Estado Solicitud Inicial'].count()}</b><br><span style='font-size:9px'>órdenes</span>", x=0.5, y=0.5, showarrow=False, font=dict(size=14,color="white",family="Barlow Condensed"))
                fig.update_layout(paper_bgcolor=CHART_BG, font=dict(color=TEXT_COLOR,family=FONT_FAMILY), margin=dict(l=0,r=0,t=0,b=0), height=310, legend=dict(bgcolor=CHART_BG,bordercolor=GRID_COLOR,font=dict(size=9),x=1.0,y=0.5))
                st.plotly_chart(fig, on_select="rerun", key="qa_est_pie", width="stretch", config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    with col2b:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">¿Por qué derivó?</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Motivo de derivación del técnico</div>', unsafe_allow_html=True)
        df_der = seg_apply_xf(df, kp, _col_map, exclude_dim="der")
        if not df_der.empty and COL_DERIV_QA in df_der.columns:
            sel_der = seg_get_xf(kp).get("der", [])
            tb, tp = st.tabs(["Barras","Donut"])
            cnt = df_der[COL_DERIV_QA].value_counts().reset_index(); cnt.columns = ["Motivo","Cantidad"]
            cnt["Pct"] = (cnt["Cantidad"]/cnt["Cantidad"].sum()*100).round(1)
            cnt["Color"] = cnt["Motivo"].map(QA_ESTADO_COLORS).fillna("#64748b")
            if sel_der:
                cnt["Color"] = cnt.apply(lambda r: r["Color"] if r["Motivo"] in sel_der else _hex_rgba(r["Color"], 0.22), axis=1)
            cnt = cnt.sort_values("Cantidad", ascending=True)
            with tb:
                fig = go.Figure(go.Bar(x=cnt["Cantidad"], y=cnt["Motivo"], orientation="h", marker_color=cnt["Color"].tolist(),
                    text=cnt.apply(lambda r: f"{r['Cantidad']}  {r['Pct']}%", axis=1), textposition="outside", textfont=dict(size=10,color=TEXT_COLOR)))
                chart_layout(fig, height=310); fig.update_layout(showlegend=False, margin=dict(l=8,r=90,t=14,b=8))
                st.plotly_chart(fig, on_select="rerun", key="qa_der_bar", width="stretch", config={"displayModeBar": False})
            with tp:
                fig = go.Figure(go.Pie(labels=cnt["Motivo"], values=cnt["Cantidad"], hole=0.55, marker_colors=cnt["Color"].tolist(), textfont=dict(size=10), textinfo="percent"))
                fig.add_annotation(text=f"<b>{df_der[COL_DERIV_QA].count()}</b><br><span style='font-size:9px'>derivaciones</span>", x=0.5, y=0.5, showarrow=False, font=dict(size=14,color="white",family="Barlow Condensed"))
                fig.update_layout(paper_bgcolor=CHART_BG, font=dict(color=TEXT_COLOR,family=FONT_FAMILY), margin=dict(l=0,r=0,t=0,b=0), height=310, legend=dict(bgcolor=CHART_BG,bordercolor=GRID_COLOR,font=dict(size=9),x=1.0,y=0.5))
                st.plotly_chart(fig, on_select="rerun", key="qa_der_pie", width="stretch", config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    with col3:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">% Completitud por día</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Tendencia diaria</div>', unsafe_allow_html=True)
        if not df_xf.empty and COL_COMP in df_xf.columns and "ID Orden" in df_xf.columns:
            daily = df_xf.groupby("Fecha").agg(Total=("ID Orden","count"), Comp=(COL_COMP, lambda x: (x=="Si").sum())).reset_index().sort_values("Fecha")
            daily["Pct_C"] = (daily["Comp"]/daily["Total"]*100).round(1)
            daily["Pct_NC"] = (100-daily["Pct_C"]).round(1)
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=daily["Fecha"], y=daily["Pct_C"], name="% Completada", mode="lines+markers", line=dict(color="#0F9B8E",width=2), marker=dict(size=5), fill="tozeroy", fillcolor="rgba(15,155,142,0.08)"))
            fig.add_trace(go.Scatter(x=daily["Fecha"], y=daily["Pct_NC"], name="% No completada", mode="lines+markers", line=dict(color="#C83050",width=2,dash="dot"), marker=dict(size=4)))
            fig.add_hline(y=50, line_dash="dash", line_color="#353545", line_width=1, annotation_text="50%", annotation_font=dict(color="#353545",size=9))
            chart_layout(fig, height=310); fig.update_yaxes(title_text="%", range=[0,108])
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    col4, col5, col6 = st.columns([1.1, 1.0, 1.9])

    with col4:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Completitud por soporte</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">% migración exitosa por agente</div>', unsafe_allow_html=True)
        df_sop = seg_apply_xf(df, kp, _col_map, exclude_dim="sop")
        if not df_sop.empty and COL_COMP in df_sop.columns and "Soporte HAINTECH" in df_sop.columns:
            sel_sop = seg_get_xf(kp).get("sop", [])
            ag = groupby_comp(df_sop, "Soporte HAINTECH", COL_COMP).sort_values("Pct_Comp", ascending=True)
            fig = go.Figure()
            for _, row in ag.iterrows():
                base_c = "#0F9B8E" if row["Pct_Comp"] >= 50 else "#C83050"
                c = base_c if (not sel_sop or row["Soporte HAINTECH"] in sel_sop) else _hex_rgba(base_c, 0.22)
                fig.add_trace(go.Bar(x=[row["Pct_Comp"]], y=[row["Soporte HAINTECH"]], orientation="h", marker_color=c, text=f"{row['Pct_Comp']}%  ({int(row['Completadas'])}/{int(row['Total'])})", textposition="outside", textfont=dict(size=10,color=TEXT_COLOR), showlegend=False))
            fig.add_vline(x=50, line_dash="dash", line_color="#353545", line_width=1, annotation_text="meta 50%", annotation_font=dict(color="#353545",size=9), annotation_position="top")
            chart_layout(fig, height=230); fig.update_xaxes(range=[0,100], fixedrange=True, title_text="%"); fig.update_layout(margin=dict(l=8,r=90,t=14,b=8))
            st.plotly_chart(fig, on_select="rerun", key="qa_sop_bar", width="stretch", config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    with col5:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Requiere intervención</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Distribución de nivel de gestión</div>', unsafe_allow_html=True)
        df_int = seg_apply_xf(df, kp, _col_map, exclude_dim="int")
        if not df_int.empty and COL_INTERV in df_int.columns:
            sel_int = seg_get_xf(kp).get("int", [])
            ig = df_int[COL_INTERV].value_counts().reset_index(); ig.columns = ["Tipo","Cantidad"]
            IC = {"Si":"#BA7517","No":"#0F9B8E","Sin Asistencia":"#C83050"}
            colors_int = [IC.get(t,"#888") if (not sel_int or t in sel_int) else _hex_rgba(IC.get(t,"#888"), 0.22) for t in ig["Tipo"]]
            fig = go.Figure(go.Pie(labels=ig["Tipo"], values=ig["Cantidad"], hole=0.55, marker_colors=colors_int, textfont=dict(size=10), textinfo="percent"))
            fig.add_annotation(text=f"<b>{len(df_int)}</b><br><span style='font-size:9px'>órdenes</span>", x=0.5, y=0.5, showarrow=False, font=dict(size=14,color="white",family="Barlow Condensed"))
            fig.update_layout(paper_bgcolor=CHART_BG, font=dict(color=TEXT_COLOR,family=FONT_FAMILY), margin=dict(l=0,r=0,t=0,b=30), height=230, legend=dict(bgcolor=CHART_BG,bordercolor=GRID_COLOR,font=dict(size=10),orientation="h",yanchor="bottom",y=-0.22,xanchor="center",x=0.5))
            st.plotly_chart(fig, on_select="rerun", key="qa_int_pie", width="stretch", config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    with col6:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Top técnicos · completitud</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Top 15 por volumen — color según tasa de éxito</div>', unsafe_allow_html=True)
        df_tec = seg_apply_xf(df, kp, _col_map, exclude_dim="tec")
        if not df_tec.empty and tec_col and COL_COMP in df_tec.columns:
            sel_tec = seg_get_xf(kp).get("tec", [])
            tec = groupby_comp(df_tec, tec_col, COL_COMP).nlargest(15,"Total").sort_values("Total",ascending=True)
            tec["BaseColor"] = tec["Pct_Comp"].apply(lambda p: "#0F9B8E" if p>=60 else ("#BA7517" if p>=40 else "#C83050"))
            tec["Color"] = tec.apply(lambda r: r["BaseColor"] if (not sel_tec or r[tec_col] in sel_tec) else _hex_rgba(r["BaseColor"], 0.22), axis=1)
            fig = go.Figure(go.Bar(x=tec["Total"], y=tec[tec_col], orientation="h", marker_color=tec["Color"].tolist(),
                text=tec.apply(lambda r: f"{int(r['Total'])}  ({r['Pct_Comp']}%)", axis=1), textposition="outside", textfont=dict(size=10,color=TEXT_COLOR)))
            chart_layout(fig, height=260); fig.update_layout(showlegend=False, margin=dict(l=8,r=110,t=14,b=8)); fig.update_xaxes(title_text="Órdenes")
            st.plotly_chart(fig, on_select="rerun", key="qa_tec_bar", width="stretch", config={"displayModeBar": False})
            st.caption("🟢 ≥60%   🟡 40–60%   🔴 <40%")
        st.markdown('</div>', unsafe_allow_html=True)

    render_agente_dist(df_xf, "Soporte HAINTECH", QA_ACCENT, "qa")

    # Tabla detalle QA
    st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">Detalle de registros</div>', unsafe_allow_html=True)
    st.markdown('<div class="panel-sub">Todos los casos según filtros aplicados</div>', unsafe_allow_html=True)
    cols_show = [c for c in ["Fecha","ID Orden","Tecnico Auditado","Soporte HAINTECH","Estado Solicitud Inicial", COL_INTERV, COL_COMP,"Estado Solicitud Final","Observacion"] if c in df_xf.columns]
    df_show = df_xf[cols_show].copy()
    df_show["Fecha"] = df_show["Fecha"].dt.strftime("%d/%m/%Y")
    if "Observacion" in df_show.columns:
        df_show["Observacion"] = df_show["Observacion"].fillna("").astype(str).str[:80]
    df_show = df_show.fillna("—")
    df_show.columns = [c.replace(COL_INTERV,"Intervención").replace(COL_COMP,"Completada") for c in df_show.columns]
    st.dataframe(df_show, width="stretch", height=280, hide_index=True)
    st.download_button("⬇ Exportar CSV filtrado", df_xf[cols_show].assign(Fecha=df_xf["Fecha"].dt.strftime("%d/%m/%Y")).to_csv(index=False).encode("utf-8"), "qa_filtrado.csv", "text/csv", key="dl_qa_det")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f'<div class="dash-footer" style="border-color:{QA_ACCENT}"><span>Fuente: Google Sheets · {source_name} · Actualización automática cada 5 min</span><span>HAINTECH · {datetime.now().strftime("%d/%m/%Y %H:%M")}</span></div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# MÓDULO 3 · SEGUIMIENTO DERIVACIONES
# ══════════════════════════════════════════════════════════════════════════════
SEG_ACCENT = "#0F9B8E"
COL_GESTION = "Gestion"
COL_DERIV   = "Veces que cliente ha sido derivado"

SEG_ESTADO_INI_COLORS = {"Cliente reagenda validado":"#378ADD","Sin Moradores validado":"#BA7517","Cliente desiste validado":"#C83050"}
SEG_ESTADO_FIN_COLORS = {"Completada correctamente":"#0F9B8E","Pendiente de Contacto":"#378ADD","Cliente desiste validado":"#C83050","Sin Moradores validado":"#BA7517","Problema Comercial validado":"#D85A30","Sin acceso a vivienda validado":"#7F77DD","Ductos tapados (Deriva Supervisor)":"#888780","NAP Problema ubicación validado":"#D85A30","Cliente reagenda validado":"#4A90D9","Orden Suspendida":"#6A6A85"}
SEG_GESTION_COLORS = {"INTERNO":"#1D6FE8","HAINTECH":"#0F9B8E"}

@st.cache_data(ttl=300, show_spinner="Cargando datos Seguimiento…")
def load_seg():
    url = f"https://docs.google.com/spreadsheets/d/{HAINTECH_SHEET}/export?format=csv&gid=758087206"
    df = pd.read_csv(url, encoding="utf-8", on_bad_lines="skip")
    df.columns = df.columns.str.strip()
    if "SF" in df.columns:
        df.rename(columns={"SF": "Fecha"}, inplace=True)
    elif "Fecha inicial" in df.columns:
        df.rename(columns={"Fecha inicial": "Fecha"}, inplace=True)
    df["Fecha"] = pd.to_datetime(df["Fecha"], dayfirst=True, errors="coerce")
    df = df.dropna(subset=["Fecha"])
    df["Semana"] = df["Fecha"].dt.isocalendar().week.astype(int)
    if "Comuna" not in df.columns and len(df.columns) >= 3:
        df.rename(columns={df.columns[2]: "Comuna"}, inplace=True)
    if "Comuna" in df.columns:
        df["Comuna"] = df["Comuna"].astype(str).str.strip()
    for col in [COL_COMP, COL_GESTION, "Estado Solicitud Inicial", "Estado Solicitud Final", "Soporte HAINTECH"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
    if COL_DERIV in df.columns:
        df[COL_DERIV] = pd.to_numeric(df[COL_DERIV], errors="coerce")
    return df

# ── CROSS-FILTER UTILITIES (Seguimiento modules) ─────────────────────────────

def _hex_rgba(hex_color, alpha=1.0):
    h = hex_color.lstrip("#")
    if len(h) == 6:
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        return f"rgba({r},{g},{b},{alpha})"
    return hex_color

def seg_init_xf(kp):
    if f"xf_{kp}" not in st.session_state:
        st.session_state[f"xf_{kp}"] = {}

def seg_get_xf(kp):
    return st.session_state.get(f"xf_{kp}", {})

def seg_apply_xf(df, kp, col_map, exclude_dim=None):
    xf = seg_get_xf(kp)
    result = df
    for dim, col in col_map.items():
        if dim == exclude_dim or not col:
            continue
        vals = xf.get(dim, [])
        if vals and col in result.columns:
            # Normalize both sides to handle trailing/leading spaces in source data.
            # _seg_proc_event already strips values; this ensures column side matches.
            stripped_vals = [str(v).strip() for v in vals]
            result = result[result[col].astype(str).str.strip().isin(stripped_vals)]
    return result

def seg_clear_xf(kp, dim=None):
    if dim is None:
        # Use exact match OR underscore-prefixed suffix to avoid matching
        # "xf_seg" when clearing "xf_seg" also erasing "xf_segor*" keys.
        keys_to_del = [k for k in list(st.session_state.keys())
                       if k == f"xf_{kp}" or k.startswith(f"xf_{kp}_")]
        for k in keys_to_del:
            del st.session_state[k]
    else:
        xf = dict(st.session_state.get(f"xf_{kp}", {}))
        xf.pop(dim, None)
        st.session_state[f"xf_{kp}"] = xf
        ev_key = f"xf_{kp}_ev_{dim}"
        if ev_key in st.session_state:
            del st.session_state[ev_key]

def _seg_proc_event(event, kp, dim, val_key="y", key_suffix=None):
    """Process a plotly on_select event; return True if cross-filter state changed.

    key_suffix: unique string per chart widget (e.g. "ef_bar", "ef_pie").
    Using per-chart ev_keys avoids bar/pie of the same dimension cancelling each other.
    """
    if event is None:
        return False
    try:
        pts = event.selection.points
    except AttributeError:
        try:
            pts = event.get("selection", {}).get("points", [])
        except Exception:
            return False
    pts = pts or []
    new_sel = []
    for p in pts:
        v = p.get(val_key) if isinstance(p, dict) else getattr(p, val_key, None)
        if v is None and val_key != "label":
            v = p.get("label") if isinstance(p, dict) else getattr(p, "label", None)
        if v is not None and str(v).strip():
            new_sel.append(str(v).strip())
    new_sel = sorted(set(new_sel))
    ev_key = f"xf_{kp}_ev_{key_suffix or dim}"
    if new_sel == st.session_state.get(ev_key, []):
        return False
    st.session_state[ev_key] = new_sel
    xf = dict(st.session_state.get(f"xf_{kp}", {}))
    if new_sel:
        xf[dim] = new_sel
    else:
        xf.pop(dim, None)
    st.session_state[f"xf_{kp}"] = xf
    return True


def build_excel_seguimiento(df_xf: pd.DataFrame, label: str) -> bytes:
    """Genera un Excel multi-hoja: Totalizado + una hoja por tipo de Gestión."""
    from openpyxl.styles import PatternFill, Font, Alignment, Border, Side

    def _fill(hex_color: str):
        return PatternFill("solid", fgColor=hex_color.lstrip("#"))

    HDR_FONT  = Font(bold=True, color="FFFFFF", size=10)
    CELL_FONT = Font(size=9)
    CENTER    = Alignment(horizontal="center", vertical="center", wrap_text=True)
    LEFT      = Alignment(horizontal="left",   vertical="center", wrap_text=True)
    THIN      = Side(style="thin", color="CCCCCC")
    BORDER    = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)

    def _write_df(ws, df, start_row=1, header_color="1D6FE8"):
        fill = _fill(header_color)
        for ci, col in enumerate(df.columns, 1):
            c = ws.cell(row=start_row, column=ci, value=col)
            c.fill = fill; c.font = HDR_FONT; c.alignment = CENTER; c.border = BORDER
        for ri, row in enumerate(df.itertuples(index=False), start_row + 1):
            for ci, val in enumerate(row, 1):
                c = ws.cell(row=ri, column=ci, value=val)
                c.font = CELL_FONT; c.border = BORDER
                c.alignment = CENTER if isinstance(val, (int, float)) else LEFT
        # auto-ancho
        for ci in range(1, df.shape[1] + 1):
            col_letter = ws.cell(start_row, ci).column_letter
            max_len = max(
                (len(str(ws.cell(r, ci).value or "")) for r in range(start_row, start_row + min(len(df), 100) + 2)),
                default=8,
            )
            ws.column_dimensions[col_letter].width = min(max_len + 4, 55)
        return start_row + len(df) + 2

    def _title_row(ws, row, text, color="0F9B8E"):
        c = ws.cell(row=row, column=1, value=text)
        c.font = Font(bold=True, color=color, size=11)
        c.alignment = LEFT
        return row + 1

    buf = BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        total       = len(df_xf)
        completadas = int((df_xf[COL_COMP] == "Si").sum()) if COL_COMP in df_xf.columns else 0
        no_comp     = int((df_xf[COL_COMP] == "No").sum()) if COL_COMP in df_xf.columns else 0
        pct_comp    = round(completadas / total * 100, 1) if total else 0

        # ── Hoja 1: Totalizado ────────────────────────────────────────────────
        # Crear hoja manualmente para poder darle formato antes de volcar datos
        writer.book.create_sheet("Totalizado")
        ws_t = writer.book["Totalizado"]
        ws_t.sheet_view.showGridLines = False

        ws_t.merge_cells("A1:G1")
        hdr = ws_t.cell(1, 1, f"Resumen {label} — {datetime.now().strftime('%d/%m/%Y %H:%M')}")
        hdr.font = Font(bold=True, size=14, color="1D6FE8")
        hdr.alignment = LEFT

        cur = 3

        # KPIs generales
        cur = _title_row(ws_t, cur, "KPIs Generales")
        kpis = pd.DataFrame([
            {"Métrica": "Total órdenes",   "Valor": total},
            {"Métrica": "Completadas",     "Valor": completadas},
            {"Métrica": "No completadas",  "Valor": no_comp},
            {"Métrica": "% Completitud",   "Valor": f"{pct_comp}%"},
        ])
        cur = _write_df(ws_t, kpis, start_row=cur, header_color="1D6FE8")

        # Acumulado de gestión
        if COL_GESTION in df_xf.columns:
            cur = _title_row(ws_t, cur, "Acumulado de Gestión")
            ges = df_xf[COL_GESTION].value_counts().reset_index()
            ges.columns = ["Gestión", "Cantidad"]
            ges["% del Total"] = (ges["Cantidad"] / ges["Cantidad"].sum() * 100).round(1).astype(str) + "%"
            cur = _write_df(ws_t, ges, start_row=cur, header_color="0F9B8E")

        # Cantidad por día
        if "Fecha" in df_xf.columns and "ID Orden" in df_xf.columns and COL_COMP in df_xf.columns:
            cur = _title_row(ws_t, cur, "Cantidad por Día")
            daily = (
                df_xf.groupby("Fecha")
                .agg(
                    Total=("ID Orden", "count"),
                    Completadas=(COL_COMP, lambda x: (x == "Si").sum()),
                    No_Completadas=(COL_COMP, lambda x: (x == "No").sum()),
                )
                .reset_index()
                .sort_values("Fecha")
            )
            daily["% Completitud"] = (daily["Completadas"] / daily["Total"] * 100).round(1).astype(str) + "%"
            daily["Fecha"] = daily["Fecha"].dt.strftime("%d/%m/%Y")
            daily = daily.rename(columns={"No_Completadas": "No Completadas"})
            cur = _write_df(ws_t, daily, start_row=cur, header_color="7F77DD")

        # Gestión por soporte (proyecto)
        if "Soporte HAINTECH" in df_xf.columns and COL_COMP in df_xf.columns:
            cur = _title_row(ws_t, cur, "Gestión por Proyecto (Soporte)")
            sop = groupby_comp(df_xf, "Soporte HAINTECH", COL_COMP).sort_values("Total", ascending=False)
            sop["% Completitud"] = sop["Pct_Comp"].astype(str) + "%"
            sop_out = sop[["Soporte HAINTECH", "Total", "Completadas", "No_Comp", "% Completitud"]].rename(
                columns={"Soporte HAINTECH": "Soporte / Proyecto", "No_Comp": "No Completadas"}
            )
            _write_df(ws_t, sop_out, start_row=cur, header_color="BA7517")

        # ── Hojas por gestión ─────────────────────────────────────────────────
        cols_det = [c for c in [
            "Fecha", "ID Orden", "Rut Cliente", "Soporte HAINTECH",
            "Estado Solicitud Inicial", COL_GESTION, COL_DERIV, COL_COMP,
            "Estado Solicitud Final", "Tecnico Auditado", "Comuna",
            "Observacion Inicial", "Observacion",
        ] if c in df_xf.columns]

        col_rename = {COL_COMP: "Completada", COL_GESTION: "Gestión", COL_DERIV: "# Deriv."}

        gesiones = sorted(df_xf[COL_GESTION].dropna().unique().tolist()) if COL_GESTION in df_xf.columns else []
        for ges_val in gesiones:
            df_g = df_xf[df_xf[COL_GESTION] == ges_val][cols_det].copy()
            df_g["Fecha"] = df_g["Fecha"].dt.strftime("%d/%m/%Y")
            if COL_DERIV in df_g.columns:
                df_g[COL_DERIV] = df_g[COL_DERIV].apply(lambda x: int(x) if pd.notna(x) and str(x) != "nan" else "")
            df_g = df_g.fillna("").rename(columns=col_rename)
            sheet_name = str(ges_val)[:31]
            df_g.to_excel(writer, sheet_name=sheet_name, index=False)

            ws = writer.sheets[sheet_name]
            ws.sheet_view.showGridLines = False
            color = SEG_GESTION_COLORS.get(ges_val, "#1D6FE8").lstrip("#")
            hdr_fill = _fill(color)
            for cell in ws[1]:
                cell.fill = hdr_fill
                cell.font = HDR_FONT
                cell.alignment = CENTER
            for ci in range(1, df_g.shape[1] + 1):
                col_letter = ws.cell(1, ci).column_letter
                max_len = max(
                    (len(str(ws.cell(r, ci).value or "")) for r in range(1, min(len(df_g) + 2, 50))),
                    default=8,
                )
                ws.column_dimensions[col_letter].width = min(max_len + 4, 55)

        # Eliminar hoja vacía por defecto si existe
        if "Sheet" in writer.book.sheetnames:
            del writer.book["Sheet"]

    return buf.getvalue()


def render_seg(df, nombre="DERIVACIONES", accent=SEG_ACCENT, key_prefix="seg", show_ini_deriv=False):
    kp = key_prefix

    # ── Detect dynamic columns at top level ──────────────────────────────────
    COL_ESC_ECO  = next((c for c in df.columns if c.strip().lower() in ("m escalada eco", "escalada a eco")), None)
    COL_MOTIVO   = next((c for c in df.columns if "por que no se puede" in c.strip().lower() or "por qué no se puede" in c.strip().lower()), None)
    COL_DUCTO    = next((c for c in df.columns if "ducto tapado" in c.strip().lower()), None)
    COL_DERIV_P  = "¿Por que Tecnico Quiso Derivar?"
    tec_col_seg  = next((c for c in ["Tecnico Auditado", "Técnico Auditado", "tecnico auditado"] if c in df.columns), None)
    has_escalada = COL_ESC_ECO is not None and not df[COL_ESC_ECO].replace("nan", pd.NA).dropna().empty

    # ── Cross-filter setup ────────────────────────────────────────────────────
    seg_init_xf(kp)
    _col_map = {
        "ef":  "Estado Solicitud Final",
        "est": "Estado Solicitud Inicial",
        "der": COL_DERIV_P,
        "mot": COL_MOTIVO,
        "duc": COL_DUCTO,
        "esc": COL_ESC_ECO,
        "ges": COL_GESTION,
        "sop": "Soporte HAINTECH",
        "tec": tec_col_seg,
    }
    _dim_labels = {
        "ef": "Estado final", "est": "Estado inicial", "der": "Motivo derivación",
        "mot": "Motivo no efectuación", "duc": "Ducto tapado",
        "esc": "Escalada ECO", "ges": "Gestión", "sop": "Soporte", "tec": "Técnico",
    }

    # ── Process all chart selection events BEFORE computing df_xf ───────────
    # Reading from session_state gives the selection Streamlit stored when
    # on_select="rerun" fired.  Per-chart key_suffix prevents bar/pie of the
    # same dimension from cancelling each other.
    for _dim, _chart_sfx, _vk in [
        ("mot", "mot_bar",  "y"),
        ("mot", "mot_pie",  "label"),
        ("ef",  "ef_bar",   "y"),
        ("ef",  "ef_pie",   "label"),
        ("est", "est_bar",  "y"),
        ("est", "est_pie",  "label"),
        ("der", "der_bar",  "y"),
        ("der", "der_pie",  "label"),
        ("esc", "esc_bar",  "y"),
        ("esc", "esc_pie",  "label"),
        ("duc", "duc_bar",  "y"),
        ("duc", "duc_pie",  "label"),
        ("tec", "tec_bar",  "y"),
        ("sop", "sop_bar",  "y"),
        ("ges", "ges_pie",  "label"),
    ]:
        _seg_proc_event(
            st.session_state.get(f"{kp}_{_chart_sfx}"),
            kp, _dim, _vk, key_suffix=_chart_sfx,
        )

    # df_xf = full cross-filter applied → used for KPIs, reactive charts, table
    df_xf = seg_apply_xf(df, kp, _col_map)


    # ── KPI metrics (from cross-filtered data) ────────────────────────────────
    total        = len(df_xf)
    completadas  = (df_xf[COL_COMP] == "Si").sum() if COL_COMP in df_xf.columns else 0
    no_comp      = (df_xf[COL_COMP] == "No").sum() if COL_COMP in df_xf.columns else 0
    pct_comp     = round(completadas / total * 100, 1) if total else 0
    kpi_color    = rank_color(pct_comp)

    st.markdown(f"""
    <div class="dash-header" style="border-bottom:3px solid {accent}">
      <div class="logo-box" style="background:{accent}">HAINTECH</div>
      <div>
        <div class="header-title">SEGUIMIENTO {nombre.upper()}</div>
        <div class="header-sub">PANEL DE CONTROL · SEPT 2026 · {total} órdenes filtradas</div>
      </div>
    </div>""", unsafe_allow_html=True)

    st.markdown(f"""
    <div class="kpi-grid">
      <div class="kpi-card" style="border-color:#1D6FE8"><div class="kpi-value" style="color:#1D6FE8">{total}</div><div class="kpi-label">Total órdenes</div><div class="kpi-dot" style="background:#1D6FE8"></div></div>
      <div class="kpi-card" style="border-color:#0F9B8E"><div class="kpi-value" style="color:#0F9B8E">{completadas}</div><div class="kpi-label">Completadas</div><div class="kpi-dot" style="background:#0F9B8E"></div></div>
      <div class="kpi-card" style="border-color:#C83050"><div class="kpi-value" style="color:#C83050">{no_comp}</div><div class="kpi-label">No completadas</div><div class="kpi-dot" style="background:#C83050"></div></div>
      <div class="kpi-card" style="border-color:{kpi_color}"><div class="kpi-value" style="color:{kpi_color}">{pct_comp}%</div><div class="kpi-label">% Completitud</div><div class="kpi-dot" style="background:{kpi_color}"></div></div>
    </div>""", unsafe_allow_html=True)

    # ── Active cross-filters bar ──────────────────────────────────────────────
    xf_state = seg_get_xf(kp)
    act_xf   = [(d, v) for d, v in xf_state.items() if v]
    if act_xf:
        pills = "".join(
            f'<span style="background:#111827;color:#93C5FD;font-size:10px;padding:2px 10px;'
            f'border-radius:10px;border:1px solid #1E3A5F;margin-right:4px">'
            f'<b style="color:#60A5FA">{_dim_labels.get(d,"?")}:</b> {" · ".join(str(x) for x in v)}'
            f'</span>'
            for d, v in act_xf
        )
        st.markdown(
            f'<div style="display:flex;align-items:center;flex-wrap:wrap;gap:5px;'
            f'margin-bottom:8px;padding:8px 14px;background:#070B14;'
            f'border:1px solid #1A2A3A;border-left:3px solid {accent};border-radius:4px">'
            f'<span style="font-size:9px;color:#334155;text-transform:uppercase;'
            f'letter-spacing:.1em;margin-right:6px">FILTROS ACTIVOS</span>'
            f'{pills}'
            f'<span style="font-size:10px;color:#334155;margin-left:auto">'
            f'{total} de {len(df)} registros</span>'
            f'</div>',
            unsafe_allow_html=True,
        )
        _bc = st.columns([2, 8])
        with _bc[0]:
            if st.button("🗑 Limpiar filtros", key=f"clr_{kp}", use_container_width=True):
                seg_clear_xf(kp)
                st.rerun()

    p_style = f'style="border-color:{accent}"'

    # ── Empty state guard ─────────────────────────────────────────────────────
    if df_xf.empty and act_xf:
        st.markdown(
            f'<div style="text-align:center;padding:48px 20px;color:#334155;background:#07070F;'
            f'border:1px dashed #1C2C3A;border-radius:6px;margin:20px 0">'
            f'<div style="font-size:36px;margin-bottom:10px">◌</div>'
            f'<div style="font-family:Barlow Condensed;font-size:18px;letter-spacing:.12em">SIN RESULTADOS</div>'
            f'<div style="font-size:11px;color:#4A5A75;margin-top:6px">'
            f'La combinación de filtros activos no retorna registros.</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
        st.markdown(f'<div class="dash-footer" style="border-color:{accent}"><span>Fuente: Google Sheets · Seguimiento {nombre} · Actualización automática cada 5 min</span><span>HAINTECH · {datetime.now().strftime("%d/%m/%Y %H:%M")}</span></div>', unsafe_allow_html=True)
        return

    # ── FILA EXTRA: Estado Inicial | ¿Por qué derivó? | Estado Final ────────
    if show_ini_deriv:
        col_est, col_der, col_ef0 = st.columns([1.3, 1.3, 1.3])

        with col_est:
            st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
            st.markdown('<div class="panel-title">Estado solicitud inicial</div>', unsafe_allow_html=True)
            st.markdown('<div class="panel-sub">Distribución de motivos de apertura</div>', unsafe_allow_html=True)
            df_est = seg_apply_xf(df, kp, _col_map, exclude_dim="est")
            est_all = df_est["Estado Solicitud Inicial"].replace("nan", pd.NA).dropna() if not df_est.empty and "Estado Solicitud Inicial" in df_est.columns else pd.Series(dtype=str)
            if not est_all.empty:
                tb_e0, tp_e0 = st.tabs(["Barras", "Donut"])
                ec0 = est_all.value_counts().reset_index(); ec0.columns = ["Estado", "Cantidad"]
                ec0["Pct"] = (ec0["Cantidad"] / ec0["Cantidad"].sum() * 100).round(1)
                ec0["Color"] = ec0["Estado"].map(SEG_ESTADO_INI_COLORS).fillna("#64748b")
                sel_est = seg_get_xf(kp).get("est", [])
                if sel_est:
                    ec0["Color"] = ec0.apply(lambda r: r["Color"] if r["Estado"] in sel_est else _hex_rgba(r["Color"], 0.22), axis=1)
                ec0 = ec0.sort_values("Cantidad", ascending=True)
                with tb_e0:
                    fig = go.Figure(go.Bar(x=ec0["Cantidad"], y=ec0["Estado"], orientation="h",
                        marker_color=ec0["Color"].tolist(),
                        text=ec0.apply(lambda r: f"{r['Cantidad']}  {r['Pct']}%", axis=1),
                        textposition="outside", textfont=dict(size=10, color=TEXT_COLOR)))
                    chart_layout(fig, height=310); fig.update_layout(showlegend=False, margin=dict(l=8, r=90, t=14, b=8))
                    st.plotly_chart(fig, on_select="rerun", key=f"{kp}_est_bar", width="stretch", config={"displayModeBar": False})
                with tp_e0:
                    fig = go.Figure(go.Pie(labels=ec0["Estado"], values=ec0["Cantidad"], hole=0.55,
                        marker_colors=ec0["Color"].tolist(), textfont=dict(size=10), textinfo="percent"))
                    fig.add_annotation(text=f"<b>{est_all.count()}</b><br><span style='font-size:9px'>órdenes</span>",
                        x=0.5, y=0.5, showarrow=False, font=dict(size=14, color="white", family="Barlow Condensed"))
                    fig.update_layout(paper_bgcolor=CHART_BG, font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
                        margin=dict(l=0, r=0, t=0, b=0), height=310,
                        legend=dict(bgcolor=CHART_BG, bordercolor=GRID_COLOR, font=dict(size=9), x=1.0, y=0.5))
                    st.plotly_chart(fig, on_select="rerun", key=f"{kp}_est_pie", width="stretch", config={"displayModeBar": False})
            else:
                st.markdown('<div style="padding:40px 0;text-align:center;color:#334155;font-size:12px">Sin datos para los filtros activos</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        with col_der:
            st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
            st.markdown('<div class="panel-title">¿Por qué derivó?</div>', unsafe_allow_html=True)
            st.markdown('<div class="panel-sub">Motivo de derivación del técnico</div>', unsafe_allow_html=True)
            df_der = seg_apply_xf(df, kp, _col_map, exclude_dim="der")
            der_all = df_der[COL_DERIV_P].replace("nan", pd.NA).dropna() if not df_der.empty and COL_DERIV_P in df_der.columns else pd.Series(dtype=str)
            if not der_all.empty:
                tb_dr, tp_dr = st.tabs(["Barras", "Donut"])
                dc = der_all.value_counts().reset_index(); dc.columns = ["Motivo", "Cantidad"]
                dc["Pct"] = (dc["Cantidad"] / dc["Cantidad"].sum() * 100).round(1)
                dc["Color"] = dc["Motivo"].map(SEG_ESTADO_INI_COLORS).fillna("#64748b")
                sel_der = seg_get_xf(kp).get("der", [])
                if sel_der:
                    dc["Color"] = dc.apply(lambda r: r["Color"] if r["Motivo"] in sel_der else _hex_rgba(r["Color"], 0.22), axis=1)
                dc = dc.sort_values("Cantidad", ascending=True)
                with tb_dr:
                    fig = go.Figure(go.Bar(x=dc["Cantidad"], y=dc["Motivo"], orientation="h",
                        marker_color=dc["Color"].tolist(),
                        text=dc.apply(lambda r: f"{r['Cantidad']}  {r['Pct']}%", axis=1),
                        textposition="outside", textfont=dict(size=10, color=TEXT_COLOR)))
                    chart_layout(fig, height=310); fig.update_layout(showlegend=False, margin=dict(l=8, r=90, t=14, b=8))
                    st.plotly_chart(fig, on_select="rerun", key=f"{kp}_der_bar", width="stretch", config={"displayModeBar": False})
                with tp_dr:
                    fig = go.Figure(go.Pie(labels=dc["Motivo"], values=dc["Cantidad"], hole=0.55,
                        marker_colors=dc["Color"].tolist(), textfont=dict(size=10), textinfo="percent"))
                    fig.add_annotation(text=f"<b>{der_all.count()}</b><br><span style='font-size:9px'>derivaciones</span>",
                        x=0.5, y=0.5, showarrow=False, font=dict(size=14, color="white", family="Barlow Condensed"))
                    fig.update_layout(paper_bgcolor=CHART_BG, font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
                        margin=dict(l=0, r=0, t=0, b=0), height=310,
                        legend=dict(bgcolor=CHART_BG, bordercolor=GRID_COLOR, font=dict(size=9), x=1.0, y=0.5))
                    st.plotly_chart(fig, on_select="rerun", key=f"{kp}_der_pie", width="stretch", config={"displayModeBar": False})
            else:
                st.markdown('<div style="padding:40px 0;text-align:center;color:#334155;font-size:12px">Sin datos para los filtros activos</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        with col_ef0:
            st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
            st.markdown('<div class="panel-title">Estado solicitud final</div>', unsafe_allow_html=True)
            st.markdown('<div class="panel-sub">Resultado final después de la gestión</div>', unsafe_allow_html=True)
            df_ef0 = seg_apply_xf(df, kp, _col_map, exclude_dim="ef")
            if not df_ef0.empty and "Estado Solicitud Final" in df_ef0.columns:
                fc0_all = df_ef0["Estado Solicitud Final"].replace("nan", pd.NA).dropna()
                if not fc0_all.empty:
                    tb_f0, tp_f0 = st.tabs(["Barras", "Donut"])
                    fc0 = fc0_all.value_counts().reset_index(); fc0.columns = ["Estado", "Cantidad"]
                    fc0["Pct"] = (fc0["Cantidad"] / fc0["Cantidad"].sum() * 100).round(1)
                    fc0["Color"] = fc0["Estado"].map(SEG_ESTADO_FIN_COLORS).fillna("#64748b")
                    fc0 = fc0.sort_values("Cantidad", ascending=True)
                    sel_ef0 = seg_get_xf(kp).get("ef", [])
                    ef0_colors = [c if (not sel_ef0 or e in sel_ef0) else _hex_rgba(c, 0.22) for e, c in zip(fc0["Estado"], fc0["Color"])]
                    with tb_f0:
                        fig = go.Figure(go.Bar(x=fc0["Cantidad"], y=fc0["Estado"], orientation="h",
                            marker_color=ef0_colors,
                            text=fc0.apply(lambda r: f"{r['Cantidad']}  {r['Pct']}%", axis=1),
                            textposition="outside", textfont=dict(size=10, color=TEXT_COLOR)))
                        chart_layout(fig, height=310); fig.update_layout(showlegend=False, margin=dict(l=8, r=90, t=14, b=8))
                        st.plotly_chart(fig, on_select="rerun", key=f"{kp}_ef_bar", width="stretch", config={"displayModeBar": False})
                    with tp_f0:
                        fig = go.Figure(go.Pie(labels=fc0["Estado"], values=fc0["Cantidad"], hole=0.55,
                            marker_colors=fc0["Color"].tolist(), textfont=dict(size=10), textinfo="percent"))
                        fig.add_annotation(text=f"<b>{fc0_all.count()}</b><br><span style='font-size:9px'>órdenes</span>",
                            x=0.5, y=0.5, showarrow=False, font=dict(size=14, color="white", family="Barlow Condensed"))
                        fig.update_layout(paper_bgcolor=CHART_BG, font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
                            margin=dict(l=0, r=0, t=0, b=0), height=310,
                            legend=dict(bgcolor=CHART_BG, bordercolor=GRID_COLOR, font=dict(size=9), x=1.0, y=0.5))
                        st.plotly_chart(fig, on_select="rerun", key=f"{kp}_ef_pie", width="stretch", config={"displayModeBar": False})
                else:
                    st.markdown('<div style="padding:40px 0;text-align:center;color:#334155;font-size:12px">Sin datos para los filtros activos</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

    if show_ini_deriv:
        # Estado Final ya está en la fila superior — no incluir col2
        if has_escalada:
            col3, col2b, col1 = st.columns([1.5, 1.3, 1.2])
        else:
            col3, col1 = st.columns([1.7, 1.3])
            col2b = None
        col2 = None
    elif has_escalada:
        col2, col3, col2b, col1 = st.columns([1.3, 1.2, 1.1, 1.0])
    else:
        col2, col3, col1 = st.columns([1.5, 1.2, 1.0])
        col2b = None

    # ── PANEL: Por qué no se puede efectuar ──────────────────────────────────
    with col1:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Por qué no se puede efectuar</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Motivos de no efectuación de la orden</div>', unsafe_allow_html=True)
        df_mot = seg_apply_xf(df, kp, _col_map, exclude_dim="mot")
        if COL_MOTIVO and not df_mot.empty:
            mv_all = df_mot[COL_MOTIVO].replace("nan", pd.NA).dropna()
            if not mv_all.empty:
                tb_m, tp_m = st.tabs(["Barras", "Donut"])
                mv = mv_all.value_counts().reset_index(); mv.columns = ["Motivo", "Cantidad"]
                mv["Pct"] = (mv["Cantidad"] / mv["Cantidad"].sum() * 100).round(1)
                mv_bar = mv.sort_values("Cantidad", ascending=True)
                sel_mot = seg_get_xf(kp).get("mot", [])
                mot_colors = [
                    accent if (not sel_mot or m in sel_mot) else _hex_rgba(accent, 0.22)
                    for m in mv_bar["Motivo"]
                ]
                with tb_m:
                    fig = go.Figure(go.Bar(x=mv_bar["Cantidad"], y=mv_bar["Motivo"], orientation="h",
                        marker_color=mot_colors,
                        text=mv_bar.apply(lambda r: f"{r['Cantidad']}  {r['Pct']}%", axis=1),
                        textposition="outside", textfont=dict(size=10, color=TEXT_COLOR)))
                    chart_layout(fig, height=310)
                    fig.update_layout(showlegend=False, margin=dict(l=8, r=90, t=14, b=8))
                    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False},
                                    on_select="rerun", key=f"{kp}_mot_bar")
                with tp_m:
                    fig = go.Figure(go.Pie(labels=mv["Motivo"], values=mv["Cantidad"], hole=0.55,
                        textfont=dict(size=10), textinfo="percent"))
                    fig.add_annotation(text=f"<b>{mv_all.count()}</b><br><span style='font-size:9px'>registros</span>",
                        x=0.5, y=0.5, showarrow=False, font=dict(size=14, color="white", family="Barlow Condensed"))
                    fig.update_layout(paper_bgcolor=CHART_BG, font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
                        margin=dict(l=0, r=0, t=0, b=0), height=310,
                        legend=dict(bgcolor=CHART_BG, bordercolor=GRID_COLOR, font=dict(size=9), x=1.0, y=0.5))
                    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False},
                                    on_select="rerun", key=f"{kp}_mot_pie")
            else:
                st.markdown('<div style="padding:40px 0;text-align:center;color:#334155;font-size:12px">Sin datos para los filtros activos</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div style="padding:40px 0;text-align:center;color:#334155;font-size:12px">Sin datos para los filtros activos</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # ── PANEL: Estado solicitud final (omitido si ya se mostró en fila superior) ──
    if col2 is not None:
        with col2:
            st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
            st.markdown('<div class="panel-title">Estado solicitud final</div>', unsafe_allow_html=True)
            st.markdown('<div class="panel-sub">Resultado final después de la gestión</div>', unsafe_allow_html=True)
            df_ef = seg_apply_xf(df, kp, _col_map, exclude_dim="ef")
            if not df_ef.empty and "Estado Solicitud Final" in df_ef.columns:
                fc_all = df_ef["Estado Solicitud Final"].replace("nan", pd.NA).dropna()
                if not fc_all.empty:
                    tb_f, tp_f = st.tabs(["Barras", "Donut"])
                    fc = fc_all.value_counts().reset_index(); fc.columns = ["Estado", "Cantidad"]
                    fc["Pct"] = (fc["Cantidad"] / fc["Cantidad"].sum() * 100).round(1)
                    fc["Color"] = fc["Estado"].map(SEG_ESTADO_FIN_COLORS).fillna("#64748b")
                    fc = fc.sort_values("Cantidad", ascending=True)
                    sel_ef = seg_get_xf(kp).get("ef", [])
                    ef_colors = [
                        c if (not sel_ef or e in sel_ef) else _hex_rgba(c, 0.22)
                        for e, c in zip(fc["Estado"], fc["Color"])
                    ]
                    with tb_f:
                        fig = go.Figure(go.Bar(x=fc["Cantidad"], y=fc["Estado"], orientation="h",
                            marker_color=ef_colors,
                            text=fc.apply(lambda r: f"{r['Cantidad']}  {r['Pct']}%", axis=1),
                            textposition="outside", textfont=dict(size=10, color=TEXT_COLOR)))
                        chart_layout(fig, height=310)
                        fig.update_layout(showlegend=False, margin=dict(l=8, r=90, t=14, b=8))
                        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False},
                                        on_select="rerun", key=f"{kp}_ef_bar")
                    with tp_f:
                        fig = go.Figure(go.Pie(labels=fc["Estado"], values=fc["Cantidad"], hole=0.55,
                            marker_colors=fc["Color"].tolist(), textfont=dict(size=10), textinfo="percent"))
                        fig.add_annotation(text=f"<b>{fc_all.count()}</b><br><span style='font-size:9px'>órdenes</span>",
                            x=0.5, y=0.5, showarrow=False, font=dict(size=14, color="white", family="Barlow Condensed"))
                        fig.update_layout(paper_bgcolor=CHART_BG, font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
                            margin=dict(l=0, r=0, t=0, b=0), height=310,
                            legend=dict(bgcolor=CHART_BG, bordercolor=GRID_COLOR, font=dict(size=9), x=1.0, y=0.5))
                        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False},
                                        on_select="rerun", key=f"{kp}_ef_pie")
                else:
                    st.markdown('<div style="padding:40px 0;text-align:center;color:#334155;font-size:12px">Sin datos para los filtros activos</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div style="padding:40px 0;text-align:center;color:#334155;font-size:12px">Sin datos para los filtros activos</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

    # ── PANEL: M escalada eco ─────────────────────────────────────────────────
    if col2b is not None:
        with col2b:
            st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
            st.markdown('<div class="panel-title">M escalada eco</div>', unsafe_allow_html=True)
            st.markdown('<div class="panel-sub">Distribución de escaladas eco</div>', unsafe_allow_html=True)
            df_esc = seg_apply_xf(df, kp, _col_map, exclude_dim="esc")
            ec_all = df_esc[COL_ESC_ECO].replace("nan", pd.NA).dropna() if not df_esc.empty else pd.Series(dtype=str)
            if not ec_all.empty:
                tb_e, tp_e = st.tabs(["Barras", "Donut"])
                ec = ec_all.value_counts().reset_index(); ec.columns = ["Valor", "Cantidad"]
                ec["Pct"] = (ec["Cantidad"] / ec["Cantidad"].sum() * 100).round(1)
                _esc_colors_map = {"Si": "#0F9B8E", "No": "#C83050", "si": "#0F9B8E", "no": "#C83050"}
                ec["Color"] = ec["Valor"].map(_esc_colors_map).fillna(accent)
                ec_bar = ec.sort_values("Cantidad", ascending=True)
                sel_esc = seg_get_xf(kp).get("esc", [])
                esc_colors = [
                    c if (not sel_esc or v in sel_esc) else _hex_rgba(c, 0.22)
                    for v, c in zip(ec_bar["Valor"], ec_bar["Color"])
                ]
                with tb_e:
                    fig = go.Figure(go.Bar(
                        x=ec_bar["Cantidad"], y=ec_bar["Valor"], orientation="h",
                        marker_color=esc_colors,
                        text=ec_bar.apply(lambda r: f"{r['Cantidad']}  {r['Pct']}%", axis=1),
                        textposition="outside", textfont=dict(size=10, color=TEXT_COLOR)))
                    chart_layout(fig, height=310)
                    fig.update_layout(showlegend=False, margin=dict(l=8, r=90, t=14, b=8))
                    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False},
                                    on_select="rerun", key=f"{kp}_esc_bar")
                with tp_e:
                    fig = go.Figure(go.Pie(
                        labels=ec["Valor"], values=ec["Cantidad"], hole=0.55,
                        marker_colors=ec["Color"].tolist(),
                        textfont=dict(size=10), textinfo="percent"))
                    fig.add_annotation(
                        text=f"<b>{ec_all.count()}</b><br><span style='font-size:9px'>registros</span>",
                        x=0.5, y=0.5, showarrow=False,
                        font=dict(size=14, color="white", family="Barlow Condensed"))
                    fig.update_layout(
                        paper_bgcolor=CHART_BG, font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
                        margin=dict(l=0, r=0, t=0, b=0), height=310,
                        legend=dict(bgcolor=CHART_BG, bordercolor=GRID_COLOR, font=dict(size=9), x=1.0, y=0.5))
                    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False},
                                    on_select="rerun", key=f"{kp}_esc_pie")
            else:
                st.markdown('<div style="padding:40px 0;text-align:center;color:#334155;font-size:12px">Sin datos para los filtros activos</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

    # ── PANEL: Orden Ducto Tapado Anteriormente ───────────────────────────────
    with col3:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Orden Ducto Tapado Anteriormente</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Distribución de órdenes con ducto tapado previo</div>', unsafe_allow_html=True)
        df_duc = seg_apply_xf(df, kp, _col_map, exclude_dim="duc")
        if COL_DUCTO and not df_duc.empty:
            dt_all = df_duc[COL_DUCTO].replace("nan", pd.NA).dropna()
            if not dt_all.empty:
                tb_d, tp_d = st.tabs(["Barras", "Donut"])
                dt = dt_all.value_counts().reset_index(); dt.columns = ["Valor", "Cantidad"]
                dt["Pct"] = (dt["Cantidad"] / dt["Cantidad"].sum() * 100).round(1)
                _ducto_colors_map = {"Si": "#0F9B8E", "No": "#C83050", "si": "#0F9B8E", "no": "#C83050"}
                dt["Color"] = dt["Valor"].map(_ducto_colors_map).fillna(accent)
                dt_bar = dt.sort_values("Cantidad", ascending=True)
                sel_duc = seg_get_xf(kp).get("duc", [])
                duc_colors = [
                    c if (not sel_duc or v in sel_duc) else _hex_rgba(c, 0.22)
                    for v, c in zip(dt_bar["Valor"], dt_bar["Color"])
                ]
                with tb_d:
                    fig = go.Figure(go.Bar(x=dt_bar["Cantidad"], y=dt_bar["Valor"], orientation="h",
                        marker_color=duc_colors,
                        text=dt_bar.apply(lambda r: f"{r['Cantidad']}  {r['Pct']}%", axis=1),
                        textposition="outside", textfont=dict(size=10, color=TEXT_COLOR)))
                    chart_layout(fig, height=310)
                    fig.update_layout(showlegend=False, margin=dict(l=8, r=90, t=14, b=8))
                    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False},
                                    on_select="rerun", key=f"{kp}_duc_bar")
                with tp_d:
                    fig = go.Figure(go.Pie(labels=dt["Valor"], values=dt["Cantidad"], hole=0.55,
                        marker_colors=dt["Color"].tolist(), textfont=dict(size=10), textinfo="percent"))
                    fig.add_annotation(text=f"<b>{dt_all.count()}</b><br><span style='font-size:9px'>registros</span>",
                        x=0.5, y=0.5, showarrow=False, font=dict(size=14, color="white", family="Barlow Condensed"))
                    fig.update_layout(paper_bgcolor=CHART_BG, font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
                        margin=dict(l=0, r=0, t=0, b=0), height=310,
                        legend=dict(bgcolor=CHART_BG, bordercolor=GRID_COLOR, font=dict(size=9), x=1.0, y=0.5))
                    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False},
                                    on_select="rerun", key=f"{kp}_duc_pie")
            else:
                st.markdown('<div style="padding:40px 0;text-align:center;color:#334155;font-size:12px">Sin datos para los filtros activos</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div style="padding:40px 0;text-align:center;color:#334155;font-size:12px">Sin datos para los filtros activos</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # ── PANEL: Completitud por técnico + % Completitud por día ───────────────
    _c_tec, _c_dia = st.columns([1.5, 1.0])
    with _c_tec:
        df_tec = seg_apply_xf(df, kp, _col_map, exclude_dim="tec")
        if not df_tec.empty and COL_COMP in df_tec.columns and tec_col_seg:
            pass  # rendered below
        else:
            st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
            st.markdown('<div class="panel-title">Completitud por técnico</div>', unsafe_allow_html=True)
            st.markdown('<div style="padding:40px 0;text-align:center;color:#334155;font-size:12px">Sin datos disponibles</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        if not df_tec.empty and COL_COMP in df_tec.columns and tec_col_seg:
            st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
            st.markdown('<div class="panel-title">Completitud por técnico</div>', unsafe_allow_html=True)
            st.markdown('<div class="panel-sub">% completitud por técnico auditado</div>', unsafe_allow_html=True)
            # ── Filtros inline Mes + Semana ──────────────────────────────────
            MESES_ES_TEC = {1:"Enero",2:"Febrero",3:"Marzo",4:"Abril",5:"Mayo",6:"Junio",
                            7:"Julio",8:"Agosto",9:"Septiembre",10:"Octubre",11:"Noviembre",12:"Diciembre"}
            _tf_mes, _tf_sem = st.columns([1, 1])
            with _tf_mes:
                if "Fecha" in df_tec.columns:
                    _t_meses_num = sorted(df_tec["Fecha"].dt.month.dropna().unique().tolist())
                    _t_meses_disp = [MESES_ES_TEC[m] for m in _t_meses_num]
                    _t_mes_sel = st.selectbox("Mes", _t_meses_disp, key=f"{kp}_tec_mes", label_visibility="collapsed")
                    _t_mes_num = next(k for k,v in MESES_ES_TEC.items() if v == _t_mes_sel)
                    if st.session_state.get(f"{kp}_tec_prev_mes") != _t_mes_sel:
                        st.session_state[f"{kp}_tec_prev_mes"] = _t_mes_sel
                        st.session_state.pop(f"{kp}_tec_sem", None)
                        st.rerun()
                    df_tec_f = df_tec[df_tec["Fecha"].dt.month == _t_mes_num].copy()
                else:
                    df_tec_f = df_tec.copy()
            with _tf_sem:
                if "Semana" in df_tec_f.columns:
                    _t_sems = sorted(df_tec_f["Semana"].dropna().unique().tolist())
                    _t_sems_sel = st.multiselect("Semanas", _t_sems, default=_t_sems,
                                                 key=f"{kp}_tec_sem", label_visibility="collapsed")
                    df_tec_f = df_tec_f[df_tec_f["Semana"].isin(_t_sems_sel)].copy() if _t_sems_sel else df_tec_f.copy()
            # ─────────────────────────────────────────────────────────────────
            df_tec2 = df_tec_f.copy()
            df_tec2[tec_col_seg] = df_tec2[tec_col_seg].astype(str).str.strip()
            tec = groupby_comp(df_tec2, tec_col_seg, COL_COMP).sort_values("Pct_Comp", ascending=True)
            n_tec = len(tec)
            sel_tec = seg_get_xf(kp).get("tec", [])
            fig = go.Figure()
            for _, row in tec.iterrows():
                c_base = "#0F9B8E" if row["Pct_Comp"] >= 50 else "#C83050"
                c = c_base if (not sel_tec or row[tec_col_seg] in sel_tec) else _hex_rgba(c_base, 0.22)
                fig.add_trace(go.Bar(x=[row["Pct_Comp"]], y=[row[tec_col_seg]], orientation="h",
                    marker_color=c,
                    text=f"{row['Pct_Comp']}%  ({int(row['Completadas'])}/{int(row['Total'])})",
                    textposition="outside", textfont=dict(size=9, color=TEXT_COLOR), showlegend=False))
            fig.add_vline(x=50, line_dash="dash", line_color="#353545", line_width=1,
                annotation_text="meta 50%", annotation_font=dict(color="#353545", size=9), annotation_position="top")
            chart_layout(fig, height=max(200, n_tec * 20))
            fig.update_xaxes(range=[0, 100], fixedrange=True, title_text="%")
            fig.update_layout(margin=dict(l=8, r=120, t=10, b=8))
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False},
                             on_select="rerun", key=f"{kp}_tec_bar")
            st.markdown('</div>', unsafe_allow_html=True)
    with _c_dia:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">% Completitud por día</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Tendencia diaria de órdenes completadas</div>', unsafe_allow_html=True)
        if not df_xf.empty and COL_COMP in df_xf.columns and "ID Orden" in df_xf.columns:
            daily = df_xf.groupby("Fecha").agg(Total=("ID Orden", "count"), Comp=(COL_COMP, lambda x: (x == "Si").sum())).reset_index().sort_values("Fecha")
            daily["Pct_C"] = (daily["Comp"] / daily["Total"] * 100).round(1)
            daily["Pct_NC"] = (100 - daily["Pct_C"]).round(1)
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=daily["Fecha"], y=daily["Pct_C"], name="% Completada", mode="lines+markers",
                line=dict(color="#0F9B8E", width=2), marker=dict(size=5), fill="tozeroy", fillcolor="rgba(15,155,142,0.08)"))
            fig.add_trace(go.Scatter(x=daily["Fecha"], y=daily["Pct_NC"], name="% No completada", mode="lines+markers",
                line=dict(color="#C83050", width=2, dash="dot"), marker=dict(size=4)))
            fig.add_hline(y=50, line_dash="dash", line_color="#353545", line_width=1,
                annotation_text="50%", annotation_font=dict(color="#353545", size=9))
            chart_layout(fig, height=310)
            fig.update_yaxes(title_text="%", range=[0, 108])
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        else:
            st.markdown('<div style="padding:40px 0;text-align:center;color:#334155;font-size:12px">Sin datos para los filtros activos</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    col4, col_sem, col5, col6 = st.columns([1.2, 1.1, 0.9, 1.9])

    # ── PANEL: Completitud por soporte ────────────────────────────────────────
    with col4:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Completitud por soporte</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">% migración exitosa por agente</div>', unsafe_allow_html=True)
        df_sop = seg_apply_xf(df, kp, _col_map, exclude_dim="sop")
        if not df_sop.empty and COL_COMP in df_sop.columns and "Soporte HAINTECH" in df_sop.columns:
            ag = groupby_comp(df_sop, "Soporte HAINTECH", COL_COMP).sort_values("Pct_Comp", ascending=True)
            sel_sop = seg_get_xf(kp).get("sop", [])
            fig = go.Figure()
            for _, row in ag.iterrows():
                c_base = "#0F9B8E" if row["Pct_Comp"] >= 50 else "#C83050"
                c = c_base if (not sel_sop or row["Soporte HAINTECH"] in sel_sop) else _hex_rgba(c_base, 0.22)
                fig.add_trace(go.Bar(x=[row["Pct_Comp"]], y=[row["Soporte HAINTECH"]], orientation="h",
                    marker_color=c,
                    text=f"{row['Pct_Comp']}%  ({int(row['Completadas'])}/{int(row['Total'])})",
                    textposition="outside", textfont=dict(size=10, color=TEXT_COLOR), showlegend=False))
            fig.add_vline(x=50, line_dash="dash", line_color="#353545", line_width=1,
                annotation_text="meta 50%", annotation_font=dict(color="#353545", size=9), annotation_position="top")
            chart_layout(fig, height=270)
            fig.update_xaxes(range=[0, 120], title_text="%")
            fig.update_layout(margin=dict(l=8, r=110, t=14, b=8))
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False},
                             on_select="rerun", key=f"{kp}_sop_bar")
        else:
            st.markdown('<div style="padding:40px 0;text-align:center;color:#334155;font-size:12px">Sin datos para los filtros activos</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # ── PANEL: Registro semanal ───────────────────────────────────────────────
    with col_sem:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Registro semanal</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Completadas vs No completadas por semana</div>', unsafe_allow_html=True)
        if not df_xf.empty and COL_COMP in df_xf.columns:
            pivot = df_xf.groupby(["Semana", COL_COMP]).size().unstack(fill_value=0).reset_index().sort_values("Semana")
            for c in ["Si", "No"]:
                if c not in pivot.columns: pivot[c] = 0
            pivot["Total"] = pivot["Si"] + pivot["No"]
            fig = go.Figure()
            fig.add_trace(go.Bar(name="Completada", x=pivot["Semana"].astype(str), y=pivot["Si"],
                marker_color="#0F9B8E", text=pivot["Si"], textposition="inside", textfont=dict(size=10, color="white")))
            fig.add_trace(go.Bar(name="No completada", x=pivot["Semana"].astype(str), y=pivot["No"],
                marker_color="#C83050", text=pivot["No"], textposition="inside", textfont=dict(size=10, color="white")))
            fig.update_layout(barmode="stack")
            chart_layout(fig, height=200)
            fig.update_xaxes(title_text="Semana ISO")
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
            tbl = pivot[["Semana", "Si", "No", "Total"]].copy(); tbl.columns = ["Sem.", "Complet.", "No comp.", "Total"]
            st.dataframe(tbl.set_index("Sem."), width="stretch", height=100)
        else:
            st.markdown('<div style="padding:40px 0;text-align:center;color:#334155;font-size:12px">Sin datos para los filtros activos</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # ── PANEL: Tipo de gestión ────────────────────────────────────────────────
    with col5:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Tipo de gestión</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">INTERNO vs HAINTECH</div>', unsafe_allow_html=True)
        df_ges = seg_apply_xf(df, kp, _col_map, exclude_dim="ges")
        if not df_ges.empty and COL_GESTION in df_ges.columns:
            gc = df_ges[COL_GESTION].value_counts().reset_index(); gc.columns = ["Gestión", "Cantidad"]
            sel_ges = seg_get_xf(kp).get("ges", [])
            ges_colors = [
                SEG_GESTION_COLORS.get(g, "#64748b") if (not sel_ges or g in sel_ges)
                else _hex_rgba(SEG_GESTION_COLORS.get(g, "#64748b"), 0.22)
                for g in gc["Gestión"]
            ]
            fig = go.Figure(go.Pie(labels=gc["Gestión"], values=gc["Cantidad"], hole=0.55,
                marker_colors=ges_colors, textfont=dict(size=10), textinfo="percent+value"))
            fig.add_annotation(text=f"<b>{len(df_ges)}</b><br><span style='font-size:9px'>órdenes</span>",
                x=0.5, y=0.5, showarrow=False, font=dict(size=14, color="white", family="Barlow Condensed"))
            fig.update_layout(paper_bgcolor=CHART_BG, font=dict(color=TEXT_COLOR, family=FONT_FAMILY),
                margin=dict(l=0, r=0, t=0, b=30), height=270,
                legend=dict(bgcolor=CHART_BG, bordercolor=GRID_COLOR, font=dict(size=10),
                    orientation="h", yanchor="bottom", y=-0.18, xanchor="center", x=0.5))
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False},
                             on_select="rerun", key=f"{kp}_ges_pie")
        else:
            st.markdown('<div style="padding:40px 0;text-align:center;color:#334155;font-size:12px">Sin datos para los filtros activos</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # ── PANEL: Veces derivado · distribución ─────────────────────────────────
    with col6:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Veces derivado · distribución</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Número de veces que el cliente ha sido derivado</div>', unsafe_allow_html=True)
        if not df_xf.empty and COL_DERIV in df_xf.columns:
            dc = df_xf[COL_DERIV].dropna().astype(int).value_counts().sort_index().reset_index(); dc.columns = ["Veces", "Cantidad"]
            dc["Pct"] = (dc["Cantidad"] / dc["Cantidad"].sum() * 100).round(1)
            def dc_color(v): return "#0F9B8E" if v <= 1 else ("#BA7517" if v <= 3 else "#C83050")
            fig = go.Figure(go.Bar(x=dc["Veces"].astype(str), y=dc["Cantidad"],
                marker_color=[dc_color(v) for v in dc["Veces"]],
                text=dc.apply(lambda r: f"{r['Cantidad']} ({r['Pct']}%)", axis=1),
                textposition="outside", textfont=dict(size=10, color=TEXT_COLOR)))
            chart_layout(fig, height=270)
            fig.update_xaxes(title_text="Número de derivaciones")
            fig.update_yaxes(title_text="Órdenes")
            fig.update_layout(showlegend=False)
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
            st.caption("🟢 1 derivación   🟡 2–3   🔴 4+")
        else:
            st.markdown('<div style="padding:40px 0;text-align:center;color:#334155;font-size:12px">Sin datos para los filtros activos</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    render_agente_dist(df_xf, "Soporte HAINTECH", accent, key_prefix)

    # ── Tabla detalle ─────────────────────────────────────────────────────────
    st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">Detalle de registros</div>', unsafe_allow_html=True)
    st.markdown('<div class="panel-sub">Todos los casos según filtros aplicados</div>', unsafe_allow_html=True)
    cols_show = [c for c in ["Fecha", "ID Orden", "Rut Cliente", "Soporte HAINTECH", "Estado Solicitud Inicial",
        COL_GESTION, COL_DERIV, COL_COMP, "Estado Solicitud Final",
        "Observacion Inicial", "Observacion"] if c in df_xf.columns]
    df_show = df_xf[cols_show].copy()
    df_show["Fecha"] = df_show["Fecha"].dt.strftime("%d/%m/%Y")
    if COL_DERIV in df_show.columns:
        df_show[COL_DERIV] = df_show[COL_DERIV].apply(lambda x: str(int(x)) if pd.notna(x) else "—")
    for _obs_col in ("Observacion Inicial", "Observacion"):
        if _obs_col in df_show.columns:
            df_show[_obs_col] = df_show[_obs_col].fillna("").astype(str).str[:120]
    df_show = df_show.fillna("—")
    df_show.columns = [c.replace(COL_COMP, "Completada").replace(COL_GESTION, "Gestión").replace(COL_DERIV, "# Deriv.") for c in df_show.columns]
    st.dataframe(df_show, width="stretch", height=300, hide_index=True)
    _dl_c1, _dl_c2 = st.columns(2)
    with _dl_c1:
        st.download_button("⬇ Exportar CSV filtrado",
            df_xf[cols_show].assign(Fecha=df_xf["Fecha"].dt.strftime("%d/%m/%Y")).to_csv(index=False).encode("utf-8"),
            f"seguimiento_{key_prefix}_filtrado.csv", "text/csv", key=f"dl_{key_prefix}_det")
    with _dl_c2:
        st.download_button(
            "⬇ Exportar Excel (Totalizado + por Gestión)",
            build_excel_seguimiento(df_xf, nombre),
            f"seguimiento_{key_prefix}_{datetime.now().strftime('%Y%m%d')}.xlsx",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key=f"dl_{key_prefix}_xlsx",
        )
    st.markdown('</div>', unsafe_allow_html=True)

    # ── Panel lista: match Estado Inicial → Estado Final ─────────────────────
    if not df_xf.empty and "Estado Solicitud Inicial" in df_xf.columns and "Estado Solicitud Final" in df_xf.columns:
        flow = (
            df_xf[["Estado Solicitud Inicial", "Estado Solicitud Final"]]
            .replace("nan", pd.NA).dropna()
            .groupby(["Estado Solicitud Inicial", "Estado Solicitud Final"])
            .size().reset_index(name="Cantidad")
            .sort_values("Cantidad", ascending=False)
        )
        if not flow.empty:
            st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
            st.markdown('<div class="panel-title">Estado de Solicitudes · inicial → final</div>', unsafe_allow_html=True)
            st.markdown('<div class="panel-sub">Combinaciones de estado de entrada y resultado final</div>', unsafe_allow_html=True)
            total_flow = flow["Cantidad"].sum()
            rows_html = ""
            for _, row in flow.iterrows():
                c_ini = SEG_ESTADO_INI_COLORS.get(row["Estado Solicitud Inicial"], "#4A90D9")
                c_fin = SEG_ESTADO_FIN_COLORS.get(row["Estado Solicitud Final"], "#64748b")
                pct   = round(row["Cantidad"] / total_flow * 100, 1)
                bar_w = min(int(pct * 2), 100)
                rows_html += f"""<div class="rank-row" style="gap:8px">
                    <span style="font-size:11px;color:{c_ini};flex:1.1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">{row['Estado Solicitud Inicial']}</span>
                    <span style="color:#353545;font-size:13px;flex-shrink:0">→</span>
                    <span style="font-size:11px;color:{c_fin};flex:1.1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">{row['Estado Solicitud Final']}</span>
                    <div class="rank-bar-wrap" style="width:60px;flex-shrink:0"><div class="rank-bar-fill" style="width:{bar_w}%;background:{c_ini}"></div></div>
                    <span class="rank-metric" style="color:{c_ini};flex-shrink:0">{int(row['Cantidad'])}</span>
                    <span class="rank-metric-sm" style="flex-shrink:0">{pct}%</span>
                </div>"""
            st.markdown(f'<div style="max-height:320px;overflow-y:auto">{rows_html}</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f'<div class="dash-footer" style="border-color:{accent}"><span>Fuente: Google Sheets · Seguimiento {nombre} · Actualización automática cada 5 min</span><span>HAINTECH · {datetime.now().strftime("%d/%m/%Y %H:%M")}</span></div>', unsafe_allow_html=True)




# ══════════════════════════════════════════════════════════════════════════════
# MÓDULO 4 · SEGUIMIENTO ORIENTE
# ══════════════════════════════════════════════════════════════════════════════
SEG_ORI_ACCENT = "#7F77DD"

@st.cache_data(ttl=60, show_spinner="Cargando datos Seguimiento Oriente…")
def load_seg_oriente():
    # ── 1. Cargar data principal ───────────────────────────────────────────────
    url = f"https://docs.google.com/spreadsheets/d/{HAINTECH_SHEET}/export?format=csv&gid=758087206"
    df = pd.read_csv(url, encoding="utf-8", on_bad_lines="skip")
    df.columns = df.columns.str.strip()
    if "SF" in df.columns:
        df.rename(columns={"SF": "Fecha"}, inplace=True)
    elif "Fecha inicial" in df.columns:
        df.rename(columns={"Fecha inicial": "Fecha"}, inplace=True)
    # ── 2. Solo desde fila 497 del sheet en adelante (índice 495 en pandas) ──
    _cnt_raw = len(df)
    df = df.iloc[489:].reset_index(drop=True)
    print(f"[DEBUG ORI] raw={_cnt_raw} tras corte fila 491: {len(df)}")

    df["Fecha"] = pd.to_datetime(df["Fecha"], dayfirst=True, errors="coerce")
    df = df.dropna(subset=["Fecha"])
    if "ID Orden" in df.columns:
        df = df.dropna(subset=["ID Orden"])
    print(f"[DEBUG ORI] tras dropna fecha+ID Orden={len(df)}")
    df["Semana"] = df["Fecha"].dt.isocalendar().week.astype(int)
    if "Comuna" not in df.columns and len(df.columns) >= 3:
        df.rename(columns={df.columns[2]: "Comuna"}, inplace=True)
    if "Comuna" in df.columns:
        df["Comuna"] = df["Comuna"].astype(str).str.strip()
    for col in [COL_COMP, COL_GESTION, "Estado Solicitud Inicial", "Estado Solicitud Final", "Soporte HAINTECH"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
    if COL_DERIV in df.columns:
        df[COL_DERIV] = pd.to_numeric(df[COL_DERIV], errors="coerce")

    return df


# ══════════════════════════════════════════════════════════════════════════════
# MÓDULO 5 · CERTIFICACION EQ CERO
# ══════════════════════════════════════════════════════════════════════════════
CERT_ACCENT = "#E8891D"

CERT_ESTADO_COLORS = {
    "Completada correctamente":     "#0F9B8E",
    "Completada sin Asistencia":    "#378ADD",
    "Direccion no encontrada":      "#C83050",
    "Sin Moradores":                "#BA7517",
    "Cliente desiste":              "#C83050",
    "Sin acceso a vivienda":        "#7F77DD",
    "Pendiente":                    "#888780",
}

@st.cache_data(ttl=300, show_spinner="Cargando datos Certificacion EQ Cero…")
def load_cert_eq_cero():
    url = f"https://docs.google.com/spreadsheets/d/{HAINTECH_SHEET}/export?format=csv&gid=435226814"
    df = pd.read_csv(url, encoding="utf-8", on_bad_lines="skip")
    df.columns = df.columns.str.strip()
    df["Fecha"] = pd.to_datetime(df["Fecha"], dayfirst=True, errors="coerce")
    df = df.dropna(subset=["Fecha"])
    df["Semana"] = df["Fecha"].dt.isocalendar().week.astype(int)
    for col in ["Estado Solicitud Final", "Soporte HAINTECH", "Nombre Tecnico", "Comuna"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
    return df


def render_cert_eq_cero(df):
    kp = "cert"

    # ── Cross-filter setup ────────────────────────────────────────────────────
    seg_init_xf(kp)
    _col_map = {
        "est": "Estado Solicitud Final",
        "sop": "Soporte HAINTECH",
        "tec": "Nombre Tecnico",
        "com": "Comuna",
    }
    _dim_labels = {"est": "Estado final", "sop": "Soporte", "tec": "Técnico", "com": "Comuna"}

    for _dim, _sfx, _vk in [
        ("est", "est_bar", "y"), ("est", "est_pie", "label"),
        ("sop", "sop_bar", "y"), ("tec", "tec_bar", "y"),
    ]:
        _seg_proc_event(st.session_state.get(f"{kp}_{_sfx}"), kp, _dim, _vk, key_suffix=_sfx)

    df_xf = seg_apply_xf(df, kp, _col_map)

    # ── KPIs ──────────────────────────────────────────────────────────────────
    total      = len(df_xf)
    completadas = (df_xf["Estado Solicitud Final"] == "Completada correctamente").sum() if "Estado Solicitud Final" in df_xf.columns else 0
    sin_asist  = (df_xf["Estado Solicitud Final"] == "Completada sin Asistencia").sum() if "Estado Solicitud Final" in df_xf.columns else 0
    pct_comp   = round(completadas / total * 100, 1) if total else 0
    kpi_color  = rank_color(pct_comp)

    st.markdown(f"""
    <div class="dash-header" style="border-bottom:3px solid {CERT_ACCENT}">
      <div class="logo-box" style="background:{CERT_ACCENT}">HAINTECH</div>
      <div>
        <div class="header-title">PILOTO TÉCNICOS · CERTIFICACION EQ CERO</div>
        <div class="header-sub">PANEL DE CONTROL · {total} órdenes filtradas</div>
      </div>
    </div>""", unsafe_allow_html=True)

    st.markdown(f"""
    <div class="kpi-grid">
      <div class="kpi-card" style="border-color:{CERT_ACCENT}"><div class="kpi-value" style="color:{CERT_ACCENT}">{total}</div><div class="kpi-label">Total órdenes</div><div class="kpi-dot" style="background:{CERT_ACCENT}"></div></div>
      <div class="kpi-card" style="border-color:#0F9B8E"><div class="kpi-value" style="color:#0F9B8E">{completadas}</div><div class="kpi-label">Completadas correctamente</div><div class="kpi-dot" style="background:#0F9B8E"></div></div>
      <div class="kpi-card" style="border-color:#378ADD"><div class="kpi-value" style="color:#378ADD">{sin_asist}</div><div class="kpi-label">Completadas sin Asistencia</div><div class="kpi-dot" style="background:#378ADD"></div></div>
      <div class="kpi-card" style="border-color:{kpi_color}"><div class="kpi-value" style="color:{kpi_color}">{pct_comp}%</div><div class="kpi-label">% Completitud</div><div class="kpi-dot" style="background:{kpi_color}"></div></div>
    </div>""", unsafe_allow_html=True)

    # ── Active cross-filters bar ──────────────────────────────────────────────
    xf_state = seg_get_xf(kp)
    act_xf   = [(d, v) for d, v in xf_state.items() if v]
    if act_xf:
        pills = "".join(
            f'<span style="background:#111827;color:#93C5FD;font-size:10px;padding:2px 10px;'
            f'border-radius:10px;border:1px solid #1E3A5F;margin-right:4px">'
            f'<b style="color:#60A5FA">{_dim_labels.get(d,"?")}:</b> {" · ".join(str(x) for x in v)}'
            f'</span>'
            for d, v in act_xf
        )
        st.markdown(
            f'<div style="display:flex;align-items:center;flex-wrap:wrap;gap:5px;'
            f'margin-bottom:8px;padding:8px 14px;background:#070B14;'
            f'border:1px solid #1A2A3A;border-left:3px solid {CERT_ACCENT};border-radius:4px">'
            f'<span style="font-size:9px;color:#334155;text-transform:uppercase;'
            f'letter-spacing:.1em;margin-right:6px">FILTROS ACTIVOS</span>'
            f'{pills}'
            f'<span style="font-size:10px;color:#334155;margin-left:auto">'
            f'{total} de {len(df)} registros</span>'
            f'</div>',
            unsafe_allow_html=True,
        )
        _bc = st.columns([2, 8])
        with _bc[0]:
            if st.button("🗑 Limpiar filtros", key=f"clr_{kp}", use_container_width=True):
                seg_clear_xf(kp)
                st.rerun()

    p_style = f'style="border-color:{CERT_ACCENT}"'
    col1, col2, col3 = st.columns([1.1, 1.6, 1.3])

    with col1:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Registro semanal</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Órdenes por semana</div>', unsafe_allow_html=True)
        if not df_xf.empty and "Semana" in df_xf.columns:
            weekly = df_xf.groupby("Semana").size().reset_index(name="Total").sort_values("Semana")
            fig = go.Figure(go.Bar(x=weekly["Semana"].astype(str), y=weekly["Total"], marker_color=CERT_ACCENT,
                text=weekly["Total"], textposition="outside", textfont=dict(size=10, color=TEXT_COLOR)))
            chart_layout(fig, height=230); fig.update_xaxes(title_text="Semana ISO")
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
            tbl = weekly.copy(); tbl.columns = ["Sem.", "Total"]
            st.dataframe(tbl.set_index("Sem."), width="stretch", height=110)
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Estado solicitud final</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Distribución de resultados</div>', unsafe_allow_html=True)
        df_est = seg_apply_xf(df, kp, _col_map, exclude_dim="est")
        if not df_est.empty and "Estado Solicitud Final" in df_est.columns:
            sel_est = seg_get_xf(kp).get("est", [])
            tb, tp = st.tabs(["Barras", "Donut"])
            cnt = df_est["Estado Solicitud Final"].value_counts().reset_index(); cnt.columns = ["Estado", "Cantidad"]
            cnt["Pct"] = (cnt["Cantidad"] / cnt["Cantidad"].sum() * 100).round(1)
            cnt["Color"] = cnt["Estado"].map(CERT_ESTADO_COLORS).fillna("#64748b")
            if sel_est:
                cnt["Color"] = cnt.apply(lambda r: r["Color"] if r["Estado"] in sel_est else _hex_rgba(r["Color"], 0.22), axis=1)
            cnt = cnt.sort_values("Cantidad", ascending=True)
            with tb:
                fig = go.Figure(go.Bar(x=cnt["Cantidad"], y=cnt["Estado"], orientation="h", marker_color=cnt["Color"].tolist(),
                    text=cnt.apply(lambda r: f"{r['Cantidad']}  {r['Pct']}%", axis=1), textposition="outside", textfont=dict(size=10, color=TEXT_COLOR)))
                chart_layout(fig, height=310); fig.update_layout(showlegend=False, margin=dict(l=8, r=90, t=14, b=8))
                st.plotly_chart(fig, on_select="rerun", key="cert_est_bar", width="stretch", config={"displayModeBar": False})
            with tp:
                fig = go.Figure(go.Pie(labels=cnt["Estado"], values=cnt["Cantidad"], hole=0.55, marker_colors=cnt["Color"].tolist(), textfont=dict(size=10), textinfo="percent"))
                fig.add_annotation(text=f"<b>{df_est['Estado Solicitud Final'].count()}</b><br><span style='font-size:9px'>órdenes</span>", x=0.5, y=0.5, showarrow=False, font=dict(size=14, color="white", family="Barlow Condensed"))
                fig.update_layout(paper_bgcolor=CHART_BG, font=dict(color=TEXT_COLOR, family=FONT_FAMILY), margin=dict(l=0, r=0, t=0, b=0), height=310, legend=dict(bgcolor=CHART_BG, bordercolor=GRID_COLOR, font=dict(size=9), x=1.0, y=0.5))
                st.plotly_chart(fig, on_select="rerun", key="cert_est_pie", width="stretch", config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    with col3:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">% Completitud por día</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Tendencia diaria</div>', unsafe_allow_html=True)
        if not df_xf.empty and "Estado Solicitud Final" in df_xf.columns and "ID Orden" in df_xf.columns:
            daily = df_xf.groupby("Fecha").size().reset_index(name="Total")
            comp  = df_xf[df_xf["Estado Solicitud Final"] == "Completada correctamente"].groupby("Fecha").size().reset_index(name="Comp")
            daily = daily.merge(comp, on="Fecha", how="left").fillna({"Comp": 0}).sort_values("Fecha")
            daily["Pct_C"] = (daily["Comp"] / daily["Total"] * 100).round(1)
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=daily["Fecha"], y=daily["Pct_C"], name="% Completada", mode="lines+markers",
                line=dict(color="#0F9B8E", width=2), marker=dict(size=5), fill="tozeroy", fillcolor="rgba(15,155,142,0.08)"))
            fig.add_hline(y=50, line_dash="dash", line_color="#353545", line_width=1, annotation_text="50%", annotation_font=dict(color="#353545", size=9))
            chart_layout(fig, height=310); fig.update_yaxes(title_text="%", range=[0, 108])
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    col4, col5 = st.columns([1.1, 1.9])

    with col4:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Por soporte HAINTECH</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Volumen de órdenes por agente</div>', unsafe_allow_html=True)
        df_sop = seg_apply_xf(df, kp, _col_map, exclude_dim="sop")
        if not df_sop.empty and "Soporte HAINTECH" in df_sop.columns:
            sel_sop = seg_get_xf(kp).get("sop", [])
            ag = df_sop.groupby("Soporte HAINTECH").size().reset_index(name="Total").sort_values("Total", ascending=True)
            colors_sop = [CERT_ACCENT if (not sel_sop or r["Soporte HAINTECH"] in sel_sop) else _hex_rgba(CERT_ACCENT, 0.22) for _, r in ag.iterrows()]
            fig = go.Figure(go.Bar(x=ag["Total"], y=ag["Soporte HAINTECH"], orientation="h", marker_color=colors_sop,
                text=ag["Total"], textposition="outside", textfont=dict(size=10, color=TEXT_COLOR)))
            chart_layout(fig, height=230); fig.update_layout(showlegend=False, margin=dict(l=8, r=50, t=14, b=8)); fig.update_xaxes(title_text="Órdenes")
            st.plotly_chart(fig, on_select="rerun", key="cert_sop_bar", width="stretch", config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    with col5:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Top técnicos · completitud</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Top 15 por volumen — color según tasa de éxito</div>', unsafe_allow_html=True)
        df_tec = seg_apply_xf(df, kp, _col_map, exclude_dim="tec")
        if not df_tec.empty and "Nombre Tecnico" in df_tec.columns:
            sel_tec = seg_get_xf(kp).get("tec", [])
            tec = df_tec.groupby("Nombre Tecnico").size().reset_index(name="Total")
            if "Estado Solicitud Final" in df_tec.columns:
                comp_t = df_tec[df_tec["Estado Solicitud Final"] == "Completada correctamente"].groupby("Nombre Tecnico").size().reset_index(name="Comp")
                tec = tec.merge(comp_t, on="Nombre Tecnico", how="left").fillna({"Comp": 0})
                tec["Pct_Comp"] = (tec["Comp"] / tec["Total"] * 100).round(1)
            else:
                tec["Pct_Comp"] = 0.0
            tec = tec.nlargest(15, "Total").sort_values("Total", ascending=True)
            tec["BaseColor"] = tec["Pct_Comp"].apply(lambda p: "#0F9B8E" if p >= 60 else ("#BA7517" if p >= 40 else "#C83050"))
            tec["Color"] = tec.apply(lambda r: r["BaseColor"] if (not sel_tec or r["Nombre Tecnico"] in sel_tec) else _hex_rgba(r["BaseColor"], 0.22), axis=1)
            fig = go.Figure(go.Bar(x=tec["Total"], y=tec["Nombre Tecnico"], orientation="h", marker_color=tec["Color"].tolist(),
                text=tec.apply(lambda r: f"{int(r['Total'])}  ({r['Pct_Comp']}%)", axis=1), textposition="outside", textfont=dict(size=10, color=TEXT_COLOR)))
            chart_layout(fig, height=260); fig.update_layout(showlegend=False, margin=dict(l=8, r=110, t=14, b=8)); fig.update_xaxes(title_text="Órdenes")
            st.plotly_chart(fig, on_select="rerun", key="cert_tec_bar", width="stretch", config={"displayModeBar": False})
            st.caption("🟢 ≥60%   🟡 40–60%   🔴 <40%")
        st.markdown('</div>', unsafe_allow_html=True)

    render_agente_dist(df_xf, "Soporte HAINTECH", CERT_ACCENT, "cert")

    # ── Tabla detalle ─────────────────────────────────────────────────────────
    st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">Detalle de registros</div>', unsafe_allow_html=True)
    st.markdown('<div class="panel-sub">Todos los casos según filtros aplicados</div>', unsafe_allow_html=True)
    cols_show = [c for c in ["Fecha", "ID Orden", "Nombre Tecnico", "Soporte HAINTECH", "Comuna", "Potencia ONT", "RSSI - 1 IPTV", "RSSI - 2 IPTV", "RSSI - 3 IPTV", "RSSI - 4 IPTV", "RSSI - 5 IPTV", "RSSI - Extensor", "Estado Solicitud Final", "Ticket de BLIP HAINTECH", "Observacion"] if c in df_xf.columns]
    df_show = df_xf[cols_show].copy()
    df_show["Fecha"] = df_show["Fecha"].dt.strftime("%d/%m/%Y")
    if "Observacion" in df_show.columns:
        df_show["Observacion"] = df_show["Observacion"].fillna("").astype(str).str[:80]
    df_show = df_show.fillna("—")
    st.dataframe(df_show, width="stretch", height=280, hide_index=True)
    st.download_button("⬇ Exportar CSV filtrado", df_xf[cols_show].assign(Fecha=df_xf["Fecha"].dt.strftime("%d/%m/%Y")).to_csv(index=False).encode("utf-8"), "cert_eq_cero_filtrado.csv", "text/csv", key="dl_cert_det")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f'<div class="dash-footer" style="border-color:{CERT_ACCENT}"><span>Fuente: Google Sheets · BOD Certificacion EQ CERO · Actualización automática cada 5 min</span><span>HAINTECH · {datetime.now().strftime("%d/%m/%Y %H:%M")}</span></div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# MÓDULO 6 · CONTROL DIARIO DIR
# ══════════════════════════════════════════════════════════════════════════════
CTRL_DIR_SHEET  = "1SB_BJjAPvqFsROYLI2Rqg4hP3kbc730HmI0BM47byJc"
CTRL_DIR_ACCENT  = "#16A34A"
TAUDIT_ACCENT    = "#F97316"
TAUDIT_PROYECTOS = ["QA Migración", "Seguimiento Derivaciones", "Seguimiento Oriente", "Certificacion EQ Cero"]
TAUDIT_COLORS    = {
    "QA Migración":             "#1D6FE8",
    "Seguimiento Derivaciones": "#0F9B8E",
    "Seguimiento Oriente":      "#7F77DD",
    "Certificacion EQ Cero":    "#E8891D",
}

CTRL_DIR_ESTADO_COLORS = {
    "RESUELTO":                              "#0F9B8E",
    "DIR SIN PROBLEMAS":                     "#378ADD",
    "DIR BIEN ASIGNADO CTO EN OTRA UBICACION":"#378ADD",
    "DIRECCION INCORRECTA":                  "#C83050",
    "VERTICAL DISTINTA":                     "#C83050",
    "DIR EN HORIZONTAL DOMICIO EN VERTICAL": "#C83050",
    "PENDIENTE REVISION CLAUDIO MANZO":      "#BA7517",
    "ESCALADO":                              "#E8891D",
    "REVICION EN TERRENO":                   "#E8891D",
    "BASE ANTERIOR":                         "#7F77DD",
    "SIN COBERTURA ONNET":                   "#6A6A85",
    "DUCTOS TAPADOS":                        "#888780",
    "REPETIDO":                              "#888780",
    "FALTA INFORMACION":                     "#888780",
    "ZONA ROJA":                             "#888780",
    "SIN ACCESO A CTO":                      "#888780",
    "CTO MAL ASIGNADA":                      "#888780",
    "SIN RECURSO ASIGNADO EN TERRENO":       "#888780",
}

@st.cache_data(ttl=300, show_spinner="Cargando datos Control Diario DIR…")
def load_ctrl_dir():
    url = f"https://docs.google.com/spreadsheets/d/{CTRL_DIR_SHEET}/export?format=csv&gid=64548804"
    df = pd.read_csv(url, encoding="utf-8", on_bad_lines="skip")
    df.columns = df.columns.str.strip()
    # Reemplazar valores Excel N/A
    df.replace("#N/D", pd.NA, inplace=True)
    df["Fecha"] = pd.to_datetime(df["FECHA ESCALAMIENTO"], dayfirst=True, errors="coerce")
    df["Semana"] = df["Fecha"].dt.isocalendar().week.astype("Int64")
    for col in ["ESTADO DE REVISIÓN", "AREA RESPONSABLE", "ENCARGADO", "TIPO DE ACTIVIDAD", "COMUNA", "RESPONSABLE"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()
    return df


def render_ctrl_dir(df):
    kp = "ctrl"

    # ── Cross-filter setup ────────────────────────────────────────────────────
    seg_init_xf(kp)
    _col_map = {
        "est":  "ESTADO DE REVISIÓN",
        "area": "AREA RESPONSABLE",
        "enc":  "ENCARGADO",
        "tipo": "TIPO DE ACTIVIDAD",
        "resp": "RESPONSABLE",
    }
    _dim_labels = {"est": "Estado", "area": "Área", "enc": "Encargado", "tipo": "Tipo", "resp": "Responsable"}

    for _dim, _sfx, _vk in [
        ("est", "est_bar", "y"), ("est", "est_pie", "label"),
        ("area", "area_bar", "y"), ("enc", "enc_bar", "y"), ("tipo", "tipo_bar", "y"),
        ("resp", "resp_bar", "y"),
    ]:
        _seg_proc_event(st.session_state.get(f"{kp}_{_sfx}"), kp, _dim, _vk, key_suffix=_sfx)

    df_xf = seg_apply_xf(df, kp, _col_map)

    # ── KPIs ──────────────────────────────────────────────────────────────────
    total         = len(df_xf)
    resueltos     = (df_xf["ESTADO DE REVISIÓN"] == "RESUELTO").sum() if "ESTADO DE REVISIÓN" in df_xf.columns else 0
    pct_res       = round(resueltos / total * 100, 1) if total else 0
    kpi_color     = rank_color(pct_res)
    pend_claudio  = (df_xf["ESTADO DE REVISIÓN"] == "PENDIENTE REVISION CLAUDIO MANZO").sum() if "ESTADO DE REVISIÓN" in df_xf.columns else 0

    st.markdown(f"""
    <div class="dash-header" style="border-bottom:3px solid {CTRL_DIR_ACCENT}">
      <div class="logo-box" style="background:{CTRL_DIR_ACCENT}">HAINTECH</div>
      <div>
        <div class="header-title">CONTROL DIARIO DIR</div>
        <div class="header-sub">PANEL DE CONTROL · {total} registros filtrados</div>
      </div>
    </div>""", unsafe_allow_html=True)

    st.markdown(f"""
    <div class="kpi-grid">
      <div class="kpi-card" style="border-color:{CTRL_DIR_ACCENT}"><div class="kpi-value" style="color:{CTRL_DIR_ACCENT}">{total}</div><div class="kpi-label">Total reclamos</div><div class="kpi-dot" style="background:{CTRL_DIR_ACCENT}"></div></div>
      <div class="kpi-card" style="border-color:#0F9B8E"><div class="kpi-value" style="color:#0F9B8E">{resueltos}</div><div class="kpi-label">Resueltos</div><div class="kpi-dot" style="background:#0F9B8E"></div></div>
      <div class="kpi-card" style="border-color:#BA7517"><div class="kpi-value" style="color:#BA7517">{pend_claudio}</div><div class="kpi-label">Pend. Rev. Claudio Manzo</div><div class="kpi-dot" style="background:#BA7517"></div></div>
      <div class="kpi-card" style="border-color:{kpi_color}"><div class="kpi-value" style="color:{kpi_color}">{pct_res}%</div><div class="kpi-label">% Resueltos</div><div class="kpi-dot" style="background:{kpi_color}"></div></div>
    </div>""", unsafe_allow_html=True)

    # ── Active cross-filters bar ──────────────────────────────────────────────
    xf_state = seg_get_xf(kp)
    act_xf   = [(d, v) for d, v in xf_state.items() if v]
    if act_xf:
        pills = "".join(
            f'<span style="background:#111827;color:#93C5FD;font-size:10px;padding:2px 10px;'
            f'border-radius:10px;border:1px solid #1E3A5F;margin-right:4px">'
            f'<b style="color:#60A5FA">{_dim_labels.get(d,"?")}:</b> {" · ".join(str(x) for x in v)}'
            f'</span>'
            for d, v in act_xf
        )
        st.markdown(
            f'<div style="display:flex;align-items:center;flex-wrap:wrap;gap:5px;'
            f'margin-bottom:8px;padding:8px 14px;background:#070B14;'
            f'border:1px solid #1A2A3A;border-left:3px solid {CTRL_DIR_ACCENT};border-radius:4px">'
            f'<span style="font-size:9px;color:#334155;text-transform:uppercase;'
            f'letter-spacing:.1em;margin-right:6px">FILTROS ACTIVOS</span>'
            f'{pills}'
            f'<span style="font-size:10px;color:#334155;margin-left:auto">'
            f'{total} de {len(df)} registros</span>'
            f'</div>',
            unsafe_allow_html=True,
        )
        _bc = st.columns([2, 8])
        with _bc[0]:
            if st.button("🗑 Limpiar filtros", key=f"clr_{kp}", use_container_width=True):
                seg_clear_xf(kp)
                st.rerun()

    p_style = f'style="border-color:{CTRL_DIR_ACCENT}"'
    col1, col2, col3 = st.columns([1.1, 1.6, 1.3])

    with col1:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Registro semanal</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Reclamos ingresados por semana</div>', unsafe_allow_html=True)
        if not df_xf.empty and "Semana" in df_xf.columns:
            weekly = df_xf.groupby("Semana").size().reset_index(name="Total").sort_values("Semana")
            fig = go.Figure(go.Bar(x=weekly["Semana"].astype(str), y=weekly["Total"], marker_color=CTRL_DIR_ACCENT,
                text=weekly["Total"], textposition="outside", textfont=dict(size=10, color=TEXT_COLOR)))
            chart_layout(fig, height=230); fig.update_xaxes(title_text="Semana ISO")
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
            tbl = weekly.copy(); tbl.columns = ["Sem.", "Total"]
            st.dataframe(tbl.set_index("Sem."), width="stretch", height=110)
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Estado de revisión</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Distribución de estados</div>', unsafe_allow_html=True)
        df_est = seg_apply_xf(df, kp, _col_map, exclude_dim="est")
        if not df_est.empty and "ESTADO DE REVISIÓN" in df_est.columns:
            sel_est = seg_get_xf(kp).get("est", [])
            tb, tp = st.tabs(["Barras", "Donut"])
            cnt = df_est["ESTADO DE REVISIÓN"].value_counts().reset_index(); cnt.columns = ["Estado", "Cantidad"]
            cnt["Pct"] = (cnt["Cantidad"] / cnt["Cantidad"].sum() * 100).round(1)
            cnt["Color"] = cnt["Estado"].map(CTRL_DIR_ESTADO_COLORS).fillna("#64748b")
            if sel_est:
                cnt["Color"] = cnt.apply(lambda r: r["Color"] if r["Estado"] in sel_est else _hex_rgba(r["Color"], 0.22), axis=1)
            cnt = cnt.sort_values("Cantidad", ascending=True)
            with tb:
                fig = go.Figure(go.Bar(x=cnt["Cantidad"], y=cnt["Estado"], orientation="h", marker_color=cnt["Color"].tolist(),
                    text=cnt.apply(lambda r: f"{r['Cantidad']}  {r['Pct']}%", axis=1), textposition="outside", textfont=dict(size=10, color=TEXT_COLOR)))
                chart_layout(fig, height=310); fig.update_layout(showlegend=False, margin=dict(l=8, r=90, t=14, b=8))
                st.plotly_chart(fig, on_select="rerun", key="ctrl_est_bar", width="stretch", config={"displayModeBar": False})
            with tp:
                fig = go.Figure(go.Pie(labels=cnt["Estado"], values=cnt["Cantidad"], hole=0.55, marker_colors=cnt["Color"].tolist(), textfont=dict(size=10), textinfo="percent"))
                fig.add_annotation(text=f"<b>{df_est['ESTADO DE REVISIÓN'].count()}</b><br><span style='font-size:9px'>reclamos</span>", x=0.5, y=0.5, showarrow=False, font=dict(size=14, color="white", family="Barlow Condensed"))
                fig.update_layout(paper_bgcolor=CHART_BG, font=dict(color=TEXT_COLOR, family=FONT_FAMILY), margin=dict(l=0, r=0, t=0, b=0), height=310, legend=dict(bgcolor=CHART_BG, bordercolor=GRID_COLOR, font=dict(size=9), x=1.0, y=0.5))
                st.plotly_chart(fig, on_select="rerun", key="ctrl_est_pie", width="stretch", config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    with col3:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">% Resueltos por día</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Tendencia diaria</div>', unsafe_allow_html=True)
        if not df_xf.empty and "ESTADO DE REVISIÓN" in df_xf.columns:
            daily = df_xf.groupby("Fecha").size().reset_index(name="Total")
            comp  = df_xf[df_xf["ESTADO DE REVISIÓN"] == "RESUELTO"].groupby("Fecha").size().reset_index(name="Res")
            daily = daily.merge(comp, on="Fecha", how="left").fillna({"Res": 0}).sort_values("Fecha")
            daily["Pct"] = (daily["Res"] / daily["Total"] * 100).round(1)
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=daily["Fecha"], y=daily["Pct"], name="% Resueltos", mode="lines+markers",
                line=dict(color=CTRL_DIR_ACCENT, width=2), marker=dict(size=5), fill="tozeroy", fillcolor="rgba(22,163,74,0.08)"))
            fig.add_hline(y=50, line_dash="dash", line_color="#353545", line_width=1, annotation_text="50%", annotation_font=dict(color="#353545", size=9))
            chart_layout(fig, height=310); fig.update_yaxes(title_text="%", range=[0, 108])
            st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    col_area, col_resp = st.columns([1, 1])

    with col_area:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Por área responsable</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Volumen de reclamos por área</div>', unsafe_allow_html=True)
        df_area = seg_apply_xf(df, kp, _col_map, exclude_dim="area")
        if not df_area.empty and "AREA RESPONSABLE" in df_area.columns:
            sel_area = seg_get_xf(kp).get("area", [])
            ag = df_area.groupby("AREA RESPONSABLE").size().reset_index(name="Total").sort_values("Total", ascending=True)
            colors_area = [CTRL_DIR_ACCENT if (not sel_area or r["AREA RESPONSABLE"] in sel_area) else _hex_rgba(CTRL_DIR_ACCENT, 0.22) for _, r in ag.iterrows()]
            fig = go.Figure(go.Bar(x=ag["Total"], y=ag["AREA RESPONSABLE"], orientation="h", marker_color=colors_area,
                text=ag["Total"], textposition="outside", textfont=dict(size=10, color=TEXT_COLOR)))
            chart_layout(fig, height=230); fig.update_layout(showlegend=False, margin=dict(l=8, r=50, t=14, b=8)); fig.update_xaxes(title_text="Reclamos")
            st.plotly_chart(fig, on_select="rerun", key="ctrl_area_bar", width="stretch", config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    with col_resp:
        st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">Por responsable</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel-sub">Volumen de reclamos por responsable</div>', unsafe_allow_html=True)
        df_resp = seg_apply_xf(df, kp, _col_map, exclude_dim="resp")
        if not df_resp.empty and "RESPONSABLE" in df_resp.columns:
            sel_resp = seg_get_xf(kp).get("resp", [])
            rg = df_resp.groupby("RESPONSABLE").size().reset_index(name="Total").sort_values("Total", ascending=True)
            colors_resp = [CTRL_DIR_ACCENT if (not sel_resp or r["RESPONSABLE"] in sel_resp) else _hex_rgba(CTRL_DIR_ACCENT, 0.22) for _, r in rg.iterrows()]
            fig = go.Figure(go.Bar(x=rg["Total"], y=rg["RESPONSABLE"], orientation="h", marker_color=colors_resp,
                text=rg["Total"], textposition="outside", textfont=dict(size=10, color=TEXT_COLOR)))
            chart_layout(fig, height=230); fig.update_layout(showlegend=False, margin=dict(l=8, r=50, t=14, b=8)); fig.update_xaxes(title_text="Reclamos")
            st.plotly_chart(fig, on_select="rerun", key="ctrl_resp_bar", width="stretch", config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    # ── Tabla detalle ─────────────────────────────────────────────────────────
    st.markdown(f'<div class="panel" {p_style}>', unsafe_allow_html=True)
    st.markdown('<div class="panel-title">Detalle de registros</div>', unsafe_allow_html=True)
    st.markdown('<div class="panel-sub">Todos los casos según filtros aplicados</div>', unsafe_allow_html=True)
    cols_show = [c for c in ["Fecha", "ID RECLAMO", "TICKET ONNET", "COMUNA", "TIPO DE ACTIVIDAD", "DIR", "ESTADO DE REVISIÓN", "RESPONSABLE", "AREA RESPONSABLE", "ENCARGADO", "OBSERVACIÓN ACTUALIZACIÓN"] if c in df_xf.columns]
    df_show = df_xf[cols_show].copy()
    df_show["Fecha"] = df_show["Fecha"].dt.strftime("%d/%m/%Y").fillna("—")
    if "OBSERVACIÓN ACTUALIZACIÓN" in df_show.columns:
        df_show["OBSERVACIÓN ACTUALIZACIÓN"] = df_show["OBSERVACIÓN ACTUALIZACIÓN"].fillna("").astype(str).str[:80]
    df_show = df_show.fillna("—")
    st.dataframe(df_show, width="stretch", height=280, hide_index=True)
    _exp = df_xf[cols_show].copy()
    _exp["Fecha"] = _exp["Fecha"].dt.strftime("%d/%m/%Y").fillna("—")
    st.download_button("⬇ Exportar CSV filtrado", _exp.to_csv(index=False).encode("utf-8"), "control_diario_dir_filtrado.csv", "text/csv", key="dl_ctrl_det")
    st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f'<div class="dash-footer" style="border-color:{CTRL_DIR_ACCENT}"><span>Fuente: Google Sheets · Control Diario DIR · Actualización automática cada 5 min</span><span>HAINTECH · {datetime.now().strftime("%d/%m/%Y %H:%M")}</span></div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# TÉCNICOS AUDITADOS · BUILDER + RENDER
# ══════════════════════════════════════════════════════════════════════════════

def build_tec_auditados(proyectos_sel):
    """Carga y combina registros de técnicos auditados desde los módulos seleccionados."""
    frames = []

    if "QA Migración" in proyectos_sel:
        raw = load_qa()
        tec = next((c for c in ["Tecnico Auditado", "tecnico", "Técnico"] if c in raw.columns), None)
        if tec:
            cols = ["Fecha", tec] + (["Soporte HAINTECH"] if "Soporte HAINTECH" in raw.columns else [])
            sub = raw[cols].copy()
            sub.rename(columns={tec: "Tecnico", "Soporte HAINTECH": "Soporte"}, inplace=True)
            sub["Proyecto"] = "QA Migración"
            frames.append(sub)

    if "Seguimiento Derivaciones" in proyectos_sel:
        raw = load_seg()
        tec = next((c for c in ["Tecnico Auditado", "Técnico Auditado", "tecnico"] if c in raw.columns), None)
        if tec:
            cols = ["Fecha", tec] + (["Soporte HAINTECH"] if "Soporte HAINTECH" in raw.columns else [])
            sub = raw[cols].copy()
            sub.rename(columns={tec: "Tecnico", "Soporte HAINTECH": "Soporte"}, inplace=True)
            sub["Proyecto"] = "Seguimiento Derivaciones"
            frames.append(sub)

    if "Seguimiento Oriente" in proyectos_sel:
        raw = load_seg_oriente()
        tec = next((c for c in ["Tecnico Auditado", "Técnico Auditado", "tecnico"] if c in raw.columns), None)
        if tec:
            cols = ["Fecha", tec] + (["Soporte HAINTECH"] if "Soporte HAINTECH" in raw.columns else [])
            sub = raw[cols].copy()
            sub.rename(columns={tec: "Tecnico", "Soporte HAINTECH": "Soporte"}, inplace=True)
            sub["Proyecto"] = "Seguimiento Oriente"
            frames.append(sub)

    if "Certificacion EQ Cero" in proyectos_sel:
        raw = load_cert_eq_cero()
        tec = next((c for c in ["Nombre Tecnico", "Tecnico Auditado", "tecnico"] if c in raw.columns), None)
        if tec:
            cols = ["Fecha", tec] + (["Soporte HAINTECH"] if "Soporte HAINTECH" in raw.columns else [])
            sub = raw[cols].copy()
            sub.rename(columns={tec: "Tecnico", "Soporte HAINTECH": "Soporte"}, inplace=True)
            sub["Proyecto"] = "Certificacion EQ Cero"
            frames.append(sub)

    if not frames:
        return pd.DataFrame(columns=["Fecha", "Tecnico", "Proyecto", "Semana"])

    combined = pd.concat(frames, ignore_index=True)
    combined["Tecnico"] = combined["Tecnico"].astype(str).str.strip().str.upper()
    combined = combined[~combined["Tecnico"].isin(["NAN", "", "NONE", "NAT", "NAN NAN"])]
    combined = combined.dropna(subset=["Fecha"])
    combined["Semana"] = combined["Fecha"].dt.isocalendar().week.astype(int)
    return combined


def render_tec_auditados(df):
    accent = TAUDIT_ACCENT

    st.markdown(f"""
    <div class="dash-header">
        <div class="logo-box" style="background:#1A1A2E;border-left:4px solid {accent}">HA</div>
        <div>
            <div class="header-title" style="color:{accent}">Técnicos Auditados</div>
            <div class="header-sub">Consolidado por proyecto · Cantidad y frecuencia de auditorías</div>
        </div>
    </div>""", unsafe_allow_html=True)

    if df.empty:
        st.warning("No hay datos para los proyectos y filtros seleccionados.")
        return

    total_audit = len(df)
    total_tec   = df["Tecnico"].nunique()
    prom        = round(total_audit / total_tec, 1) if total_tec else 0
    vc          = df["Tecnico"].value_counts()
    top_tec     = vc.idxmax() if total_tec else "—"
    top_count   = int(vc.max()) if total_tec else 0
    top_label   = top_tec[:20] if isinstance(top_tec, str) else str(top_tec)

    kpis = [
        (str(total_tec),   "Técnicos únicos",              accent),
        (str(total_audit), "Total auditorías",              accent),
        (f"{prom}",        "Prom. auditorías / técnico",    accent),
        (str(top_count),   f"Más auditado · {top_label}",   accent),
    ]
    cols_k = st.columns(len(kpis))
    for col, (val, label, color) in zip(cols_k, kpis):
        col.markdown(f"""
        <div class="kpi-card" style="border-top-color:{color};border-left-color:{color}">
            <div class="kpi-value" style="color:{color}">{val}</div>
            <div class="kpi-label">{label}</div>
            <div class="kpi-dot" style="background:{color}"></div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    # ── Ranking + Donut ──────────────────────────────────────────────────────
    ranking   = df.groupby("Tecnico").size().reset_index(name="Auditorías").sort_values("Auditorías", ascending=False)
    top_n     = min(25, len(ranking))
    top_tecs  = ranking.head(top_n)["Tecnico"].tolist()
    by_proy   = df.groupby(["Tecnico", "Proyecto"]).size().reset_index(name="Auditorías")
    bp_top    = by_proy[by_proy["Tecnico"].isin(top_tecs)]
    proyectos_en_df = df["Proyecto"].unique().tolist()

    col_rank, col_right = st.columns([3, 2])

    with col_rank:
        st.markdown(f'<div class="panel" style="border-top-color:{accent};border-left-color:{accent}"><div class="panel-title">Ranking de Técnicos · Top {top_n}</div><div class="panel-sub">Auditorías acumuladas por proyecto · barras apiladas</div>', unsafe_allow_html=True)
        fig_rank = go.Figure()
        for proy in proyectos_en_df:
            sub = bp_top[bp_top["Proyecto"] == proy].set_index("Tecnico").reindex(top_tecs).fillna(0)
            vals = sub["Auditorías"].values
            texts = [str(int(v)) if v > 0 else "" for v in vals]
            fig_rank.add_trace(go.Bar(
                name=proy, y=top_tecs, x=vals, orientation="h",
                marker_color=TAUDIT_COLORS.get(proy, accent),
                text=texts, textposition="inside", insidetextanchor="middle",
                textfont=dict(size=9),
            ))
        fig_rank.update_layout(
            barmode="stack",
            height=max(320, top_n * 26),
            paper_bgcolor=CHART_BG, plot_bgcolor=CHART_BG,
            font=dict(family=FONT_FAMILY, color=TEXT_COLOR),
            margin=dict(l=0, r=10, t=10, b=0),
            legend=dict(orientation="h", y=-0.04, font=dict(size=10)),
            xaxis=dict(gridcolor=GRID_COLOR, tickfont=dict(size=10)),
            yaxis=dict(gridcolor="rgba(0,0,0,0)", tickfont=dict(size=10), autorange="reversed"),
        )
        st.plotly_chart(fig_rank, use_container_width=True, config={"displayModeBar": False})

    with col_right:
        # Donut por proyecto
        proy_total = df.groupby("Proyecto").size().reset_index(name="Auditorías")
        st.markdown(f'<div class="panel" style="border-top-color:{accent};border-left-color:{accent}"><div class="panel-title">Distribución por Proyecto</div><div class="panel-sub">Proporción de auditorías por fuente</div>', unsafe_allow_html=True)
        fig_pie = go.Figure(go.Pie(
            labels=proy_total["Proyecto"],
            values=proy_total["Auditorías"],
            hole=0.52,
            marker_colors=[TAUDIT_COLORS.get(p, accent) for p in proy_total["Proyecto"]],
            textinfo="percent",
            textfont=dict(size=10),
            hovertemplate="%{label}<br>%{value} auditorías<br>%{percent}<extra></extra>",
        ))
        fig_pie.update_layout(
            height=240,
            paper_bgcolor=CHART_BG, plot_bgcolor=CHART_BG,
            font=dict(family=FONT_FAMILY, color=TEXT_COLOR),
            margin=dict(l=0, r=0, t=10, b=0),
            showlegend=False,
        )
        st.plotly_chart(fig_pie, use_container_width=True, config={"displayModeBar": False})

        # Resumen por proyecto
        for _, row in proy_total.sort_values("Auditorías", ascending=False).iterrows():
            tecs_proy = df[df["Proyecto"] == row["Proyecto"]]["Tecnico"].nunique()
            color = TAUDIT_COLORS.get(row["Proyecto"], accent)
            pct   = round(row["Auditorías"] / total_audit * 100, 1) if total_audit else 0
            st.markdown(f"""
            <div style="display:flex;align-items:center;gap:10px;padding:6px 10px;background:#0A0A16;border:1px solid #1C1C2C;border-left:3px solid {color};border-radius:3px;margin-bottom:4px">
                <div style="flex:1;font-size:10px;color:#D0D0E0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{row['Proyecto']}</div>
                <div style="font-family:'Barlow Condensed',sans-serif;font-size:14px;font-weight:700;color:{color}">{int(row['Auditorías'])}</div>
                <div style="font-size:10px;color:#6A6A85">{tecs_proy} téc. · {pct}%</div>
            </div>""", unsafe_allow_html=True)

    # ── Tendencia semanal ────────────────────────────────────────────────────
    weekly = df.groupby(["Semana", "Proyecto"]).size().reset_index(name="Auditorías")
    if not weekly.empty and weekly["Semana"].nunique() > 1:
        st.markdown(f'<div class="panel" style="border-top-color:{accent};border-left-color:{accent}"><div class="panel-title">Tendencia Semanal</div><div class="panel-sub">Auditorías por semana y proyecto</div>', unsafe_allow_html=True)
        fig_trend = go.Figure()
        for proy in proyectos_en_df:
            sub = weekly[weekly["Proyecto"] == proy].sort_values("Semana")
            if sub.empty:
                continue
            fig_trend.add_trace(go.Scatter(
                x=sub["Semana"], y=sub["Auditorías"],
                name=proy, mode="lines+markers",
                line=dict(color=TAUDIT_COLORS.get(proy, accent), width=2),
                marker=dict(size=5),
            ))
        fig_trend.update_layout(
            height=200,
            paper_bgcolor=CHART_BG, plot_bgcolor=CHART_BG,
            font=dict(family=FONT_FAMILY, color=TEXT_COLOR),
            margin=dict(l=0, r=10, t=10, b=10),
            xaxis=dict(gridcolor=GRID_COLOR, title="Semana ISO", tickfont=dict(size=10)),
            yaxis=dict(gridcolor=GRID_COLOR, tickfont=dict(size=10)),
            legend=dict(orientation="h", y=-0.3, font=dict(size=10)),
        )
        st.plotly_chart(fig_trend, use_container_width=True, config={"displayModeBar": False})

    # ── Tabla pivot ──────────────────────────────────────────────────────────
    pivot_raw = df.groupby(["Tecnico", "Proyecto"]).size().reset_index(name="n")
    pivot = pivot_raw.pivot_table(index="Tecnico", columns="Proyecto", values="n", fill_value=0)
    pivot.columns.name = None
    pivot["TOTAL"] = pivot.sum(axis=1)
    pivot = pivot.sort_values("TOTAL", ascending=False).reset_index()

    st.markdown(f'<div class="panel" style="border-top-color:{accent};border-left-color:{accent}"><div class="panel-title">Detalle por Técnico</div><div class="panel-sub">Auditorías acumuladas por técnico y proyecto</div>', unsafe_allow_html=True)
    st.dataframe(pivot, use_container_width=True, height=min(420, 38 + len(pivot) * 35), hide_index=True)

    st.markdown(f'<div class="dash-footer" style="border-color:{accent}"><span>Fuente: Google Sheets · Múltiples módulos · Actualización automática</span><span>HAINTECH · {datetime.now().strftime("%d/%m/%Y %H:%M")}</span></div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR · SELECTOR DE MÓDULO + FILTROS
# ══════════════════════════════════════════════════════════════════════════════
MODULOS = ["📊 Gestión NPS · Claro", "📡 QA Migración", "📋 Seguimiento Derivaciones", "🗺️ Seguimiento Oriente", "✅ Certificacion EQ Cero", "📁 Control Diario DIR", "👷 Técnicos Auditados"]

with st.sidebar:
    st.markdown('<div class="sidebar-section" style="color:#1D6FE8">Módulo</div>', unsafe_allow_html=True)
    modulo = st.selectbox("Selecciona módulo", MODULOS, label_visibility="collapsed")

    st.markdown('<div class="sidebar-section" style="color:#1D6FE8;margin-top:10px">Filtros</div>', unsafe_allow_html=True)

    # ── NPS filters ──
    if modulo == MODULOS[0]:
        df_raw = load_nps()
        meses = ["Todos"] + sorted(df_raw["Mes_Actual"].dropna().unique().tolist()) if "Mes_Actual" in df_raw.columns else ["Todos"]
        mes = st.selectbox("Mes", meses, index=meses.index("May") if "May" in meses else 0)
        soportes = ["Todos"] + sorted(df_raw["Soporte"].dropna().unique().tolist()) if "Soporte" in df_raw.columns else ["Todos"]
        soporte = st.selectbox("Soporte / Agente", soportes)
        semanas_disp = sorted(df_raw["Semana_Actual"].dropna().unique().tolist()) if "Semana_Actual" in df_raw.columns else []
        semanas_sel = st.multiselect("Semanas", semanas_disp, default=[s for s in semanas_disp if s >= 18])
        asig_opts = ["Todas"] + (df_raw["Asignación"].dropna().unique().tolist() if "Asignación" in df_raw.columns else [])
        asignacion = st.selectbox("Asignación", asig_opts)
        tipo_red = st.multiselect("Tipo de red", df_raw["Tipo_Red"].dropna().unique().tolist() if "Tipo_Red" in df_raw.columns else [], default=df_raw["Tipo_Red"].dropna().unique().tolist() if "Tipo_Red" in df_raw.columns else [])
        zonas = st.multiselect("Zona", df_raw["Zona"].dropna().unique().tolist() if "Zona" in df_raw.columns else [], default=df_raw["Zona"].dropna().unique().tolist() if "Zona" in df_raw.columns else [])
        df = df_raw.copy()
        if mes != "Todos" and "Mes_Actual" in df.columns: df = df[df["Mes_Actual"] == mes]
        if soporte != "Todos" and "Soporte" in df.columns: df = df[df["Soporte"] == soporte]
        if semanas_sel and "Semana_Actual" in df.columns: df = df[df["Semana_Actual"].isin(semanas_sel)]
        if asignacion != "Todas" and "Asignación" in df.columns: df = df[df["Asignación"] == asignacion]
        if tipo_red and "Tipo_Red" in df.columns: df = df[df["Tipo_Red"].isin(tipo_red)]
        if zonas and "Zona" in df.columns: df = df[df["Zona"].isin(zonas)]

    # ── QA filters ──
    elif modulo == MODULOS[1]:
        df_raw = load_qa()
        min_d, max_d = df_raw["Fecha"].min().date(), df_raw["Fecha"].max().date()
        date_range = st.date_input("Período", value=(min_d, max_d), min_value=min_d, max_value=max_d)
        MESES_ES = {1:"Enero",2:"Febrero",3:"Marzo",4:"Abril",5:"Mayo",6:"Junio",7:"Julio",8:"Agosto",9:"Septiembre",10:"Octubre",11:"Noviembre",12:"Diciembre"}
        meses_num = sorted(df_raw["Fecha"].dt.month.dropna().unique().tolist())
        meses_disp = [MESES_ES[m] for m in meses_num]
        meses_sel = st.multiselect("Mes", meses_disp, default=meses_disp)
        meses_num_sel = [k for k,v in MESES_ES.items() if v in meses_sel]
        semanas_disp = sorted(df_raw["Semana"].dropna().unique().tolist())
        semanas_sel = st.multiselect("Semanas", semanas_disp, default=semanas_disp)
        soportes = ["Todos"] + sorted(df_raw["Soporte HAINTECH"].dropna().unique().tolist()) if "Soporte HAINTECH" in df_raw.columns else ["Todos"]
        soporte_sel = st.selectbox("Soporte HAINTECH", soportes)
        estados_disp = df_raw["Estado Solicitud Inicial"].dropna().unique().tolist() if "Estado Solicitud Inicial" in df_raw.columns else []
        estados_sel = st.multiselect("Estado Inicial", estados_disp, default=estados_disp)
        start = pd.Timestamp(date_range[0]) if len(date_range) >= 1 else df_raw["Fecha"].min()
        end   = pd.Timestamp(date_range[1]) if len(date_range) == 2 else df_raw["Fecha"].max()
        df = df_raw[(df_raw["Fecha"] >= start) & (df_raw["Fecha"] <= end)].copy()
        if meses_num_sel: df = df[df["Fecha"].dt.month.isin(meses_num_sel)]
        if semanas_sel: df = df[df["Semana"].isin(semanas_sel)]
        if soporte_sel != "Todos" and "Soporte HAINTECH" in df.columns: df = df[df["Soporte HAINTECH"] == soporte_sel]
        if estados_sel and "Estado Solicitud Inicial" in df.columns: df = df[df["Estado Solicitud Inicial"].isin(estados_sel) | df["Estado Solicitud Inicial"].isna()]

    # ── Seguimiento Derivaciones filters ──
    elif modulo == MODULOS[2]:
        df_raw = load_seg()
        min_d, max_d = df_raw["Fecha"].min().date(), df_raw["Fecha"].max().date()
        date_range = st.date_input("Período", value=(min_d, max_d), min_value=min_d, max_value=max_d)
        MESES_ES = {1:"Enero",2:"Febrero",3:"Marzo",4:"Abril",5:"Mayo",6:"Junio",7:"Julio",8:"Agosto",9:"Septiembre",10:"Octubre",11:"Noviembre",12:"Diciembre"}
        meses_num = sorted(df_raw["Fecha"].dt.month.dropna().unique().tolist())
        meses_disp = [MESES_ES[m] for m in meses_num]
        meses_sel = st.multiselect("Mes", meses_disp, default=meses_disp)
        meses_num_sel = [k for k,v in MESES_ES.items() if v in meses_sel]
        semanas_disp = sorted(df_raw["Semana"].dropna().unique().tolist())
        semanas_sel = st.multiselect("Semanas", semanas_disp, default=semanas_disp)
        soportes = ["Todos"] + sorted(df_raw["Soporte HAINTECH"].dropna().unique().tolist()) if "Soporte HAINTECH" in df_raw.columns else ["Todos"]
        soporte_sel = st.selectbox("Soporte HAINTECH", soportes)
        estados_disp = df_raw["Estado Solicitud Inicial"].dropna().unique().tolist() if "Estado Solicitud Inicial" in df_raw.columns else []
        estados_sel = st.multiselect("Estado Inicial", estados_disp, default=estados_disp)
        gestion_opts = ["Todas"] + sorted(df_raw[COL_GESTION].dropna().unique().tolist() if COL_GESTION in df_raw.columns else [])
        gestion_sel = st.selectbox("Gestión", gestion_opts)
        comunas_disp = sorted(df_raw["Comuna"].dropna().unique().tolist()) if "Comuna" in df_raw.columns else []
        comunas_sel = st.multiselect("Comuna", comunas_disp, default=comunas_disp)
        start = pd.Timestamp(date_range[0]) if len(date_range) >= 1 else df_raw["Fecha"].min()
        end   = pd.Timestamp(date_range[1]) if len(date_range) == 2 else df_raw["Fecha"].max()
        df = df_raw[(df_raw["Fecha"] >= start) & (df_raw["Fecha"] <= end)].copy()
        if meses_num_sel: df = df[df["Fecha"].dt.month.isin(meses_num_sel)]
        if semanas_sel: df = df[df["Semana"].isin(semanas_sel)]
        if soporte_sel != "Todos" and "Soporte HAINTECH" in df.columns: df = df[df["Soporte HAINTECH"] == soporte_sel]
        if estados_sel and "Estado Solicitud Inicial" in df.columns: df = df[df["Estado Solicitud Inicial"].isin(estados_sel) | df["Estado Solicitud Inicial"].isna()]
        if gestion_sel != "Todas" and COL_GESTION in df.columns: df = df[df[COL_GESTION] == gestion_sel]
        if comunas_sel and "Comuna" in df.columns: df = df[df["Comuna"].isin(comunas_sel) | df["Comuna"].isna()]

    # ── Seguimiento Oriente filters ──
    elif modulo == MODULOS[3]:
        df_raw = load_seg_oriente()
        if df_raw.empty or df_raw["Fecha"].isna().all():
            st.warning("No hay datos disponibles para Seguimiento Oriente.")
            st.stop()
        min_d, max_d = df_raw["Fecha"].min().date(), df_raw["Fecha"].max().date()
        date_range = st.date_input("Período", value=(min_d, max_d), min_value=min_d, key="ori_date")
        MESES_ES = {1:"Enero",2:"Febrero",3:"Marzo",4:"Abril",5:"Mayo",6:"Junio",7:"Julio",8:"Agosto",9:"Septiembre",10:"Octubre",11:"Noviembre",12:"Diciembre"}
        meses_num = sorted(df_raw["Fecha"].dt.month.dropna().unique().tolist())
        meses_disp = [MESES_ES[m] for m in meses_num]
        meses_sel = st.multiselect("Mes", meses_disp, default=meses_disp, key="ori_mes")
        meses_num_sel = [k for k,v in MESES_ES.items() if v in meses_sel]
        semanas_disp = sorted(df_raw["Semana"].dropna().unique().tolist())
        semanas_sel = st.multiselect("Semanas", semanas_disp, default=semanas_disp, key="ori_sem")
        soportes = ["Todos"] + sorted(df_raw["Soporte HAINTECH"].dropna().unique().tolist()) if "Soporte HAINTECH" in df_raw.columns else ["Todos"]
        soporte_sel = st.selectbox("Soporte HAINTECH", soportes, key="ori_sop")
        estados_disp = df_raw["Estado Solicitud Inicial"].dropna().unique().tolist() if "Estado Solicitud Inicial" in df_raw.columns else []
        estados_sel = st.multiselect("Estado Inicial", estados_disp, default=estados_disp, key="ori_est")
        gestion_opts = ["Todas"] + sorted(df_raw[COL_GESTION].dropna().unique().tolist() if COL_GESTION in df_raw.columns else [])
        gestion_sel = st.selectbox("Gestión", gestion_opts, key="ori_gest")
        comunas_disp = sorted(df_raw["Comuna"].dropna().unique().tolist()) if "Comuna" in df_raw.columns else []
        comunas_sel = st.multiselect("Comuna", comunas_disp, default=comunas_disp, key="ori_com")
        start = pd.Timestamp(date_range[0]) if len(date_range) >= 1 else df_raw["Fecha"].min()
        # Usar siempre el máximo real del df para que registros nuevos no queden bloqueados por el widget congelado
        widget_end = pd.Timestamp(date_range[1]) if len(date_range) == 2 else df_raw["Fecha"].max()
        end = max(widget_end, df_raw["Fecha"].max())
        df = df_raw[(df_raw["Fecha"] >= start) & (df_raw["Fecha"] <= end)].copy()
        if meses_num_sel: df = df[df["Fecha"].dt.month.isin(meses_num_sel)]
        if semanas_sel: df = df[df["Semana"].isin(semanas_sel)]
        if soporte_sel != "Todos" and "Soporte HAINTECH" in df.columns: df = df[df["Soporte HAINTECH"] == soporte_sel]
        if estados_sel and "Estado Solicitud Inicial" in df.columns: df = df[df["Estado Solicitud Inicial"].isin(estados_sel) | df["Estado Solicitud Inicial"].isna()]
        if gestion_sel != "Todas" and COL_GESTION in df.columns: df = df[df[COL_GESTION] == gestion_sel]
        if comunas_sel and "Comuna" in df.columns: df = df[df["Comuna"].isin(comunas_sel) | df["Comuna"].isna()]

    # ── Certificacion EQ Cero filters ──
    elif modulo == MODULOS[4]:
        df_raw = load_cert_eq_cero()
        min_d, max_d = df_raw["Fecha"].min().date(), df_raw["Fecha"].max().date()
        date_range = st.date_input("Período", value=(min_d, max_d), min_value=min_d, max_value=max_d, key="cert_date")
        MESES_ES = {1:"Enero",2:"Febrero",3:"Marzo",4:"Abril",5:"Mayo",6:"Junio",7:"Julio",8:"Agosto",9:"Septiembre",10:"Octubre",11:"Noviembre",12:"Diciembre"}
        meses_num = sorted(df_raw["Fecha"].dt.month.dropna().unique().tolist())
        meses_disp = [MESES_ES[m] for m in meses_num]
        meses_sel = st.multiselect("Mes", meses_disp, default=meses_disp, key="cert_mes")
        meses_num_sel = [k for k,v in MESES_ES.items() if v in meses_sel]
        semanas_disp = sorted(df_raw["Semana"].dropna().unique().tolist())
        semanas_sel = st.multiselect("Semanas", semanas_disp, default=semanas_disp, key="cert_sem")
        soportes = ["Todos"] + sorted(df_raw["Soporte HAINTECH"].dropna().unique().tolist()) if "Soporte HAINTECH" in df_raw.columns else ["Todos"]
        soporte_sel = st.selectbox("Soporte HAINTECH", soportes, key="cert_sop")
        estados_disp = df_raw["Estado Solicitud Final"].dropna().unique().tolist() if "Estado Solicitud Final" in df_raw.columns else []
        estados_sel = st.multiselect("Estado Final", estados_disp, default=estados_disp, key="cert_est")
        start = pd.Timestamp(date_range[0]) if len(date_range) >= 1 else df_raw["Fecha"].min()
        end   = pd.Timestamp(date_range[1]) if len(date_range) == 2 else df_raw["Fecha"].max()
        df = df_raw[(df_raw["Fecha"] >= start) & (df_raw["Fecha"] <= end)].copy()
        if meses_num_sel: df = df[df["Fecha"].dt.month.isin(meses_num_sel)]
        if semanas_sel: df = df[df["Semana"].isin(semanas_sel)]
        if soporte_sel != "Todos" and "Soporte HAINTECH" in df.columns: df = df[df["Soporte HAINTECH"] == soporte_sel]
        if estados_sel and "Estado Solicitud Final" in df.columns: df = df[df["Estado Solicitud Final"].isin(estados_sel)]

    # ── Control Diario DIR filters ──
    elif modulo == MODULOS[5]:
        df_raw = load_ctrl_dir()
        min_d, max_d = df_raw["Fecha"].dropna().min().date(), df_raw["Fecha"].dropna().max().date()
        date_range = st.date_input("Período", value=(min_d, max_d), min_value=min_d, max_value=max_d, key="ctrl_date")
        MESES_ES = {1:"Enero",2:"Febrero",3:"Marzo",4:"Abril",5:"Mayo",6:"Junio",7:"Julio",8:"Agosto",9:"Septiembre",10:"Octubre",11:"Noviembre",12:"Diciembre"}
        meses_num = sorted(df_raw["Fecha"].dt.month.dropna().unique().tolist())
        meses_disp = [MESES_ES[m] for m in meses_num]
        meses_sel = st.multiselect("Mes", meses_disp, default=meses_disp, key="ctrl_mes")
        meses_num_sel = [k for k,v in MESES_ES.items() if v in meses_sel]
        semanas_disp = sorted(df_raw["Semana"].dropna().unique().tolist())
        semanas_sel = st.multiselect("Semanas", semanas_disp, default=semanas_disp, key="ctrl_sem")
        estados_disp = df_raw["ESTADO DE REVISIÓN"].dropna().unique().tolist() if "ESTADO DE REVISIÓN" in df_raw.columns else []
        estados_sel = st.multiselect("Estado", estados_disp, default=estados_disp, key="ctrl_est")
        areas_disp = sorted(df_raw["AREA RESPONSABLE"].dropna().unique().tolist()) if "AREA RESPONSABLE" in df_raw.columns else []
        area_sel = st.selectbox("Área responsable", ["Todas"] + areas_disp, key="ctrl_area")
        enc_disp = ["Todos"] + sorted(df_raw["ENCARGADO"].dropna().unique().tolist()) if "ENCARGADO" in df_raw.columns else ["Todos"]
        enc_sel = st.selectbox("Encargado", enc_disp, key="ctrl_enc")
        start = pd.Timestamp(date_range[0]) if len(date_range) >= 1 else df_raw["Fecha"].dropna().min()
        end   = pd.Timestamp(date_range[1]) if len(date_range) == 2 else df_raw["Fecha"].dropna().max()
        # Incluir filas sin fecha (NaT) siempre; filtrar por rango sólo las que tienen fecha
        _date_mask = df_raw["Fecha"].isna() | ((df_raw["Fecha"] >= start) & (df_raw["Fecha"] <= end))
        df = df_raw[_date_mask].copy()
        if meses_num_sel: df = df[df["Fecha"].isna() | df["Fecha"].dt.month.isin(meses_num_sel)]
        if semanas_sel: df = df[df["Semana"].isna() | df["Semana"].isin(semanas_sel)]
        if estados_sel and "ESTADO DE REVISIÓN" in df.columns: df = df[df["ESTADO DE REVISIÓN"].isin(estados_sel)]
        if area_sel != "Todas" and "AREA RESPONSABLE" in df.columns: df = df[df["AREA RESPONSABLE"] == area_sel]
        if enc_sel != "Todos" and "ENCARGADO" in df.columns: df = df[df["ENCARGADO"] == enc_sel]

    # ── Técnicos Auditados filters ──
    else:
        MESES_ES = {1:"Enero",2:"Febrero",3:"Marzo",4:"Abril",5:"Mayo",6:"Junio",7:"Julio",8:"Agosto",9:"Septiembre",10:"Octubre",11:"Noviembre",12:"Diciembre"}
        proyectos_sel = st.multiselect("Proyecto", TAUDIT_PROYECTOS, default=TAUDIT_PROYECTOS, key="taud_proy")
        if not proyectos_sel:
            proyectos_sel = TAUDIT_PROYECTOS
        df_raw = build_tec_auditados(proyectos_sel)
        if not df_raw.empty:
            min_d, max_d = df_raw["Fecha"].min().date(), df_raw["Fecha"].max().date()
            date_range = st.date_input("Período", value=(min_d, max_d), min_value=min_d, max_value=max_d, key="taud_date")
            meses_num = sorted(df_raw["Fecha"].dt.month.dropna().unique().tolist())
            meses_disp = [MESES_ES[m] for m in meses_num]
            meses_sel = st.multiselect("Mes", meses_disp, default=meses_disp, key="taud_mes")
            meses_num_sel = [k for k,v in MESES_ES.items() if v in meses_sel]
            if "Soporte" in df_raw.columns:
                soportes_disp = ["Todos"] + sorted(df_raw["Soporte"].dropna().unique().tolist())
                soporte_sel = st.selectbox("Soporte HAINTECH", soportes_disp, key="taud_sop")
            else:
                soporte_sel = "Todos"
            start = pd.Timestamp(date_range[0]) if len(date_range) >= 1 else df_raw["Fecha"].min()
            end   = pd.Timestamp(date_range[1]) if len(date_range) == 2 else df_raw["Fecha"].max()
            df = df_raw[(df_raw["Fecha"] >= start) & (df_raw["Fecha"] <= end)].copy()
            if meses_num_sel: df = df[df["Fecha"].dt.month.isin(meses_num_sel)]
            if soporte_sel != "Todos" and "Soporte" in df.columns: df = df[df["Soporte"] == soporte_sel]
        else:
            df = df_raw

    st.markdown("---")
    st.markdown('<p style="font-size:10px;color:#353545;text-align:center">Datos actualizados automáticamente<br>desde Google Sheets</p>', unsafe_allow_html=True)
    if st.button("🔄  Recargar datos", use_container_width=True):
        st.cache_data.clear()
        st.rerun()


# ── RENDERIZAR MÓDULO SELECCIONADO ────────────────────────────────────────────
if modulo == MODULOS[0]:
    render_nps(df)
elif modulo == MODULOS[1]:
    render_qa(df)
elif modulo == MODULOS[2]:
    render_seg(df)
elif modulo == MODULOS[3]:
    render_seg(df, nombre="ORIENTE", accent=SEG_ORI_ACCENT, key_prefix="segor", show_ini_deriv=True)
elif modulo == MODULOS[4]:
    render_cert_eq_cero(df)
elif modulo == MODULOS[5]:
    render_ctrl_dir(df)
else:
    render_tec_auditados(df)
