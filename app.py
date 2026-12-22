import streamlit as st
import random
import math
import time

# ==========================================
# CONFIGURAÇÃO DA PÁGINA & DESIGN (CSS)
# ==========================================
st.set_page_config(
    page_title="Duelo de Magos: Guerra dos Elementos",
    page_icon="🧙‍♂️",
    layout="wide",
    initial_sidebar_state="expanded"
)

def inject_custom_css():
    st.markdown("""
        <style>
        .block-container {
            padding-top: 1.2rem;
            padding-bottom: 2rem;
            max-width: 980px;
        }
        .game-title {
            text-align: center;
            font-size: 2.1rem;
            font-weight: 900;
            letter-spacing: 1.5px;
            background: linear-gradient(90deg, #ffffff, #ff595e);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.1rem;
        }
        .game-subtitle {
            text-align: center;
            color: #94a3b8;
            font-size: 0.9rem;
            margin-bottom: 0.8rem;
        }
        /* HUD Estilo Street Fighter */
        .sf-hud {
            display: flex;
            align-items: center;
            justify-content: space-between;
            background: linear-gradient(180deg, #161d2f 0%, #0d121f 100%);
            border: 2px solid #2d3a59;
            border-radius: 14px;
            padding: 12px 16px;
            margin-bottom: 10px;
            box-shadow: 0 8px 20px rgba(0,0,0,0.45);
            gap: 12px;
        }
        .hud-player {
            flex: 1;
        }
        .hud-header-p1 {
            display: flex;
            justify-content: space-between;
            font-weight: 800;
            font-size: 0.95rem;
            color: #ffffff;
            margin-bottom: 4px;
        }
        .hud-header-p2 {
            display: flex;
            justify-content: space-between;
            font-weight: 800;
            font-size: 0.95rem;
            color: #ff6b6b;
            margin-bottom: 4px;
        }
        .hp-bar-outer {
            width: 100%;
            height: 22px;
            background-color: #1e2538;
            border: 2px solid #475569;
            border-radius: 6px;
            overflow: hidden;
            position: relative;
        }
        .hp-bar-p1 {
            height: 100%;
            background: linear-gradient(90deg, #cbd5e1, #ffffff);
            transition: width 0.4s ease;
            float: right;
        }
        .hp-bar-p2 {
            height: 100%;
            background: linear-gradient(90deg, #ff4b4b, #b8001f);
            transition: width 0.4s ease;
            float: left;
        }
        .wall-bar-outer {
            width: 100%;
            height: 8px;
            background-color: #0f172a;
            border: 1px solid #38bdf8;
            border-radius: 4px;
            margin-top: 4px;
            overflow: hidden;
        }
        .wall-bar-fill {
            height: 100%;
            background: linear-gradient(90deg, #0284c7, #38bdf8);
        }
        .hud-center {
            text-align: center;
            min-width: 175px;
            background: #0b0f19;
            border: 1px solid #334155;
            border-radius: 10px;
            padding: 6px 10px;
        }
        .hud-score {
            font-size: 1.25rem;
            font-weight: 900;
            color: #f8fafc;
            letter-spacing: 2px;
        }
        .hud-wind {
            font-size: 0.9rem;
            font-weight: 700;
            color: #38bdf8;
            margin-top: 2px;
        }
        .hud-weather {
            font-size: 0.78rem;
            color: #cbd5e1;
            margin-top: 2px;
        }
        .log-banner {
            text-align: center;
            padding: 8px 14px;
            border-radius: 10px;
            font-size: 0.95rem;
            font-weight: 600;
            background: rgba(30, 41, 59, 0.85);
            border: 1px solid #475569;
            color: #f1f5f9;
            margin-bottom: 10px;
        }
        .arena-wrapper {
            width: 100%;
            border-radius: 14px;
            overflow: hidden;
            border: 3px solid #2d3a59;
            box-shadow: 0 10px 25px rgba(0,0,0,0.5);
            background-color: #0b0e17;
        }
        </style>
    """, unsafe_allow_html=True)

# ==========================================
# CONSTANTES DO JOGO & GRIMÓRIO
# ==========================================
MAP_W = 800
MAP_H = 420
PLAYER_1 = 1
PLAYER_2 = 2

WEATHERS = [
    {"name": "🌌 Céu Limpo", "gravity": 9.8, "wind_max": 18, "desc": "Gravidade Normal (1.0x)"},
    {"name": "🪐 Lua Baixa", "gravity": 6.8, "wind_max": 15, "desc": "Gravidade Leve (0.7x) — Tiros voam longe"},
    {"name": "🪨 Núcleo Denso", "gravity": 13.2, "wind_max": 15, "desc": "Gravidade Pesada (1.35x) — Tiros caem rápido"},
    {"name": "🌪️ Tempestade", "gravity": 9.8, "wind_max": 30, "desc": "Ventos Fortes e Instáveis"}
]

