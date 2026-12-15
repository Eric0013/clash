# /// script
# dependencies = [
#   "pygame-ce",
#   "numpy",
# ]
# ///

import asyncio
import numpy as np
import pygame
import ctypes
import json
import math
import os
import random
import sys
from collections import deque

os.environ["SDL_VIDEO_CENTERED"] = "1"
if sys.platform == "win32":
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

# ==========================================
# 1. 視窗、路徑與 14 張卡片設定
# ==========================================
WIDTH, HEIGHT = 460, 720
TOP_BAR_H = 42
NAV_BAR_H = 64
ARENA_TOP = 38
ARENA_BOTTOM = 562
RIVER_Y = 300
LEFT_BRIDGE_X = 115
RIGHT_BRIDGE_X = 345
BRIDGE_W = 56
FPS = 60
MATCH_DURATION = 180.0

MODEL_PATH = "clash_ai_model.npz"
SAVE_PATH = "player_save.json"

RARITY_COLORS = {
    "common": ((135, 195, 245), (55, 100, 150)),
    "rare": ((255, 168, 55), (175, 90, 20)),
    "epic": ((205, 85, 255), (115, 35, 175)),
    "legendary": ((255, 225, 95), (90, 215, 235)),
}

CARDS = [
    {
        "id": "megaknight", "name": "超級騎士", "cost": 7, "type": "troop", "rarity": "legendary",
        "hp": 3300, "dmg": 230, "range": 26, "speed": 50, "hit_speed": 1.6,
        "count": 1, "flying": False, "targets": "ground", "splash": 42,
        "radius": 18, "color": (85, 75, 115), "desc": "落地重擊"
    },
    {
        "id": "log", "name": "滾木", "cost": 2, "type": "spell", "rarity": "legendary",
        "hp": 0, "dmg": 260, "range": 0, "speed": 260, "hit_speed": 0,
        "count": 1, "flying": False, "targets": "ground", "splash": 48,
        "radius": 48, "color": (165, 105, 55), "desc": "滾動碾壓"
    },
    {
        "id": "hog", "name": "野豬騎士", "cost": 4, "type": "troop", "rarity": "rare",
        "hp": 1250, "dmg": 230, "range": 24, "speed": 90, "hit_speed": 1.5,
        "count": 1, "flying": False, "targets": "building", "splash": 0,
        "radius": 13, "color": (195, 95, 65), "desc": "跳河拆塔"
    },
    {
        "id": "minipekka", "name": "迷你皮卡", "cost": 4, "type": "troop", "rarity": "rare",
        "hp": 980, "dmg": 480, "range": 24, "speed": 70, "hit_speed": 1.6,
        "count": 1, "flying": False, "targets": "ground", "splash": 0,
        "radius": 13, "color": (75, 105, 215), "desc": "坦克殺手"
    },
    {
        "id": "fireball", "name": "火球術", "cost": 4, "type": "spell", "rarity": "rare",
        "hp": 0, "dmg": 490, "range": 0, "speed": 390, "hit_speed": 0,
        "count": 1, "flying": True, "targets": "all", "splash": 62,
        "radius": 62, "color": (255, 110, 30), "desc": "範圍高傷"
    },
    {
        "id": "dragon", "name": "飛龍寶寶", "cost": 4, "type": "troop", "rarity": "epic",
        "hp": 890, "dmg": 130, "range": 96, "speed": 60, "hit_speed": 1.4,
        "count": 1, "flying": True, "targets": "all", "splash": 35,
        "radius": 14, "color": (85, 210, 165), "desc": "飛行濺射"
    },
    {
        "id": "archers", "name": "弓箭手", "cost": 3, "type": "troop", "rarity": "common",
        "hp": 265, "dmg": 90, "range": 122, "speed": 58, "hit_speed": 1.0,
        "count": 2, "flying": False, "targets": "all", "splash": 0,
        "radius": 9, "color": (225, 95, 165), "desc": "雙體對空"
    },
    {
        "id": "cannon", "name": "加農砲", "cost": 3, "type": "building", "rarity": "common",
        "hp": 760, "dmg": 140, "range": 132, "speed": 0, "hit_speed": 0.85,
        "count": 1, "flying": False, "targets": "ground", "splash": 0,
        "radius": 15, "color": (115, 125, 140), "lifetime": 30.0, "desc": "防禦建築"
    },
    {
        "id": "knight", "name": "騎士", "cost": 3, "type": "troop", "rarity": "common",
        "hp": 1200, "dmg": 145, "range": 24, "speed": 54, "hit_speed": 1.1,
        "count": 1, "flying": False, "targets": "ground", "splash": 0,
        "radius": 13, "color": (70, 150, 230), "desc": "半坦近戰"
    },
    {
        "id": "giant", "name": "巨人", "cost": 5, "type": "troop", "rarity": "rare",
        "hp": 2750, "dmg": 200, "range": 26, "speed": 37, "hit_speed": 1.5,
        "count": 1, "flying": False, "targets": "building", "splash": 0,
        "radius": 18, "color": (215, 145, 75), "desc": "坦克拆塔"
    },
    {
        "id": "wizard", "name": "法師", "cost": 5, "type": "troop", "rarity": "rare",
        "hp": 560, "dmg": 215, "range": 132, "speed": 54, "hit_speed": 1.4,
        "count": 1, "flying": False, "targets": "all", "splash": 38,
        "radius": 12, "color": (160, 80, 230), "desc": "遠程清場"
    },
    {
        "id": "skarmy", "name": "骷髏軍團", "cost": 3, "type": "troop", "rarity": "epic",
        "hp": 75, "dmg": 65, "range": 18, "speed": 76, "hit_speed": 1.0,
        "count": 8, "flying": False, "targets": "ground", "splash": 0,
        "radius": 7, "color": (230, 230, 238), "desc": "極致人海"
    },
    {
        "id": "goblins", "name": "哥布林幫", "cost": 3, "type": "troop", "rarity": "common",
        "hp": 175, "dmg": 92, "range": 20, "speed": 84, "hit_speed": 1.0,
        "count": 4, "flying": False, "targets": "ground", "splash": 0,
        "radius": 8, "color": (60, 195, 80), "desc": "高速人海"
    },
    {
        "id": "arrows", "name": "萬箭齊發", "cost": 3, "type": "spell", "rarity": "common",
        "hp": 0, "dmg": 245, "range": 0, "speed": 480, "hit_speed": 0,
        "count": 1, "flying": True, "targets": "all", "splash": 94,
        "radius": 94, "color": (235, 200, 60), "desc": "大範圍清"
    },
]

