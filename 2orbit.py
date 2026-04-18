import math
import sys
import pygame


WIDTH, HEIGHT = 800, 600
FPS = 60

PLANET_POS = (WIDTH // 2, HEIGHT // 2)
PLANET_RADIUS = 25

G_M = 3000000.0

THRUST_ACC = 200.0

MIN_R = 00.0

BACKGROUND_COLOR = (10, 10, 30)
PLANET_COLOR = (240, 200, 50)
OBJECT_COLOR = (100, 200, 255)
OBJECT2_COLOR = (255, 150, 100)
TRAIL_COLOR = (180, 180, 255)
TRAIL2_COLOR = (255, 0, 0)
THRUST_COLOR = (255, 120, 120)
TEXT_COLOR = (220, 220, 220)

OBJECT_RADIUS = 8
OBJECT2_RADIUS = 8
TRAIL_MAX_LEN = 400

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("2D Orbital Sim")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 20)

obj_x, obj_y = WIDTH // 2 + 150, HEIGHT // 2
obj_vx, obj_vy = 0.0, -120.0  # initial roughly circular orbit
trail = []

obj2_x, obj2_y = WIDTH // 2 - 150, HEIGHT // 2
obj2_vx, obj2_vy = 0.0, 120.0  # initial roughly circular orbit
trail2 = []


def reset_object():
    global obj_x, obj_y, obj_vx, obj_vy, trail
    global obj2_x, obj2_y, obj2_vx, obj2_vy, trail2
    obj_x, obj_y = WIDTH // 2 + 150, HEIGHT // 2
    obj_vx, obj_vy = 0.0, -120.0
    trail = []

    global obj2_x, obj2_y, obj2_vx, obj2_vy, trail2
    obj2_x, obj2_y = WIDTH // 2 - 150, HEIGHT // 2
    obj2_vx, obj2_vy = 0.0, 120.0
    trail2 = []


def update_physics(dt, g_m, thrust_ax, thrust_ay, thrust2_ax, thrust2_ay):
    global obj_x, obj_y, obj_vx, obj_vy, trail
    global obj2_x, obj2_y, obj2_vx, obj2_vy, trail2

    # Vector from object to planet
    dx = PLANET_POS[0] - obj_x
    dy = PLANET_POS[1] - obj_y
    r = math.sqrt(dx * dx + dy * dy)

    if r < MIN_R:
        r = MIN_R

    dx2 = PLANET_POS[0] - obj2_x
    dy2 = PLANET_POS[1] - obj2_y
    r2 = math.sqrt(dx2 * dx2 + dy2 * dy2)

    if r2 < MIN_R:
        r2 = MIN_R

    # Newtonian gravity, magnitude G*M/r^2
    a_mag = g_m / (r * r)
    a_mag2 = g_m / (r2 * r2)

    # Direction towards planet
    grav_ax = a_mag * dx / r
    grav_ay = a_mag * dy / r

    grav2_ax = a_mag2 * dx2 / r2
    grav2_ay = a_mag2 * dy2 / r2

    # Total acceleration = gravity + thrust
    ax = grav_ax + thrust_ax
    ay = grav_ay + thrust_ay

    ax2 = grav2_ax + thrust2_ax
    ay2 = grav2_ay + thrust2_ay

    # Semi-implicit Euler integration
    obj_vx += ax * dt
    obj_vy += ay * dt

    obj2_vx += ax2 * dt
    obj2_vy += ay2 * dt

    obj_x += obj_vx * dt
    obj_y += obj_vy * dt

    obj2_x += obj2_vx * dt
    obj2_y += obj2_vy * dt

    # Record trail
    trail.append((int(obj_x), int(obj_y)))
    if len(trail) > TRAIL_MAX_LEN:
        trail.pop(0)

    trail2.append((int(obj2_x), int(obj2_y)))
    if len(trail2) > TRAIL_MAX_LEN:
        trail2.pop(0)


def draw(thrusting, thrusting2):
    screen.fill(BACKGROUND_COLOR)

    # Draw planet
    pygame.draw.circle(screen, PLANET_COLOR, PLANET_POS, PLANET_RADIUS)

    # Draw trail
    if len(trail) > 1:
        pygame.draw.lines(screen, TRAIL_COLOR, False, trail, 1)

    if len(trail2) > 1:
        pygame.draw.lines(screen, TRAIL2_COLOR, False, trail2, 1)

    # Draw object
    pygame.draw.circle(screen, OBJECT_COLOR, (int(obj_x), int(obj_y)), OBJECT_RADIUS)
    pygame.draw.circle(screen, OBJECT2_COLOR, (int(obj2_x), int(obj2_y)), OBJECT2_RADIUS)

    # Optional: draw a small thrust indicator when any arrow key is held
    if thrusting:
        pygame.draw.circle(
            screen,
            THRUST_COLOR,
            (int(obj_x), int(obj_y)),
            OBJECT_RADIUS + 4,
            width=2
        )

    if thrusting2:
        pygame.draw.circle(
            screen,
            THRUST_COLOR,
            (int(obj2_x), int(obj2_y)),
            OBJECT_RADIUS + 4,
            width=2
        )

    # HUD text
    g_text = font.render(f"G*M: {G_M:.0f}", True, TEXT_COLOR)
    info_text = font.render(
        "Arrows/WASD: thrust, R: reset, +/-: gravity, Esc: quit",
        True,
        TEXT_COLOR,
    )

    screen.blit(g_text, (10, 10))
    screen.blit(info_text, (10, 30))

    pygame.display.flip()


def main():
    global obj_x, obj_y, obj_vx, obj_vy, obj2_x, obj2_y, obj2_vx, obj2_vy, G_M

    reset_object()

    running = True
    while running:
        dt_ms = clock.tick(FPS)
        dt = dt_ms / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_r:
                    reset_object()
                elif event.key in (pygame.K_PLUS, pygame.K_EQUALS):
                    G_M *= 1.1
                elif event.key == pygame.K_MINUS:
                    G_M *= 0.9

        # Continuous key presses for thrust (use get_pressed for smooth control) [web:27][web:33]
        keys = pygame.key.get_pressed()
        thrust_ax = 0.0
        thrust_ay = 0.0

        thrust2_ax = 0.0
        thrust2_ay = 0.0

        if keys[pygame.K_LEFT]:
            thrust_ax -= THRUST_ACC
        if keys[pygame.K_RIGHT]:
            thrust_ax += THRUST_ACC
        if keys[pygame.K_UP]:
            thrust_ay -= THRUST_ACC
        if keys[pygame.K_DOWN]:
            thrust_ay += THRUST_ACC

        if keys[pygame.K_a]:
            thrust2_ax -= THRUST_ACC
        if keys[pygame.K_d]:
            thrust2_ax += THRUST_ACC
        if keys[pygame.K_w]:
            thrust2_ay -= THRUST_ACC
        if keys[pygame.K_s]:
            thrust2_ay += THRUST_ACC

        thrusting = any((keys[pygame.K_LEFT], keys[pygame.K_RIGHT],
                         keys[pygame.K_UP], keys[pygame.K_DOWN]))

        thrusting2 = any((keys[pygame.K_a], keys[pygame.K_d],
                         keys[pygame.K_w], keys[pygame.K_s]))

        update_physics(dt, G_M, thrust_ax, thrust_ay, thrust2_ax, thrust2_ay)

        draw(thrusting, thrusting2)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