SPELLS = {
    "fireball": {
        "name": "🔥 Bola de Fogo",
        "cost": 0,
        "max_qty": 999,
        "targeted": True,
        "desc": "Ataque básico ilimitado. Causa até 35 de dano e abre cratera média."
    },
    "wall": {
        "name": "🪨 Muralha de Terra",
        "cost": 100,
        "max_qty": 2,
        "targeted": False,
        "desc": "Sem mira: ergue um muro à sua frente com 100 HP de resistência (~3 tiros)."
    },
    "triple": {
        "name": "⚡ Tempestade Tripla",
        "cost": 150,
        "max_qty": 2,
        "targeted": True,
        "desc": "Divide-se em 3 raios no topo da curva (até 25 de dano cada)."
    },
    "portal": {
        "name": "🌀 Portal Astral",
        "cost": 250,
        "max_qty": 1,
        "targeted": False,
        "desc": "Sem mira: impacto 50. Destrói até 50 do muro inimigo e transfere o resto ao arremessar o rival."
    },
    "meteor": {
        "name": "☄️ Meteoro Arcano",
        "cost": 300,
        "max_qty": 1,
        "targeted": True,
        "desc": "Explosão gigante (até 60 de dano) e cratera massiva."
    }
}
# ==========================================
# GERAÇÃO DE ARENA PROCEDURAL & TERRENO
# ==========================================
def generate_terrain():
    base_h = random.randint(120, 175)
    amp1 = random.uniform(45, 95)
    freq1 = random.uniform(0.006, 0.013)
    phase1 = random.uniform(0, 2 * math.pi)

    amp2 = random.uniform(15, 40)
    freq2 = random.uniform(0.018, 0.032)
    phase2 = random.uniform(0, 2 * math.pi)

    center_bump = random.choice([-45, 45, 70, 85])

    heights = []
    for x in range(MAP_W):
        dist_center = abs(x - MAP_W / 2) / (MAP_W / 2)
        bump = center_bump * math.exp(-4.5 * (dist_center ** 2))
        h = base_h + amp1 * math.sin(freq1 * x + phase1) + amp2 * math.cos(freq2 * x + phase2) + bump
        h = max(45, min(MAP_H - 95, h))
        heights.append(float(h))

    p1_x = random.randint(75, 135)
    p2_x = random.randint(MAP_W - 135, MAP_W - 75)

    for px in [p1_x, p2_x]:
        avg_h = sum(heights[px - 18:px + 19]) / 37.0
        for dx in range(-20, 21):
            if 0 <= px + dx < MAP_W:
                heights[px + dx] = avg_h

    return heights, p1_x, p2_x

def deform_terrain(heights, impact_x, radius, depth):
    ix = int(round(impact_x))
    for x in range(max(0, ix - radius), min(MAP_W, ix + radius + 1)):
        dist = abs(x - ix)
        if dist <= radius:
            factor = math.cos((dist / radius) * (math.pi / 2))
            heights[x] = max(25.0, heights[x] - depth * factor)

def apply_fall_damage(state, player_key):
    p = state["players"][player_key]
    ground_y = state["terrain"][int(p["x"])]
    drop_dist = p["y"] - ground_y
    p["y"] = ground_y
    if drop_dist > 28:
        fall_dmg = min(25, int((drop_dist - 25) * 0.45))
        if fall_dmg > 0:
            p["hp"] = max(0, p["hp"] - fall_dmg)
            return fall_dmg
    return 0

# ==========================================
# FÍSICA BALÍSTICA & RESOLUÇÃO DE MAGIAS
# ==========================================
def simulate_projectile(terrain, start_x, start_y, angle_deg, power, wind, gravity, direction):
    rad = math.radians(angle_deg)
    speed = power * 1.18
    vx = math.cos(rad) * speed * direction
    vy = math.sin(rad) * speed

    x = float(start_x)
    y = float(start_y + 18)
    dt = 0.08
    wind_acc = wind * 0.38

    path = [(x, y)]
    apex_idx = 0
    max_y = y

    for step in range(450):
        vx += wind_acc * dt
        vy -= gravity * dt
        x += vx * dt
        y += vy * dt

        if step % 2 == 0:
            path.append((x, y))

        if y > max_y:
            max_y = y
            apex_idx = len(path) - 1

        if x < 0 or x >= MAP_W:
            return {"hit": False, "x": max(0, min(MAP_W - 1, x)), "y": y, "path": path, "apex_idx": apex_idx}

        ground_y = terrain[int(x)]
        if y <= ground_y:
            path.append((x, ground_y))
            return {"hit": True, "x": x, "y": ground_y, "path": path, "apex_idx": apex_idx}

    return {"hit": False, "x": x, "y": y, "path": path, "apex_idx": apex_idx}

def check_wall_interception(path, opp_player):
    if opp_player["wall_hp"] <= 0:
        return None
    wx = opp_player["wall_x"]
    wy_base = opp_player["wall_y"]
    wy_top = wy_base + 68

    for i, (px, py) in enumerate(path):
        if abs(px - wx) <= 12 and wy_base <= py <= wy_top:
            return (wx, py, path[:i + 1])
    return None