# ==========================================
# 2. 玩家存檔 (5 組自訂牌組、獎盃、金幣)
# ==========================================
class PlayerProfile:
    def __init__(self):
        self.trophies = 1000
        self.gold = 12500
        self.active_slot = 0
        self.decks = [
            [0, 1, 2, 3, 4, 5, 6, 7],   # 牌組 1: 超騎野豬流
            [9, 10, 8, 6, 13, 4, 11, 7], # 牌組 2: 巨人法師流
            [2, 1, 8, 6, 12, 4, 7, 13],  # 牌組 3: 速轉野豬流
            [0, 5, 3, 11, 1, 4, 6, 12],  # 牌組 4: 超騎飛龍流
            [9, 3, 5, 10, 1, 13, 12, 7], # 牌組 5: 均衡推進流
        ]
        self.load()

    @property
    def current_deck(self):
        return self.decks[self.active_slot]

    def avg_elixir(self):
        return sum(CARDS[i]["cost"] for i in self.current_deck) / 8.0

    def swap_card(self, deck_pos, new_card_idx):
        if new_card_idx in self.current_deck:
            old_pos = self.current_deck.index(new_card_idx)
            self.current_deck[old_pos], self.current_deck[deck_pos] = (
                self.current_deck[deck_pos], self.current_deck[old_pos]
            )
        else:
            self.current_deck[deck_pos] = new_card_idx
        self.save()

    def randomize_deck(self):
        self.decks[self.active_slot] = random.sample(range(len(CARDS)), 8)
        self.save()

    def save(self):
        data = {
            "trophies": self.trophies,
            "gold": self.gold,
            "active_slot": self.active_slot,
            "decks": self.decks,
        }
        try:
            with open(SAVE_PATH, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def load(self):
        if not os.path.exists(SAVE_PATH):
            return
        try:
            with open(SAVE_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.trophies = int(data.get("trophies", 1000))
            self.gold = int(data.get("gold", 12500))
            self.active_slot = int(data.get("active_slot", 0)) % 5
            decks = data.get("decks", [])
            if len(decks) == 5 and all(len(d) == 8 for d in decks):
                self.decks = [[c % len(CARDS) for c in d] for d in decks]
        except Exception:
            pass

# ==========================================
# 3. 遊戲實體與戰場模擬引擎
# ==========================================
def dist(x1, y1, x2, y2):
    return math.hypot(x2 - x1, y2 - y1)

class Tower:
    def __init__(self, team, kind, x, y):
        self.team = team
        self.kind = kind
        self.x, self.y = float(x), float(y)
        self.is_king = (kind == "king")
        self.max_hp = 3600.0 if self.is_king else 2200.0
        self.hp = self.max_hp
        self.dmg = 95.0 if self.is_king else 82.0
        self.range = 152.0 if self.is_king else 142.0
        self.hit_speed = 0.9 if self.is_king else 0.8
        self.cooldown = 0.0
        self.radius = 24 if self.is_king else 19
        self.active = not self.is_king
        self.is_building = True
        self.flying = False
        self.alive = True
        self.hit_flash = 0.0

class Unit:
    def __init__(self, team, card, x, y):
        self.team = team
        self.card = card
        self.x, self.y = float(x), float(y)
        self.max_hp = float(card["hp"])
        self.hp = self.max_hp
        self.dmg = float(card["dmg"])
        self.range = float(card["range"])
        self.speed = float(card["speed"])
        self.hit_speed = float(card["hit_speed"])
        self.deploy_timer = 0.6
        self.cooldown = 0.15
        self.flying = card["flying"]
        self.targets = card["targets"]
        self.splash = card["splash"]
        self.radius = card["radius"]
        self.is_building = (card["type"] == "building")
        self.lifetime = card.get("lifetime", 0.0)
        self.alive = True
        self.hit_flash = 0.0

class Projectile:
    def __init__(self, team, x, y, tx, ty, dmg, speed, splash=0, target_obj=None,
                 is_spell=False, is_log=False, color=(255, 230, 120)):
        self.team = team
        self.x, self.y = float(x), float(y)
        self.tx, self.ty = float(tx), float(ty)
        self.dmg = float(dmg)
        self.speed = float(speed)
        self.splash = splash
        self.target_obj = target_obj
        self.is_spell = is_spell
        self.is_log = is_log
        self.hit_ids = set()
        self.color = color
        self.alive = True

class Effect:
    def __init__(self, x, y, radius, color, duration=0.35, text=None):
        self.x, self.y = x, y
        self.radius = radius
        self.color = color
        self.duration = duration
        self.timer = duration
        self.text = text

class ClashEnv:
    def __init__(self, deck0=None, deck1=None):
        self.reset(deck0, deck1)

    def reset(self, deck0=None, deck1=None):
        self.time_left = MATCH_DURATION
        self.elixir = [5.0, 5.0]
        self.units = []
        self.projectiles = []
        self.effects = []
        self.shake_timer = 0.0
        self.towers = [
            Tower(0, "left", LEFT_BRIDGE_X, 466),
            Tower(0, "right", RIGHT_BRIDGE_X, 466),
            Tower(0, "king", WIDTH / 2, 518),
            Tower(1, "left", LEFT_BRIDGE_X, 134),
            Tower(1, "right", RIGHT_BRIDGE_X, 134),
            Tower(1, "king", WIDTH / 2, 82),
        ]
        d0 = list(deck0) if deck0 is not None else random.sample(range(len(CARDS)), 8)
        d1 = list(deck1) if deck1 is not None else random.sample(range(len(CARDS)), 8)
        random.shuffle(d0)
        random.shuffle(d1)
        self.hands = [d0[:4], d1[:4]]
        self.queues = [deque(d0[4:]), deque(d1[4:])]

        self.done = False
        self.winner = None
        self.step_rewards = [0.0, 0.0]
        return self

    def get_towers(self, team):
        return [t for t in self.towers if t.team == team]

    def get_crowns(self, team):
        enemy_towers = self.get_towers(1 - team)
        king = [t for t in enemy_towers if t.is_king][0]
        if not king.alive:
            return 3
        return sum(1 for t in enemy_towers if not t.alive)

    def can_deploy_pos(self, team, card, x, y):
        if not (20 <= x <= WIDTH - 20 and ARENA_TOP + 14 <= y <= ARENA_BOTTOM - 14):
            return False
        if card["type"] == "spell" and card["id"] != "log":
            return True

        enemy_towers = {t.kind: t for t in self.get_towers(1 - team)}
        left_down = not enemy_towers["left"].alive
        right_down = not enemy_towers["right"].alive

        if team == 0:
            if y >= RIVER_Y + 18:
                return True
            if left_down and x < WIDTH / 2 and y >= 190:
                return True
            if right_down and x >= WIDTH / 2 and y >= 190:
                return True
            return False
        else:
            if y <= RIVER_Y - 18:
                return True
            if left_down and x < WIDTH / 2 and y <= 410:
                return True
            if right_down and x >= WIDTH / 2 and y <= 410:
                return True
            return False

    def play_card(self, team, hand_idx, x, y):
        if self.done or hand_idx < 0 or hand_idx >= 4:
            return False
        card_idx = self.hands[team][hand_idx]
        card = CARDS[card_idx]
        if self.elixir[team] < card["cost"]:
            return False
        if not self.can_deploy_pos(team, card, x, y):
            return False

        self.elixir[team] -= card["cost"]
        if card["id"] == "log":
            dest_y = max(ARENA_TOP + 18, y - 165) if team == 0 else min(ARENA_BOTTOM - 18, y + 165)
            self.projectiles.append(
                Projectile(team, x, y, x, dest_y, card["dmg"], card["speed"],
                           splash=card["splash"], is_spell=True, is_log=True, color=card["color"])
            )
        elif card["type"] == "spell":
            king = [t for t in self.get_towers(team) if t.is_king][0]
            self.projectiles.append(
                Projectile(team, king.x, king.y, x, y, card["dmg"], card["speed"],
                           splash=card["splash"], is_spell=True, color=card["color"])
            )
        else:
            cnt = card["count"]
            for i in range(cnt):
                ang = (2 * math.pi * i / cnt) if cnt > 1 else 0
                spread = 14 if cnt <= 4 else 21
                ux = max(24, min(WIDTH - 24, x + math.cos(ang) * spread))
                uy = max(ARENA_TOP + 18, min(ARENA_BOTTOM - 18, y + math.sin(ang) * spread))
                self.units.append(Unit(team, card, ux, uy))
            # 超級騎士落地重擊！
            if card["id"] == "megaknight":
                self.shake_timer = max(self.shake_timer, 0.25)
                self.effects.append(Effect(x, y, 54, (220, 140, 255), 0.4))
                enemy = 1 - team
                for u in self.units:
                    if u.alive and u.team == enemy and not u.flying and dist(x, y, u.x, u.y) <= 58 + u.radius:
                        self._damage_entity(team, u, 360)
            else:
                self.effects.append(Effect(x, y, 22, (255, 255, 255), 0.22))

        self.queues[team].append(card_idx)
        self.hands[team][hand_idx] = self.queues[team].popleft()
        return True

    def _damage_entity(self, attacker_team, target, dmg, is_spell=False):
        if not target.alive:
            return
        actual_dmg = dmg * 0.35 if (is_spell and isinstance(target, Tower)) else dmg
        target.hp -= actual_dmg
        target.hit_flash = 0.12

        if isinstance(target, Tower):
            ratio = actual_dmg / 1000.0
            self.step_rewards[attacker_team] += ratio * 1.5
            self.step_rewards[target.team] -= ratio * 1.5
            if target.is_king:
                target.active = True
            if actual_dmg >= 140:
                self.effects.append(Effect(target.x, target.y - 18, 0, (255, 235, 110), 0.5, f"-{int(actual_dmg)}"))
            if target.hp <= 0:
                target.hp = 0
                target.alive = False
                self.shake_timer = 0.35
                self.effects.append(Effect(target.x, target.y, 48, (255, 165, 45), 0.65))
                if target.is_king:
                    self.done = True
                    self.winner = attacker_team
                    self.step_rewards[attacker_team] += 15.0
                    self.step_rewards[target.team] -= 15.0
                else:
                    self.step_rewards[attacker_team] += 5.0
                    self.step_rewards[target.team] -= 5.0
                    for t in self.get_towers(target.team):
                        if t.is_king:
                            t.active = True
        else:
            if target.hp <= 0:
                target.hp = 0
                target.alive = False
                val = target.card["cost"] / max(1, target.card["count"]) * 0.15
                self.step_rewards[attacker_team] += val
                self.step_rewards[target.team] -= val * 0.5

    def _find_target(self, entity):
        enemy_team = 1 - entity.team
        candidates = []
        if isinstance(entity, Tower):
            for u in self.units:
                if u.alive and u.team == enemy_team and dist(entity.x, entity.y, u.x, u.y) <= entity.range + u.radius:
                    candidates.append(u)
            return min(candidates, key=lambda o: dist(entity.x, entity.y, o.x, o.y)) if candidates else None

        aggro_range = 152.0 if not entity.is_building else entity.range
        if entity.targets != "building":
            for u in self.units:
                if not u.alive or u.team != enemy_team:
                    continue
                if entity.targets == "ground" and u.flying:
                    continue
                if dist(entity.x, entity.y, u.x, u.y) - u.radius <= max(aggro_range, entity.range):
                    candidates.append(u)

        if entity.targets == "building":
            for u in self.units:
                if u.alive and u.team == enemy_team and u.is_building and dist(entity.x, entity.y, u.x, u.y) <= 185:
                    candidates.append(u)

        if candidates:
            chosen = min(candidates, key=lambda o: dist(entity.x, entity.y, o.x, o.y))
            # 若敵方單位躲在防禦塔後方，先攻擊擋住行進路線的塔，
            # 避免角色為了追逐後方單位而直接穿過塔身。
            if not entity.is_building and not entity.flying:
                vx, vy = chosen.x - entity.x, chosen.y - entity.y
                seg_len2 = vx * vx + vy * vy
                if seg_len2 > 1e-6:
                    blocking_towers = []
                    for tower in self.get_towers(enemy_team):
                        if not tower.alive:
                            continue
                        t = ((tower.x - entity.x) * vx + (tower.y - entity.y) * vy) / seg_len2
                        if 0.0 < t < 1.0:
                            px = entity.x + t * vx
                            py = entity.y + t * vy
                            perpendicular = math.hypot(tower.x - px, tower.y - py)
                            if perpendicular < tower.radius + entity.radius + 5:
                                blocking_towers.append((t, tower))
                    if blocking_towers:
                        return min(blocking_towers, key=lambda item: item[0])[1]
            return chosen
        if entity.is_building:
            return None
        enemy_towers = [t for t in self.get_towers(enemy_team) if t.alive]
        return min(enemy_towers, key=lambda t: dist(entity.x, entity.y, t.x, t.y)) if enemy_towers else None

    def step(self, dt):
        if self.done:
            return

        self.time_left -= dt
        self.shake_timer = max(0.0, self.shake_timer - dt)
        elixir_rate = 0.72 if self.time_left <= 60.0 else 0.36
        for team in (0, 1):
            if self.elixir[team] >= 9.95:
                self.step_rewards[team] -= 0.02 * dt
            self.elixir[team] = min(10.0, self.elixir[team] + elixir_rate * dt)

        for t in self.towers:
            t.hit_flash = max(0.0, t.hit_flash - dt)
            if not t.alive or not t.active:
                continue
            t.cooldown = max(0.0, t.cooldown - dt)
            if t.cooldown <= 0:
                target = self._find_target(t)
                if target:
                    self.projectiles.append(
                        Projectile(t.team, t.x, t.y, target.x, target.y, t.dmg, 340,
                                   target_obj=target, color=(120, 215, 255) if t.team == 0 else (255, 115, 115))
                    )
                    t.cooldown = t.hit_speed

        for u in self.units:
            if not u.alive:
                continue
            u.hit_flash = max(0.0, u.hit_flash - dt)
            if u.deploy_timer > 0:
                u.deploy_timer = max(0.0, u.deploy_timer - dt)
                continue
            if u.is_building and u.lifetime > 0:
                u.hp -= (u.max_hp / u.lifetime) * dt
                if u.hp <= 0:
                    u.alive = False
                    continue

            u.cooldown = max(0.0, u.cooldown - dt)
            target = self._find_target(u)
            if not target:
                continue

            d = dist(u.x, u.y, target.x, target.y)
            if d <= u.range + target.radius:
                if u.cooldown <= 0:
                    if u.range > 40:
                        self.projectiles.append(
                            Projectile(u.team, u.x, u.y, target.x, target.y, u.dmg, 320,
                                       splash=u.splash, target_obj=target, color=u.card["color"])
                        )
                    else:
                        if u.splash > 0:  # 近戰範圍傷 (超級騎士)
                            self.effects.append(Effect(target.x, target.y, u.splash, (210, 175, 255), 0.2))
                            enemy_team = 1 - u.team
                            for eu in self.units:
                                if eu.alive and eu.team == enemy_team and not eu.flying:
                                    if dist(target.x, target.y, eu.x, eu.y) <= u.splash + eu.radius:
                                        self._damage_entity(u.team, eu, u.dmg)
                            if isinstance(target, Tower):
                                self._damage_entity(u.team, target, u.dmg)
                        else:
                            self._damage_entity(u.team, target, u.dmg)
                    u.cooldown = u.hit_speed
            elif not u.is_building:
                dest_x, dest_y = target.x, target.y
                can_cross = u.flying or u.card["id"] == "hog"
                if not can_cross:
                    bx = LEFT_BRIDGE_X if abs(u.x - LEFT_BRIDGE_X) < abs(u.x - RIGHT_BRIDGE_X) else RIGHT_BRIDGE_X
                    aligned_x = abs(u.x - bx) <= 12
                    # 由上往下過河：必須完全走到橋下出口 (RIVER_Y + 25) 才能轉彎
                    if u.y < RIVER_Y + 25 and dest_y > RIVER_Y + 15:
                        if not aligned_x:
                            dest_x = bx
                            dest_y = min(u.y, RIVER_Y - 24) if u.y < RIVER_Y else u.y
                        else:
                            dest_x, dest_y = bx, RIVER_Y + 26
                    # 由下往上過河：必須完全走到橋上出口 (RIVER_Y - 25) 才能轉彎
                    elif u.y > RIVER_Y - 25 and dest_y < RIVER_Y - 15:
                        if not aligned_x:
                            dest_x = bx
                            dest_y = max(u.y, RIVER_Y + 24) if u.y > RIVER_Y else u.y
                        else:
                            dest_x, dest_y = bx, RIVER_Y - 26

                vx, vy = dest_x - u.x, dest_y - u.y
                mag = math.hypot(vx, vy) + 1e-6
                next_x = u.x + (vx / mag) * u.speed * dt
                next_y = u.y + (vy / mag) * u.speed * dt

                # 防禦塔具有實體碰撞範圍：地面角色不能穿過敵方塔身。
                # 若本身正在攻擊該塔，會停在塔外可攻擊的位置。
                if not u.flying:
                    for tower in self.get_towers(1 - u.team):
                        if not tower.alive:
                            continue
                        dx = next_x - tower.x
                        dy = next_y - tower.y
                        min_dist = tower.radius + u.radius + 1.0
                        next_dist = math.hypot(dx, dy)
                        if next_dist < min_dist:
                            if next_dist < 1e-6:
                                dx, dy = u.x - tower.x, u.y - tower.y
                                next_dist = math.hypot(dx, dy)
                            if next_dist < 1e-6:
                                dx, dy = (0.0, 1.0 if u.team == 0 else -1.0)
                                next_dist = 1.0
                            next_x = tower.x + dx / next_dist * min_dist
                            next_y = tower.y + dy / next_dist * min_dist

                u.x, u.y = next_x, next_y

        # 單位碰撞推擠
        n_units = len(self.units)
        for i in range(n_units):
            u1 = self.units[i]
            if not u1.alive or u1.is_building:
                continue
            for j in range(i + 1, n_units):
                u2 = self.units[j]
                if not u2.alive or u2.is_building or u1.flying != u2.flying:
                    continue
                dx, dy = u2.x - u1.x, u2.y - u1.y
                d = math.hypot(dx, dy)
                min_d = (u1.radius + u2.radius) * 0.85
                if 0.01 < d < min_d:
                    push = (min_d - d) * 0.3
                    nx, ny = dx / d, dy / d
                    u1.x -= nx * push; u1.y -= ny * push
                    u2.x += nx * push; u2.y += ny * push

        # 河道與橋面護欄碰撞限制
        half_bw = BRIDGE_W / 2 - 5
        for u in self.units:
            if not u.alive or u.is_building or u.flying or u.card["id"] == "hog":
                continue
            bx = LEFT_BRIDGE_X if abs(u.x - LEFT_BRIDGE_X) < abs(u.x - RIGHT_BRIDGE_X) else RIGHT_BRIDGE_X
            river_top = RIVER_Y - 15 - u.radius
            river_bot = RIVER_Y + 15 + u.radius
            if RIVER_Y - 16 < u.y < RIVER_Y + 16:
                u.x = max(bx - half_bw, min(bx + half_bw, u.x))
            elif river_top < u.y < river_bot and abs(u.x - bx) > half_bw:
                u.y = river_top if u.y < RIVER_Y else river_bot

        # 河道硬碰撞牆：禁止地面單位（野豬除外）在非橋樑處踩進河裡
        half_bw = BRIDGE_W / 2 - 4
        for u in self.units:
            if not u.alive or u.is_building or u.flying or u.card["id"] == "hog":
                continue
            in_bridge = (abs(u.x - LEFT_BRIDGE_X) <= half_bw) or (abs(u.x - RIGHT_BRIDGE_X) <= half_bw)
            if not in_bridge:
                river_top = RIVER_Y - 15 - u.radius
                river_bot = RIVER_Y + 15 + u.radius
                if river_top < u.y < river_bot:
                    u.y = river_top if u.y < RIVER_Y else river_bot

        for p in self.projectiles:
            if not p.alive:
                continue
            if p.is_log:
                dy = p.ty - p.y
                step_d = p.speed * dt
                if abs(dy) <= step_d:
                    p.alive = False
                else:
                    p.y += math.copysign(step_d, dy)
                enemy_team = 1 - p.team
                for u in self.units:
                    if u.alive and u.team == enemy_team and not u.flying and id(u) not in p.hit_ids:
                        if abs(u.x - p.x) <= p.splash and abs(u.y - p.y) <= 18 + u.radius:
                            p.hit_ids.add(id(u))
                            self._damage_entity(p.team, u, p.dmg, is_spell=True)
                            u.y += (-16 if p.team == 0 else 16)
                for t in self.get_towers(enemy_team):
                    if t.alive and id(t) not in p.hit_ids:
                        if abs(t.x - p.x) <= p.splash and abs(t.y - p.y) <= 20 + t.radius:
                            p.hit_ids.add(id(t))
                            self._damage_entity(p.team, t, p.dmg, is_spell=True)
                continue

            if p.target_obj and p.target_obj.alive and not p.is_spell:
                p.tx, p.ty = p.target_obj.x, p.target_obj.y
            dx, dy = p.tx - p.x, p.ty - p.y
            d = math.hypot(dx, dy)
            step_d = p.speed * dt
            if d <= step_d:
                p.alive = False
                if p.splash > 0:
                    if p.is_spell:
                        self.shake_timer = max(self.shake_timer, 0.16)
                    self.effects.append(Effect(p.tx, p.ty, p.splash, p.color, 0.35))
                    enemy_team = 1 - p.team
                    for u in self.units:
                        if u.alive and u.team == enemy_team and dist(p.tx, p.ty, u.x, u.y) <= p.splash + u.radius:
                            self._damage_entity(p.team, u, p.dmg, is_spell=p.is_spell)
                    for t in self.get_towers(enemy_team):
                        if t.alive and dist(p.tx, p.ty, t.x, t.y) <= p.splash + t.radius:
                            self._damage_entity(p.team, t, p.dmg, is_spell=p.is_spell)
                elif p.target_obj and p.target_obj.alive:
                    self._damage_entity(p.team, p.target_obj, p.dmg)
            else:
                p.x += (dx / d) * step_d
                p.y += (dy / d) * step_d

        self.units = [u for u in self.units if u.alive]
        self.projectiles = [p for p in self.projectiles if p.alive]
        for e in self.effects:
            e.timer -= dt
            if e.text:
                e.y -= 28 * dt
        self.effects = [e for e in self.effects if e.timer > 0]

        if not self.done and self.time_left <= 0:
            self.done = True
            c0, c1 = self.get_crowns(0), self.get_crowns(1)
            if c0 > c1:
                self.winner = 0
            elif c1 > c0:
                self.winner = 1
            else:
                hp0 = sum(t.hp for t in self.get_towers(0))
                hp1 = sum(t.hp for t in self.get_towers(1))
                self.winner = 0 if hp0 > hp1 else (1 if hp1 > hp0 else -1)
            if self.winner == 0:
                self.step_rewards[0] += 10.0; self.step_rewards[1] -= 10.0
            elif self.winner == 1:
                self.step_rewards[1] += 10.0; self.step_rewards[0] -= 10.0

# ==========================================
# 4. 狀態編碼、動作映射與純 NumPy DQN
# ==========================================
STATE_DIM = 24
ACTION_DIM = 13

def extract_state(env: ClashEnv, team: int) -> np.ndarray:
    enemy = 1 - team
    my_t = {t.kind: t for t in env.get_towers(team)}
    en_t = {t.kind: t for t in env.get_towers(enemy)}

    def lane_stats(is_left):
        en_g_hp, en_a_hp, en_cnt, my_hp = 0.0, 0.0, 0.0, 0.0
        closest = 1.0
        my_tower_y = 134.0 if team == 1 else 466.0
        for u in env.units:
            if (u.x < WIDTH / 2) != is_left:
                continue
            if u.team == enemy:
                en_cnt += 1.0
                if u.flying: en_a_hp += u.hp
                else: en_g_hp += u.hp
                d = abs(u.y - my_tower_y) / 400.0
                closest = min(closest, max(0.0, min(1.0, d)))
            else:
                my_hp += u.hp
        return [
            min(1.0, en_g_hp / 2500.0), min(1.0, en_a_hp / 1200.0),
            min(1.0, en_cnt / 8.0), 1.0 - closest, min(1.0, my_hp / 2500.0),
        ]

    hand_feats = []
    for c_idx in env.hands[team]:
        c = CARDS[c_idx]
        hand_feats.append(c["cost"] / 7.0)
        hand_feats.append(1.0 if env.elixir[team] >= c["cost"] else 0.0)

    state = [
        env.elixir[team] / 10.0, env.time_left / MATCH_DURATION,
        my_t["left"].hp / my_t["left"].max_hp, my_t["right"].hp / my_t["right"].max_hp,
        en_t["left"].hp / en_t["left"].max_hp, en_t["right"].hp / en_t["right"].max_hp,
    ] + lane_stats(True) + lane_stats(False) + hand_feats
    return np.array(state, dtype=np.float32)

def get_valid_action_mask(env: ClashEnv, team: int) -> np.ndarray:
    mask = np.zeros(ACTION_DIM, dtype=bool)
    mask[0] = True
    for i in range(4):
        if env.elixir[team] >= CARDS[env.hands[team][i]]["cost"]:
            mask[1 + i] = mask[5 + i] = mask[9 + i] = True
    return mask

def execute_tactical_action(env: ClashEnv, team: int, action: int) -> bool:
    if action == 0:
        return True
    hand_idx = (action - 1) % 4
    mode = (action - 1) // 4
    card = CARDS[env.hands[team][hand_idx]]
    enemy = 1 - team

    if mode in (0, 1):
        is_left = (mode == 0)
        bx = LEFT_BRIDGE_X if is_left else RIGHT_BRIDGE_X
        if card["id"] == "log":
            x, y = bx, (265 if team == 1 else 335)
        elif card["type"] == "spell":
            lane_enemies = [u for u in env.units if u.team == enemy and ((u.x < WIDTH / 2) == is_left)]
            if lane_enemies:
                target = min(lane_enemies, key=lambda u: abs(u.y - (134 if team == 1 else 466)))
                x, y = target.x, target.y
            else:
                x, y = bx, (230 if team == 1 else 370)
        elif card["type"] == "building":
            x = WIDTH / 2 + (-25 if is_left else 25)
            y = 225 if team == 1 else 375
        else:
            x = bx + random.uniform(-18, 18)
            y = (200 if team == 1 else 400) + random.uniform(-12, 12)
    else:
        en_t = {t.kind: t for t in env.get_towers(enemy)}
        if en_t["left"].alive and en_t["right"].alive:
            attack_left = en_t["left"].hp <= en_t["right"].hp
        elif en_t["left"].alive:
            attack_left = True
        elif en_t["right"].alive:
            attack_left = False
        else:
            attack_left = random.random() < 0.5

        bx = LEFT_BRIDGE_X if attack_left else RIGHT_BRIDGE_X
        if card["id"] == "log":
            x, y = bx, (272 if team == 1 else 328)
        elif card["type"] == "spell":
            target_t = en_t["left"] if attack_left and en_t["left"].alive else (
                en_t["right"] if en_t["right"].alive else en_t["king"]
            )
            x, y = target_t.x, target_t.y
        elif card["type"] == "building":
            x, y = WIDTH / 2, (230 if team == 1 else 370)
        else:
            x = bx + random.uniform(-14, 14)
            y = (272 if team == 1 else 328)
    return env.play_card(team, hand_idx, x, y)

def rule_bot_action(env: ClashEnv, team: int) -> int:
    enemy = 1 - team
    my_y = 466 if team == 0 else 134
    left_threat = sum(u.hp for u in env.units if u.team == enemy and u.x < WIDTH / 2 and abs(u.y - my_y) < 210)
    right_threat = sum(u.hp for u in env.units if u.team == enemy and u.x >= WIDTH / 2 and abs(u.y - my_y) < 210)
    playable = [i for i in range(4) if env.elixir[team] >= CARDS[env.hands[team][i]]["cost"]]
    if not playable:
        return 0
    if left_threat > 300:
        return 1 + random.choice(playable)
    if right_threat > 300:
        return 5 + random.choice(playable)
    if env.elixir[team] >= 6.8:
        return 9 + random.choice(playable)
    return 0

class NumpyMLP:
    def __init__(self, in_dim, h1, h2, out_dim, lr=0.0015):
        self.lr = lr
        rng = np.random.default_rng(42)
        self.params = {
            "W1": (rng.standard_normal((in_dim, h1)) * np.sqrt(2.0 / in_dim)).astype(np.float32),
            "b1": np.zeros(h1, dtype=np.float32),
            "W2": (rng.standard_normal((h1, h2)) * np.sqrt(2.0 / h1)).astype(np.float32),
            "b2": np.zeros(h2, dtype=np.float32),
            "W3": (rng.standard_normal((h2, out_dim)) * np.sqrt(2.0 / h2)).astype(np.float32),
            "b3": np.zeros(out_dim, dtype=np.float32),
        }
        self.m = {k: np.zeros_like(v) for k, v in self.params.items()}
        self.v = {k: np.zeros_like(v) for k, v in self.params.items()}
        self.t = 0

    def forward(self, x):
        z1 = x @ self.params["W1"] + self.params["b1"]
        a1 = np.maximum(0.0, z1)
        z2 = a1 @ self.params["W2"] + self.params["b2"]
        a2 = np.maximum(0.0, z2)
        q = a2 @ self.params["W3"] + self.params["b3"]
        return q, (x, z1, a1, z2, a2)

    def update(self, grads):
        self.t += 1
        b1, b2, eps = 0.9, 0.999, 1e-8
        for k in self.params:
            g = np.clip(grads[k], -2.0, 2.0)
            self.m[k] = b1 * self.m[k] + (1 - b1) * g
            self.v[k] = b2 * self.v[k] + (1 - b2) * (g * g)
            m_hat = self.m[k] / (1 - b1 ** self.t)
            v_hat = self.v[k] / (1 - b2 ** self.t)
            self.params[k] -= self.lr * m_hat / (np.sqrt(v_hat) + eps)

    def copy_from(self, other):
        for k in self.params:
            self.params[k] = other.params[k].copy()

class DQNAgent:
    def __init__(self):
        self.net = NumpyMLP(STATE_DIM, 64, 64, ACTION_DIM, lr=0.0015)
        self.target_net = NumpyMLP(STATE_DIM, 64, 64, ACTION_DIM, lr=0.0015)
        self.target_net.copy_from(self.net)
        self.memory = deque(maxlen=15000)
        self.gamma = 0.95
        self.epsilon = 1.0
        self.epsilon_min = 0.08
        self.epsilon_decay = 0.985
        self.train_steps = 0
        self.episodes_trained = 0
        self.reward_history = []
        self.load()

    def select_action(self, state, mask, eval_mode=False):
        valid_actions = np.where(mask)[0]
        if not eval_mode and random.random() < self.epsilon:
            return int(random.choice(valid_actions))
        q, _ = self.net.forward(state[None, :])
        q = q[0]
        q[~mask] = -1e9
        return int(np.argmax(q))

    def remember(self, s, a, r, ns, nmask, done):
        self.memory.append((s, a, r, ns, nmask, done))

    def train_batch(self, batch_size=64):
        if len(self.memory) < batch_size:
            return
        batch = random.sample(self.memory, batch_size)
        s = np.array([b[0] for b in batch], dtype=np.float32)
        a = np.array([b[1] for b in batch], dtype=np.int32)
        r = np.array([b[2] for b in batch], dtype=np.float32)
        ns = np.array([b[3] for b in batch], dtype=np.float32)
        nmask = np.array([b[4] for b in batch], dtype=bool)
        done = np.array([b[5] for b in batch], dtype=np.float32)

        q_pred, (x, z1, a1, z2, a2) = self.net.forward(s)
        nq, _ = self.target_net.forward(ns)
        nq[~nmask] = -1e9
        targets = r + self.gamma * np.max(nq, axis=1) * (1.0 - done)

        td_err = np.clip(q_pred[np.arange(batch_size), a] - targets, -1.0, 1.0)
        dq = np.zeros_like(q_pred)
        dq[np.arange(batch_size), a] = td_err / batch_size

        grads = {"W3": a2.T @ dq, "b3": dq.sum(axis=0)}
        dz2 = (dq @ self.net.params["W3"].T) * (z2 > 0)
        grads["W2"] = a1.T @ dz2; grads["b2"] = dz2.sum(axis=0)
        dz1 = (dz2 @ self.net.params["W2"].T) * (z1 > 0)
        grads["W1"] = x.T @ dz1; grads["b1"] = dz1.sum(axis=0)

        self.net.update(grads)
        self.train_steps += 1
        if self.train_steps % 60 == 0:
            self.target_net.copy_from(self.net)

    def save(self):
        try:
            np.savez(
                MODEL_PATH, **self.net.params,
                epsilon=np.array([self.epsilon]),
                episodes=np.array([self.episodes_trained]),
                rewards=np.array(self.reward_history[-120:], dtype=np.float32),
            )
        except Exception:
            pass

    def load(self):
        if os.path.exists(MODEL_PATH):
            try:
                data = np.load(MODEL_PATH)
                for k in self.net.params:
                    self.net.params[k] = data[k].astype(np.float32)
                self.target_net.copy_from(self.net)
                self.epsilon = float(data["epsilon"][0])
                self.episodes_trained = int(data["episodes"][0])
                if "rewards" in data:
                    self.reward_history = list(data["rewards"].astype(float))
            except Exception:
                pass

# ==========================================
# 5. 皇室戰爭風格 UI 與角色繪製元件
# ==========================================
def get_font(size, bold=False):
    """
    跨平台字型載入：
    1. 優先使用專案資料夾內的字型。
    2. Windows 環境直接讀取 Windows Fonts，避免 pygame.match_font()
       在部分 Windows 字型登錄資料下發生 TypeError。
    3. 找不到字型時使用 Pygame 內建字型。
    """
    candidates = [
        "font.ttf",
        "NotoSansTC-Regular.ttf",
        "kaiu.ttf",
        "msjhbd.ttc" if bold else "msjh.ttc",
        "msjh.ttc",
        "simhei.ttf",
        "arial.ttf",
    ]

    for fname in candidates:
        if os.path.isfile(fname):
            try:
                font = pygame.font.Font(fname, size)
                font.set_bold(bold)
                return font
            except (pygame.error, OSError):
                pass

    if sys.platform == "win32":
        fonts_dir = os.path.join(os.environ.get("WINDIR", r"C:\\Windows"), "Fonts")
        windows_candidates = [
            "msjhbd.ttc" if bold else "msjh.ttc",
            "msjh.ttc",
            "simhei.ttf",
            "arial.ttf",
        ]
        for fname in windows_candidates:
            font_path = os.path.join(fonts_dir, fname)
            if os.path.isfile(font_path):
                try:
                    font = pygame.font.Font(font_path, size)
                    font.set_bold(bold)
                    return font
                except (pygame.error, OSError):
                    pass

    # 不呼叫 SysFont/match_font，避免再次觸發 Windows 系統字型掃描錯誤。
    font = pygame.font.Font(None, size)
    font.set_bold(bold)
    return font

def draw_glossy_button(surf, rect, top_col, bot_col, border_col, text="", font=None, text_col=(255, 255, 255)):
    shadow = rect.move(0, 4)
    pygame.draw.rect(surf, border_col, shadow, border_radius=12)
    pygame.draw.rect(surf, bot_col, rect, border_radius=12)
    top_half = pygame.Rect(rect.x + 2, rect.y + 2, rect.w - 4, rect.h // 2)
    pygame.draw.rect(surf, top_col, top_half, border_radius=10)
    pygame.draw.rect(surf, border_col, rect, 2, border_radius=12)
    if text and font:
        sh = font.render(text, True, (40, 25, 10))
        tx = font.render(text, True, text_col)
        surf.blit(sh, (rect.centerx - tx.get_width() // 2, rect.centery - tx.get_height() // 2 + 2))
        surf.blit(tx, (rect.centerx - tx.get_width() // 2, rect.centery - tx.get_height() // 2))

def draw_elixir_drop(surf, cx, cy, r, cost_str, font):
    pts = [(cx, cy - r - 3), (cx + r, cy + 1), (cx, cy + r), (cx - r, cy + 1)]
    pygame.draw.circle(surf, (215, 45, 235), (cx, cy + 2), r)
    pygame.draw.polygon(surf, (215, 45, 235), pts)
    pygame.draw.circle(surf, (255, 165, 255), (cx - r // 3, cy), max(2, r // 3))
    txt = font.render(str(cost_str), True, (255, 255, 255))
    surf.blit(txt, (cx - txt.get_width() // 2, cy - txt.get_height() // 2 + 1))

def draw_crown(surf, cx, cy, size=10, color=(255, 210, 50)):
    pts = [
        (cx - size, cy + size * 0.5), (cx - size, cy - size * 0.4),
        (cx - size * 0.4, cy + size * 0.05), (cx, cy - size * 0.6),
        (cx + size * 0.4, cy + size * 0.05), (cx + size, cy - size * 0.4),
        (cx + size, cy + size * 0.5),
    ]
    pygame.draw.polygon(surf, color, pts)
    pygame.draw.polygon(surf, (130, 85, 15), pts, 1)

def draw_unit_sprite(surf, card_id, cx, cy, r, team_col, scale=1.0, tick=0):
    cx, cy, r = int(cx), int(cy), max(4, int(r * scale))
    if card_id == "megaknight":
        pygame.draw.circle(surf, (58, 52, 72), (cx, cy), r)
        pygame.draw.rect(surf, (105, 100, 125), (cx - r + 2, cy - r + 2, (r - 2) * 2, r), border_radius=4)
        pygame.draw.circle(surf, (45, 45, 55), (cx - r + 1, cy + 5), max(4, r // 2))
        pygame.draw.circle(surf, (45, 45, 55), (cx + r - 1, cy + 5), max(4, r // 2))
        pygame.draw.line(surf, (255, 95, 235), (cx - 5, cy - 2), (cx + 5, cy - 2), 3)
        pygame.draw.circle(surf, team_col, (cx, cy), r, 3)
    elif card_id == "log":
        pygame.draw.rect(surf, (150, 92, 42), (cx - r, cy - r // 2, r * 2, r), border_radius=4)
        pygame.draw.rect(surf, (105, 62, 26), (cx - r, cy - r // 2, r * 2, r), 2, border_radius=4)
        for sx in (-r // 2, 0, r // 2):
            pygame.draw.polygon(surf, (220, 225, 235), [(cx + sx - 2, cy - r // 2), (cx + sx + 2, cy - r // 2), (cx + sx, cy - r // 2 - 5)])
    elif card_id == "knight":
        pygame.draw.circle(surf, (170, 185, 200), (cx, cy), r)
        pygame.draw.circle(surf, team_col, (cx, cy), r, 3)
        pygame.draw.rect(surf, (235, 240, 250), (cx + r - 3, cy - r, 4, r + 4))
        pygame.draw.circle(surf, (220, 180, 70), (cx - r + 2, cy + 2), max(4, r // 2))
    elif card_id == "archers":
        pygame.draw.circle(surf, (230, 110, 175), (cx, cy), r)
        pygame.draw.circle(surf, team_col, (cx, cy), r, 2)
        pygame.draw.arc(surf, (140, 85, 35), (cx - r, cy - r - 3, r * 2, r * 2), 0.2, 2.9, 2)
    elif card_id == "giant":
        pygame.draw.ellipse(surf, (185, 115, 55), (cx - r - 2, cy - r + 3, (r + 2) * 2, r * 1.6))
        pygame.draw.circle(surf, (240, 195, 150), (cx, cy - 3), int(r * 0.65))
        pygame.draw.circle(surf, team_col, (cx, cy), r, 3)
    elif card_id == "goblins":
        pygame.draw.circle(surf, (65, 195, 75), (cx, cy), r)
        pygame.draw.polygon(surf, (65, 195, 75), [(cx - r, cy - 2), (cx - r - 5, cy - 6), (cx - r + 2, cy - 5)])
        pygame.draw.polygon(surf, (65, 195, 75), [(cx + r, cy - 2), (cx + r + 5, cy - 6), (cx + r - 2, cy - 5)])
        pygame.draw.circle(surf, team_col, (cx, cy), r, 2)
    elif card_id == "dragon":
        flap = int(math.sin(tick * 0.25) * 4)
        pygame.draw.polygon(surf, (55, 165, 130), [(cx, cy), (cx - r - 8, cy - 5 + flap), (cx - r - 2, cy + 6)])
        pygame.draw.polygon(surf, (55, 165, 130), [(cx, cy), (cx + r + 8, cy - 5 + flap), (cx + r + 2, cy + 6)])
        pygame.draw.circle(surf, (90, 215, 170), (cx, cy), r)
        pygame.draw.circle(surf, team_col, (cx, cy), r, 2)
    elif card_id == "minipekka":
        pygame.draw.rect(surf, (65, 80, 120), (cx - r, cy - r, r * 2, r * 2), border_radius=4)
        pygame.draw.rect(surf, team_col, (cx - r, cy - r, r * 2, r * 2), 2, border_radius=4)
        pygame.draw.line(surf, (90, 235, 255), (cx - 5, cy - 2), (cx + 5, cy - 2), 3)
    elif card_id == "wizard":
        pygame.draw.circle(surf, (95, 55, 180), (cx, cy), r)
        pygame.draw.circle(surf, team_col, (cx, cy), r, 2)
        pygame.draw.circle(surf, (255, 130, 30), (cx + r - 1, cy - 3), 5)
    elif card_id == "skarmy":
        pygame.draw.circle(surf, (238, 238, 245), (cx, cy), r)
        pygame.draw.circle(surf, (40, 40, 50), (cx - 2, cy - 1), 1)
        pygame.draw.circle(surf, (40, 40, 50), (cx + 2, cy - 1), 1)
        pygame.draw.circle(surf, team_col, (cx, cy), r, 1)
    elif card_id == "hog":
        pygame.draw.ellipse(surf, (150, 90, 65), (cx - r, cy - r + 2, r * 2, r * 1.8))
        pygame.draw.circle(surf, (120, 65, 35), (cx, cy - 2), int(r * 0.6))
        pygame.draw.rect(surf, (190, 195, 210), (cx + r - 3, cy - r, 7, 5))
        pygame.draw.circle(surf, team_col, (cx, cy), r, 2)
    elif card_id == "cannon":
        pygame.draw.rect(surf, (125, 85, 45), (cx - r, cy - r + 4, r * 2, r * 2 - 4), border_radius=4)
        pygame.draw.rect(surf, (55, 60, 70), (cx - 5, cy - r - 4, 10, r + 8), border_radius=2)
        pygame.draw.rect(surf, team_col, (cx - r, cy - r + 4, r * 2, r * 2 - 4), 2, border_radius=4)
    elif card_id == "fireball":
        pygame.draw.circle(surf, (255, 95, 25), (cx, cy), r)
        pygame.draw.circle(surf, (255, 220, 70), (cx, cy), int(r * 0.55))
    elif card_id == "arrows":
        for ox, oy in [(-5, -4), (0, 2), (5, -3)]:
            pygame.draw.line(surf, (240, 210, 70), (cx + ox - 5, cy + oy + 6), (cx + ox + 5, cy + oy - 6), 2)

def draw_card_tile(surf, rect, card, fonts, selected=False, affordable=True, tick=0, show_desc=True):
    font_xs, font_sm = fonts
    r_main, r_dark = RARITY_COLORS[card["rarity"]]
    bg = (48, 58, 86) if affordable else (36, 38, 48)
    border = (255, 235, 90) if selected else (r_main if affordable else (75, 78, 92))

    pygame.draw.rect(surf, r_dark, rect.move(0, 3), border_radius=10)
    pygame.draw.rect(surf, bg, rect, border_radius=10)
    inner = pygame.Rect(rect.x + 4, rect.y + 4, rect.w - 8, rect.h - 32)
    pygame.draw.rect(surf, (32, 40, 64), inner, border_radius=7)
    pygame.draw.rect(surf, border, rect, 3 if selected else 2, border_radius=10)

    draw_unit_sprite(surf, card["id"], rect.centerx, rect.y + 40, 16, r_main, 1.0, tick)
    draw_elixir_drop(surf, rect.x + 12, rect.y + 13, 10, card["cost"], font_sm)

    name_col = (255, 255, 255) if affordable else (140, 145, 160)
    n_txt = font_sm.render(card["name"], True, name_col)
    surf.blit(n_txt, (rect.centerx - n_txt.get_width() // 2, rect.bottom - 30))
    if show_desc:
        d_txt = font_xs.render(card["desc"], True, (185, 200, 225))
        surf.blit(d_txt, (rect.centerx - d_txt.get_width() // 2, rect.bottom - 15))

# ==========================================
# 6. 主程式 (牌組、大廳、AI訓練、即時對戰)
# ==========================================
class GameApp:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Mini Clash AI - 皇室戰爭自訂牌組 & RL 專題")
        self.clock = pygame.time.Clock()
        self.font_xs = get_font(11)
        self.font_sm = get_font(13, bold=True)
        self.font_md = get_font(17, bold=True)
        self.font_lg = get_font(25, bold=True)

        self.profile = PlayerProfile()
        self.agent = DQNAgent()
        self.env = ClashEnv(self.profile.current_deck)

        self.screen_mode = "lobby"  # "deck", "lobby", "ai_lab", "play", "watch"
        self.selected_hand_slot = None
        self.dragging_card = False
        self.selected_collection_card = None
        self.ai_timer = 0.0
        self.bot_timer = 0.0
        self.last_ai_action_text = "觀察中"
        self.match_reward_claimed = False
        self.chest_opened = False
        self.chest_reward = 0
        self.chest_button_rect = pygame.Rect(105, 455, 250, 62)
        self.chest_back_rect = pygame.Rect(105, 545, 250, 52)
        self.tick = 0
        self._quit_requested = False

    def draw_royal_bg(self):
        self.screen.fill((22, 42, 86))
        for i in range(-HEIGHT, WIDTH, 48):
            pygame.draw.line(self.screen, (28, 52, 104), (i, 0), (i + HEIGHT // 2, HEIGHT), 20)

    def draw_top_bar(self):
        pygame.draw.rect(self.screen, (14, 24, 52), (0, 0, WIDTH, TOP_BAR_H))
        pygame.draw.line(self.screen, (55, 90, 155), (0, TOP_BAR_H - 1), (WIDTH, TOP_BAR_H - 1), 2)
        items = [
            (12, 130, (255, 205, 65), f"獎盃 {self.profile.trophies}"),
            (152, 145, (255, 220, 80), f"金幣 {self.profile.gold:,}"),
            (307, 140, (95, 235, 140), f"AI {self.agent.episodes_trained}場"),
        ]
        for x, w, col, txt in items:
            pygame.draw.rect(self.screen, (24, 40, 78), (x, 8, w, 26), border_radius=8)
            pygame.draw.rect(self.screen, (60, 95, 155), (x, 8, w, 26), 1, border_radius=8)
            t = self.font_sm.render(txt, True, col)
            self.screen.blit(t, (x + w // 2 - t.get_width() // 2, 13))

    def draw_nav_bar(self):
        y = HEIGHT - NAV_BAR_H
        pygame.draw.rect(self.screen, (28, 42, 74), (0, y, WIDTH, NAV_BAR_H))
        pygame.draw.line(self.screen, (75, 115, 185), (0, y), (WIDTH, y), 2)

        tabs = [
            ("deck", "牌組", (105, 175, 255)),
            ("lobby", "對戰", (255, 205, 60)),
            ("ai_lab", "AI 訓練", (120, 235, 145)),
        ]
        tab_w = WIDTH // len(tabs)
        self.nav_rects = []
        for idx, (mode, label, col) in enumerate(tabs):
            active = (self.screen_mode == mode)
            rect = pygame.Rect(idx * tab_w + 4, y - (8 if active else 0) + 6, tab_w - 8, NAV_BAR_H - 10 + (8 if active else 0))
            self.nav_rects.append((rect, mode))
            bg = (52, 82, 140) if active else (34, 48, 82)
            pygame.draw.rect(self.screen, bg, rect, border_radius=10)
            if active:
                pygame.draw.rect(self.screen, col, rect, 2, border_radius=10)
            t = self.font_md.render(label, True, col if active else (180, 195, 220))
            self.screen.blit(t, (rect.centerx - t.get_width() // 2, rect.centery - t.get_height() // 2))

    # --- 分頁 1：皇室大廳 (Lobby) ---
    def draw_lobby(self):
        self.draw_royal_bg()
        self.draw_top_bar()

        banner = pygame.Rect(16, 54, 240, 68)
        pygame.draw.rect(self.screen, (225, 135, 35), banner, border_radius=12)
        pygame.draw.rect(self.screen, (255, 210, 95), banner, 2, border_radius=12)
        draw_crown(self.screen, 48, 86, 15)
        self.screen.blit(self.font_md.render("指揮官 Eric", True, (255, 255, 255)), (76, 65))
        self.screen.blit(self.font_sm.render(f"牌組 #{self.profile.active_slot + 1} | 均費 {self.profile.avg_elixir():.1f}", True, (255, 240, 195)), (76, 92))

        pass_rect = pygame.Rect(268, 54, 176, 68)
        pygame.draw.rect(self.screen, (195, 145, 30), pass_rect, border_radius=12)
        pygame.draw.rect(self.screen, (255, 230, 120), pass_rect, 2, border_radius=12)
        self.screen.blit(self.font_sm.render("DQN 強化學習 AI", True, (255, 250, 220)), (284, 65))
        self.screen.blit(self.font_sm.render(f"探索率 ε: {self.agent.epsilon:.2f}", True, (255, 255, 255)), (284, 90))

        island_cx, island_cy = WIDTH // 2, 285
        pygame.draw.ellipse(self.screen, (15, 25, 55), (island_cx - 135, island_cy + 65, 270, 58))
        pygame.draw.rect(self.screen, (68, 56, 48), (island_cx - 120, island_cy - 55, 240, 150), border_radius=24)
        pygame.draw.rect(self.screen, (95, 170, 72), (island_cx - 110, island_cy - 68, 220, 138), border_radius=20)
        pygame.draw.rect(self.screen, (55, 155, 225), (island_cx - 110, island_cy - 8, 220, 18))
        pygame.draw.rect(self.screen, (150, 100, 55), (island_cx - 75, island_cy - 12, 34, 26), border_radius=4)
        pygame.draw.rect(self.screen, (150, 100, 55), (island_cx + 41, island_cy - 12, 34, 26), border_radius=4)
        pygame.draw.rect(self.screen, (220, 60, 60), (island_cx - 22, island_cy - 54, 44, 30), border_radius=6)
        draw_crown(self.screen, island_cx, island_cy - 40, 7)
        pygame.draw.rect(self.screen, (50, 130, 230), (island_cx - 22, island_cy + 24, 44, 30), border_radius=6)
        draw_crown(self.screen, island_cx, island_cy + 39, 7)

        arena_lbl = self.font_md.render("皇室訓練競技場", True, (255, 235, 165))
        self.screen.blit(arena_lbl, (WIDTH // 2 - arena_lbl.get_width() // 2, 405))

        panel = pygame.Rect(20, 495, WIDTH - 40, 118)
        pygame.draw.rect(self.screen, (180, 45, 45), panel, border_radius=20)
        pygame.draw.rect(self.screen, (255, 195, 70), panel, 3, border_radius=20)

        self.btn_quick_deck = pygame.Rect(34, 514, 76, 80)
        draw_glossy_button(self.screen, self.btn_quick_deck, (85, 135, 225), (50, 88, 175), (30, 50, 105),
                           f"牌組{self.profile.active_slot+1}", self.font_sm)

        self.btn_battle = pygame.Rect(122, 510, 216, 88)
        draw_glossy_button(self.screen, self.btn_battle, (255, 215, 65), (235, 155, 20), (145, 80, 10),
                           "對戰", self.font_lg)

        self.btn_watch = pygame.Rect(350, 514, 76, 80)
        draw_glossy_button(self.screen, self.btn_watch, (75, 185, 115), (45, 135, 78), (25, 80, 45),
                           "觀戰", self.font_sm)

        tip = self.font_xs.render("點擊「牌組」自由搭配 8 張卡，或去「AI 訓練」提升 AI 實力", True, (195, 215, 245))
        self.screen.blit(tip, (WIDTH // 2 - tip.get_width() // 2, 626))
        self.draw_nav_bar()

    # --- 分頁 2：自訂配牌系統 (Deck Builder) ---
    def draw_deck_builder(self):
        self.draw_royal_bg()
        self.draw_top_bar()

        pygame.draw.rect(self.screen, (195, 70, 45), (0, TOP_BAR_H, WIDTH, 44))
        self.deck_slot_rects = []
        for s in range(5):
            r = pygame.Rect(24 + s * 62, TOP_BAR_H + 6, 52, 32)
            self.deck_slot_rects.append((r, s))
            active = (s == self.profile.active_slot)
            bg = (255, 205, 50) if active else (130, 55, 25)
            pygame.draw.rect(self.screen, bg, r, border_radius=8)
            pygame.draw.rect(self.screen, (255, 235, 140) if active else (90, 35, 15), r, 2, border_radius=8)
            t = self.font_md.render(str(s + 1), True, (45, 25, 5) if active else (255, 230, 195))
            self.screen.blit(t, (r.centerx - t.get_width() // 2, r.centery - t.get_height() // 2))

        self.btn_rand_deck = pygame.Rect(344, TOP_BAR_H + 6, 100, 32)
        draw_glossy_button(self.screen, self.btn_rand_deck, (130, 105, 235), (88, 65, 185), (50, 35, 115),
                           "隨機配牌", self.font_sm)

        self.deck_card_rects = []
        cw, ch, gap = 98, 108, 10
        start_x = (WIDTH - (cw * 4 + gap * 3)) // 2
        for i, c_idx in enumerate(self.profile.current_deck):
            row, col = divmod(i, 4)
            rect = pygame.Rect(start_x + col * (cw + gap), 96 + row * (ch + 8), cw, ch)
            self.deck_card_rects.append((rect, i))
            highlight = (self.selected_collection_card is not None)
            draw_card_tile(self.screen, rect, CARDS[c_idx], (self.font_xs, self.font_sm),
                           selected=highlight, tick=self.tick)

        avg_y = 326
        pygame.draw.rect(self.screen, (26, 36, 68), (18, avg_y, WIDTH - 36, 36), border_radius=10)
        draw_elixir_drop(self.screen, 42, avg_y + 18, 10, "", self.font_xs)
        self.screen.blit(self.font_md.render(f"平均聖水: {self.profile.avg_elixir():.1f}", True, (255, 255, 255)), (62, avg_y + 7))
        hint = "點上方牌位即可替換！" if self.selected_collection_card is not None else "點下方卡片可換進牌組"
        h_col = (255, 235, 95) if self.selected_collection_card is not None else (165, 190, 230)
        h_txt = self.font_sm.render(hint, True, h_col)
        self.screen.blit(h_txt, (WIDTH - 28 - h_txt.get_width(), avg_y + 10))

        self.collection_rects = []
        unused = [i for i in range(len(CARDS)) if i not in self.profile.current_deck]
        for idx, c_idx in enumerate(unused):
            row, col = divmod(idx, 4)
            rect = pygame.Rect(start_x + col * (cw + gap), 374 + row * (ch + 10), cw, ch)
            self.collection_rects.append((rect, c_idx))
            sel = (self.selected_collection_card == c_idx)
            draw_card_tile(self.screen, rect, CARDS[c_idx], (self.font_xs, self.font_sm),
                           selected=sel, tick=self.tick)

        self.draw_nav_bar()

    # --- 分頁 3：AI 訓練室 (AI Lab) ---
    def draw_ai_lab(self):
        self.draw_royal_bg()
        self.draw_top_bar()

        title = self.font_lg.render("DQN 強化學習訓練室", True, (255, 220, 85))
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 62))

        card = pygame.Rect(24, 108, WIDTH - 48, 110)
        pygame.draw.rect(self.screen, (28, 44, 82), card, border_radius=14)
        pygame.draw.rect(self.screen, (80, 125, 195), card, 2, border_radius=14)
        lines = [
            f"累積訓練場次：{self.agent.episodes_trained} 場",
            f"當前探索率 ε：{self.agent.epsilon:.3f} (越低越專注最佳策略)",
            f"網路架構：24 維戰況特徵 → 64 → 64 → 13 戰術動作",
        ]
        for i, line in enumerate(lines):
            self.screen.blit(self.font_sm.render(line, True, (225, 235, 250)), (40, 124 + i * 28))

        chart = pygame.Rect(24, 234, WIDTH - 48, 175)
        pygame.draw.rect(self.screen, (18, 28, 54), chart, border_radius=14)
        pygame.draw.rect(self.screen, (65, 100, 165), chart, 2, border_radius=14)
        self.screen.blit(self.font_sm.render("最近訓練獎勵趨勢 (Reward Curve)", True, (150, 225, 175)), (38, 244))

        hist = self.agent.reward_history[-80:]
        if len(hist) >= 2:
            mn, mx = min(hist) - 1, max(hist) + 1
            pts = []
            for idx, val in enumerate(hist):
                px = chart.x + 18 + int((chart.w - 36) * idx / (len(hist) - 1))
                py = chart.bottom - 18 - int((chart.h - 52) * (val - mn) / (mx - mn))
                pts.append((px, py))
            pygame.draw.lines(self.screen, (95, 235, 145), False, pts, 2)
        else:
            empty = self.font_sm.render("尚未有訓練紀錄，請點下方開始訓練！", True, (150, 165, 190))
            self.screen.blit(empty, (chart.centerx - empty.get_width() // 2, chart.centery))

        self.btn_train_50 = pygame.Rect(24, 434, WIDTH - 48, 58)
        draw_glossy_button(self.screen, self.btn_train_50, (255, 165, 55), (215, 105, 25), (125, 55, 10),
                           "極速訓練 AI (50 場)", self.font_md)

        self.btn_train_150 = pygame.Rect(24, 508, WIDTH - 48, 58)
        draw_glossy_button(self.screen, self.btn_train_150, (85, 195, 115), (45, 145, 75), (25, 85, 45),
                           "深度強化訓練 (150 場)", self.font_md)

        self.btn_reset_ai = pygame.Rect(24, 582, WIDTH - 48, 44)
        draw_glossy_button(self.screen, self.btn_reset_ai, (195, 75, 85), (145, 45, 55), (85, 25, 30),
                           "重置 AI 模型權重", self.font_sm)

        self.draw_nav_bar()

    # --- 戰場繪製 ---
    def draw_arena(self):
        ox = random.randint(-4, 4) if self.env.shake_timer > 0 else 0
        oy = random.randint(-4, 4) if self.env.shake_timer > 0 else 0

        self.screen.fill((28, 32, 42))
        pygame.draw.rect(self.screen, (98, 168, 72), (ox, ARENA_TOP + oy, WIDTH, ARENA_BOTTOM - ARENA_TOP))
        tile = 32
        for y in range(ARENA_TOP, ARENA_BOTTOM, tile):
            for x in range(0, WIDTH, tile):
                if ((x // tile) + (y // tile)) % 2 == 0:
                    pygame.draw.rect(self.screen, (90, 158, 66), (x + ox, y + oy, tile, min(tile, ARENA_BOTTOM - y)))

        path_col = (196, 178, 134)
        for bx in (LEFT_BRIDGE_X, RIGHT_BRIDGE_X):
            pygame.draw.rect(self.screen, path_col, (bx - 13 + ox, 134 + oy, 26, 332))
        pygame.draw.rect(self.screen, path_col, (LEFT_BRIDGE_X + ox, 82 + oy, RIGHT_BRIDGE_X - LEFT_BRIDGE_X, 20))
        pygame.draw.rect(self.screen, path_col, (LEFT_BRIDGE_X + ox, 508 + oy, RIGHT_BRIDGE_X - LEFT_BRIDGE_X, 20))

        pygame.draw.rect(self.screen, (45, 135, 205), (ox, RIVER_Y - 15 + oy, WIDTH, 30))
        pygame.draw.rect(self.screen, (75, 165, 225), (ox, RIVER_Y - 11 + oy, WIDTH, 22))
        for i in range(6):
            wx = ((i * 85 + self.tick) % (WIDTH + 40)) - 20
            pygame.draw.line(self.screen, (150, 215, 250), (wx + ox, RIVER_Y - 4 + oy), (wx + 22 + ox, RIVER_Y - 4 + oy), 2)
        for bx in (LEFT_BRIDGE_X, RIGHT_BRIDGE_X):
            rx, ry = bx - BRIDGE_W // 2 + ox, RIVER_Y - 21 + oy
            pygame.draw.rect(self.screen, (148, 102, 56), (rx, ry, BRIDGE_W, 42), border_radius=3)
            for py in range(ry + 5, ry + 40, 8):
                pygame.draw.line(self.screen, (112, 74, 38), (rx + 2, py), (rx + BRIDGE_W - 2, py), 2)
            pygame.draw.rect(self.screen, (95, 62, 30), (rx, ry, 5, 42))
            pygame.draw.rect(self.screen, (95, 62, 30), (rx + BRIDGE_W - 5, ry, 5, 42))

        pygame.draw.rect(self.screen, (95, 92, 88), (ox, ARENA_TOP + oy, WIDTH, ARENA_BOTTOM - ARENA_TOP), 6)

        if self.screen_mode == "play" and self.selected_hand_slot is not None:
            card = CARDS[self.env.hands[0][self.selected_hand_slot]]
            if card["type"] != "spell" or card["id"] == "log":
                enemy_t = {t.kind: t for t in self.env.get_towers(1)}
                zone = pygame.Surface((WIDTH, RIVER_Y - ARENA_TOP + 18), pygame.SRCALPHA)
                zone.fill((220, 45, 45, 65))
                if not enemy_t["left"].alive:
                    pygame.draw.rect(zone, (0, 0, 0, 0), (0, 190 - ARENA_TOP, WIDTH // 2, RIVER_Y - 190 + 18))
                if not enemy_t["right"].alive:
                    pygame.draw.rect(zone, (0, 0, 0, 0), (WIDTH // 2, 190 - ARENA_TOP, WIDTH // 2, RIVER_Y - 190 + 18))
                self.screen.blit(zone, (0, ARENA_TOP))

        for t in self.env.towers:
            tx, ty, r = int(t.x + ox), int(t.y + oy), t.radius
            if not t.alive:
                pygame.draw.circle(self.screen, (105, 98, 88), (tx, ty), r)
                continue
            team_col = (48, 125, 230) if t.team == 0 else (220, 62, 62)
            stone_col = (240, 240, 240) if t.hit_flash > 0 else (188, 185, 178)
            pygame.draw.rect(self.screen, (50, 50, 50), (tx - r + 2, ty - r + 4, r * 2, r * 2), border_radius=5)
            pygame.draw.rect(self.screen, stone_col, (tx - r, ty - r, r * 2, r * 2), border_radius=5)
            pygame.draw.rect(self.screen, team_col, (tx - r + 4, ty - r + 4, (r - 4) * 2, (r - 4) * 2), border_radius=3)
            if t.is_king:
                draw_crown(self.screen, tx, ty, 9)
            else:
                pygame.draw.circle(self.screen, (240, 220, 175), (tx, ty), 5)
            self._draw_hp_bar(tx, ty - r - 11, r * 2.3, 6, t.hp / t.max_hp, team_col, f"{int(t.hp)}")

        for u in sorted(self.env.units, key=lambda item: (item.flying, item.y)):
            ux, uy = u.x + ox, u.y + oy
            team_col = (255, 255, 255) if u.hit_flash > 0 else ((55, 145, 255) if u.team == 0 else (240, 70, 70))
            shadow_y = uy + (14 if u.flying else 5)
            pygame.draw.ellipse(self.screen, (45, 70, 35), (ux - u.radius, shadow_y, u.radius * 2, max(6, u.radius // 2)))
            draw_unit_sprite(self.screen, u.card["id"], ux, uy, u.radius, team_col, 1.0, self.tick)
            if u.deploy_timer > 0:
                pygame.draw.circle(self.screen, (255, 240, 120), (int(ux), int(uy)), u.radius + 4, 2)
            self._draw_hp_bar(ux, uy - u.radius - 7, max(18, u.radius * 2), 4, u.hp / u.max_hp, team_col)

        for p in self.env.projectiles:
            if p.is_log:
                draw_unit_sprite(self.screen, "log", p.x + ox, p.y + oy, 22, (165, 105, 55), 1.0, self.tick)
            else:
                rad = 9 if p.is_spell else 4
                pygame.draw.circle(self.screen, p.color, (int(p.x + ox), int(p.y + oy)), rad)
                pygame.draw.circle(self.screen, (255, 255, 255), (int(p.x + ox), int(p.y + oy)), rad, 1)

        for e in self.env.effects:
            if e.text:
                txt = self.font_sm.render(e.text, True, e.color)
                self.screen.blit(txt, (e.x - txt.get_width() // 2 + ox, e.y + oy))
            else:
                alpha_r = int(e.radius * (1.0 - 0.3 * (e.timer / e.duration)))
                pygame.draw.circle(self.screen, e.color, (int(e.x + ox), int(e.y + oy)), max(2, alpha_r), 3)

        if self.screen_mode == "play" and self.selected_hand_slot is not None:
            mx, my = pygame.mouse.get_pos()
            if ARENA_TOP < my < ARENA_BOTTOM:
                card = CARDS[self.env.hands[0][self.selected_hand_slot]]
                ok = self.env.can_deploy_pos(0, card, mx, my) and self.env.elixir[0] >= card["cost"]
                c_preview = (90, 255, 130) if ok else (255, 75, 75)
                if card["id"] == "log":
                    pygame.draw.rect(self.screen, c_preview, (mx - 44, my - 155, 88, 155), 2)
                else:
                    r = card["splash"] if card["type"] == "spell" else 20
                    pygame.draw.circle(self.screen, c_preview, (mx, my), r, 2)

        c0, c1 = self.env.get_crowns(0), self.env.get_crowns(1)
        pygame.draw.rect(self.screen, (25, 28, 38), (WIDTH - 40, RIVER_Y - 44, 36, 88), border_radius=8)
        draw_crown(self.screen, WIDTH - 22, RIVER_Y - 26, 7, (235, 80, 80))
        t_c1 = self.font_sm.render(str(c1), True, (255, 130, 130))
        self.screen.blit(t_c1, (WIDTH - 22 - t_c1.get_width() // 2, RIVER_Y - 16))
        draw_crown(self.screen, WIDTH - 22, RIVER_Y + 14, 7, (80, 175, 255))
        t_c0 = self.font_sm.render(str(c0), True, (130, 200, 255))
        self.screen.blit(t_c0, (WIDTH - 22 - t_c0.get_width() // 2, RIVER_Y + 24))

    def _draw_hp_bar(self, cx, y, w, h, ratio, color, text=None):
        ratio = max(0.0, min(1.0, ratio))
        pygame.draw.rect(self.screen, (25, 25, 28), (cx - w / 2, y, w, h))
        pygame.draw.rect(self.screen, color, (cx - w / 2, y, w * ratio, h))
        if text:
            t = self.font_xs.render(text, True, (255, 255, 255))
            self.screen.blit(t, (cx - t.get_width() // 2, y - 13))

    def draw_battle_hud(self):
        pygame.draw.rect(self.screen, (22, 26, 36), (0, 0, WIDTH, ARENA_TOP))
        mins, secs = divmod(max(0, int(self.env.time_left)), 60)
        is_2x = self.env.time_left <= 60
        time_str = f"{mins:02d}:{secs:02d}" + (" [2x]" if is_2x else "")
        self.screen.blit(self.font_md.render(time_str, True, (255, 120, 120) if is_2x else (255, 255, 255)), (10, 8))
        self.screen.blit(self.font_xs.render(f"AI: {self.last_ai_action_text}", True, (255, 210, 130)), (120, 12))
        self.screen.blit(self.font_xs.render("對戰中", True, (175, 180, 195)), (WIDTH - 48, 12))

        pygame.draw.rect(self.screen, (30, 36, 52), (0, ARENA_BOTTOM, WIDTH, HEIGHT - ARENA_BOTTOM))
        pygame.draw.line(self.screen, (85, 100, 135), (0, ARENA_BOTTOM), (WIDTH, ARENA_BOTTOM), 2)

        ex_x, ex_y, ex_w, ex_h = 12, ARENA_BOTTOM + 8, WIDTH - 24, 22
        pygame.draw.rect(self.screen, (48, 35, 62), (ex_x, ex_y, ex_w, ex_h), border_radius=8)
        pygame.draw.rect(self.screen, (205, 58, 225), (ex_x, ex_y, int(ex_w * self.env.elixir[0] / 10.0), ex_h), border_radius=8)
        for seg in range(1, 10):
            sx = ex_x + int(ex_w * seg / 10)
            pygame.draw.line(self.screen, (35, 25, 48), (sx, ex_y + 2), (sx, ex_y + ex_h - 2), 1)
        ex_txt = self.font_sm.render(f"聖水 {int(self.env.elixir[0])} / 10", True, (255, 255, 255))
        self.screen.blit(ex_txt, (WIDTH // 2 - ex_txt.get_width() // 2, ex_y + 3))

        next_card = CARDS[self.env.queues[0][0]]
        nx, ny = 8, ARENA_BOTTOM + 44
        pygame.draw.rect(self.screen, (45, 52, 72), (nx, ny, 50, 98), border_radius=8)
        pygame.draw.rect(self.screen, (95, 110, 145), (nx, ny, 50, 98), 2, border_radius=8)
        self.screen.blit(self.font_xs.render("Next", True, (180, 195, 220)), (nx + 11, ny + 4))
        draw_unit_sprite(self.screen, next_card["id"], nx + 25, ny + 48, 12, (120, 170, 235), 0.9, self.tick)
        self.screen.blit(self.font_xs.render(next_card["name"][:2], True, (220, 225, 235)), (nx + 11, ny + 74))

        cw, ch, gap, start_x = 92, 112, 7, 65
        self.hand_rects = []
        for i in range(4):
            cx = start_x + i * (cw + gap)
            sel = (self.selected_hand_slot == i)
            cy = ARENA_BOTTOM + (34 if sel else 40)
            rect = pygame.Rect(cx, cy, cw, ch)
            self.hand_rects.append((rect, i))
            card = CARDS[self.env.hands[0][i]]
            draw_card_tile(self.screen, rect, card, (self.font_xs, self.font_sm),
                           selected=sel, affordable=(self.env.elixir[0] >= card["cost"]),
                           tick=self.tick, show_desc=True)

        if self.env.done:
            if self.screen_mode == "play" and not self.match_reward_claimed:
                self.match_reward_claimed = True
                if self.env.winner == 0:
                    self.profile.trophies += 30
                    self.profile.gold += 350
                elif self.env.winner == 1:
                    self.profile.trophies = max(0, self.profile.trophies - 20)
                    self.profile.gold += 80
                self.profile.save()

            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 155))
            self.screen.blit(overlay, (0, 0))
            msg = "勝利！(+30 獎盃)" if self.env.winner == 0 else ("AI 獲勝！(-20 獎盃)" if self.env.winner == 1 else "平手！")
            col = (100, 255, 140) if self.env.winner == 0 else (255, 115, 115)
            t1 = self.font_lg.render(msg, True, col)
            reward_text = "勝利獎勵：+350 金幣、+30 獎盃" if self.env.winner == 0 else ("參與獎勵：+80 金幣" if self.env.winner == 1 else "平手！")
            t2 = self.font_sm.render(reward_text, True, (255, 225, 130))
            self.screen.blit(t1, (WIDTH // 2 - t1.get_width() // 2, 300))
            self.screen.blit(t2, (WIDTH // 2 - t2.get_width() // 2, 350))

            # 結束後只能透過畫面按鈕選擇，不再提示使用 ESC 退出。
            self.end_replay_rect = pygame.Rect(35, 420, 185, 62)
            self.end_exit_rect = pygame.Rect(240, 420, 185, 62)
            for rect, label, color_btn in [
                (self.end_replay_rect, "再玩一次", (35, 145, 90)),
                (self.end_exit_rect, "退出", (170, 75, 55)),
            ]:
                pygame.draw.rect(self.screen, (12, 18, 32), rect.move(0, 4), border_radius=13)
                pygame.draw.rect(self.screen, color_btn, rect, border_radius=13)
                pygame.draw.rect(self.screen, (235, 225, 195), rect, 2, border_radius=13)
                label_surf = self.font_md.render(label, True, (255, 255, 255))
                self.screen.blit(label_surf, (rect.centerx - label_surf.get_width() // 2,
                                               rect.centery - label_surf.get_height() // 2))

    def draw_chest_screen(self):
        self.draw_royal_bg()
        self.draw_top_bar()
        title = self.font_lg.render("勝利寶箱", True, (255, 220, 105))
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 105))
        subtitle = self.font_sm.render("退出對戰後獲得一次免費開箱機會", True, (220, 230, 245))
        self.screen.blit(subtitle, (WIDTH // 2 - subtitle.get_width() // 2, 150))

        # 寶箱外觀
        box = pygame.Rect(145, 235, 170, 125)
        pygame.draw.ellipse(self.screen, (12, 20, 38), (120, 335, 220, 34))
        pygame.draw.rect(self.screen, (115, 62, 28), (box.x, box.y + 38, box.w, 82), border_radius=12)
        pygame.draw.rect(self.screen, (190, 112, 42), (box.x, box.y, box.w, 65), border_radius=24)
        pygame.draw.rect(self.screen, (255, 205, 85), (box.x + 12, box.y + 12, box.w - 24, 18), border_radius=8)
        pygame.draw.rect(self.screen, (245, 190, 65), (box.centerx - 13, box.y + 48, 26, 42), border_radius=5)
        pygame.draw.rect(self.screen, (255, 225, 125), box, 3, border_radius=12)

        if not self.chest_opened:
            prompt = self.font_md.render("點擊下方按鈕開啟寶箱！", True, (255, 245, 205))
            self.screen.blit(prompt, (WIDTH // 2 - prompt.get_width() // 2, 390))
            self._draw_menu_button(self.chest_button_rect, "開啟寶箱", (190, 125, 35))
        else:
            result = self.font_lg.render(f"+{self.chest_reward} 金幣！", True, (255, 225, 95))
            self.screen.blit(result, (WIDTH // 2 - result.get_width() // 2, 395))
            note = self.font_sm.render("金幣已加入帳戶", True, (190, 245, 195))
            self.screen.blit(note, (WIDTH // 2 - note.get_width() // 2, 435))
            self._draw_menu_button(self.chest_back_rect, "返回大廳", (45, 115, 175))

    def _draw_menu_button(self, rect, label, color):
        pygame.draw.rect(self.screen, (10, 18, 32), rect.move(0, 4), border_radius=12)
        pygame.draw.rect(self.screen, color, rect, border_radius=12)
        pygame.draw.rect(self.screen, (245, 225, 175), rect, 2, border_radius=12)
        text_surf = self.font_md.render(label, True, (255, 255, 255))
        self.screen.blit(text_surf, (rect.centerx - text_surf.get_width() // 2,
                                     rect.centery - text_surf.get_height() // 2))

    async def run_fast_training(self, episodes=50):
        wins = 0
        recent = deque(maxlen=20)
        for ep in range(1, episodes + 1):
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.agent.save()
                    self._quit_requested = True
                    return
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.agent.save()
                    self.screen_mode = "ai_lab"
                    return

            sim = ClashEnv(self.profile.current_deck, random.sample(range(len(CARDS)), 8))
            ep_reward = 0.0
            dt = 0.05
            state = extract_state(sim, 1)
            mask = get_valid_action_mask(sim, 1)

            while not sim.done:
                execute_tactical_action(sim, 0, rule_bot_action(sim, 0))
                action = self.agent.select_action(state, mask, eval_mode=False)
                execute_tactical_action(sim, 1, action)

                sim.step_rewards = [0.0, 0.0]
                for _ in range(10):
                    sim.step(dt)
                    if sim.done:
                        break
                next_state = extract_state(sim, 1)
                next_mask = get_valid_action_mask(sim, 1)
                r = sim.step_rewards[1]
                ep_reward += r
                self.agent.remember(state, action, r, next_state, next_mask, sim.done)
                self.agent.train_batch(64)
                state, mask = next_state, next_mask

            if sim.winner == 1:
                wins += 1
            recent.append(ep_reward)
            self.agent.reward_history.append(ep_reward)
            self.agent.episodes_trained += 1
            self.agent.epsilon = max(self.agent.epsilon_min, self.agent.epsilon * self.agent.epsilon_decay)

            self.draw_royal_bg()
            t1 = self.font_lg.render("AI 極速強化學習訓練中...", True, (255, 215, 80))
            t2 = self.font_md.render(f"進度: {ep} / {episodes} (累積 {self.agent.episodes_trained} 場)", True, (255, 255, 255))
            t3 = self.font_sm.render(f"勝率: {wins/ep*100:.1f}% | 平均獎勵: {sum(recent)/len(recent):+.2f} | ε: {self.agent.epsilon:.2f}", True, (115, 240, 155))
            t4 = self.font_xs.render("按 [ESC] 可隨時停止並保存訓練進度", True, (185, 200, 225))
            self.screen.blit(t1, (WIDTH // 2 - t1.get_width() // 2, 240))
            self.screen.blit(t2, (WIDTH // 2 - t2.get_width() // 2, 300))
            self.screen.blit(t3, (WIDTH // 2 - t3.get_width() // 2, 340))
            self.screen.blit(t4, (WIDTH // 2 - t4.get_width() // 2, 425))
            pygame.draw.rect(self.screen, (35, 48, 82), (45, 382, WIDTH - 90, 20), border_radius=8)
            pygame.draw.rect(self.screen, (95, 225, 130), (45, 382, int((WIDTH - 90) * ep / episodes), 20), border_radius=8)
            pygame.display.flip()
            await asyncio.sleep(0)

        self.agent.save()
        self.screen_mode = "ai_lab"

    def _start_match(self, mode):
        self.screen_mode = mode
        self.env.reset(self.profile.current_deck, random.sample(range(len(CARDS)), 8))
        self.selected_hand_slot = None
        self.dragging_card = False
        self.match_reward_claimed = False
        self.chest_opened = False
        self.chest_reward = 0

    def _describe_action(self, action):
        if action == 0:
            return "存聖水"
        slot = (action - 1) % 4
        mode = ["左防", "右防", "進攻"][(action - 1) // 4]
        return f"{mode}({CARDS[self.env.hands[1][slot]]['name']})"

    async def run(self):
        self._quit_requested = False
        running = True
        while running:
            dt = min(self.clock.tick(FPS) / 1000.0, 0.05)
            self.tick += 1

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False

                elif self.screen_mode in ("lobby", "deck", "ai_lab"):
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        pos = event.pos
                        nav_clicked = False

                        for r, target in getattr(self, "nav_rects", []):
                            if r.collidepoint(pos):
                                self.screen_mode = target
                                self.selected_collection_card = None
                                nav_clicked = True
                                break

                        # 點擊底部導覽列後，停止處理這次點擊，避免
                        # 把同一個座標誤判成新頁面上的其他按鈕。
                        if nav_clicked:
                            continue

                        if self.screen_mode == "lobby":
                            if self.btn_battle.collidepoint(pos):
                                self._start_match("play")
                            elif self.btn_watch.collidepoint(pos):
                                self._start_match("watch")
                            elif self.btn_quick_deck.collidepoint(pos):
                                self.screen_mode = "deck"

                        elif self.screen_mode == "deck":
                            for r, s in self.deck_slot_rects:
                                if r.collidepoint(pos):
                                    self.profile.active_slot = s
                                    self.profile.save()
                                    self.selected_collection_card = None
                            if self.btn_rand_deck.collidepoint(pos):
                                self.profile.randomize_deck()
                                self.selected_collection_card = None
                            for r, c_idx in self.collection_rects:
                                if r.collidepoint(pos):
                                    self.selected_collection_card = c_idx
                            for r, d_pos in self.deck_card_rects:
                                if r.collidepoint(pos) and self.selected_collection_card is not None:
                                    self.profile.swap_card(d_pos, self.selected_collection_card)
                                    self.selected_collection_card = None

                        elif self.screen_mode == "ai_lab":
                            if self.btn_train_50.collidepoint(pos):
                                await self.run_fast_training(50)
                            elif self.btn_train_150.collidepoint(pos):
                                await self.run_fast_training(150)
                            elif self.btn_reset_ai.collidepoint(pos):
                                if os.path.exists(MODEL_PATH):
                                    os.remove(MODEL_PATH)
                                self.agent = DQNAgent()

                elif self.screen_mode == "chest":
                    if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        if not self.chest_opened and self.chest_button_rect.collidepoint(event.pos):
                            self.chest_reward = random.randint(100, 500)
                            self.profile.gold += self.chest_reward
                            self.profile.save()
                            self.chest_opened = True
                        elif self.chest_opened and self.chest_back_rect.collidepoint(event.pos):
                            self.screen_mode = "lobby"

                elif self.screen_mode in ("play", "watch"):
                    if event.type == pygame.KEYDOWN:
                        # 對戰結束後不接受 ESC/R 快捷退出，必須使用畫面上的兩個按鈕。
                        if self.env.done:
                            pass
                        elif event.key == pygame.K_ESCAPE:
                            self.screen_mode = "lobby"
                        elif event.key == pygame.K_r:
                            self._start_match(self.screen_mode)
                        elif self.screen_mode == "play" and event.key in (pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4):
                            self.selected_hand_slot = event.key - pygame.K_1

                    elif self.env.done and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                        if getattr(self, "end_replay_rect", pygame.Rect(0, 0, 0, 0)).collidepoint(event.pos):
                            self._start_match(self.screen_mode)
                        elif getattr(self, "end_exit_rect", pygame.Rect(0, 0, 0, 0)).collidepoint(event.pos):
                            self.chest_opened = False
                            self.chest_reward = 0
                            self.screen_mode = "chest"

                    elif self.screen_mode == "play" and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and not self.env.done:
                        mx, my = event.pos
                        hit_card = False
                        for r, i in getattr(self, "hand_rects", []):
                            if r.collidepoint(mx, my):
                                self.selected_hand_slot = i
                                self.dragging_card = True
                                hit_card = True
                                break
                        if not hit_card and self.selected_hand_slot is not None and ARENA_TOP < my < ARENA_BOTTOM:
                            if self.env.play_card(0, self.selected_hand_slot, mx, my):
                                self.selected_hand_slot = None

                    elif self.screen_mode == "play" and not self.env.done and event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                        if self.dragging_card and self.selected_hand_slot is not None:
                            mx, my = event.pos
                            if ARENA_TOP < my < ARENA_BOTTOM:
                                if self.env.play_card(0, self.selected_hand_slot, mx, my):
                                    self.selected_hand_slot = None
                        self.dragging_card = False

            if self._quit_requested:
                break

            if self.screen_mode == "lobby":
                self.draw_lobby()
            elif self.screen_mode == "deck":
                self.draw_deck_builder()
            elif self.screen_mode == "ai_lab":
                self.draw_ai_lab()
            elif self.screen_mode == "chest":
                self.draw_chest_screen()
            elif self.screen_mode in ("play", "watch"):
                if not self.env.done:
                    self.ai_timer += dt
                    if self.ai_timer >= 0.55:
                        self.ai_timer = 0.0
                        s = extract_state(self.env, 1)
                        m = get_valid_action_mask(self.env, 1)
                        act = self.agent.select_action(s, m, eval_mode=True)
                        self.last_ai_action_text = self._describe_action(act)
                        execute_tactical_action(self.env, 1, act)
                    if self.screen_mode == "watch":
                        self.bot_timer += dt
                        if self.bot_timer >= 0.55:
                            self.bot_timer = 0.0
                            execute_tactical_action(self.env, 0, rule_bot_action(self.env, 0))
                    self.env.step(dt)
                self.draw_arena()
                self.draw_battle_hud()

            pygame.display.flip()
            await asyncio.sleep(0)
        pygame.quit()

async def main():
    await GameApp().run()

if __name__ == "__main__":
    asyncio.run(main())
