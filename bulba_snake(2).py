import collections, json, math, random, ssl, sys, threading, time, traceback, urllib.parse, urllib.request, pygame

pygame.init()
W, H, CELL = 640, 640, 32
COLS, ROWS = W // CELL, H // CELL
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Бульба-Змейка 60 FPS")
clock = pygame.time.Clock()

f_hud = pygame.font.SysFont("Arial", 20, bold=True)
f_rate = pygame.font.SysFont("Arial", 18, bold=True)
f_btn = pygame.font.SysFont("Arial", 21, bold=True)
f_title = pygame.font.SysFont("Arial", 44, bold=True)
f_play = pygame.font.SysFont("Arial", 28, bold=True)
f_over = pygame.font.SysFont("Arial", 42, bold=True)
f_popup = pygame.font.SysFont("Arial", 22, bold=True)

BTN_RECT = pygame.Rect(W - 165, H - 70, 145, 50)
PLAY_BTN_RECT = pygame.Rect(W // 2 - 110, H // 2 + 120, 220, 56)
usd_text = "USD: загрузка..."


def create_potato_icon():
    surf = pygame.Surface((64, 64), pygame.SRCALPHA)
    pygame.draw.ellipse(surf, (130, 88, 38), (6, 12, 52, 40))
    pygame.draw.ellipse(surf, (186, 138, 68), (9, 15, 46, 34))
    pygame.draw.ellipse(surf, (224, 178, 102), (16, 20, 22, 11))
    for ex, ey in [(22, 34), (40, 28), (35, 41), (46, 36)]:
        pygame.draw.circle(surf, (110, 72, 30), (ex, ey), 2)
    pygame.draw.ellipse(surf, (62, 138, 52), (24, 4, 10, 14))
    pygame.draw.ellipse(surf, (82, 168, 68), (31, 6, 11, 13))
    return surf


ICON_SURF = create_potato_icon()
pygame.display.set_icon(ICON_SURF)

bg_surface = pygame.Surface((W, H))
for r in range(ROWS):
    for c in range(COLS):
        color = (33, 61, 39) if (r + c) % 2 == 0 else (27, 51, 32)
        pygame.draw.rect(bg_surface, color, (c * CELL, r * CELL, CELL, CELL))


def fetch_usd():
    global usd_text
    url = urllib.parse.urlunparse(("https", "api.nbrb.by", "/exrates/rates/431", "", "", ""))
    ctx = ssl.create_default_context()
    while True:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=8, context=ctx) as r:
                rate = float(json.loads(r.read().decode())["Cur_OfficialRate"])
                usd_text = f"1 USD = {rate:.4f} BYN"
        except Exception:
            try:
                unverified = ssl._create_unverified_context()
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=8, context=unverified) as r:
                    rate = float(json.loads(r.read().decode())["Cur_OfficialRate"])
                    usd_text = f"1 USD = {rate:.4f} BYN"
            except Exception as e:
                usd_text = f"USD: {type(e).__name__}"
        time.sleep(30)


threading.Thread(target=fetch_usd, daemon=True).start()


def cell_center(gx, gy):
    return gx * CELL + CELL / 2.0, gy * CELL + CELL / 2.0


def spawn_cell(snake):
    while True:
        gx, gy = random.randint(0, COLS - 1), random.randint(2, ROWS - 2)
        cell_rect = pygame.Rect(gx * CELL, gy * CELL, CELL, CELL)
        if (gx, gy) not in snake and not cell_rect.colliderect(BTN_RECT.inflate(16, 16)):
            return (gx, gy)