def apply_explosion_damage(state, attacker_id, defender_id, impact_x, impact_y, max_dmg, blast_radius, crater_depth):
    attacker = state["players"][attacker_id]
    defender = state["players"][defender_id]

    deform_terrain(state["terrain"], impact_x, blast_radius, crater_depth)

    wall_dmg_done = 0
    if defender["wall_hp"] > 0:
        dist_wall = math.hypot(impact_x - defender["wall_x"], impact_y - (defender["wall_y"] + 25))
        if dist_wall <= blast_radius + 14:
            ratio = max(0.35, 1.0 - (dist_wall / (blast_radius + 25)))
            wall_dmg_done = int(round(max_dmg * ratio))
            defender["wall_hp"] = max(0, defender["wall_hp"] - wall_dmg_done)

    dmg_done = 0
    dist_mag = math.hypot(impact_x - defender["x"], impact_y - (defender["y"] + 15))
    if dist_mag <= blast_radius + 12:
        ratio = max(0.30, 1.0 - (dist_mag / (blast_radius + 22)))
        dmg_done = int(round(max_dmg * ratio))
        defender["hp"] = max(0, defender["hp"] - dmg_done)
        attacker["round_damage"] += dmg_done

    self_dmg = 0
    dist_self = math.hypot(impact_x - attacker["x"], impact_y - (attacker["y"] + 15))
    if dist_self <= blast_radius * 0.85:
        self_dmg = int(round(max_dmg * 0.45))
        attacker["hp"] = max(0, attacker["hp"] - self_dmg)

    fall_def = apply_fall_damage(state, defender_id)
    fall_att = apply_fall_damage(state, attacker_id)
    if fall_def > 0:
        attacker["round_damage"] += fall_def

    return dmg_done + fall_def, wall_dmg_done, self_dmg + fall_att
# ==========================================
# INTELIGÊNCIA ARTIFICIAL (MIRA ADAPTATIVA)
# ==========================================
def compute_ai_shot(state, difficulty):
    ai = state["players"][PLAYER_2]
    target = state["players"][PLAYER_1]
    terrain = state["terrain"]
    wind = state["wind"]
    gravity = state["weather"]["gravity"]

    chosen_spell = "fireball"
    inv = ai["inventory"]
    if target["wall_hp"] >= 45 and inv["portal"] > 0:
        chosen_spell = "portal"
    elif inv["meteor"] > 0 and random.random() < 0.65:
        chosen_spell = "meteor"
    elif inv["triple"] > 0 and random.random() < 0.6:
        chosen_spell = "triple"
    elif ai["wall_hp"] == 0 and ai["hp"] <= 60 and inv["wall"] > 0:
        chosen_spell = "wall"

    if not SPELLS[chosen_spell]["targeted"]:
        return chosen_spell, 60, 65

    best_angle = 60
    best_power = 65
    best_dist = 999999.0

    for ang in range(35, 83, 4):
        for pwr in range(30, 101, 5):
            sim = simulate_projectile(terrain, ai["x"], ai["y"], ang, pwr, wind, gravity, -1)
            if sim["hit"]:
                d = math.hypot(sim["x"] - target["x"], sim["y"] - target["y"])
                if d < best_dist:
                    best_dist = d
                    best_angle = ang
                    best_power = pwr

    if difficulty == "Fácil":
        best_angle = max(15, min(88, best_angle + random.randint(-9, 9)))
        best_power = max(15, min(100, best_power + random.randint(-14, 14)))
    elif difficulty == "Médio":
        best_angle = max(15, min(88, best_angle + random.randint(-4, 4)))
        best_power = max(15, min(100, best_power + random.randint(-6, 6)))
    else:
        best_angle = max(15, min(88, best_angle + random.randint(-1, 1)))
        best_power = max(15, min(100, best_power + random.randint(-2, 2)))

    return chosen_spell, best_angle, best_power

# ==========================================
# GERENCIAMENTO DE SALAS & ESTADO DE JOGO
# ==========================================
def create_new_match_state():
    state = {
        "round": 1,
        "phase": "battle",
        "turn": PLAYER_1,
        "scores": {PLAYER_1: 0, PLAYER_2: 0},
        "players": {
            PLAYER_1: {
                "hp": 100, "coins": 100, "x": 100, "y": 150,
                "wall_hp": 0, "wall_x": 0, "wall_y": 0,
                "fireballs_used": 0, "round_damage": 0,
                "shop_ready": False,
                "inventory": {"fireball": 999, "wall": 0, "triple": 0, "portal": 0, "meteor": 0}
            },
            PLAYER_2: {
                "hp": 100, "coins": 100, "x": 700, "y": 150,
                "wall_hp": 0, "wall_x": 0, "wall_y": 0,
                "fireballs_used": 0, "round_damage": 0,
                "shop_ready": False,
                "inventory": {"fireball": 999, "wall": 0, "triple": 0, "portal": 0, "meteor": 0}
            }
        },
        "terrain": [],
        "weather": WEATHERS[0],
        "wind": 0,
        "trails": [],
        "portal_arc": None,
        "last_log": "⚔️ Rodada 1 iniciada! Ajustem o ângulo e a força para lançar suas Bolas de Fogo.",
        "round_summary": "",
        "last_update": time.time()
    }
    setup_round_arena(state, first_round=True)
    return state

def setup_round_arena(state, first_round=False):
    terrain, p1_x, p2_x = generate_terrain()
    weather = random.choice(WEATHERS)
    wind = random.randint(-weather["wind_max"], weather["wind_max"])

    state["terrain"] = terrain
    state["weather"] = weather
    state["wind"] = wind
    state["trails"] = []
    state["portal_arc"] = None
    state["phase"] = "battle"
    state["turn"] = PLAYER_1 if state["round"] % 2 == 1 else PLAYER_2

    for pid, px in [(PLAYER_1, p1_x), (PLAYER_2, p2_x)]:
        p = state["players"][pid]
        p["hp"] = 100
        p["x"] = px
        p["y"] = terrain[px]
        p["wall_hp"] = 0
        p["fireballs_used"] = 0
        p["round_damage"] = 0
        p["shop_ready"] = False

    if not first_round:
        starter = "Mago 1 (Branco)" if state["turn"] == PLAYER_1 else "Mago 2 (Vermelho)"
        state["last_log"] = f"🗺️ Rodada {state['round']} começou! Clima: {weather['name']}. Vez de {starter}."

