import streamlit as st
import random
import json
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional

# ==========================================
# CONFIGURAÇÃO DA PÁGINA & ESTILO COZY
# ==========================================
st.set_page_config(
    page_title="PyDew Valley - Fazenda em Streamlit",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

CUSTOM_CSS = """
<style>
    /* Fundo e tipografia aconchegante */
    .stApp {
        background-color: #f4efe6;
        color: #3d2b1f;
    }
    h1, h2, h3 {
        color: #4a3525 !important;
        font-family: 'Trebuchet MS', sans-serif;
    }
    /* Cards de métricas */
    div[data-testid="stMetric"] {
        background-color: #fffaf0;
        border: 2px solid #c9a66b;
        border-radius: 12px;
        padding: 10px 14px;
        box-shadow: 2px 2px 0px #b08b4f;
    }
    /* Estilização dos botões do grid da fazenda */
    div[data-testid="column"] button {
        height: 86px !important;
        font-size: 1.05rem !important;
        border-radius: 10px !important;
        border: 2px solid #8b6f47 !important;
        background-color: #e6d5b8 !important;
        color: #2f2014 !important;
        font-weight: bold !important;
        transition: transform 0.1s ease, background-color 0.2s ease;
    }
    div[data-testid="column"] button:hover {
        transform: translateY(-2px);
        background-color: #d9c39e !important;
        border-color: #5c4033 !important;
    }
    /* Log de eventos */
    .log-box {
        background-color: #fffaf0;
        border: 2px solid #c9a66b;
        border-radius: 10px;
        padding: 12px;
        max-height: 220px;
        overflow-y: auto;
        font-family: monospace;
        font-size: 0.9rem;
    }
    .stSidebar {
        background-color: #ebe2d3;
        border-right: 2px solid #c9a66b;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# ==========================================
# DADOS DO JOGO (Culturas, Estações, Config)
# ==========================================
GRID_SIZE = 5
SEASONS = ["Primavera", "Verão", "Outono", "Inverno"]

SEASON_ICONS = {
    "Primavera": "🌸",
    "Verão": "☀️",
    "Outono": "🍂",
    "Inverno": "❄️"
}

CROPS = {
    "chirivia": {
        "name": "Chirívia",
        "icon": "🥕",
        "seed_cost": 20,
        "sell_price": 45,
        "growth_days": 3,
        "seasons": ["Primavera"]
    },
    "morango": {
        "name": "Morango",
        "icon": "🍓",
        "seed_cost": 60,
        "sell_price": 135,
        "growth_days": 5,
        "seasons": ["Primavera"]
    },
    "melao": {
        "name": "Melão",
        "icon": "🍈",
        "seed_cost": 80,
        "sell_price": 210,
        "growth_days": 6,
        "seasons": ["Verão"]
    },
    "milho": {
        "name": "Milho",
        "icon": "🌽",
        "seed_cost": 50,
        "sell_price": 115,
        "growth_days": 4,
        "seasons": ["Verão", "Outono"]
    },
    "abobora": {
        "name": "Abóbora",
        "icon": "🎃",
        "seed_cost": 100,
        "sell_price": 280,
        "growth_days": 7,
        "seasons": ["Outono"]
    },
    "raiz_inverno": {
        "name": "Cristal de Gelo",
        "icon": "💎",
        "seed_cost": 70,
        "sell_price": 170,
        "growth_days": 5,
        "seasons": ["Inverno"]
    }
}

TOOLS = {
    "enxada": "⛏️ Enxada (Arar)",
    "semente": "🌱 Plantar Semente",
    "regador": "💧 Regador (Regar)",
    "colher": "🧺 Colher"
}

# ==========================================
# INICIALIZAÇÃO DO ESTADO
# ==========================================
def create_empty_plot():
    return {
        "tilled": False,
        "watered": False,
        "crop": None,       # chave em CROPS
        "days_grown": 0
    }

def init_game():
    st.session_state.game = {
        "day": 1,
        "season_idx": 0,
        "year": 1,
        "gold": 120,
        "energy": 100,
        "max_energy": 100,
        "weather": "Ensolarado",
        "selected_tool": "enxada",
        "selected_seed": "chirivia",
        "seeds": {"chirivia": 3, "morango": 0, "melao": 0, "milho": 0, "abobora": 0, "raiz_inverno": 0},
        "inventory": {},
        "farm": [[create_empty_plot() for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)],
        "logs": ["🌞 Bem-vindo à sua nova fazenda em PyDew Valley! Ara a terra, plante e prospere."]
    }

if "game" not in st.session_state:
    init_game()

g = st.session_state.game

# ==========================================
# FUNÇÕES AUXILIARES / REGRAS DE NEGÓCIO
# ==========================================
def add_log(msg: str):
    season = SEASONS[g["season_idx"]]
    g["logs"].insert(0, f"[Ano {g['year']} - {season}, Dia {g['day']}] {msg}")
    g["logs"] = g["logs"][:30]

def get_current_season() -> str:
    return SEASONS[g["season_idx"]]

def use_energy(amount: int) -> bool:
    if g["energy"] < amount:
        st.toast("⚠️ Você está sem energia! Vá dormir para recuperar.", icon="😴")
        return False
    g["energy"] -= amount
    return True

def interact_with_plot(r: int, c: int):
    plot = g["farm"][r][c]
    tool = g["selected_tool"]

    if tool == "enxada":
        if plot["tilled"]:
            st.toast("Este solo já está arado.", icon="ℹ️")
        elif use_energy(4):
            plot["tilled"] = True
            add_log(f"Você arou o lote ({r+1}, {c+1}).")

    elif tool == "semente":
        seed = g["selected_seed"]
        crop_data = CROPS[seed]
        if not plot["tilled"]:
            st.toast("Você precisa arar a terra primeiro com a Enxada!", icon="⛏️")
        elif plot["crop"] is not None:
            st.toast("Já existe uma planta aqui.", icon="🌿")
        elif g["seeds"].get(seed, 0) <= 0:
            st.toast(f"Você não tem sementes de {crop_data['name']}. Compre na loja!", icon="🛒")
        elif get_current_season() not in crop_data["seasons"]:
            st.toast(f"{crop_data['name']} não cresce na estação {get_current_season()}!", icon="🍂")
        elif use_energy(3):
            g["seeds"][seed] -= 1
            plot["crop"] = seed
            plot["days_grown"] = 0
            add_log(f"Plantou {crop_data['icon']} {crop_data['name']} em ({r+1}, {c+1}).")

    elif tool == "regador":
        if not plot["tilled"]:
            st.toast("Só é possível regar terra arada.", icon="ℹ️")
        elif plot["watered"]:
            st.toast("Este lote já está regado hoje.", icon="💧")
        elif use_energy(3):
            plot["watered"] = True
            add_log(f"Regou o lote ({r+1}, {c+1}).")

    elif tool == "colher":
        if plot["crop"] is None:
            st.toast("Não há nada para colher aqui.", icon="ℹ️")
            return
        crop_key = plot["crop"]
        crop_data = CROPS[crop_key]
        if plot["days_grown"] >= crop_data["growth_days"]:
            g["inventory"][crop_key] = g["inventory"].get(crop_key, 0) + 1
            plot["crop"] = None
            plot["days_grown"] = 0
            add_log(f"Colheu 1x {crop_data['icon']} {crop_data['name']}!")
            st.toast(f"Colhido: {crop_data['icon']} {crop_data['name']}!", icon="🎉")
        else:
            faltam = crop_data["growth_days"] - plot["days_grown"]
            st.toast(f"Ainda não está maduro. Faltam {faltam} dia(s) de crescimento.", icon="⏳")

def next_day():
    # 1. Crescimento das plantas que foram regadas
    grown_ready = 0
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            plot = g["farm"][r][c]
            if plot["crop"] and plot["watered"]:
                plot["days_grown"] += 1
                if plot["days_grown"] == CROPS[plot["crop"]]["growth_days"]:
                    grown_ready += 1
            plot["watered"] = False

    # 2. Avançar calendário (28 dias por estação, estilo Stardew)
    g["day"] += 1
    season_changed = False
    if g["day"] > 28:
        g["day"] = 1
        g["season_idx"] = (g["season_idx"] + 1) % 4
        season_changed = True
        if g["season_idx"] == 0:
            g["year"] += 1

    new_season = get_current_season()

    # 3. Se mudou de estação, murchar plantas fora de época
    withered = 0
    if season_changed:
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                plot = g["farm"][r][c]
                if plot["crop"] and new_season not in CROPS[plot["crop"]]["seasons"]:
                    plot["crop"] = None
                    plot["days_grown"] = 0
                    withered += 1

    # 4. Restaurar energia e definir clima
    g["energy"] = g["max_energy"]
    rain_chance = 0.28 if new_season != "Inverno" else 0.35
    g["weather"] = "Chuva" if random.random() < rain_chance else "Ensolarado"

    # 5. Se choveu, rega tudo automaticamente
    if g["weather"] == "Chuva":
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                if g["farm"][r][c]["tilled"]:
                    g["farm"][r][c]["watered"] = True
        add_log("🌧️ Está chovendo! Todas as áreas aradas foram regadas automaticamente.")
    else:
        add_log("☀️ Um novo dia ensolarado começou!")

    if grown_ready > 0:
        add_log(f"✨ {grown_ready} plantação(ões) ficaram prontas para colheita!")
    if season_changed:
        add_log(f"📅 Nova estação: {SEASON_ICONS[new_season]} {new_season}!")
        if withered > 0:
            add_log(f"🥀 {withered} planta(s) murcharam por estarem fora de estação.")

def render_plot_label(plot: dict) -> str:
    if plot["crop"] is None:
        if not plot["tilled"]:
            return "🟩\nGrama"
        return "🟫💧\nRegado" if plot["watered"] else "🟫\nArado"
    else:
        crop = CROPS[plot["crop"]]
        progress = plot["days_grown"]
        total = crop["growth_days"]
        water_icon = "💧" if plot["watered"] else ""
        if progress >= total:
            return f"{crop['icon']}✨\nPRONTO!"
        elif progress == 0:
            return f"🌱{water_icon}\n{progress}/{total}d"
        else:
            return f"🌿{water_icon}\n{progress}/{total}d"

# ==========================================
# CABEÇALHO E STATUS (HUD)
# ==========================================
season_name = get_current_season()
weather_icon = "🌧️" if g["weather"] == "Chuva" else "☀️"

st.title("🌾 PyDew Valley")
st.caption("Simulador agrícola minimalista em um único arquivo Python + Streamlit.")

col_m1, col_m2, col_m3, col_m4, col_m5 = st.columns(5)
col_m1.metric("Data", f"{SEASON_ICONS[season_name]} {season_name} • Dia {g['day']}", f"Ano {g['year']}")
col_m2.metric("Clima", f"{weather_icon} {g['weather']}")
col_m3.metric("Ouro", f"🪙 {g['gold']}g")
col_m4.metric("Energia", f"⚡ {g['energy']}/{g['max_energy']}")
with col_m5:
    st.write("")
    if st.button("🛏️ Dormir (Próximo Dia)", use_container_width=True, type="primary"):
        next_day()
        st.rerun()

# ==========================================
# BARRA LATERAL (FERRAMENTAS, LOJA E SAVE)
# ==========================================
with st.sidebar:
    st.header("🧰 Ferramentas")
    tool_keys = list(TOOLS.keys())
    selected_tool = st.radio(
        "Escolha sua ação:",
        tool_keys,
        format_func=lambda k: TOOLS[k],
        index=tool_keys.index(g["selected_tool"])
    )
    g["selected_tool"] = selected_tool

    if selected_tool == "semente":
        st.markdown("**Semente selecionada:**")
        seed_options = list(CROPS.keys())
        g["selected_seed"] = st.selectbox(
            "Escolha a semente:",
            seed_options,
            index=seed_options.index(g["selected_seed"]),
            format_func=lambda k: f"{CROPS[k]['icon']} {CROPS[k]['name']} (Qtd: {g['seeds'].get(k, 0)})"
        )

    st.divider()
    st.header("💾 Save / Load (JSON)")
    save_json = json.dumps(g, ensure_ascii=False, indent=2)
    st.download_button(
        label="⬇️ Baixar Progresso",
        data=save_json,
        file_name="pydew_save.json",
        mime="application/json",
        use_container_width=True
    )

    uploaded = st.file_uploader("⬆️ Carregar Save", type=["json"])
    if uploaded is not None:
        try:
            loaded_data = json.load(uploaded)
            if "farm" in loaded_data and "gold" in loaded_data:
                st.session_state.game = loaded_data
                st.success("Save carregado!")
                st.rerun()
        except Exception as e:
            st.error(f"Erro ao carregar save: {e}")

    if st.button("🔄 Novo Jogo (Resetar)", use_container_width=True):
        init_game()
        st.rerun()

# ==========================================
# CORPO PRINCIPAL (FAZENDA / LOJA / INVENTÁRIO)
# ==========================================
tab_farm, tab_shop, tab_inv = st.tabs(["🏡 Fazenda", "🏪 Loja do Pierre", "🎒 Inventário & Vendas"])

with tab_farm:
    st.subheader(f"Seu Campo ({GRID_SIZE}x{GRID_SIZE})")
    st.info(f"Ferramenta ativa: **{TOOLS[g['selected_tool']]}** — Clique em qualquer lote abaixo para interagir.")

    for r in range(GRID_SIZE):
        cols = st.columns(GRID_SIZE)
        for c in range(GRID_SIZE):
            plot = g["farm"][r][c]
            label = render_plot_label(plot)
            if cols[c].button(label, key=f"plot_{r}_{c}", use_container_width=True):
                interact_with_plot(r, c)
                st.rerun()

    st.markdown("### 📜 Diário da Fazenda")
    log_html = "<div class='log-box'>" + "<br>".join(g["logs"]) + "</div>"
    st.markdown(log_html, unsafe_allow_html=True)

with tab_shop:
    st.subheader("🏪 Loja de Sementes")
    st.write(f"Estação atual: **{SEASON_ICONS[season_name]} {season_name}** — Compre sementes compatíveis com a época.")

    for crop_key, data in CROPS.items():
        in_season = season_name in data["seasons"]
        c1, c2, c3 = st.columns([3, 2, 2])
        with c1:
            status_tag = "✅ Na estação" if in_season else "⚠️ Fora de estação"
            st.markdown(
                f"**{data['icon']} {data['name']}** ({status_tag})  \n"
                f"Cresce em **{data['growth_days']} dias** | Venda: **{data['sell_price']}g**"
            )
        with c2:
            st.write(f"Preço: **{data['seed_cost']}g**")
            st.caption(f"Você tem: {g['seeds'].get(crop_key, 0)}")
        with c3:
            if st.button(f"Comprar 1 ({data['seed_cost']}g)", key=f"buy_{crop_key}", disabled=(g["gold"] < data["seed_cost"]), use_container_width=True):
                g["gold"] -= data["seed_cost"]
                g["seeds"][crop_key] = g["seeds"].get(crop_key, 0) + 1
                add_log(f"Comprou 1x semente de {data['icon']} {data['name']} por {data['seed_cost']}g.")
                st.rerun()
        st.divider()

with tab_inv:
    st.subheader("🧺 Sua Colheita")
    inv_items = {k: v for k, v in g["inventory"].items() if v > 0}

    if not inv_items:
        st.write("Seu inventário de colheitas está vazio. Plante, regue e colha para vender aqui!")
    else:
        total_value = 0
        for crop_key, qty in inv_items.items():
            data = CROPS[crop_key]
            subtotal = qty * data["sell_price"]
            total_value += subtotal
            c1, c2, c3 = st.columns([3, 2, 2])
            c1.markdown(f"### {data['icon']} {data['name']}")
            c2.write(f"Quantidade: **{qty}**  \nValor unitário: **{data['sell_price']}g**")
            if c3.button(f"Vender tudo (+{subtotal}g)", key=f"sell_{crop_key}", use_container_width=True):
                g["gold"] += subtotal
                g["inventory"][crop_key] = 0
                add_log(f"Vendeu {qty}x {data['icon']} {data['name']} por {subtotal}g!")
                st.rerun()
        st.divider()
        if st.button(f"💰 Vender TODA a colheita (+{total_value}g)", type="primary"):
            g["gold"] += total_value
            g["inventory"] = {}
            add_log(f"Vendeu toda a colheita por {total_value}g!")
            st.rerun()
