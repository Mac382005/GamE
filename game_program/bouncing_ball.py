import math
import pygame
import numpy as np

def is_ball_in_arc(ball_pos, CIRCLE_CENTER, start_angle, end_angle):
    dx = ball_pos[0] - CIRCLE_CENTER[0]
    dy = ball_pos[1] - CIRCLE_CENTER[1]
    ball_angle = math.atan2(dy, dx) % (2 * math.pi)
    start_angle = start_angle % (2 * math.pi)
    end_angle = end_angle % (2 * math.pi)

    if start_angle > end_angle:
        return start_angle <= ball_angle or ball_angle <= end_angle
    else:
        return start_angle <= ball_angle <= end_angle

def draw_arc(window, center, radius, start_angle, end_angle, color, thickness=2, segments=100):
    points = []
    angle_range = np.linspace(start_angle, end_angle, segments)
    for angle in angle_range:
        x = center[0] + radius * math.cos(angle)
        y = center[1] + radius * math.sin(angle)
        points.append((x, y))
    if len(points) >= 2:
        pygame.draw.lines(window, color, False, points, thickness)

# Initialize Pygame
pygame.init()
WIDTH = 800
HEIGHT = 800
window = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Arc Ball Game")
clock = pygame.time.Clock()

# Colors
BLACK = (0, 0, 0)
ORANGE = (255, 165, 0)
RED = (255, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)

# Game constants
CIRCLE_CENTER = np.array([WIDTH/2, HEIGHT/2], dtype=np.float64)
CIRCLE_RADIUS = 200
BALL_RADIUS = 6
GRAVITY = 0.2
BASE_SPINNING_SPEED = 0.03
BOOSTED_SPINNING_SPEED = 0.08
ARC_DEGREES = 70

font = pygame.font.SysFont(None, 36)
big_font = pygame.font.SysFont(None, 48)

def reset_game():
    return (
        np.array([WIDTH/2, HEIGHT/2 - 120], dtype=np.float64),  # ball_pos
        np.array([0, 0], dtype=np.float64),                     # ball_vel
        math.radians(-ARC_DEGREES / 2),                         # start_angle
        math.radians(ARC_DEGREES / 2),                          # end_angle
        True                                                    # is_ball_in
    )

ball_pos, ball_vel, start_angle, end_angle, is_ball_in = reset_game()

running = True
game_over = False
score = 0
high_score = 0

# Game loop
while running:
    # Input handling
    keys = pygame.key.get_pressed()
    spinning_speed = BOOSTED_SPINNING_SPEED if keys[pygame.K_SPACE] else BASE_SPINNING_SPEED

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if game_over and event.type == pygame.KEYDOWN:
            ball_pos, ball_vel, start_angle, end_angle, is_ball_in = reset_game()
            game_over = False
            score = 0

    if not game_over:
        # Increase score every frame
        score += 1

        # Spin the arc
        start_angle += spinning_speed
        end_angle += spinning_speed

        # Update ball
        ball_vel[1] += GRAVITY
        ball_pos += ball_vel

        # Collision with circle
        dist = np.linalg.norm(ball_pos - CIRCLE_CENTER)
        if dist + BALL_RADIUS > CIRCLE_RADIUS:
            if not is_ball_in_arc(ball_pos, CIRCLE_CENTER, start_angle, end_angle):
                game_over = True
                if score > high_score:
                    high_score = score
            elif is_ball_in:
                d = ball_pos - CIRCLE_CENTER
                d_unit = d / np.linalg.norm(d)
                ball_pos = CIRCLE_CENTER + (CIRCLE_RADIUS - BALL_RADIUS) * d_unit
                t = np.array([-d_unit[1], d_unit[0]], dtype=np.float64)
                proj_v_t = (np.dot(ball_vel, t)) * t
                ball_vel = 2 * proj_v_t - ball_vel
                ball_vel += t * spinning_speed

    # Drawing
    window.fill(BLACK)
    pygame.draw.circle(window, ORANGE, CIRCLE_CENTER.astype(int), CIRCLE_RADIUS, 3)
    draw_arc(window, CIRCLE_CENTER, CIRCLE_RADIUS + 10, start_angle, end_angle, GREEN, thickness=6)
    pygame.draw.circle(window, RED, ball_pos.astype(int), BALL_RADIUS)

    # Display score
    score_text = font.render(f"Score: {score}", True, WHITE)
    high_score_text = font.render(f"High Score: {high_score}", True, WHITE)
    window.blit(score_text, (10, 10))
    window.blit(high_score_text, (10, 40))

    if game_over:
        text = big_font.render("Game Over - Press Any Key to Restart", True, WHITE)
        window.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