@st.cache_resource
def get_online_rooms():
    return {}

def get_or_create_room(room_code):
    rooms = get_online_rooms()
    code = room_code.strip().upper() or "MAGOS1"
    if code not in rooms:
        rooms[code] = create_new_match_state()
    return rooms[code]

def reset_online_room(room_code):
    rooms = get_online_rooms()
    code = room_code.strip().upper() or "MAGOS1"
    rooms[code] = create_new_match_state()

def get_precision_bonus(fireballs_count):
    if fireballs_count <= 4:
        return 150, "🎯 Mestre da Precisão (≤4 Bolas de Fogo): +150 moedas!"
    elif fireballs_count <= 6:
        return 100, "✨ Mira Afiada (5–6 Bolas de Fogo): +100 moedas!"
    elif fireballs_count <= 9:
        return 50, "🔥 Boa Pontaria (7–9 Bolas de Fogo): +50 moedas!"
    return 0, "💨 Muitos disparos (10+ Bolas de Fogo): +0 bônus de precisão."

def finalize_round(state, winner_id, is_vs_ai=False):
    loser_id = PLAYER_2 if winner_id == PLAYER_1 else PLAYER_1
    state["scores"][winner_id] += 1

    win_p = state["players"][winner_id]
    lose_p = state["players"][loser_id]

    prec_bonus, prec_msg = get_precision_bonus(win_p["fireballs_used"])
    dmg_bonus_w = min(100, win_p["round_damage"])
    dmg_bonus_l = min(100, lose_p["round_damage"])

    total_win_coins = 300 + prec_bonus + dmg_bonus_w
    total_lose_coins = 200 + dmg_bonus_l

    win_p["coins"] += total_win_coins
    lose_p["coins"] += total_lose_coins

    w_name = "Mago 1 (Branco)" if winner_id == PLAYER_1 else "Mago 2 (Vermelho)"
    state["round_summary"] = (
        f"🏆 **{w_name} venceu a Rodada {state['round']}!**\n\n"
        f"* **Recompensa do Vencedor:** +300 (vitória) + {dmg_bonus_w} (dano) + {prec_bonus} (precisão) = **+{total_win_coins} moedas**\n"
        f"* *{prec_msg}*\n"
        f"* **Recompensa do Desafiante:** +200 (participação) + {dmg_bonus_l} (dano) = **+{total_lose_coins} moedas**"
    )
    state["phase"] = "shop"

    if is_vs_ai:
        ai = state["players"][PLAYER_2]
        ai_options = ["meteor", "portal", "triple", "wall"]
        random.shuffle(ai_options)
        for sp_key in ai_options:
            sp = SPELLS[sp_key]
            if ai["coins"] >= sp["cost"] and ai["inventory"][sp_key] < sp["max_qty"]:
                ai["coins"] -= sp["cost"]
                ai["inventory"][sp_key] += 1
        ai["shop_ready"] = True
