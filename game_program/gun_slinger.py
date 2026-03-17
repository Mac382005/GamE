import pygame
import random

pygame.init()
WIDTH, HEIGHT = 800, 600
MAP_WIDTH = 3000
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Gunslinger")
clock = pygame.time.Clock()

# Colors
WHITE = (255, 255, 255)
BROWN = (139, 69, 19)
BLUE = (50, 100, 255)
SKIN = (255, 220, 200)
GREY = (100, 100, 100)
RED = (200, 0, 0)
GREEN = (0, 200, 0)
BLACK = (0, 0, 0)
PURPLE = (128, 0, 128)
# Camera
camera_x = 0

# Player
player = pygame.Rect(100, HEIGHT - 100, 40, 60)
player_lives = 3
vel_x, vel_y = 0, 0
gravity = 0.5
jump_power = -10
speed = 5
facing_right = True
on_ground = False
bullets = []
special_bullet = None  # Only one X-bullet can exist at a time

# Platforms
ground = pygame.Rect(0, HEIGHT - 40, MAP_WIDTH, 40)

# Barriers (low enough to jump over)
barriers = [
    pygame.Rect(500, HEIGHT - 80, 40, 40),
    pygame.Rect(900, HEIGHT - 80, 60, 40),
    pygame.Rect(1400, HEIGHT - 90, 50, 50),
    pygame.Rect(1800, HEIGHT - 85, 40, 45),
    pygame.Rect(2200, HEIGHT - 100, 60, 60),
]

# Game state
game_over = False
game_win = False
shoot_cooldown = 0
special_cooldown = 0

