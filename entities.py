# entities.py
import random
import pygame
from config import *
from rooms import ROUTINE_INFO, ANOMALY_INFO


class Hotspot:
    def __init__(self, hid, rel_rect, action_type):
        self.id = hid
        self.rel_rect = rel_rect
        self.action_type = action_type
        self.state = "normal"

    def rect(self):
        x, y, w, h = self.rel_rect
        return pygame.Rect(int(x * WIDTH), int(y * HEIGHT),
                           int(w * WIDTH), int(h * HEIGHT))

    def draw(self, surf, hovered, active=False):
        r = self.rect()
        if active:
            color = COL_HOTSPOT_ACTIVE
            width = 3
        elif hovered:
            color = COL_HOTSPOT_HOVER
            width = 2
        else:
            color = COL_HOTSPOT
            width = 1
        pygame.draw.rect(surf, color, r, width)
        label = FONT_TINY.render(self.action_type, True, COL_TEXT)
        surf.blit(label, (r.x + 4, r.y + 4))

    def contains(self, pos):
        return self.rect().collidepoint(pos)


class Anomaly:
    def __init__(self, room_id, hotspot_id, kind):
        self.room_id = room_id
        self.hotspot_id = hotspot_id
        self.kind = kind
        self.timer = ANOMALY_LIFETIME
        self.penalty = ANOMALY_PENALTY
        self.resolved = False
        self.matured = False
        info = ANOMALY_INFO.get(kind, ("Аномалия", "Реагировать", "исчезло"))
        self.title, self.action, self.done = info

    def update(self, dt):
        if self.resolved or self.matured:
            return False
        self.timer -= dt
        if self.timer <= 0:
            self.matured = True
            return True
        return False

    def resolve(self):
        self.resolved = True


class Mold:
    def __init__(self, room_id, hotspot_id):
        self.room_id = room_id
        self.hotspot_id = hotspot_id
        self.stage = 0
        self.growth_timer = random.uniform(*MOLD_GROW_TIME)
        self.treated_with = None
        self.dead = False

    def update(self, dt, room_infected):
        if self.dead or self.stage >= MOLD_STAGES:
            return False
        speed = MOLD_INFECT_GROWTH if room_infected else 1.0
        self.growth_timer -= dt * speed
        if self.growth_timer <= 0:
            self.stage += 1
            self.growth_timer = random.uniform(*MOLD_GROW_TIME)
            return True
        return False

    def treat(self, tool):
        if tool == "spray":
            self.stage = 0
            self.treated_with = "spray"
            self.growth_timer = random.uniform(*MOLD_GROW_TIME)
        elif tool == "fire":
            self.dead = True
            self.treated_with = "fire"


class Routine:
    def __init__(self, room_id, hotspot_id, kind):
        self.room_id = room_id
        self.hotspot_id = hotspot_id
        self.kind = kind
        self.timer = ROUTINE_REACTION
        self.penalty = ROUTINE_PENALTY
        self.resolved = False
        self.matured = False
        info = ROUTINE_INFO.get(kind, ("Рутина", "Сделать", "готово"))
        self.title, self.action, self.done = info

    def update(self, dt):
        if self.resolved or self.matured:
            return False
        self.timer -= dt
        if self.timer <= 0:
            self.matured = True
            return True
        return False

    def resolve(self):
        self.resolved = True