# ==========================================
# EXECUÇÃO DA JOGADA DO TURNO
# ==========================================
def execute_turn(state, player_id, spell_key, angle, power, is_vs_ai=False):
    if state["phase"] != "battle" or state["turn"] != player_id:
        return

    attacker = state["players"][player_id]
    defender_id = PLAYER_2 if player_id == PLAYER_1 else PLAYER_1
    defender = state["players"][defender_id]
    direction = 1 if player_id == PLAYER_1 else -1
    p_name = "Mago 1 (Branco)" if player_id == PLAYER_1 else "Mago 2 (Vermelho)"

    if attacker["inventory"][spell_key] <= 0:
        return

    if spell_key != "fireball":
        attacker["inventory"][spell_key] -= 1
    else:
        attacker["fireballs_used"] += 1

    state["trails"] = []
    state["portal_arc"] = None
    log_msg = ""

    # 1. MURALHA DE TERRA
    if spell_key == "wall":
        wx = max(30, min(MAP_W - 30, int(attacker["x"] + direction * 48)))
        wy = state["terrain"][wx]
        attacker["wall_hp"] = 100
        attacker["wall_x"] = wx
        attacker["wall_y"] = wy
        log_msg = f"🪨 {p_name} conjurou uma Muralha de Terra (100 HP de resistência) à sua frente!"

    # 2. PORTAL ASTRAL
    elif spell_key == "portal":
        portal_power = 50
        wall_absorbed = 0
        mag_dmg = 0

        if defender["wall_hp"] > 0:
            wall_absorbed = min(defender["wall_hp"], portal_power)
            defender["wall_hp"] -= wall_absorbed
            mag_dmg = max(0, portal_power - wall_absorbed)
        else:
            mag_dmg = 40

        old_x, old_y = defender["x"], defender["y"]
        shift = random.choice([-45, -30, 30, 45])
        new_x = max(45, min(MAP_W - 45, int(old_x + shift)))
        new_y = state["terrain"][new_x]

        defender["x"] = new_x
        defender["y"] = new_y
        defender["hp"] = max(0, defender["hp"] - mag_dmg)
        attacker["round_damage"] += mag_dmg

        state["portal_arc"] = (old_x, old_y, new_x, new_y)

        if wall_absorbed > 0:
            log_msg = (
                f"🌀 {p_name} abriu um Portal Astral! O muro absorveu {wall_absorbed} de impacto "
                f"e o inimigo sofreu {mag_dmg} de dano ao ser arremessado!"
            )
        else:
            log_msg = f"🌀 {p_name} abriu um Portal Astral sob o rival, arremessando-o e causando {mag_dmg} de dano!"

    # 3. MAGIAS DE PROJÉTIL
    else:
        wind = state["wind"]
        gravity = state["weather"]["gravity"]
        sim = simulate_projectile(state["terrain"], attacker["x"], attacker["y"], angle, power, wind, gravity, direction)

        if spell_key in ["fireball", "meteor"]:
            max_dmg = 35 if spell_key == "fireball" else 60
            blast_r = 34 if spell_key == "fireball" else 62
            crater_d = 24 if spell_key == "fireball" else 48
            spell_label = "Bola de Fogo" if spell_key == "fireball" else "Meteoro Arcano"

            wall_hit = check_wall_interception(sim["path"], defender)
            if wall_hit:
                wx, wy, cut_path = wall_hit
                state["trails"].append({"path": cut_path, "player": player_id, "impact": (wx, wy)})
                dmg, w_dmg, s_dmg = apply_explosion_damage(state, player_id, defender_id, wx, wy, max_dmg, blast_r, crater_d)
                log_msg = f"💥 {spell_label} de {p_name} atingiu a Muralha ({w_dmg} dano no muro, {dmg} no mago)!"
            elif sim["hit"]:
                ix, iy = sim["x"], sim["y"]
                state["trails"].append({"path": sim["path"], "player": player_id, "impact": (ix, iy)})
                dmg, w_dmg, s_dmg = apply_explosion_damage(state, player_id, defender_id, ix, iy, max_dmg, blast_r, crater_d)
                if dmg > 0:
                    log_msg = f"🔥 Acerto! {spell_label} de {p_name} causou {dmg} de dano!"
                elif w_dmg > 0:
                    log_msg = f"🪨 {spell_label} de {p_name} danificou a Muralha inimiga (-{w_dmg} HP)!"
                elif s_dmg > 0:
                    log_msg = f"😬 Opa! {p_name} acertou perto de si mesmo (-{s_dmg} HP)!"
                else:
                    log_msg = f"💨 {spell_label} de {p_name} abriu uma cratera na montanha, mas errou o alvo."
            else:
                state["trails"].append({"path": sim["path"], "player": player_id, "impact": None})
                log_msg = f"🌌 O feitiço de {p_name} voou para fora da arena!"

        elif spell_key == "triple":
            apex_i = sim["apex_idx"]
            apex_x, apex_y = sim["path"][apex_i]
            base_trunk = sim["path"][:apex_i + 1]
            state["trails"].append({"path": base_trunk, "player": player_id, "impact": None})

            total_mag_dmg = 0
            total_wall_dmg = 0
            for spread_angle in [angle - 8, angle, angle + 8]:
                sub_sim = simulate_projectile(
                    state["terrain"], apex_x, apex_y - 18,
                    max(10, min(88, spread_angle)), power * 0.55, wind, gravity, direction
                )
                wall_hit = check_wall_interception(sub_sim["path"], defender)
                if wall_hit:
                    wx, wy, cut_p = wall_hit
                    state["trails"].append({"path": cut_p, "player": player_id, "impact": (wx, wy)})
                    d, wd, _ = apply_explosion_damage(state, player_id, defender_id, wx, wy, 25, 26, 16)
                    total_mag_dmg += d
                    total_wall_dmg += wd
                elif sub_sim["hit"]:
                    ix, iy = sub_sim["x"], sub_sim["y"]
                    state["trails"].append({"path": sub_sim["path"], "player": player_id, "impact": (ix, iy)})
                    d, wd, _ = apply_explosion_damage(state, player_id, defender_id, ix, iy, 25, 26, 16)
                    total_mag_dmg += d
                    total_wall_dmg += wd

            log_msg = (
                f"⚡ Tempestade Tripla de {p_name}! Causou {total_mag_dmg} de dano ao mago "
                f"e {total_wall_dmg} na muralha."
            )

    state["last_log"] = log_msg
    state["last_update"] = time.time()

    if defender["hp"] <= 0:
        finalize_round(state, player_id, is_vs_ai=is_vs_ai)
    elif attacker["hp"] <= 0:
        finalize_round(state, defender_id, is_vs_ai=is_vs_ai)
    else:
        state["turn"] = defender_id
        w_max = state["weather"]["wind_max"]
        delta_w = random.randint(-5, 5)
        state["wind"] = max(-w_max, min(w_max, state["wind"] + delta_w))
