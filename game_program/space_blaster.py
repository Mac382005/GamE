import pygame
import random

# Init
pygame.init()
WIDTH, HEIGHT = 600, 800
window = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Space Blaster")
clock = pygame.time.Clock()

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 50, 50)
GREEN = (50, 255, 50)
BLUE = (100, 100, 255)
YELLOW = (255, 255, 100)

# Player
player_width = 40
player_height = 60
player_x = WIDTH // 2
player_y = HEIGHT - 80
player_speed = 6

# Bullets
bullets = []
bullet_speed = 10

# Enemies
enemy_types = [
    {"color": RED, "radius": 15, "speed": 4},
    {"color": GREEN, "radius": 25, "speed": 2},
    {"color": BLUE, "radius": 10, "speed": 6},
]
enemies = []

# Game state
score = 0
font = pygame.font.SysFont(None, 36)
running = True
game_over = False

def draw_spaceship(x, y):
    pygame.draw.polygon(window, YELLOW, [
        (x, y),
        (x - player_width // 2, y + player_height),
        (x + player_width // 2, y + player_height)
    ])

def draw_bullet(x, y):
    pygame.draw.rect(window, WHITE, (x - 2, y, 4, 10))

def draw_enemy(enemy):
    pygame.draw.circle(window, enemy["color"], (enemy["x"], enemy["y"]), enemy["radius"])

def show_score():
    text = font.render(f"Score: {score}", True, WHITE)
    window.blit(text, (10, 10))

def show_game_over():
    text = font.render("Game Over - Press R to Restart", True, WHITE)
    window.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2))

# Game loop
while running:
    clock.tick(60)
    window.fill(BLACK)
    keys = pygame.key.get_pressed()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    # Restart
    if game_over and keys[pygame.K_r]:
        enemies.clear()
        bullets.clear()
        player_x = WIDTH // 2
        score = 0
        game_over = False

    if not game_over:
        # Movement
        if keys[pygame.K_LEFT] and player_x > player_width // 2:
            player_x -= player_speed
        if keys[pygame.K_RIGHT] and player_x < WIDTH - player_width // 2:
            player_x += player_speed

        # Shoot
        if keys[pygame.K_SPACE]:
            if len(bullets) < 5:  # limit bullets
                bullets.append({"x": player_x, "y": player_y})

        # Update bullets
        for bullet in bullets:
            bullet["y"] -= bullet_speed
        bullets = [b for b in bullets if b["y"] > 0]

        # Spawn enemies
        if random.random() < 0.03:
            etype = random.choice(enemy_types)
            enemies.append({
                "x": random.randint(etype["radius"], WIDTH - etype["radius"]),
                "y": 0,
                "radius": etype["radius"],
                "speed": etype["speed"],
                "color": etype["color"]
            })

        # Update enemies
        for enemy in enemies:
            enemy["y"] += enemy["speed"]

        # Collision: bullets vs enemies
        for bullet in bullets:
            for enemy in enemies:
                dx = bullet["x"] - enemy["x"]
                dy = bullet["y"] - enemy["y"]
                dist = (dx**2 + dy**2)**0.5
                if dist < enemy["radius"]:
                    if enemy in enemies:
                        enemies.remove(enemy)
                    if bullet in bullets:
                        bullets.remove(bullet)
                    score += 10
                    break

        # Collision: enemies vs player

        player_rect = pygame.Rect(player_x - player_width // 2, player_y, player_width, player_height)

        # Enemy circle collision with bounding rect
        for enemy in enemies:
            enemy_rect = pygame.Rect(enemy["x"] - enemy["radius"], enemy["y"] - enemy["radius"],
                                     enemy["radius"] * 2, enemy["radius"] * 2)
            if player_rect.colliderect(enemy_rect):
                game_over = True

        # Draw
        draw_spaceship(player_x, player_y)
        for bullet in bullets:
            draw_bullet(bullet["x"], bullet["y"])
        for enemy in enemies:
            draw_enemy(enemy)
        show_score()

    else:
        show_game_over()

    pygame.display.flip()

pygame.quit()
