import pygame
import sys
import random
import math

# --- INITIERING ---
pygame.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Tank Battle - Final Version")

# Färger
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARK_GREY = (50, 50, 50)
RED = (180, 0, 0)
BLUE = (0, 0, 180)
GREEN = (0, 180, 0)
GRAY_WALL = (100, 100, 100)

# Vapen-färger
YELLOW = (255, 255, 0)   # Machinegun
CYAN = (0, 255, 255)     # Plasma
ORANGE = (255, 165, 0)   # Shotgun
PURPLE = (255, 0, 255)   # Laser

FPS = 60
TANK_SIZE = 40
SPEED = 3

font_big = pygame.font.SysFont(None, 80)
font_med = pygame.font.SysFont(None, 40)
font_small = pygame.font.SysFont(None, 30)

# --- BANAN ---
walls = [
    pygame.Rect(300, 100, 200, 50),
    pygame.Rect(300, 450, 200, 50),
    pygame.Rect(100, 200, 50, 200),
    pygame.Rect(650, 200, 50, 200),
    pygame.Rect(380, 280, 40, 40)
]

# --- KLASSER ---

class Bullet:
    def __init__(self, x, y, direction, weapon_type, angle_offset=0):
        self.weapon_type = weapon_type
        self.rect = pygame.Rect(x, y, 0, 0) 
        self.life = 100 
        
        speed = 0
        if self.weapon_type == "MACHINEGUN":
            speed = 12
            self.color = YELLOW
            self.rect.width, self.rect.height = 6, 6
            self.damage = 1
        elif self.weapon_type == "PLASMA":
            speed = 7
            self.color = CYAN
            self.rect.width, self.rect.height = 20, 20
            self.damage = 1
        elif self.weapon_type == "SHOTGUN":
            speed = 10
            self.color = ORANGE
            self.rect.width, self.rect.height = 8, 8
            self.life = 25 
            self.damage = 1
        elif self.weapon_type == "LASER":
            speed = 25 
            self.color = PURPLE
            self.rect.width, self.rect.height = 4, 4
            self.damage = 1

        # Vektorer för rörelse
        base_angle = 0
        if direction == "UP": base_angle = -90
        elif direction == "DOWN": base_angle = 90
        elif direction == "LEFT": base_angle = 180
        elif direction == "RIGHT": base_angle = 0
        
        final_angle = math.radians(base_angle + angle_offset)
        self.vx = speed * math.cos(final_angle)
        self.vy = speed * math.sin(final_angle)

    def move(self):
        self.rect.x += self.vx
        self.rect.y += self.vy
        self.life -= 1 

    def draw(self, surface):
        if self.weapon_type == "PLASMA":
            pygame.draw.circle(surface, self.color, self.rect.center, self.rect.width // 2)
        else:
            pygame.draw.rect(surface, self.color, self.rect)

class Tank:
    def __init__(self, x, y, color, controls, start_weapon="MACHINEGUN"):
        self.rect = pygame.Rect(x, y, TANK_SIZE, TANK_SIZE)
        self.color = color
        self.start_pos = (x, y) 
        self.turret_color = (max(0, color[0]-50), max(0, color[1]-50), max(0, color[2]-50))
        self.controls = controls 
        self.direction = "UP"
        self.bullets = []
        self.cooldown = 0
        self.weapons_list = ["MACHINEGUN", "PLASMA", "SHOTGUN", "LASER"]
        self.current_weapon_index = self.weapons_list.index(start_weapon)
        self.switch_cooldown = 0
        self.health = 3 

    def get_weapon_name(self):
        return self.weapons_list[self.current_weapon_index]

    def reset(self):
        self.rect.x, self.rect.y = self.start_pos
        self.health = 3
        self.bullets = []
        self.direction = "UP"

    def move(self, keys_pressed, walls):
        if not self.controls: return 
        old_x, old_y = self.rect.x, self.rect.y
        if keys_pressed[self.controls[0]]: self.direction = "UP"; self.rect.y -= SPEED
        if keys_pressed[self.controls[1]]: self.direction = "DOWN"; self.rect.y += SPEED
        if keys_pressed[self.controls[2]]: self.direction = "LEFT"; self.rect.x -= SPEED
        if keys_pressed[self.controls[3]]: self.direction = "RIGHT"; self.rect.x += SPEED
        self.check_collision(walls, old_x, old_y)

    def check_collision(self, walls, old_x, old_y):
        self.rect.clamp_ip(screen.get_rect())
        for wall in walls:
            if self.rect.colliderect(wall):
                self.rect.x = old_x
                self.rect.y = old_y
                return True
        return False

    def switch_weapon(self):
        if self.switch_cooldown == 0:
            self.current_weapon_index += 1
            if self.current_weapon_index >= len(self.weapons_list):
                self.current_weapon_index = 0
            self.switch_cooldown = 30

    def shoot(self):
        # Här styrs hastigheten av cooldown, inte av hur snabbt man trycker
        if self.cooldown == 0:
            weapon = self.get_weapon_name()
            cx, cy = self.rect.centerx, self.rect.centery
            
            if weapon == "SHOTGUN":
                self.bullets.append(Bullet(cx, cy, self.direction, weapon, 0))
                self.bullets.append(Bullet(cx, cy, self.direction, weapon, -15))
                self.bullets.append(Bullet(cx, cy, self.direction, weapon, 15))
                self.cooldown = 50 
            else:
                self.bullets.append(Bullet(cx, cy, self.direction, weapon))
                if weapon == "MACHINEGUN": self.cooldown = 8
                elif weapon == "PLASMA": self.cooldown = 40
                elif weapon == "LASER": self.cooldown = 60

    def update(self, walls):
        if self.cooldown > 0: self.cooldown -= 1
        if self.switch_cooldown > 0: self.switch_cooldown -= 1
        
        for bullet in self.bullets[:]:
            bullet.move()
            if bullet.life <= 0 or not screen.get_rect().colliderect(bullet.rect):
                self.bullets.remove(bullet)
                continue
            
            hit_wall = False
            for wall in walls:
                if bullet.rect.colliderect(wall):
                    hit_wall = True
                    break
            if hit_wall:
                self.bullets.remove(bullet)

    def draw(self, surface):
        # HP Bar
        pygame.draw.rect(surface, RED, (self.rect.x, self.rect.y - 10, TANK_SIZE, 5))
        pygame.draw.rect(surface, GREEN, (self.rect.x, self.rect.y - 10, TANK_SIZE * (self.health/3), 5))

        # Tank Grafik
        tread_thick = 6
        if self.direction in ["UP", "DOWN"]:
            pygame.draw.rect(surface, DARK_GREY, (self.rect.left, self.rect.top, tread_thick, TANK_SIZE))
            pygame.draw.rect(surface, DARK_GREY, (self.rect.right - tread_thick, self.rect.top, tread_thick, TANK_SIZE))
            body_rect = pygame.Rect(self.rect.left + tread_thick, self.rect.top, TANK_SIZE - tread_thick*2, TANK_SIZE)
        else:
            pygame.draw.rect(surface, DARK_GREY, (self.rect.left, self.rect.top, TANK_SIZE, tread_thick))
            pygame.draw.rect(surface, DARK_GREY, (self.rect.left, self.rect.bottom - tread_thick, TANK_SIZE, tread_thick))
            body_rect = pygame.Rect(self.rect.left, self.rect.top + tread_thick, TANK_SIZE, TANK_SIZE - tread_thick*2)

        pygame.draw.rect(surface, self.color, body_rect)
        pygame.draw.rect(surface, self.turret_color, self.rect.inflate(-14, -14))

        # Pipa
        current = self.get_weapon_name()
        barrel_color = BLACK
        barrel_thick = 4
        if current == "PLASMA": barrel_color = CYAN; barrel_thick = 8
        elif current == "SHOTGUN": barrel_color = ORANGE; barrel_thick = 6
        elif current == "LASER": barrel_color = PURPLE; barrel_thick = 2
        
        barrel_len = 12
        if self.direction == "UP": pygame.draw.rect(surface, barrel_color, (self.rect.centerx - barrel_thick//2, self.rect.top - barrel_len, barrel_thick, barrel_len))
        elif self.direction == "DOWN": pygame.draw.rect(surface, barrel_color, (self.rect.centerx - barrel_thick//2, self.rect.bottom, barrel_thick, barrel_len))
        elif self.direction == "LEFT": pygame.draw.rect(surface, barrel_color, (self.rect.left - barrel_len, self.rect.centery - barrel_thick//2, barrel_len, barrel_thick))
        elif self.direction == "RIGHT": pygame.draw.rect(surface, barrel_color, (self.rect.right, self.rect.centery - barrel_thick//2, barrel_len, barrel_thick))
        
        for bullet in self.bullets: bullet.draw(surface)

class CPUTank(Tank):
    def __init__(self, x, y, color, start_weapon, difficulty):
        super().__init__(x, y, color, None, start_weapon)
        self.move_timer = 0
        self.current_move_dir = random.choice(["UP", "DOWN", "LEFT", "RIGHT"])
        self.difficulty = difficulty 

    def ai_move(self, target_tank, walls):
        old_x, old_y = self.rect.x, self.rect.y
        
        # Byt vapen ibland
        if random.randint(0, 500) == 0: self.switch_weapon()

        should_shoot = False
        x_aligned = abs(self.rect.centerx - target_tank.rect.centerx) < 30
        y_aligned = abs(self.rect.centery - target_tank.rect.centery) < 30

        if x_aligned:
            self.direction = "UP" if self.rect.y > target_tank.rect.y else "DOWN"
            should_shoot = True
        elif y_aligned:
            self.direction = "LEFT" if self.rect.x > target_tank.rect.x else "RIGHT"
            should_shoot = True

        if should_shoot:
            chance = 2 if self.difficulty == "NORMAL" else (0 if self.difficulty == "HARD" else 6)
            if random.randint(0, 10) > chance: self.shoot()

        self.move_timer -= 1
        reaction = 15 if self.difficulty == "HARD" else (40 if self.difficulty == "NORMAL" else 60)

        if self.move_timer <= 0:
            chase_chance = 0.9 if self.difficulty == "HARD" else (0.5 if self.difficulty == "NORMAL" else 0.2)
            if random.random() < chase_chance:
                dx = target_tank.rect.x - self.rect.x
                dy = target_tank.rect.y - self.rect.y
                if abs(dx) > abs(dy): self.current_move_dir = "RIGHT" if dx > 0 else "LEFT"
                else: self.current_move_dir = "DOWN" if dy > 0 else "UP"
            else:
                self.current_move_dir = random.choice(["UP", "DOWN", "LEFT", "RIGHT"])
            self.move_timer = reaction
        
        if self.current_move_dir == "UP": self.rect.y -= SPEED; self.direction = "UP"
        if self.current_move_dir == "DOWN": self.rect.y += SPEED; self.direction = "DOWN"
        if self.current_move_dir == "LEFT": self.rect.x -= SPEED; self.direction = "LEFT"
        if self.current_move_dir == "RIGHT": self.rect.x += SPEED; self.direction = "RIGHT"

        if self.check_collision(walls, old_x, old_y): self.move_timer = 0 


# --- HJÄLPFUNKTIONER ---
def draw_text_centered(text, y_offset, color=WHITE, font=font_small):
    text_obj = font.render(text, True, color)
    rect = text_obj.get_rect(center=(WIDTH//2, HEIGHT//2 + y_offset))
    screen.blit(text_obj, rect)

def play_round(tank1, tank2, game_mode, score_p1, score_p2):
    tank1.reset()
    tank2.reset()
    round_running = True
    clock = pygame.time.Clock()
    
    while round_running:
        clock.tick(FPS)
        
        # --- 1. EVENT LOOPEN (Här kollar vi enstaka tryck) ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                # Endast vapenbyte och restart ligger här
                if event.key == tank1.controls[5]: tank1.switch_weapon()
                if game_mode == "2P":
                    if event.key == tank2.controls[5]: tank2.switch_weapon()
                if event.key == pygame.K_r: return "RESTART"

        # --- 2. MAIN LOOPEN (Här kollar vi nedhållna knappar) ---
        keys = pygame.key.get_pressed()
        
        # P1
        tank1.move(keys, walls)
        if keys[tank1.controls[4]]: # SPACE hålls inne
            tank1.shoot()

        # P2
        if game_mode == "2P":
            tank2.move(keys, walls)
            if keys[tank2.controls[4]]: # ENTER hålls inne
                tank2.shoot()
        else:
            tank2.ai_move(tank1, walls)
        
        tank1.update(walls)
        tank2.update(walls)

        # Kollisioner
        for b in tank1.bullets:
            if b.rect.colliderect(tank2.rect):
                tank1.bullets.remove(b)
                tank2.health -= 1
        for b in tank2.bullets:
            if b.rect.colliderect(tank1.rect):
                tank2.bullets.remove(b)
                tank1.health -= 1

        if tank1.health <= 0: return "P2"
        if tank2.health <= 0: return "P1"

        # RITA
        screen.fill(BLACK)
        for w in walls: pygame.draw.rect(screen, GRAY_WALL, w)
        tank1.draw(screen)
        tank2.draw(screen)
        
        score_text = font_med.render(f"{score_p1} - {score_p2}", True, WHITE)
        screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, 20))
        pygame.display.flip()

def main_menu():
    mode = "1P"
    weapons = ["MACHINEGUN", "PLASMA", "SHOTGUN", "LASER"]
    w_index = 0
    difficulty = "NORMAL"
    
    while True:
        screen.fill(BLACK)
        draw_text_centered("TANK BATTLE: ARSENAL", -200, ORANGE, font_big)
        
        c1 = GREEN if mode == "1P" else WHITE
        c2 = GREEN if mode == "2P" else WHITE
        draw_text_centered("[1] En Spelare", -100, c1)
        draw_text_centered("[2] Två Spelare", -70, c2)

        w_name = weapons[w_index]
        w_color = WHITE
        if w_name == "MACHINEGUN": w_color = YELLOW
        elif w_name == "PLASMA": w_color = CYAN
        elif w_name == "SHOTGUN": w_color = ORANGE
        elif w_name == "LASER": w_color = PURPLE
        
        draw_text_centered(f"Startvapen: < {w_name} >", 0, w_color, font_med)
        draw_text_centered("(Tryck M för att byta startvapen)", 30, DARK_GREY, font_small)

        if mode == "1P":
            draw_text_centered(f"Svårighet: {difficulty}", 90, WHITE)
            draw_text_centered("[E] Easy   [N] Normal   [H] Hard", 120, WHITE)
        
        draw_text_centered("Tryck [ENTER] för START", 200, RED)

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1: mode = "1P"
                if event.key == pygame.K_2: mode = "2P"
                if event.key == pygame.K_m: w_index = (w_index + 1) % 4
                if event.key == pygame.K_e: difficulty = "EASY"
                if event.key == pygame.K_n: difficulty = "NORMAL"
                if event.key == pygame.K_h: difficulty = "HARD"
                if event.key == pygame.K_RETURN: return mode, weapons[w_index], difficulty

# --- MAIN LOOP ---
while True:
    game_mode, start_weapon, difficulty_level = main_menu()

    c_p1 = [pygame.K_w, pygame.K_s, pygame.K_a, pygame.K_d, pygame.K_SPACE, pygame.K_LSHIFT]
    tank1 = Tank(50, 50, RED, c_p1, start_weapon)
    
    if game_mode == "2P":
        c_p2 = [pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT, pygame.K_RETURN, pygame.K_RSHIFT]
        tank2 = Tank(700, 500, BLUE, c_p2, start_weapon)
    else:
        tank2 = CPUTank(700, 500, GREEN, start_weapon, difficulty_level)

    p1_wins = 0
    p2_wins = 0
    match_running = True

    while match_running:
        round_winner = play_round(tank1, tank2, game_mode, p1_wins, p2_wins)
        if round_winner == "RESTART": match_running = False; continue

        if round_winner == "P1": p1_wins += 1
        else: p2_wins += 1

        grand_winner = None
        if p1_wins == 3: grand_winner = "Röd Spelare" 
        elif p2_wins == 3: grand_winner = "Blå/Grön Spelare"

        if grand_winner:
            waiting = True
            while waiting:
                screen.fill(BLACK)
                draw_text_centered(f"{grand_winner} VINNER!", -50, YELLOW, font_med)
                draw_text_centered(f"{p1_wins} - {p2_wins}", 10, WHITE)
                draw_text_centered("[R] Meny   [Q] Avsluta", 100, WHITE)
                pygame.display.flip()
                for e in pygame.event.get():
                    if e.type == pygame.QUIT: pygame.quit(); sys.exit()
                    if e.type == pygame.KEYDOWN and e.key == pygame.K_r: waiting = False; match_running = False
                    if e.type == pygame.KEYDOWN and e.key == pygame.K_q: pygame.quit(); sys.exit()
        else:
            waiting = True
            while waiting:
                screen.fill(BLACK)
                col = RED if round_winner == "P1" else BLUE
                draw_text_centered(f"{round_winner} poäng!", -20, col, font_med)
                draw_text_centered(f"Ställning: {p1_wins} - {p2_wins}", 30, WHITE)
                draw_text_centered("[SPACE] Nästa runda", 100, WHITE)
                pygame.display.flip()
                for e in pygame.event.get():
                    if e.type == pygame.QUIT: pygame.quit(); sys.exit()
                    if e.type == pygame.KEYDOWN and e.key == pygame.K_SPACE: waiting = False
                    if e.type == pygame.KEYDOWN and e.key == pygame.K_r: waiting = False; match_running = False