# ==========================================
# RENDERIZAÇÃO SVG DA ARENA (ALTO CONTRASTE)
# ==========================================
def render_arena_svg(state):
    terrain = state["terrain"]
    p1 = state["players"][PLAYER_1]
    p2 = state["players"][PLAYER_2]

    pts = [f"0,{MAP_H}"]
    line_pts = []
    for x in range(0, MAP_W, 2):
        sy = MAP_H - terrain[x]
        pts.append(f"{x},{sy:.1f}")
        line_pts.append(f"{x},{sy:.1f}")
    pts.append(f"{MAP_W - 1},{MAP_H - terrain[-1]:.1f}")
    pts.append(f"{MAP_W},{MAP_H}")
    poly_str = " ".join(pts)
    line_str = " ".join(line_pts)

    stars_svg = ""
    rng = random.Random(state["round"] * 99)
    for _ in range(38):
        sx = rng.randint(15, MAP_W - 15)
        sy = rng.randint(15, 190)
        sr = rng.choice([1.0, 1.4, 1.8])
        stars_svg += f'<circle cx="{sx}" cy="{sy}" r="{sr}" fill="#cbd5e1" opacity="0.55" />'

    trails_svg = ""
    for tr in state["trails"]:
        t_color = "#ffffff" if tr["player"] == PLAYER_1 else "#ff595e"
        t_pts = " ".join([f"{px:.1f},{(MAP_H - py):.1f}" for px, py in tr["path"]])
        trails_svg += (
            f'<polyline points="{t_pts}" fill="none" stroke="{t_color}" '
            f'stroke-width="2.5" stroke-dasharray="6,5" opacity="0.9" />'
        )
        if tr["impact"]:
            ix, iy = tr["impact"]
            isy = MAP_H - iy
            trails_svg += f'<circle cx="{ix:.1f}" cy="{isy:.1f}" r="14" fill="{t_color}" opacity="0.35" />'
            trails_svg += f'<circle cx="{ix:.1f}" cy="{isy:.1f}" r="6" fill="#fde047" />'

    portal_svg = ""
    if state["portal_arc"]:
        ox, oy, nx, ny = state["portal_arc"]
        soy, sny = MAP_H - oy, MAP_H - ny
        mid_x = (ox + nx) / 2
        mid_y = min(soy, sny) - 110
        portal_svg = (
            f'<path d="M {ox} {soy} Q {mid_x} {mid_y} {nx} {sny}" fill="none" '
            f'stroke="#c084fc" stroke-width="3" stroke-dasharray="7,5" />'
            f'<ellipse cx="{ox}" cy="{soy}" rx="16" ry="6" fill="#a855f7" opacity="0.85" />'
            f'<ellipse cx="{nx}" cy="{sny}" rx="16" ry="6" fill="#38bdf8" opacity="0.85" />'
        )

    walls_svg = ""
    for pid, w_color in [(PLAYER_1, "#e2e8f0"), (PLAYER_2, "#fca5a5")]:
        pl = state["players"][pid]
        if pl["wall_hp"] > 0:
            wx = pl["wall_x"]
            wy = MAP_H - pl["wall_y"]
            w_height = max(24, int(68 * (pl["wall_hp"] / 100.0)))
            walls_svg += (
                f'<rect x="{wx - 8}" y="{wy - w_height}" width="16" height="{w_height}" '
                f'rx="3" fill="#475569" stroke="{w_color}" stroke-width="2" />'
                f'<text x="{wx}" y="{wy - w_height - 6}" fill="#38bdf8" font-size="11" '
                f'font-weight="bold" text-anchor="middle">{pl["wall_hp"]}</text>'
            )

    def draw_wizard(pl, fill_col, stroke_col, orb_col, symbol, facing):
        wx = pl["x"]
        wy = MAP_H - pl["y"]
        staff_x = wx + (13 * facing)
        return (
            f'<g>'
            f'<polygon points="{wx - 11},{wy} {wx + 11},{wy} {wx},{wy - 26}" fill="{fill_col}" stroke="{stroke_col}" stroke-width="2" />'
            f'<circle cx="{wx}" cy="{wy - 28}" r="7" fill="{fill_col}" stroke="{stroke_col}" stroke-width="2" />'
            f'<polygon points="{wx - 10},{wy - 32} {wx + 10},{wy - 32} {wx},{wy - 48}" fill="{fill_col}" stroke="{stroke_col}" stroke-width="2" />'
            f'<line x1="{staff_x}" y1="{wy}" x2="{staff_x}" y2="{wy - 34}" stroke="#cbd5e1" stroke-width="2.5" />'
            f'<circle cx="{staff_x}" cy="{wy - 36}" r="4.5" fill="{orb_col}" />'
            f'<text x="{wx}" y="{wy - 54}" fill="{fill_col}" font-size="13" font-weight="900" text-anchor="middle">{symbol}</text>'
            f'</g>'
        )

    wiz1_svg = draw_wizard(p1, "#ffffff", "#0f172a", "#38bdf8", "✕", 1)
    wiz2_svg = draw_wizard(p2, "#ff4b4b", "#450a0a", "#fde047", "●", -1)

    svg_code = (
        f'<div class="arena-wrapper">'
        f'<svg viewBox="0 0 {MAP_W} {MAP_H}" width="100%" style="display:block;">'
        f'<defs>'
        f'<linearGradient id="skyGrad" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#070a12" />'
        f'<stop offset="100%" stop-color="#131c31" />'
        f'</linearGradient>'
        f'<linearGradient id="earthGrad" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="#27364f" />'
        f'<stop offset="100%" stop-color="#111827" />'
        f'</linearGradient>'
        f'</defs>'
        f'<rect width="{MAP_W}" height="{MAP_H}" fill="url(#skyGrad)" />'
        f'{stars_svg}'
        f'{trails_svg}'
        f'{portal_svg}'
        f'<polygon points="{poly_str}" fill="url(#earthGrad)" />'
        f'<polyline points="{line_str}" fill="none" stroke="#94a3b8" stroke-width="2.5" />'
        f'{walls_svg}'
        f'{wiz1_svg}'
        f'{wiz2_svg}'
        f'</svg>'
        f'</div>'
    )
    st.markdown(svg_code, unsafe_allow_html=True)

