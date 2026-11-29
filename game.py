import random
from config import *
from rooms import ROOMS, HOTSPOTS, START_ROOM
from entities import Hotspot, Anomaly, Mold, Routine


class Game:
    def __init__(self, screen, settings=None, audio_manager=None):
        self.screen = screen
        self.settings = settings or {"difficulty": "normal"}
        self.audio_manager = audio_manager
        self.difficulty = DIFFICULTIES.get(self.settings.get("difficulty", "normal"), DIFFICULTIES["normal"])
        self.running = True
        self.paused = False
        self.state = "play"

        self.room_id = START_ROOM
        self.tension = 0.0
        self.shift_timer = SHIFT_DURATION
        self.ignored_anomalies = 0
        self.fixed_anomalies = 0
        self.molds_sprayed = 0
        self.molds_burned = 0

        from assets_loader import load_all_assets
        self.assets = load_all_assets()
        self.spot_sprites = self.assets["spots"]
        self.mold_sprites = self.assets["molds"]
        self.mold_mapping = self.assets.get("mold_mapping", {})
        self.lamp_overlay_red = self.assets["overlays"].get("lamp_red")
        self.lamp_overlay_yellow = self.assets["overlays"].get("lamp_yellow")
        if self.lamp_overlay_red:
            self.lamp_overlay_red.set_alpha(70)
        if self.lamp_overlay_yellow:
            self.lamp_overlay_yellow.set_alpha(70)
        self.frame = self.assets["overlays"].get("frame")
        

        self.rooms = {}
        for rid, data in ROOMS.items():
            spots = []
            for hid, rect, act in HOTSPOTS.get(rid, []):
                sprite_data = self.spot_sprites.get(act) 
                spots.append(Hotspot(hid, rect, act, sprite_data))
                
            self.rooms[rid] = {
                "name": data["name"],
                "neighbors": data["neighbors"],
                "spots": spots,
                "infected": False,
                "spray_cooldown": 0.0,
                "fire_mark": False,
            }

        self.anomalies = []
        self.molds = []
        self.routines = []

        self.routine_timer = random.uniform(*self.difficulty["routine_interval"])
        self.anomaly_timer = random.uniform(*self.difficulty["anomaly_interval"])
        self.mold_timer = random.uniform(*self.difficulty["mold_spawn_interval"])

        self.selected_mold = None
        self.hovered_spot = None
        self.hovered_btn = None
        self.message = ""
        self.message_timer = 0.0
        self.message_color = COL_TEXT

        self.transition_buttons = []
        self._rebuild_transition_buttons()

        self.minimap_layout = {
            "bedroom":  (2, 2),
            "kitchen":  (0, 0),
            "entrance": (1, 2),
            "bathroom": (0, 2),
            "living":   (1, 0),
        }

        self.snd_hover = load_sound("hover.wav")
        self.snd_click = load_sound("click.wav")
        self.snd_mold = load_sound("mold.wav")
        self.snd_fire = load_sound("fire.wav")
        self.snd_spray = load_sound("spray.wav")
        self.snd_growl = load_sound("growl.wav")
                # звуки для событий
        self.snd_door = load_sound("door.wav")
        self.snd_phone = load_sound("phone.wav")
        self.snd_sink = load_sound("sink.wav")
        self.snd_kettle = load_sound("kettle.wav")
        self.snd_window = load_sound("window.wav")
        self.snd_lamp = load_sound("lamp.wav")
        self.snd_wardrobe = load_sound("wardrobe.wav")
        self.snd_mirror = load_sound("mirror.wav")
        self.snd_tv = load_sound("tv.wav")

        self.bg_cache = {}
        for rid in ROOMS:
            img = load_image(f"rooms/bg_{rid}.png")
            if img:
                self.bg_cache[rid] = pygame.transform.scale(img, (WIDTH, HEIGHT))

        self.end_text = ""
        self.end_sub = ""

    def say(self, text, dur=2.0, color=COL_TEXT):
        self.message = text
        self.message_timer = dur
        self.message_color = color

    def play(self, snd):
        if self.audio_manager:
            self.audio_manager.play_sfx(snd)
        elif snd:
            snd.play()

    def current_room(self):
        return self.rooms[self.room_id]

    def room_spots(self):
        return self.current_room()["spots"]

    def find_hotspot(self, hid):
        for s in self.room_spots():
            if s.id == hid:
                return s
        return None

    def add_tension(self, amount):
        self.tension = max(0.0, min(TENSION_MAX, self.tension + amount))

    def go_to(self, rid):
        if rid in self.current_room()["neighbors"] and rid != self.room_id:
            self.room_id = rid
            self.selected_mold = None
            self._rebuild_transition_buttons()
            self.play(self.snd_click)
            self.say(f"→ {self.rooms[rid]['name']}", 1.0, COL_TEXT_DIM)

    def _rebuild_transition_buttons(self):
        self.transition_buttons = []
        neighbors = self.current_room()["neighbors"]
        btn_w, btn_h = 200, 50
        gap = 20
        total_w = len(neighbors) * btn_w + (len(neighbors) - 1) * gap
        x0 = (WIDTH - total_w) // 2
        y = HEIGHT - 100
        for i, nid in enumerate(neighbors):
            rect = pygame.Rect(x0 + i * (btn_w + gap), y, btn_w, btn_h)
            self.transition_buttons.append((rect, nid))

    def _free_hotspots_in(self, rid):
        taken = set()
        for a in self.anomalies:
            if a.room_id == rid:
                taken.add(a.hotspot_id)
        for r in self.routines:
            if r.room_id == rid:
                taken.add(r.hotspot_id)
        for m in self.molds:
            if m.room_id == rid and not m.dead:
                taken.add(m.hotspot_id)
        return [s for s in self.rooms[rid]["spots"] if s.id not in taken]

    def spawn_routine(self):
        candidates = [rid for rid in self.rooms if rid != self.room_id]
        random.shuffle(candidates)
        for rid in candidates:
            free = self._free_hotspots_in(rid)
            if free:
                spot = random.choice(free)
                self.routines.append(Routine(rid, spot.id, spot.action_type, reaction=self.difficulty["routine_reaction"]))
                
                snd = getattr(self, f"snd_{spot.action_type}", None)
                self.play(snd)
                return

    def spawn_anomaly(self):
        candidates = [rid for rid in self.rooms if rid != self.room_id]
        random.shuffle(candidates)
        for rid in candidates:
            free = self._free_hotspots_in(rid)
            if free:
                spot = random.choice(free)
                self.anomalies.append(Anomaly(rid, spot.id, spot.action_type, lifetime=self.difficulty["anomaly_lifetime"]))
                
                snd = getattr(self, f"snd_{spot.action_type}", None)
                self.play(snd)
                return
    def spawn_mold(self):
        active = [m for m in self.molds if not m.dead and m.stage < MOLD_STAGES]
        if len(active) >= MOLD_MAX_ACTIVE:
            return
        candidates = [rid for rid in self.rooms if rid != self.room_id]
        random.shuffle(candidates)
        for rid in candidates:
            free = self._free_hotspots_in(rid)
            if free:
                spot = random.choice(free)
                self.molds.append(Mold(rid, spot.id, grow_time=self.difficulty["mold_grow_time"]))
                return

    def update(self, dt):
        if self.state != "play" or self.paused:
            return

        self.shift_timer -= dt
        if self.shift_timer <= 0:
            self.end_game("shift")
            return

        self.tension = max(0.0, self.tension - self.difficulty["tension_decay"] * dt)
        infected = sum(1 for r in self.rooms.values() if r["infected"])
        if self.tension >= TENSION_FAIL or infected > 4:
            self.end_game("consumed")
            return

        self.routine_timer -= dt
        if self.routine_timer <= 0:
            self.spawn_routine()
            self.routine_timer = random.uniform(*self.difficulty["routine_interval"])

        self.anomaly_timer -= dt
        if self.anomaly_timer <= 0:
            self.spawn_anomaly()
            self.anomaly_timer = random.uniform(*self.difficulty["anomaly_interval"])

        self.mold_timer -= dt
        if self.mold_timer <= 0:
            self.spawn_mold()
            self.mold_timer = random.uniform(*self.difficulty["mold_spawn_interval"])

        for r in list(self.routines):
            if r.update(dt):
                self.add_tension(r.penalty)
                self.say(f"Пропущено: {r.title} ({self.rooms[r.room_id]['name']})", 2.5, COL_WARN)
                self.routines.remove(r)
            elif r.resolved:
                self.routines.remove(r)

        for a in list(self.anomalies):
            if a.update(dt):
                self.add_tension(a.penalty)
                self.ignored_anomalies += 1
                if random.random() < self.difficulty["anomaly_infect_chance"]:
                    self.rooms[a.room_id]["infected"] = True
                self.say(f"Галлюцинация не проверена: {self.rooms[a.room_id]['name']}", 2.5, COL_WARN)
                self.play(self.snd_growl)
                self.anomalies.remove(a)
            elif a.resolved:
                self.anomalies.remove(a)

        for m in list(self.molds):
            room = self.rooms[m.room_id]
            grew = m.update(dt, room["infected"])
            if grew:
                if m.stage >= MOLD_STAGES:
                    room["infected"] = True
                    self.say(f"Комната заражена: {room['name']}", 2.5, COL_MOLD)
                    self.play(self.snd_growl)
                else:
                    self.play(self.snd_mold)
            if m.dead:
                self.molds.remove(m)


        for room in self.rooms.values():
            if room["spray_cooldown"] > 0:
                room["spray_cooldown"] = max(0.0, room["spray_cooldown"] - dt)

        if self.message_timer > 0:
            self.message_timer -= dt

    def click_hotspot(self, spot):
        rid = self.room_id

        for r in self.routines:
            if r.room_id == rid and r.hotspot_id == spot.id and not r.resolved:
                r.resolve()
                self.play(self.snd_click)  # <--- Только клик!
                self.say(f"Сделано: {r.title} — {r.done}", 1.5, COL_GOOD)
                return
            
        for a in self.anomalies:
            if a.room_id == rid and a.hotspot_id == spot.id and not a.resolved:
                a.resolve()
                self.fixed_anomalies += 1
                self.add_tension(3)
                self.play(self.snd_click)  # <--- Только клик!
                self.say(f"Замечено: {a.title} — {a.done}", 1.5, COL_GOOD)
                return
            
            
        for m in self.molds:
            if m.room_id == rid and m.hotspot_id == spot.id and not m.dead:
                self.selected_mold = (spot, m)
                self.say("Спрей [1] / Зажигалка [2] / Esc — отмена", 3.0)
                return

        self.play(self.snd_click)
        self.say(f"{spot.action_type}: всё нормально", 1.0, COL_TEXT_DIM)

    def treat_selected(self, tool):
        if not self.selected_mold:
            return
        spot, mold = self.selected_mold
        room = self.rooms[mold.room_id]
        if tool == "spray":
            mold.treat("spray")
            room["spray_cooldown"] = MOLD_SPRAY_COOLDOWN
            self.molds_sprayed += 1
            self.play(self.snd_spray)
            self.say("Спрей: неокрепшая часть отмерла, на восстановление уйдёт некоторое время", 1.8)
        elif tool == "fire":
            if self.tension > 3*TENSION_FAIL/4:
                self.end_game("burned")
            mold.treat("fire")
            room["fire_mark"] = True
            self.add_tension(MOLD_FIRE_TENSION)
            self.molds_burned += 1
            self.play(self.snd_fire)
            self.say("Зажигалка: выжжено полностью, но с огнём надо быть осторожным", 1.8, COL_WARN)
        self.selected_mold = None

    def handle_event(self, event):
        if event.type == pygame.QUIT:
            self.running = False
            return

        if event.type == pygame.KEYDOWN:
            if self.state == "end":
                if event.key == pygame.K_r:
                    self.__init__(self.screen, self.settings, self.audio_manager)
                elif event.key == pygame.K_ESCAPE:
                    self.running = False
                return
            if event.key == pygame.K_p:
                self.paused = not self.paused
                return
            if event.key == pygame.K_ESCAPE:
                if self.selected_mold:
                    self.selected_mold = None
                else:
                    self.running = False
                return
            if self.selected_mold:
                if event.key in (pygame.K_1, pygame.K_KP1):
                    self.treat_selected("spray")
                elif event.key in (pygame.K_2, pygame.K_KP2):
                    self.treat_selected("fire")
            return

        if event.type == pygame.MOUSEMOTION:
            self.hovered_spot = None
            self.hovered_btn = None
            for s in self.room_spots():
                if s.contains(event.pos):
                    self.hovered_spot = s
                    break
            for rect, rid in self.transition_buttons:
                if rect.collidepoint(event.pos):
                    self.hovered_btn = (rect, rid)
                    break
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.state == "end" or self.paused:
                return
            for rect, rid in self.transition_buttons:
                if rect.collidepoint(event.pos):
                    self.go_to(rid)
                    return
            for s in self.room_spots():
                if s.contains(event.pos):
                    self.click_hotspot(s)
                    return

    def end_game(self, reason):
        self.state = "end"
        if reason == "consumed":
            self.end_text = "ОНО ПОВСЮДУ"
            self.end_sub = "Ты больше не в состоянии справиться с этим. Просто сдайся. Концовка 1/6"
        elif reason == "burned":
            self.end_text = "ГОРИ ГОРИ ЯСНО"
            self.end_sub = (f"Из-за твоей неосторожности начался пожар. "
                            f"Не используй зажигалку когда руки трясутся. Концовка 2/6")
        elif reason == "shift":
            infected = sum(1 for r in self.rooms.values() if r["infected"])
            if self.tension < 35 and self.fixed_anomalies == 0 and self.molds_burned == 0:
                self.end_text = "ТИХАЯ СМЕНА"
                self.end_sub = "Ничего не произошло. Думаешь игнорировать это было хорошей идеей? Концовка 3/6"
            elif self.tension < 70 and infected == 0:
                self.end_text = "УТРО"
                self.end_sub = (f"Ты дожил. Проверено: {self.fixed_anomalies}, "
                                f"пропущено: {self.ignored_anomalies}. Концовка 6/6")
            elif self.molds_burned >= 2:
                self.end_text = "ПОЖАРНИК"
                self.end_sub = ("Ты выжег слишком много. Квартире понадобится ремонт. Концовка 5/6")
            else:
                self.end_text = "ПОЧТИ"
                self.end_sub = (f"Ты не пострадал, но жить здесь больше нельзя."
                                f"Заражено комнат: {infected}. Концовка 4/6")

    def draw(self):
        if self.state == "end":
            self.draw_end()
            pygame.display.flip()
            return

        self.screen.fill(COL_BG)

        if self.room_id in self.bg_cache:
            self.screen.blit(self.bg_cache[self.room_id], (0, 0))
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 90))
            self.screen.blit(overlay, (0, 0))
        else:
            base = pygame.Rect(80, 80, WIDTH - 160, HEIGHT - 220)
            room = self.current_room()
            color = COL_ROOM_INFECTED if room["infected"] else COL_ROOM
            pygame.draw.rect(self.screen, color, base)
            if room["infected"]:
                pygame.draw.rect(self.screen, COL_MOLD_DARK, base, 4)

        room = self.current_room()
        name = FONT_BIG.render(room["name"], True, COL_TEXT)
        self.screen.blit(name, (90, 90))
        if room["infected"]:
            inf = FONT_SMALL.render("[ ЗАРАЖЕНА ]", True, COL_MOLD)
            self.screen.blit(inf, (90 + name.get_width() + 20, 110))

        for s in room["spots"]:
            is_active = False
            has_anomaly = False
            has_routine = False

            for r in self.routines:
                if r.room_id == self.room_id and r.hotspot_id == s.id:
                    is_active = True
                    has_routine = True
            for a in self.anomalies:
                if a.room_id == self.room_id and a.hotspot_id == s.id:
                    is_active = True
                    has_anomaly = True
                    
            s.draw(self.screen, s is self.hovered_spot, is_active, has_anomaly, has_routine)

            for r in self.routines:
                if r.room_id == self.room_id and r.hotspot_id == s.id:
                    cx = s.rect().centerx
                    cy = s.rect().y - 12
                    pygame.draw.circle(self.screen, COL_GOOD, (cx, cy), 7)
                    t = FONT_TINY.render(f"{r.title} [{r.timer:.1f}]", True, COL_GOOD)
                    self.screen.blit(t, (s.rect().x, s.rect().y - 30))

            for a in self.anomalies:
                if a.room_id == self.room_id and a.hotspot_id == s.id:
                    cx = s.rect().centerx
                    cy = s.rect().y - 12
                    pygame.draw.circle(self.screen, COL_WARN, (cx, cy), 7)
                    t = FONT_TINY.render(f"{a.title} [{a.timer:.1f}]", True, COL_WARN)
                    self.screen.blit(t, (s.rect().x, s.rect().y - 30))

        for m in self.molds:
            if m.room_id == self.room_id and not m.dead:
                spot = self.find_hotspot(m.hotspot_id)
                if spot:
                    r = spot.rect()
                    mold_name = self.mold_mapping.get(spot.action_type, spot.action_type)
                    mold_set = self.mold_sprites.get(mold_name, self.mold_sprites.get("default"))
                    img = mold_set[min(m.stage, 2)]
                    
                    if img:
                        scaled_mold = pygame.transform.scale(img, (r.width, r.height))
                        mold_rect = scaled_mold.get_rect(center=(r.centerx, r.centery))
                        self.screen.blit(scaled_mold, mold_rect)
                    
                    t = FONT_TINY.render(f"плесень {m.stage}/{MOLD_STAGES}", True, COL_TEXT)
                    self.screen.blit(t, (r.x, r.bottom + 2))
                    
        has_lamp_routine = False
        has_lamp_anomaly = False

        for r in self.routines:
            if r.room_id == self.room_id and r.kind == "lamp":
                has_lamp_routine = True
        for a in self.anomalies:
            if a.room_id == self.room_id and a.kind == "lamp":
                has_lamp_anomaly = True

        if has_lamp_anomaly and self.lamp_overlay_red:
            self.screen.blit(self.lamp_overlay_red, (0,0), special_flags=pygame.BLEND_RGB_ADD)
        elif has_lamp_routine and self.lamp_overlay_yellow:
            current_time = pygame.time.get_ticks()
            if (current_time // 250)%2 == 0:
                self.screen.blit(self.lamp_overlay_yellow, (0,0))

        if self.frame:
            self.screen.blit(self.frame,(0,0))

        for rect, rid in self.transition_buttons:
            hovered = self.hovered_btn and self.hovered_btn[0] == rect
            color = COL_BTN_HOVER if hovered else COL_BTN
            pygame.draw.rect(self.screen, color, rect)
            pygame.draw.rect(self.screen, COL_BTN_BORDER, rect, 2)
            t = FONT_SMALL.render(f"→ {self.rooms[rid]['name']}", True, COL_TEXT)
            self.screen.blit(t, (rect.x + 10, rect.y + 14))

        self.draw_ui()
        self.draw_minimap()

        if self.paused:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 180))
            self.screen.blit(overlay, (0, 0))
            p = FONT_BIG.render("ПАУЗА (P — продолжить)", True, COL_TEXT)
            self.screen.blit(p, (WIDTH // 2 - p.get_width() // 2, HEIGHT // 2 - 20))

        pygame.display.flip()

    def draw_ui(self):
        bar = pygame.Rect(90, 30, 300, 18)
        pygame.draw.rect(self.screen, COL_UI, bar)
        pygame.draw.rect(self.screen, COL_TENSION, bar, 2)
        fill = int(bar.width * self.tension / TENSION_MAX)
        pygame.draw.rect(self.screen, COL_TENSION, (bar.x, bar.y, fill, bar.height))

        mins = int(self.shift_timer // 60)
        secs = int(self.shift_timer % 60)
        t = FONT.render(f"Смена: {mins:02d}:{secs:02d}", True, COL_TEXT)
        self.screen.blit(t, (WIDTH - 260, 28))

        if self.message_timer > 0:
            m = FONT.render(self.message, True, self.message_color)
            self.screen.blit(m, (90, HEIGHT - 140))

        hint = FONT_SMALL.render("ЛКМ — действие · 1/2 — инструмент · P — пауза · Esc — выход", True, COL_TEXT_DIM)
        self.screen.blit(hint, (90, HEIGHT - 30))

    def draw_minimap(self):
        if not hasattr(self, "minimap_layout"):
            return
        box_w, box_h = 160, 160
        x0 = WIDTH - box_w - 30
        y0 = 70
        bg = pygame.Rect(x0, y0, box_w, box_h)
        pygame.draw.rect(self.screen, COL_UI, bg)
        pygame.draw.rect(self.screen, COL_BTN_BORDER, bg, 2)

        cell = 36
        for rid, (cx, cy) in self.minimap_layout.items():
            rx = x0 + 20 + cx * (cell + 8)
            ry = y0 + 20 + cy * (cell + 8)
            if rid == 'living':
                cell = cell * 2 + 10
            r = pygame.Rect(rx, ry, cell, cell)
            room = self.rooms[rid]
            color = COL_ROOM_INFECTED if room["infected"] else COL_BTN
            if rid == self.room_id:
                color = COL_GOOD
            pygame.draw.rect(self.screen, color, r)
            pygame.draw.rect(self.screen, COL_BTN_BORDER, r, 1)
            
            cx_c, cy_c = r.centerx, r.centery
            for a in self.anomalies:
                if a.room_id == rid:
                    pygame.draw.circle(self.screen, COL_WARN, (cx_c, cy_c), 3)
                    break
            for m in self.molds:
                if m.room_id == rid and not m.dead:
                    pygame.draw.circle(self.screen, COL_MOLD, (cx_c, cy_c), 3)
                    break

    def draw_end(self):
        self.screen.fill((10, 10, 12))
        t = FONT_HUGE.render(self.end_text, True, COL_TEXT)
        self.screen.blit(t, (WIDTH // 2 - t.get_width() // 2, HEIGHT // 2 - 80))
        s = FONT.render(self.end_sub, True, COL_TEXT_DIM)
        self.screen.blit(s, (WIDTH // 2 - s.get_width() // 2, HEIGHT // 2 + 10))
        r = FONT_SMALL.render("R — заново  ·  Esc — выход", True, COL_TEXT_DIM)
        self.screen.blit(r, (WIDTH // 2 - r.get_width() // 2, HEIGHT // 2 + 80))