# Functions
def draw_player():
    px = player.x - camera_x
    pygame.draw.rect(screen, BLUE, (px, player.y, player.width, player.height))  # body
    pygame.draw.circle(screen, SKIN, (px + player.width // 2, player.y - 10), 12)  # head
    gun_end = px + player.width if facing_right else px - 20
    pygame.draw.line(screen, GREY, (px + player.width // 2, player.y + 20), (gun_end, player.y + 20), 5)

def draw_platforms():
    pygame.draw.rect(screen, BROWN, (ground.x - camera_x, ground.y, ground.width, ground.height))
    for b in barriers:
        pygame.draw.rect(screen, BROWN, pygame.Rect(b.x - camera_x, b.y, b.width, b.height))

def draw_bullets():
    for b in bullets:
        pygame.draw.rect(screen, BLACK, pygame.Rect(b["x"] - camera_x, b["y"], 10, 5))

def draw_hud():
    font = pygame.font.SysFont(None, 36)
    lives = font.render(f"Lives: {player_lives}", True, RED)
    screen.blit(lives, (10, 10))

# === ENEMY SETUP ===
enemies = []
enemy_bullets = []
enemy_spawns = [600, 1000, 1500, 1900]
for x in enemy_spawns:
    enemies.append({
        "rect": pygame.Rect(x, HEIGHT - 100, 40, 60),
        "dir": 1,
        "speed": 2,
        "cooldown": 2,
        "health": 3
    })

# === BOSS SETUP ===
boss = {
    "rect": pygame.Rect(2300, HEIGHT - 150, 80, 120),
    "dir": -1,
    "speed": 2,
    "cooldown": 1,
    "health": 22,
    "active": False
}
boss_bullets = []

# === GAME LOOP ===
running = True
while running:
    screen.fill(WHITE)
    keys = pygame.key.get_pressed()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # === RESTART LOGIC ===
    if (game_over or game_win) and keys[pygame.K_r]:
        player.x, player.y = 100, HEIGHT - 100
        player_lives = 3
        vel_x, vel_y = 0, 0
        bullets.clear()
        special_bullet = None
        special_cooldown = 0
        enemy_bullets.clear()
        boss_bullets.clear()
        boss["health"] = 22
        boss["active"] = False
        enemies = []

        for x in enemy_spawns:
            enemies.append({
                "rect": pygame.Rect(x, HEIGHT - 100, 40, 60),
                "dir": 1,
                "speed": 2,
                "cooldown": 2,
                "health": 3
            })
        game_over = False
        game_win = False

    if not game_over and not game_win:
        # === PLAYER MOVEMENT ===
        vel_x = 0
        if keys[pygame.K_LEFT]:
            vel_x = -speed
            facing_right = False
        if keys[pygame.K_RIGHT]:
            vel_x = speed
            facing_right = True
        if keys[pygame.K_UP] and on_ground:
            vel_y = jump_power
            on_ground = False

        # Normal fire (C) with cooldown
        if keys[pygame.K_c] and shoot_cooldown == 0:
            bullet_x = player.centerx + (20 if facing_right else -30)
            bullets.append({"x": bullet_x, "y": player.centery, "dir": 1 if facing_right else -1})
            shoot_cooldown = 20
        shoot_cooldown = max(shoot_cooldown - 1, 0)
        special_cooldown = max(special_cooldown - 1, 0)

        # Fire one special bullet with X (only if none active and cooldown is 0)
        if keys[pygame.K_x] and special_bullet is None and special_cooldown == 0:
            bullet_x = player.centerx + (20 if facing_right else -30)
            special_bullet = {
                "x": bullet_x,
                "y": player.centery,
                "dir": 1 if facing_right else -1,
                "speed": 10  # keep your preferred speed (10 or 14)
            }
            special_cooldown = 80

        # === PLAYER PHYSICS ===
        vel_y += gravity
        player.x += vel_x
        player.y += vel_y
        on_ground = False

        if player.colliderect(ground):
            if vel_y > 0:
                player.bottom = ground.top
                vel_y = 0
                on_ground = True

        for b in barriers:
            if player.colliderect(b):
                if vel_y > 0 and player.bottom <= b.bottom:
                    player.bottom = b.top
                    vel_y = 0
                    on_ground = True
                elif vel_y < 0:
                    player.top = b.bottom
                    vel_y = 0
                elif vel_x > 0:
                    player.right = b.left
                elif vel_x < 0:
                    player.left = b.right

        player.x = max(0, min(player.x, MAP_WIDTH - player.width))

        # === CAMERA ===
        camera_x = player.centerx - WIDTH // 2
        camera_x = max(0, min(camera_x, MAP_WIDTH - WIDTH))

        # === BULLET MOVEMENT (player) ===
        for bullet in bullets:
            bullet["x"] += bullet["dir"] * 10
        bullets = [b for b in bullets if 0 < b["x"] < MAP_WIDTH]

        # === SPECIAL BULLET MOVEMENT & COLLISIONS ===
        if special_bullet is not None:
            special_bullet["x"] += special_bullet["dir"] * special_bullet["speed"]
            sr = pygame.Rect(special_bullet["x"], special_bullet["y"], 14, 6)

            # Remove if out of bounds or hits a barrier
            if not (0 < special_bullet["x"] < MAP_WIDTH) or any(sr.colliderect(bar) for bar in barriers):
                special_bullet = None
            else:
                # Hit enemy
                hit_something = False
                for enemy in enemies:
                    if enemy["rect"].colliderect(sr):
                        enemy["health"] -= 2
                        special_bullet = None
                        hit_something = True
                        break
                # Hit boss
                if (not hit_something) and boss["active"] and boss["rect"].colliderect(sr):
                    boss["health"] -= 2
                    special_bullet = None

        # === ENEMY/BOSS BULLET MOVEMENT + COLLISIONS ===
        # Enemy bullets
        for b in enemy_bullets[:]:
            b["x"] += b["dir"] * b["speed"]
            br = pygame.Rect(b["x"], b["y"], 10, 5)
            # Remove if hitting a barrier or out of world
            if any(br.colliderect(bar) for bar in barriers) or not (0 < b["x"] < MAP_WIDTH):
                enemy_bullets.remove(b)
                continue
            # Hit player
            if br.colliderect(player):
                player_lives -= 1
                enemy_bullets.remove(b)
                continue

        # Boss bullets
        for b in boss_bullets[:]:
            b["x"] += b["dir"] * b["speed"]
            br = pygame.Rect(b["x"], b["y"], 10, 5)
            if any(br.colliderect(bar) for bar in barriers) or not (0 < b["x"] < MAP_WIDTH):
                boss_bullets.remove(b)
                continue
            if br.colliderect(player):
                player_lives -= 2
                boss_bullets.remove(b)
                continue

        # === ENEMY BEHAVIOR ===
        for enemy in enemies:
            rect = enemy["rect"]
            rect.x += enemy["dir"] * enemy["speed"]

            if rect.left < 0 or rect.right > MAP_WIDTH:
                enemy["dir"] *= -1
            for bar in barriers:
                if rect.colliderect(bar):
                    enemy["dir"] *= -1
                    break

            # Fire only in move direction and only if player is on same level
            dx = player.centerx - rect.centerx
            same_level = abs(player.bottom - rect.bottom) <= 10
            if same_level and enemy["cooldown"] == 0:
                direction = enemy["dir"]
                player_in_front = (direction == 1 and player.centerx > rect.centerx) or (direction == -1 and player.centerx < rect.centerx)
                within_range = abs(dx) < 400
                if player_in_front and within_range:
                    enemy_bullets.append({
                        "x": rect.centerx,
                        "y": rect.centery,
                        "dir": direction,
                        "speed": 6
                    })
                    enemy["cooldown"] = 60
            enemy["cooldown"] = max(enemy["cooldown"] - 1, 0)

        # === BOSS ACTIVATION (spawn separately when player reaches area) ===
        if not boss["active"] and player.centerx > 1800:
            boss["active"] = True

        if boss["active"]:
            rect = boss["rect"]
            rect.x += boss["dir"] * boss["speed"]
            if rect.left < 2300 or rect.right > MAP_WIDTH:
                boss["dir"] *= -1

            dx = player.centerx - rect.centerx
            player_in_front = (boss["dir"] == 1 and player.centerx > rect.centerx) or (
                        boss["dir"] == -1 and player.centerx < rect.centerx)

            if player_in_front and abs(dx) < 600 and boss["cooldown"] == 0:
                direction = boss["dir"]
                boss_bullets.append({
                    "x": rect.centerx,
                    "y": rect.centery,
                    "dir": direction,
                    "speed": 8
                })
                boss["cooldown"] = 30
            boss["cooldown"] = max(boss["cooldown"] - 1, 0)


        # === COLLISIONS (player bullets vs enemies/boss/barriers) ===
        for bullet in bullets[:]:
            bullet_rect = pygame.Rect(bullet["x"], bullet["y"], 10, 5)

            # Barrier hit
            if any(bullet_rect.colliderect(bar) for bar in barriers):
                bullets.remove(bullet)
                continue

            # Enemy hit
            hit_enemy = False
            for enemy in enemies:
                if enemy["rect"].colliderect(bullet_rect):
                    enemy["health"] -= 1
                    bullets.remove(bullet)
                    hit_enemy = True
                    break

            # Boss hit (only if not already consumed on enemy)
            if (not hit_enemy) and boss["active"] and boss["rect"].colliderect(bullet_rect):
                boss["health"] -= 1
                bullets.remove(bullet)

        # === DEATH/WIN CONDITIONS ===
        enemies = [e for e in enemies if e["health"] > 0]
        if player_lives <= 0:
            game_over = True
        if boss["active"] and boss["health"] <= 0:
            game_win = True

    # === DRAW ===
    draw_platforms()
    draw_player()
    draw_bullets()
    # Special bullet (gold)
    if special_bullet is not None:
        pygame.draw.rect(screen, (255, 215, 0), pygame.Rect(special_bullet["x"] - camera_x, special_bullet["y"], 14, 6))
    draw_hud()

    # Enemies
    for e in enemies:
        ex = e["rect"].x - camera_x
        ey = e["rect"].y
        pygame.draw.rect(screen, RED, (ex, ey, e["rect"].width, e["rect"].height))
        pygame.draw.circle(screen, SKIN, (ex + 20, ey - 10), 12)
        pygame.draw.rect(screen, GREEN, (ex + 5, ey - 30, e["health"] * 10, 5))

    # Enemy bullets
    for b in enemy_bullets:
        pygame.draw.rect(screen, RED, pygame.Rect(b["x"] - camera_x, b["y"], 10, 5))

    # Boss
    if boss["active"]:
        bx = boss["rect"].x - camera_x
        by = boss["rect"].y
        pygame.draw.rect(screen, (80, 0, 0), (bx, by, boss["rect"].width, boss["rect"].height))
        pygame.draw.circle(screen, SKIN, (bx + 40, by - 10), 18)
        pygame.draw.rect(screen, RED, (bx - 50, by - 40, boss["health"] * 10, 8))

    # Boss bullets
    for b in boss_bullets:
        pygame.draw.rect(screen, PURPLE, pygame.Rect(b["x"] - camera_x, b["y"], 10, 5))

    # End screens
    if game_over:
        font = pygame.font.SysFont(None, 72)
        text = font.render("GAME OVER - Press R to Restart", True, RED)
        screen.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2))
    elif game_win:
        font = pygame.font.SysFont(None, 72)
        text = font.render("YOU WIN! - Press R to Restart", True, GREEN)
        screen.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