# ==========================================
# COMPONENTES DE INTERFACE (HUD & LOJA)
# ==========================================
def render_street_fighter_hud(state, is_vs_ai):
    p1 = state["players"][PLAYER_1]
    p2 = state["players"][PLAYER_2]
    p2_title = "🤖 Mago 2 (Vermelho ●)" if is_vs_ai else "🔴 Mago 2 (Vermelho ●)"

    wind = state["wind"]
    if wind < 0:
        wind_str = f"⬅️ Vento {abs(wind)}"
    elif wind > 0:
        wind_str = f"Vento {wind} ➡️"
    else:
        wind_str = "🎯 Sem Vento (0)"

    p1_wall_html = ""
    if p1["wall_hp"] > 0:
        p1_wall_html = f'<div class="wall-bar-outer"><div class="wall-bar-fill" style="width:{p1["wall_hp"]}%; float:right;"></div></div>'

    p2_wall_html = ""
    if p2["wall_hp"] > 0:
        p2_wall_html = f'<div class="wall-bar-outer"><div class="wall-bar-fill" style="width:{p2["wall_hp"]}%; float:left;"></div></div>'

    hud_html = (
        f'<div class="sf-hud">'
        f'<div class="hud-player">'
        f'<div class="hud-header-p1">'
        f'<span>⚪ Mago 1 (Branco ✕)</span>'
        f'<span>💰 {p1["coins"]} | ❤️ {p1["hp"]}%</span>'
        f'</div>'
        f'<div class="hp-bar-outer">'
        f'<div class="hp-bar-p1" style="width: {p1["hp"]}%;"></div>'
        f'</div>'
        f'{p1_wall_html}'
        f'</div>'
        f'<div class="hud-center">'
        f'<div class="hud-score">{state["scores"][PLAYER_1]} 🆚 {state["scores"][PLAYER_2]}</div>'
        f'<div class="hud-wind">{wind_str}</div>'
        f'<div class="hud-weather">R{state["round"]} • {state["weather"]["name"]}</div>'
        f'</div>'
        f'<div class="hud-player">'
        f'<div class="hud-header-p2">'
        f'<span>❤️ {p2["hp"]}% | 💰 {p2["coins"]}</span>'
        f'<span>{p2_title}</span>'
        f'</div>'
        f'<div class="hp-bar-outer">'
        f'<div class="hp-bar-p2" style="width: {p2["hp"]}%;"></div>'
        f'</div>'
        f'{p2_wall_html}'
        f'</div>'
        f'</div>'
    )
    st.markdown(hud_html, unsafe_allow_html=True)
def render_shop_phase(state, game_mode, my_player):
    st.success(state["round_summary"])
    st.subheader("📖 Loja do Grimório — Prepare-se para a Próxima Rodada")

    is_online = (game_mode == "🌐 Online (Com Amigo)")
    is_vs_ai = (game_mode == "🤖 Contra o Computador")

    shoppers = [my_player] if is_online else ([PLAYER_1] if is_vs_ai else [PLAYER_1, PLAYER_2])

    cols = st.columns(len(shoppers))
    for idx, pid in enumerate(shoppers):
        p = state["players"][pid]
        p_label = "⚪ Mago 1 (Branco ✕)" if pid == PLAYER_1 else "🔴 Mago 2 (Vermelho ●)"

        with cols[idx]:
            st.markdown(f"### {p_label}")
            st.markdown(f"**Saldo disponível:** `💰 {p['coins']} moedas`")

            for sp_key in ["wall", "triple", "portal", "meteor"]:
                sp = SPELLS[sp_key]
                owned = p["inventory"][sp_key]
                can_buy = (p["coins"] >= sp["cost"]) and (owned < sp["max_qty"]) and (not p["shop_ready"])

                c_info, c_btn = st.columns([3, 1])
                with c_info:
                    st.markdown(f"**{sp['name']}** (`💰 {sp['cost']}`) — Na mochila: **{owned}/{sp['max_qty']}**")
                    st.caption(sp["desc"])
                with c_btn:
                    if st.button("Comprar", key=f"buy_{pid}_{sp_key}", disabled=not can_buy, use_container_width=True):
                        p["coins"] -= sp["cost"]
                        p["inventory"][sp_key] += 1
                        state["last_update"] = time.time()
                        st.rerun()

            st.divider()
            if p["shop_ready"]:
                st.info("✅ Pronto! Aguardando o outro mago finalizar as compras...")
            else:
                if st.button(f"⚔️ Pronto para Rodada {state['round'] + 1}!", key=f"ready_{pid}", type="primary", use_container_width=True):
                    p["shop_ready"] = True
                    state["last_update"] = time.time()
                    st.rerun()

    if state["players"][PLAYER_1]["shop_ready"] and state["players"][PLAYER_2]["shop_ready"]:
        state["round"] += 1
        setup_round_arena(state, first_round=False)
        st.rerun()

