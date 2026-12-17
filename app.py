import random
from dataclasses import dataclass, field
from typing import Dict, Optional
import streamlit as st

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(
    page_title="PyDew Valley",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- ESTILO VISUAL (CSS) ---
st.markdown(
    """
    <style>
    .stApp {
        background-color: #f4f1ea;
    }
    .hud-card {
        background: #fffdf8;
        border: 2px solid #8b6f47;
        border-radius: 10px;
        padding: 12px 16px;
        margin-bottom: 10px;
        box-shadow: 2px 2px 0px #c9b79c;
        text-align: center;
    }
    .stButton > button {
        width: 100%;
        height: 82px;
        font-size: 16px;
        font-weight: 600;
        border-radius: 10px;
        border: 2px solid #8b6f47;
        white-space: pre-wrap;
        line-height: 1.25;
        transition: transform 0.08s ease;
    }
    .stButton > button:hover {
        transform: scale(1.03);
        border-color: #4f772d;
    }
    div[data-testid="stSidebar"] .stButton > button {
        height: 44px;
        font-size: 14px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- DADOS DO JOGO ---
SEASONS = ["Primavera", "Verão", "Outono", "Inverno"]
DAYS_PER_SEASON = 14
GRID_SIZE = 5

CROPS = {
    "chirivia": {
        "name": "Chirívia",
        "emoji": "🥕",
        "seed_cost": 20,
        "sell_price": 40,
        "days": 3,
        "xp": 10,
        "seasons": ["Primavera"],
    },
    "batata": {
        "name": "Batata",
        "emoji": "🥔",
        "seed_cost": 50,
        "sell_price": 90,
        "days": 4,
        "xp": 18,
        "seasons": ["Primavera"],
    },
    "mirtilo": {
        "name": "Mirtilo",
        "emoji": "🫐",
        "seed_cost": 80,
        "sell_price": 150,
        "days": 5,
        "xp": 25,
        "seasons": ["Verão"],
    },
    "melao": {
        "name": "Melão",
        "emoji": "🍈",
        "seed_cost": 100,
        "sell_price": 240,
        "days": 6,
        "xp": 35,
        "seasons": ["Verão"],
    },
    "abobora": {
        "name": "Abóbora",
        "emoji": "🎃",
        "seed_cost": 120,
        "sell_price": 300,
        "days": 6,
        "xp": 40,
        "seasons": ["Outono"],
    },
}

TOOLS = {
    "hoe": "🪓 Enxada (Arar) - 4 ⚡",
    "water": "💧 Regador (Regar) - 3 ⚡",
    "harvest": "🧺 Colher / Inspecionar - 0 ⚡",
    "plant_chirivia": "🌱 Plantar Chirívia",
    "plant_batata": "🌱 Plantar Batata",
    "plant_mirtilo": "🌱 Plantar Mirtilo",
    "plant_melao": "🌱 Plantar Melão",
    "plant_abobora": "🌱 Plantar Abóbora",
}


@dataclass
class Tile:
    tilled: bool = False
    watered: bool = False
    crop: Optional[str] = None
    growth_days: int = 0
    is_gold: bool = False


# --- INICIALIZAÇÃO DO ESTADO ---
def init_game():
    st.session_state.day = 1
    st.session_state.season_idx = 0
    st.session_state.year = 1
    st.session_state.weather = "Sol"
    st.session_state.gold = 200
    st.session_state.energy = 100
    st.session_state.max_energy = 100
    st.session_state.farming_xp = 0
    st.session_state.farming_level = 1
    st.session_state.selected_tool = "hoe"
    st.session_state.seeds = {
        "chirivia": 6,
        "batata": 2,
        "mirtilo": 0,
        "melao": 0,
        "abobora": 0,
    }
    st.session_state.grid = [
        [Tile() for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)
    ]
    st.session_state.logs = [
        "Bem-vindo ao PyDew Valley! Use a Enxada, plante suas Chirívias e regue todo dia."
    ]


if "grid" not in st.session_state:
    init_game()


# --- FUNÇÕES AUXILIARES ---
def current_season() -> str:
    return SEASONS[st.session_state.season_idx]


def add_log(msg: str):
    st.session_state.logs.insert(0, f"[Dia {st.session_state.day}] {msg}")
    st.session_state.logs = st.session_state.logs[:15]


def add_xp(amount: int):
    st.session_state.farming_xp += amount
    xp_needed = st.session_state.farming_level * 60
    if st.session_state.farming_xp >= xp_needed:
        st.session_state.farming_xp -= xp_needed
        st.session_state.farming_level += 1
        st.session_state.max_energy += 10
        add_log(
            f"🎉 Subiu para Agricultura Nível {st.session_state.farming_level}! (+10 Energia Máxima)"
        )


def interact_tile(r: int, c: int):
    tile: Tile = st.session_state.grid[r][c]
    tool = st.session_state.selected_tool

    # Arar a terra
    if tool == "hoe":
        if tile.crop is not None:
            add_log("Já existe uma planta aqui!")
        elif tile.tilled:
            add_log("Este espaço já está arado.")
        elif st.session_state.energy < 4:
            add_log("⚡ Energia insuficiente! Vá dormir para recuperar.")
        else:
            tile.tilled = True
            st.session_state.energy -= 4
            add_log(f"Você arou o lote ({r+1}, {c+1}).")

    # Regar
    elif tool == "water":
        if not tile.tilled:
            add_log("Você precisa arar o solo antes de regar.")
        elif tile.watered:
            add_log("Este lote já está regado hoje.")
        elif st.session_state.energy < 3:
            add_log("⚡ Energia insuficiente! Vá dormir para recuperar.")
        else:
            tile.watered = True
            st.session_state.energy -= 3
            add_log(f"Você regou o lote ({r+1}, {c+1}).")

    # Plantar
    elif tool.startswith("plant_"):
        crop_key = tool.replace("plant_", "")
        crop_info = CROPS[crop_key]
        if not tile.tilled:
            add_log("Are o solo com a Enxada antes de plantar!")
        elif tile.crop is not None:
            add_log("Já existe uma planta neste lote.")
        elif st.session_state.seeds[crop_key] <= 0:
            add_log(f"Sem sementes de {crop_info['name']}! Compre na Loja.")
        elif current_season() not in crop_info["seasons"]:
            add_log(
                f"{crop_info['name']} só cresce em: {', '.join(crop_info['seasons'])}."
            )
        else:
            tile.crop = crop_key
            tile.growth_days = 0
            st.session_state.seeds[crop_key] -= 1
            add_log(f"Plantou {crop_info['emoji']} {crop_info['name']} em ({r+1}, {c+1}).")

    # Colher / Inspecionar
    elif tool == "harvest":
        if tile.crop is None:
            add_log(f"Lote ({r+1}, {c+1}): {'Arado' if tile.tilled else 'Terra livre'}.")
            return
        crop_info = CROPS[tile.crop]
        if tile.growth_days >= crop_info["days"]:
            gold_chance = 0.05 + (st.session_state.farming_level * 0.06)
            is_gold = random.random() < gold_chance
            value = int(crop_info["sell_price"] * (1.5 if is_gold else 1.0))
            st.session_state.gold += value
            add_xp(crop_info["xp"])
            star = " ⭐(Ouro!)" if is_gold else ""
            add_log(
                f"Colheu {crop_info['emoji']} {crop_info['name']}{star} e vendeu por +{value}g!"
            )
            tile.crop = None
            tile.growth_days = 0
        else:
            faltam = crop_info["days"] - tile.growth_days
            add_log(
                f"{crop_info['emoji']} {crop_info['name']} ainda está crescendo (faltam {faltam} dias regados)."
            )


def next_day():
    st.session_state.day += 1
    season_changed = False

    # Avança estação
    if st.session_state.day > DAYS_PER_SEASON:
        st.session_state.day = 1
        st.session_state.season_idx = (st.session_state.season_idx + 1) % 4
        if st.session_state.season_idx == 0:
            st.session_state.year += 1
        season_changed = True
        add_log(f"🍂 Nova estação: {current_season()} (Ano {st.session_state.year})!")

    # Sorteia clima (25% de chance de chuva fora do inverno)
    if current_season() == "Inverno":
        st.session_state.weather = "Neve"
    else:
        st.session_state.weather = "Chuva" if random.random() < 0.25 else "Sol"

    # Crescimento das plantas
    withered = 0
    for row in st.session_state.grid:
        for tile in row:
            if tile.crop is not None:
                crop_info = CROPS[tile.crop]
                if season_changed and current_season() not in crop_info["seasons"]:
                    tile.crop = None
                    tile.growth_days = 0
                    withered += 1
                elif tile.watered:
                    tile.growth_days += 1
            # Chuva rega tudo automaticamente para o novo dia
            tile.watered = st.session_state.weather == "Chuva" and tile.tilled

    if withered > 0:
        add_log(f"🥀 {withered} planta(s) murcharam com a mudança de estação.")
    if st.session_state.weather == "Chuva":
        add_log("🌧️ Dia de chuva! Toda a terra arada foi regada automaticamente.")

    st.session_state.energy = st.session_state.max_energy


def get_tile_label(tile: Tile) -> str:
    if tile.crop is not None:
        info = CROPS[tile.crop]
        if tile.growth_days >= info["days"]:
            return f"{info['emoji']}✨\nPRONTO!"
        water_icon = "💧" if tile.watered else "☀️"
        return f"🌱 {info['name'][:6]}\n{tile.growth_days}/{info['days']}d {water_icon}"
    if tile.tilled:
        return "🟦\nMolhada" if tile.watered else "🟫\nArada"
    return "🟩\nGrama"


# --- SIDEBAR: FERRAMENTAS E AÇÕES ---
with st.sidebar:
    st.title("🧰 Ferramentas")
    tool_options = list(TOOLS.keys())
    st.session_state.selected_tool = st.radio(
        "Selecione sua ação:",
        options=tool_options,
        format_func=lambda k: TOOLS[k],
        index=tool_options.index(st.session_state.selected_tool),
    )

    st.divider()
    st.subheader("🎒 Suas Sementes")
    for k, qty in st.session_state.seeds.items():
        if qty > 0:
            st.write(f"{CROPS[k]['emoji']} {CROPS[k]['name']}: **{qty}**")

    st.divider()
    if st.button("🌙 Dormir (Próximo Dia)", type="primary"):
        next_day()
        st.rerun()

    if st.button("🔄 Reiniciar Fazenda"):
        init_game()
        st.rerun()


# --- CABEÇALHO / HUD ---
st.title("🌾 PyDew Valley")
weather_emoji = {"Sol": "☀️", "Chuva": "🌧️", "Neve": "❄️"}[st.session_state.weather]

h1, h2, h3, h4, h5 = st.columns(5)
with h1:
    st.markdown(
        f"<div class='hud-card'><b>📅 Calendário</b><br>Dia {st.session_state.day} — {current_season()}<br><small>Ano {st.session_state.year}</small></div>",
        unsafe_allow_html=True,
    )
with h2:
    st.markdown(
        f"<div class='hud-card'><b>{weather_emoji} Clima</b><br>{st.session_state.weather}<br><small>&nbsp;</small></div>",
        unsafe_allow_html=True,
    )
with h3:
    st.markdown(
        f"<div class='hud-card'><b>💰 Ouro</b><br>{st.session_state.gold} g<br><small>&nbsp;</small></div>",
        unsafe_allow_html=True,
    )
with h4:
    st.markdown(
        f"<div class='hud-card'><b>⚡ Energia</b><br>{st.session_state.energy} / {st.session_state.max_energy}<br><small>&nbsp;</small></div>",
        unsafe_allow_html=True,
    )
with h5:
    xp_needed = st.session_state.farming_level * 60
    st.markdown(
        f"<div class='hud-card'><b>🧑‍🌾 Agricultura</b><br>Nível {st.session_state.farming_level}<br><small>{st.session_state.farming_xp}/{xp_needed} XP</small></div>",
        unsafe_allow_html=True,
    )

# --- ABAS PRINCIPAIS ---
tab_farm, tab_shop, tab_logs = st.tabs(["🏡 Fazenda", "🏪 Loja de Sementes", "📜 Diário"])

with tab_farm:
    st.caption(
        f"Ferramenta ativa: **{TOOLS[st.session_state.selected_tool]}** — clique em qualquer lote abaixo para interagir."
    )
    for r in range(GRID_SIZE):
        cols = st.columns(GRID_SIZE)
        for c in range(GRID_SIZE):
            tile = st.session_state.grid[r][c]
            with cols[c]:
                if st.button(get_tile_label(tile), key=f"tile_{r}_{c}"):
                    interact_tile(r, c)
                    st.rerun()

with tab_shop:
    st.subheader(f"Loja Sazonal — Estação atual: {current_season()}")
    for key, info in CROPS.items():
        in_season = current_season() in info["seasons"]
        c1, c2, c3 = st.columns([3, 2, 1])
        with c1:
            season_badge = "✅ Na estação" if in_season else f"⏳ Estação: {', '.join(info['seasons'])}"
            st.markdown(
                f"**{info['emoji']} Semente de {info['name']}**  \n"
                f"Cresce em `{info['days']}` dias | Vende por `{info['sell_price']}g` | {season_badge}"
            )
        with c2:
            st.write(f"Preço: **{info['seed_cost']}g**")
        with c3:
            if st.button("Comprar 1", key=f"buy_{key}"):
                if st.session_state.gold >= info["seed_cost"]:
                    st.session_state.gold -= info["seed_cost"]
                    st.session_state.seeds[key] += 1
                    add_log(f"Comprou 1 semente de {info['name']} (-{info['seed_cost']}g).")
                    st.rerun()
                else:
                    st.warning("Ouro insuficiente!")
        st.divider()

with tab_logs:
    st.subheader("Últimos acontecimentos")
    for entry in st.session_state.logs:
        st.write(entry)