def draw_target(gx, gy, pulse=0.0):
    ix, iy = int(gx * CELL + CELL // 2), int(gy * CELL + CELL // 2 + math.sin(pulse * 5.0) * 2.5)
    glow_r = int(20 + math.sin(pulse * 6.0) * 3)
    glow = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
    pygame.draw.circle(glow, (255, 220, 90, 45), (glow_r, glow_r), glow_r)
    screen.blit(glow, (ix - glow_r, iy - glow_r))

    pygame.draw.ellipse(screen, (25, 38, 66), (ix - 14, iy + 6, 28, 14))
    pygame.draw.polygon(screen, (255, 255, 255), [(ix - 4, iy + 7), (ix + 4, iy + 7), (ix, iy + 16)])
    pygame.draw.polygon(screen, (198, 40, 40), [(ix - 2, iy + 9), (ix + 2, iy + 9), (ix, iy + 18)])
    pygame.draw.circle(screen, (115, 74, 48), (ix - 12, iy - 1), 4)
    pygame.draw.circle(screen, (115, 74, 48), (ix + 12, iy - 1), 4)
    pygame.draw.ellipse(screen, (45, 45, 48), (ix - 12, iy - 15, 24, 14))
    pygame.draw.ellipse(screen, (141, 95, 65), (ix - 11, iy - 12, 22, 24))
    pygame.draw.line(screen, (45, 45, 48), (ix - 7, iy - 5), (ix - 3, iy - 5), 2)
    pygame.draw.line(screen, (45, 45, 48), (ix + 3, iy - 5), (ix + 7, iy - 5), 2)
    pygame.draw.circle(screen, (255, 255, 255), (ix - 4, iy - 2), 2)
    pygame.draw.circle(screen, (255, 255, 255), (ix + 4, iy - 2), 2)
    pygame.draw.circle(screen, (0, 0, 0), (ix - 4, iy - 2), 1)
    pygame.draw.circle(screen, (0, 0, 0), (ix + 4, iy - 2), 1)
    pygame.draw.arc(screen, (255, 255, 255), (ix - 6, iy, 12, 7), math.pi, math.tau, 2)


def draw_lukashenko_head(hx, hy, fx, fy):
    pygame.draw.ellipse(screen, (30, 35, 45), (hx - 15, hy + 7, 30, 14))
    pygame.draw.polygon(screen, (255, 255, 255), [(hx - 5, hy + 8), (hx + 5, hy + 8), (hx, hy + 17)])
    pygame.draw.polygon(screen, (185, 35, 40), [(hx - 2, hy + 10), (hx + 2, hy + 10), (hx, hy + 19)])
    pygame.draw.circle(screen, (220, 178, 148), (hx - 13, hy - 1), 3)
    pygame.draw.circle(screen, (220, 178, 148), (hx + 13, hy - 1), 3)
    pygame.draw.ellipse(screen, (238, 198, 168), (hx - 12, hy - 14, 24, 26))
    pygame.draw.arc(screen, (95, 85, 78), (hx - 11, hy - 15, 22, 10), 0.1, math.pi * 0.85, 3)
    pygame.draw.line(screen, (95, 85, 78), (hx - 9, hy - 12), (hx + 8, hy - 13), 2)
    sx, sy = int(fx * 1.5), int(fy * 1.5)
    pygame.draw.line(screen, (75, 65, 58), (hx - 9 + sx, hy - 6 + sy), (hx - 3 + sx, hy - 5 + sy), 2)
    pygame.draw.line(screen, (75, 65, 58), (hx + 3 + sx, hy - 5 + sy), (hx + 9 + sx, hy - 6 + sy), 2)
    pygame.draw.circle(screen, (255, 255, 255), (hx - 5 + sx, hy - 3 + sy), 2)
    pygame.draw.circle(screen, (255, 255, 255), (hx + 5 + sx, hy - 3 + sy), 2)
    pygame.draw.circle(screen, (40, 45, 50), (hx - 5 + sx, hy - 3 + sy), 1.5)
    pygame.draw.circle(screen, (40, 45, 50), (hx + 5 + sx, hy - 3 + sy), 1.5)
    pygame.draw.ellipse(screen, (85, 72, 62), (hx - 8 + sx, hy + 2 + sy, 16, 5))
    pygame.draw.line(screen, (60, 50, 42), (hx + sx, hy + 2 + sy), (hx + sx, hy + 6 + sy), 1)


def draw_potato(x, y, ang):
    ix, iy = int(x), int(y)
    pygame.draw.ellipse(screen, (158, 114, 56), (ix - 11, iy - 8, 22, 16))
    pygame.draw.ellipse(screen, (204, 158, 86), (ix - 9, iy - 6, 18, 12))
    pygame.draw.ellipse(screen, (232, 192, 120), (ix - 5, iy - 4, 8, 4))
    ox, oy = int(math.cos(ang) * 4), int(math.sin(ang) * 3)
    pygame.draw.circle(screen, (110, 74, 32), (ix + ox, iy + oy), 1.5)
    pygame.draw.circle(screen, (110, 74, 32), (ix - ox, iy - oy), 1.5)


def new_state():
    snake = [(10, 10), (9, 10), (8, 10), (7, 10)]
    return {
        "snake": snake,
        "prev": list(snake),
        "dir": (0, 0),
        "input_q": collections.deque(maxlen=2),
        "face": (1, 0),
        "step_delay": 0.22,
        "timer": 0.0,
        "score": 0,
        "target": spawn_cell(snake),
        "shots": [],
        "trail": [],
        "parts": [],
        "rings": [],
        "popups": [],
        "shake": 0.0,
        "flash": 0.0,
        "anim_t": 0.0,
        "game_over": False,
    }


def interp_pos(p1, p2, t):
    x1, y1 = cell_center(*p1)
    x2, y2 = cell_center(*p2)
    if abs(p2[0] - p1[0]) > 1 or abs(p2[1] - p1[1]) > 1:
        return (x2, y2)
    return (x1 + (x2 - x1) * t, y1 + (y2 - y1) * t)


def fire(st):
    t = 1.0 if st["dir"] == (0, 0) else min(1.0, st["timer"] / st["step_delay"])
    hx, hy = interp_pos(st["prev"][0], st["snake"][0], t)
    fx, fy = st["face"]
    sx, sy = hx + fx * 16, hy + fy * 16
    st["shots"].append({"x": sx, "y": sy, "dx": fx, "dy": fy, "ang": 0.0, "t": 1.4})
    st["flash"] = 0.15
    st["shake"] = max(st["shake"], 0.08)
    for _ in range(8):
        ang = math.atan2(fy, fx) + random.uniform(-0.7, 0.7)
        spd = random.uniform(70, 180)
        st["parts"].append({
            "x": sx, "y": sy,
            "vx": math.cos(ang) * spd, "vy": math.sin(ang) * spd,
            "t": 0.22, "max_t": 0.22, "r": 3,
            "col": random.choice([(255, 230, 120), (255, 160, 50), (255, 255, 220)])
        })


def hit_target(st, hi, grow=True):
    tx, ty = cell_center(*st["target"])
    st["shake"] = 0.22
    st["rings"].append({"x": tx, "y": ty, "r": 8.0, "max_r": 68.0, "t": 0.35, "max_t": 0.35})
    st["popups"].append({"x": tx, "y": ty - 10, "text": "+10 БУЛЬБА!", "t": 0.85, "max_t": 0.85})

    palette = [(255, 215, 80), (232, 192, 120), (255, 140, 40), (255, 255, 200), (198, 60, 50)]
    for _ in range(28):
        a, s = random.uniform(0, math.tau), random.uniform(70, 290)
        lt = random.uniform(0.30, 0.55)
        st["parts"].append({
            "x": tx, "y": ty,
            "vx": math.cos(a) * s, "vy": math.sin(a) * s,
            "t": lt, "max_t": lt,
            "r": random.randint(3, 6),
            "col": random.choice(palette)
        })

    if grow:
        st["snake"].append(st["snake"][-1])
        st["prev"].append(st["prev"][-1])
    st["target"] = spawn_cell(st["snake"])
    st["step_delay"] = max(0.07, st["step_delay"] * 0.95)
    st["score"] += 10
    return max(hi, st["score"])


def draw_launch_menu(progress, menu_t, mouse_pos):
    screen.blit(bg_surface, (0, 0))
    dim = pygame.Surface((W, H), pygame.SRCALPHA)
    dim.fill((10, 22, 14, 175))
    screen.blit(dim, (0, 0))

    # Плавающие фоновые частицы
    for i in range(18):
        px = (i * 97 + int(menu_t * (20 + (i % 4) * 8))) % W
        py = (i * 73 + int(math.sin(menu_t * 2 + i) * 25)) % H
        pygame.draw.circle(screen, (90, 140, 80), (px, py), 2 + (i % 2))

    # Анимированная крупная иконка по центру
    bob_y = math.sin(menu_t * 3.5) * 6
    big_icon = pygame.transform.smoothscale(ICON_SURF, (116, 116))
    screen.blit(big_icon, (W // 2 - 58, int(H // 2 - 195 + bob_y)))

    # Заголовок
    shadow = f_title.render("БУЛЬБА-ЗМЕЙКА", True, (20, 35, 22))
    title = f_title.render("БУЛЬБА-ЗМЕЙКА", True, (255, 215, 75))
    screen.blit(shadow, (W // 2 - title.get_width() // 2 + 3, H // 2 - 62))
    screen.blit(title, (W // 2 - title.get_width() // 2, H // 2 - 65))

    sub = f_rate.render("АРКАДНЫЙ РЕЖИМ  •  60 FPS", True, (190, 225, 195))
    screen.blit(sub, (W // 2 - sub.get_width() // 2, H // 2 - 10))

    # Шкала загрузки с процентами
    pct = min(100, int(progress))
    bar_w, bar_h = 340, 26
    bar_x, bar_y = W // 2 - bar_w // 2, H // 2 + 35

    pygame.draw.rect(screen, (22, 42, 26), (bar_x, bar_y, bar_w, bar_h), border_radius=13)
    fill_w = int((bar_w - 6) * (pct / 100.0))
    if fill_w > 0:
        pygame.draw.rect(screen, (230, 155, 40), (bar_x + 3, bar_y + 3, fill_w, bar_h - 6), border_radius=10)
    pygame.draw.rect(screen, (255, 230, 140), (bar_x, bar_y, bar_w, bar_h), 2, border_radius=13)

    status_msg = f"Загрузка бульбы: {pct}%" if pct < 100 else "Готово к запуску! (100%)"
    p_txt = f_hud.render(status_msg, True, (255, 255, 255))
    screen.blit(p_txt, (W // 2 - p_txt.get_width() // 2, bar_y + 34))

    # Кнопка ИГРАТЬ появляется при 100%
    if pct >= 100:
        hovered = PLAY_BTN_RECT.collidepoint(mouse_pos)
        pulse = int(math.sin(menu_t * 6.0) * 4)
        btn_r = PLAY_BTN_RECT.inflate(pulse if hovered else 0, pulse if hovered else 0)
        btn_col = (68, 185, 82) if hovered else (46, 155, 62)

        pygame.draw.rect(screen, (20, 45, 24), btn_r.move(0, 4), border_radius=14)
        pygame.draw.rect(screen, btn_col, btn_r, border_radius=14)
        pygame.draw.rect(screen, (255, 255, 255), btn_r, 3, border_radius=14)

        play_lbl = f_play.render("ИГРАТЬ", True, (255, 255, 255))
        screen.blit(play_lbl, (btn_r.centerx - play_lbl.get_width() // 2, btn_r.centery - play_lbl.get_height() // 2))


def main():
    hi, st = 0, new_state()
    overlay = pygame.Surface((W, H), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 165))

    in_menu = True
    load_progress = 1.0
    menu_t = 0.0

    while True:
        dt = clock.tick(60) / 1000.0
        mouse_pos = pygame.mouse.get_pos()

        if in_menu:
            menu_t += dt
            if load_progress < 100.0:
                load_progress = min(100.0, load_progress + dt * 58.0)

            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif ev.type == pygame.KEYDOWN:
                    if load_progress >= 100.0 and ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                        in_menu = False
                elif ev.type == pygame.MOUSEBUTTONDOWN:
                    if load_progress >= 100.0 and PLAY_BTN_RECT.collidepoint(ev.pos):
                        in_menu = False

            draw_launch_menu(load_progress, menu_t, mouse_pos)
            pygame.display.flip()
            continue

        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif ev.type == pygame.KEYDOWN:
                if st["game_over"]:
                    if ev.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_r):
                        st = new_state()
                    continue

                last_dir = st["input_q"][-1] if st["input_q"] else st["dir"]
                dx, dy = last_dir
                new_dir = None

                if ev.key in (pygame.K_UP, pygame.K_w) and dy == 0:
                    new_dir = (0, -1)
                elif ev.key in (pygame.K_DOWN, pygame.K_s) and dy == 0:
                    new_dir = (0, 1)
                elif ev.key in (pygame.K_LEFT, pygame.K_a) and dx == 0 and last_dir != (0, 0):
                    new_dir = (-1, 0)
                elif ev.key in (pygame.K_RIGHT, pygame.K_d) and dx == 0:
                    new_dir = (1, 0)
                elif ev.key == pygame.K_SPACE:
                    fire(st)

                if new_dir and new_dir != last_dir:
                    st["input_q"].append(new_dir)

            elif ev.type == pygame.MOUSEBUTTONDOWN:
                pos = getattr(ev, "pos", None)
                if st["game_over"]:
                    st = new_state()
                elif pos and BTN_RECT.collidepoint(pos):
                    fire(st)

        st["anim_t"] += dt
        st["shake"] = max(0.0, st["shake"] - dt)

        if not st["game_over"]:
            st["flash"] = max(0.0, st["flash"] - dt)
            if st["input_q"]:
                st["face"] = st["input_q"][0]
            if st["dir"] == (0, 0) and st["input_q"]:
                st["timer"] = st["step_delay"]

            st["timer"] += dt
            if st["timer"] >= st["step_delay"]:
                st["timer"] %= st["step_delay"]
                if st["input_q"]:
                    st["dir"] = st["input_q"].popleft()
                dx, dy = st["dir"]
                if dx != 0 or dy != 0:
                    hx, hy = st["snake"][0]
                    nh = ((hx + dx) % COLS, (hy + dy) % ROWS)
                    if nh in st["snake"][:-1]:
                        st["game_over"] = True
                        st["shake"] = 0.45
                        hx_c, hy_c = cell_center(hx, hy)
                        for _ in range(32):
                            a, s = random.uniform(0, math.tau), random.uniform(50, 260)
                            st["parts"].append({
                                "x": hx_c, "y": hy_c,
                                "vx": math.cos(a) * s, "vy": math.sin(a) * s,
                                "t": 0.6, "max_t": 0.6, "r": 5,
                                "col": random.choice([(255, 70, 70), (255, 180, 60), (255, 255, 255)])
                            })
                    else:
                        st["prev"] = list(st["snake"])
                        st["snake"].insert(0, nh)
                        if nh == st["target"]:
                            hi = hit_target(st, hi, grow=False)
                            st["prev"].append(st["prev"][-1])
                        else:
                            st["snake"].pop()

            tx, ty = cell_center(*st["target"])
            ns = []
            for s in st["shots"]:
                st["trail"].append({"x": s["x"], "y": s["y"], "t": 0.16, "max_t": 0.16})
                s["x"] += s["dx"] * 680.0 * dt
                s["y"] += s["dy"] * 680.0 * dt
                s["ang"] += 14.0 * dt
                s["t"] -= dt
                if math.hypot(s["x"] - tx, s["y"] - ty) < 24:
                    hi = hit_target(st, hi, grow=True)
                    tx, ty = cell_center(*st["target"])
                    continue
                if 0 <= s["x"] <= W and 0 <= s["y"] <= H and s["t"] > 0:
                    ns.append(s)
            st["shots"] = ns

        # Обновление эффектов
        st["trail"] = [{**tr, "t": tr["t"] - dt} for tr in st["trail"] if tr["t"] - dt > 0]
        st["parts"] = [
            {**p, "x": p["x"] + p["vx"] * dt, "y": p["y"] + p["vy"] * dt, "vy": p["vy"] + 160.0 * dt, "t": p["t"] - dt}
            for p in st["parts"]
            if p["t"] - dt > 0
        ]
        st["rings"] = [
            {**rg, "r": rg["r"] + (rg["max_r"] - rg["r"]) * min(1.0, dt * 10.0), "t": rg["t"] - dt}
            for rg in st["rings"]
            if rg["t"] - dt > 0
        ]
        st["popups"] = [
            {**pp, "y": pp["y"] - 38.0 * dt, "t": pp["t"] - dt}
            for pp in st["popups"]
            if pp["t"] - dt > 0
        ]

        # Отрисовка мира на буферный холст (для тряски камеры)
        world = pygame.Surface((W, H))
        world.blit(bg_surface, (0, 0))

        # Смена target surface на world
        old_screen = screen
        globals()["screen"] = world

        draw_target(*st["target"], st["anim_t"])

        for rg in st["rings"]:
            alpha = int(200 * (rg["t"] / rg["max_t"]))
            rsurf = pygame.Surface((int(rg["r"] * 2 + 6), int(rg["r"] * 2 + 6)), pygame.SRCALPHA)
            pygame.draw.circle(rsurf, (255, 225, 110, alpha), (int(rg["r"] + 3), int(rg["r"] + 3)), int(rg["r"]), 3)
            world.blit(rsurf, (int(rg["x"] - rg["r"] - 3), int(rg["y"] - rg["r"] - 3)))

        for tr in st["trail"]:
            ratio = tr["t"] / tr["max_t"]
            rad = max(2, int(7 * ratio))
            pygame.draw.circle(world, (240, 195, 110), (int(tr["x"]), int(tr["y"])), rad)

        for p in st["parts"]:
            ratio = p["t"] / p["max_t"]
            rad = max(1, int(p["r"] * ratio))
            pygame.draw.circle(world, p["col"], (int(p["x"]), int(p["y"])), rad)

        for s in st["shots"]:
            draw_potato(s["x"], s["y"], s["ang"])

        t = 1.0 if (st["dir"] == (0, 0) or st["game_over"]) else min(1.0, st["timer"] / st["step_delay"])
        pts = [interp_pos(st["prev"][i], st["snake"][i], t) for i in range(len(st["snake"]))]
        tot = len(pts)

        for i in range(tot - 1):
            x1, y1 = pts[i]
            x2, y2 = pts[i + 1]
            if math.hypot(x2 - x1, y2 - y1) < CELL * 1.5:
                w_line = max(10, int(22 * (1.0 - (i / (tot + 3)) * 0.5)))
                pygame.draw.line(world, (30, 35, 45), (int(x1), int(y1)), (int(x2), int(y2)), w_line)
                pygame.draw.line(world, (185, 35, 40), (int(x1), int(y1)), (int(x2), int(y2)), max(2, w_line // 5))

        for idx in range(tot - 1, 0, -1):
            bx, by = int(pts[idx][0]), int(pts[idx][1])
            rad = max(6, int(11 * (1.0 - (idx / (tot + 3)) * 0.5)))
            pygame.draw.circle(world, (45, 52, 65) if idx % 2 == 0 else (30, 35, 45), (bx, by), rad)

        draw_lukashenko_head(int(pts[0][0]), int(pts[0][1]), *st["face"])

        for pp in st["popups"]:
            ptxt = f_popup.render(pp["text"], True, (255, 240, 100))
            pshad = f_popup.render(pp["text"], True, (30, 20, 10))
            world.blit(pshad, (int(pp["x"] - ptxt.get_width() // 2 + 2), int(pp["y"] + 2)))
            world.blit(ptxt, (int(pp["x"] - ptxt.get_width() // 2), int(pp["y"])))

        globals()["screen"] = old_screen

        ox = random.randint(-6, 6) if st["shake"] > 0 else 0
        oy = random.randint(-6, 6) if st["shake"] > 0 else 0
        screen.blit(world, (ox, oy))

        # Интерфейс
        pygame.draw.rect(screen, (230, 145, 40) if st["flash"] > 0 else (184, 110, 28), BTN_RECT, border_radius=8)
        pygame.draw.rect(screen, (255, 255, 255), BTN_RECT, 2, border_radius=8)
        bl = f_btn.render("БУЛЬБА", True, (255, 255, 255))
        screen.blit(bl, (BTN_RECT.centerx - bl.get_width() // 2, BTN_RECT.centery - bl.get_height() // 2))

        hud = f_hud.render(f"Счёт: {st['score']}  Рекорд: {hi}  x{round(0.22 / st['step_delay'], 1)}", True, (255, 255, 255))
        screen.blit(hud, (14, 12))

        rs = f_rate.render(usd_text, True, (255, 213, 79))
        rx = W - rs.get_width() - 14
        pygame.draw.rect(screen, (20, 38, 24), (rx - 8, 8, rs.get_width() + 16, rs.get_height() + 8), border_radius=6)
        screen.blit(rs, (rx, 12))

        if st["game_over"]:
            screen.blit(overlay, (0, 0))
            t1 = f_over.render("ИГРА ОКОНЧЕНА", True, (255, 85, 85))
            t2 = f_hud.render(f"Ваш счёт: {st['score']}   |   Рекорд: {hi}", True, (255, 255, 255))
            t3 = f_rate.render("Нажмите Пробел или кликните для новой игры", True, (200, 220, 200))
            screen.blit(t1, (W // 2 - t1.get_width() // 2, H // 2 - 60))
            screen.blit(t2, (W // 2 - t2.get_width() // 2, H // 2))
            screen.blit(t3, (W // 2 - t3.get_width() // 2, H // 2 + 40))

        pygame.display.flip()


try:
    main()
except Exception:
    traceback.print_exc()