# ==========================================
# FUNÇÃO PRINCIPAL (MAIN)
# ==========================================
def main():
    inject_custom_css()

    if "local_match" not in st.session_state:
        st.session_state.local_match = create_new_match_state()

    with st.sidebar:
        st.header("⚙️ Configurações")
        game_mode = st.radio(
            "Modo de Jogo:",
            [
                "🌐 Online (Com Amigo)",
                "🤖 Contra o Computador",
                "👥 2 Jogadores (Mesmo PC)"
            ]
        )

        room_code = "MAGOS1"
        my_player = PLAYER_1
        difficulty = "Médio"

        if game_mode == "🌐 Online (Com Amigo)":
            st.info("Envie o link e o código da sala para seu amigo.")
            room_code = st.text_input("🔑 Código da Sala:", value="MAGOS1", max_chars=15).strip().upper() or "MAGOS1"
            p_choice = st.radio("Seu Mago na Sala:", ["⚪ Mago 1 (Branco ✕)", "🔴 Mago 2 (Vermelho ●)"])
            my_player = PLAYER_1 if "Mago 1" in p_choice else PLAYER_2
        elif game_mode == "🤖 Contra o Computador":
            difficulty = st.select_slider("Dificuldade da IA:", options=["Fácil", "Médio", "Difícil"], value="Médio")

        st.divider()
        st.markdown("**🌦️ Clima Atual da Arena:**")
        active_preview = get_or_create_room(room_code) if game_mode == "🌐 Online (Com Amigo)" else st.session_state.local_match
        st.caption(f"{active_preview['weather']['name']}: {active_preview['weather']['desc']}")

        st.divider()
        if st.button("🔄 Nova Guerra (Zerar Tudo)", use_container_width=True):
            if game_mode == "🌐 Online (Com Amigo)":
                reset_online_room(room_code)
            else:
                st.session_state.local_match = create_new_match_state()
            st.rerun()

    st.markdown('<div class="game-title">DUELO DE MAGOS: GUERRA DOS ELEMENTOS</div>', unsafe_allow_html=True)
    if game_mode == "🌐 Online (Com Amigo)":
        role_txt = "Mago 1 (Branco ✕)" if my_player == PLAYER_1 else "Mago 2 (Vermelho ●)"
        st.markdown(f'<div class="game-subtitle">Sala Online: <b>{room_code}</b> • Você controla: <b>{role_txt}</b></div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="game-subtitle">Calcule o vento e a gravidade, destrua o terreno e domine a arena</div>', unsafe_allow_html=True)

    refresh_sec = 2 if game_mode == "🌐 Online (Com Amigo)" else None

    @st.fragment(run_every=refresh_sec)
    def game_loop():
        state = get_or_create_room(room_code) if game_mode == "🌐 Online (Com Amigo)" else st.session_state.local_match
        is_vs_ai = (game_mode == "🤖 Contra o Computador")
        is_online = (game_mode == "🌐 Online (Com Amigo)")

        render_street_fighter_hud(state, is_vs_ai)

        if state["phase"] == "shop":
            render_shop_phase(state, game_mode, my_player)
            return

        # Fase de Batalha
        st.markdown(f'<div class="log-banner">{state["last_log"]}</div>', unsafe_allow_html=True)
        render_arena_svg(state)

        st.write("")
        current_turn = state["turn"]
        turn_name = "Mago 1 (Branco ✕)" if current_turn == PLAYER_1 else "Mago 2 (Vermelho ●)"

        is_locked = (is_vs_ai and current_turn == PLAYER_2) or (is_online and current_turn != my_player)

        if is_locked:
            st.info(f"⏳ Aguardando a jogada de **{turn_name}**...")
        else:
            active_p = state["players"][current_turn]
            st.markdown(f"### 🎯 Turno de **{turn_name}**")

            available_spells = []
            for sp_k, sp_info in SPELLS.items():
                qty = active_p["inventory"][sp_k]
                if qty > 0:
                    qty_label = "∞" if sp_k == "fireball" else f"{qty}x"
                    available_spells.append((sp_k, f"{sp_info['name']} ({qty_label})"))

            c_spell, c_ang, c_pwr, c_fire = st.columns([2.2, 2, 2, 1.3])

            with c_spell:
                selected_label = st.selectbox(
                    "Magia:",
                    [lbl for _, lbl in available_spells],
                    key=f"spell_sel_{current_turn}_{state['round']}"
                )
                selected_key = next(k for k, lbl in available_spells if lbl == selected_label)
                spell_obj = SPELLS[selected_key]

            with c_ang:
                angle = st.slider(
                    "📐 Ângulo (°):",
                    min_value=10, max_value=88, value=55,
                    disabled=not spell_obj["targeted"],
                    key=f"ang_{current_turn}_{state['round']}"
                )

            with c_pwr:
                power = st.slider(
                    "⚡ Força:",
                    min_value=10, max_value=100, value=65,
                    disabled=not spell_obj["targeted"],
                    key=f"pwr_{current_turn}_{state['round']}"
                )

            with c_fire:
                st.write("")
                st.write("")
                btn_txt = "🔥 LANÇAR!" if spell_obj["targeted"] else "✨ CONJURAR!"
                if st.button(btn_txt, type="primary", use_container_width=True):
                    execute_turn(state, current_turn, selected_key, angle, power, is_vs_ai=is_vs_ai)
                    st.rerun()

            st.caption(f"ℹ️ {spell_obj['desc']}")

        # Turno Automático da IA
        if is_vs_ai and state["phase"] == "battle" and state["turn"] == PLAYER_2:
            with st.spinner("🤖 Mago 2 (IA) calculando o feitiço..."):
                time.sleep(0.6)
                ai_spell, ai_ang, ai_pwr = compute_ai_shot(state, difficulty)
                execute_turn(state, PLAYER_2, ai_spell, ai_ang, ai_pwr, is_vs_ai=True)
                st.rerun()

    game_loop()

if __name__ == "__main__":
    main()
