import pygame
import random
import sys

# ── Setup ──────────────────────────────────────────────────────────────────────
pygame.init()

WIDTH  = 400
HEIGHT = 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Flappy Bird")
clock  = pygame.time.Clock()

# ── Load images ────────────────────────────────────────────────────────────────
bird_img = pygame.image.load("assets/bird.png").convert_alpha()
pipe_img = pygame.image.load("assets/pipe.png").convert_alpha()
bg_img   = pygame.image.load("assets/bg.png").convert()

# ── Fonts ──────────────────────────────────────────────────────────────────────
font_big   = pygame.font.SysFont("Arial", 52, bold=True)
font_small = pygame.font.SysFont("Arial", 24)

# ── Game variables ─────────────────────────────────────────────────────────────
GRAVITY     = 0.5       # how fast the bird falls
FLAP        = -9        # how high the bird jumps
PIPE_SPEED  = 3         # how fast pipes move left
PIPE_GAP    = 160       # gap between top and bottom pipe
GROUND_Y    = 550       # where the ground starts

# Bird
bird_x   = 80
bird_y   = 250
bird_vel = 0            # current up/down speed

# Pipes  (each pipe = [x, gap_y])
pipes    = []
pipe_timer = 0          # counts frames before spawning next pipe

# Score
score    = 0
best     = 0

# Game state:  "menu"  "playing"  "dead"
state    = "menu"

# ── Helper functions ───────────────────────────────────────────────────────────

def draw_text_center(text, font, color, y):
    """Draw text horizontally centred on screen."""
    surf = font.render(text, True, color)
    screen.blit(surf, (WIDTH // 2 - surf.get_width() // 2, y))


def get_bird_rect():
    """Return a slightly shrunk rectangle for fair collision."""
    return pygame.Rect(bird_x + 5, bird_y + 5,
                       bird_img.get_width() - 10,
                       bird_img.get_height() - 10)


def get_pipe_rects(px, gap_y):
    """Return (top_rect, bottom_rect) for one pipe pair."""
    top_rect    = pygame.Rect(px, 0,       60, gap_y)
    bottom_rect = pygame.Rect(px, gap_y + PIPE_GAP, 60, HEIGHT)
    return top_rect, bottom_rect


def spawn_pipe():
    """Add a new pipe pair at the right side of the screen."""
    gap_y = random.randint(120, GROUND_Y - PIPE_GAP - 60)
    pipes.append([WIDTH + 20, gap_y])


def reset_game():
    """Reset everything for a new game."""
    global bird_y, bird_vel, pipes, pipe_timer, score, state
    bird_y     = 250
    bird_vel   = 0
    pipes      = []
    pipe_timer = 0
    score      = 0
    state      = "playing"
    spawn_pipe()


# ── Main game loop ─────────────────────────────────────────────────────────────
while True:

    clock.tick(60)   # run at 60 frames per second

    # ── 1. Handle input ────────────────────────────────────────────────────────
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()

            if state == "menu":
                reset_game()

            elif state == "playing":
                bird_vel = FLAP          # flap!

            elif state == "dead":
                state = "menu"           # go back to menu

    # ── 2. Update (only when playing) ─────────────────────────────────────────
    if state == "playing":

        # Bird physics
        bird_vel += GRAVITY              # gravity pulls down each frame
        bird_y   += bird_vel             # move bird by its speed

        # Spawn pipes every 90 frames
        pipe_timer += 1
        if pipe_timer >= 90:
            pipe_timer = 0
            spawn_pipe()

        # Move pipes left
        for pipe in pipes:
            pipe[0] -= PIPE_SPEED

        # Remove pipes that went off screen
        pipes = [p for p in pipes if p[0] > -80]

        # Check scoring (bird passed the pipe)
        for pipe in pipes:
            if pipe[0] + 60 < bird_x and not getattr(pipe, "scored", False):
                # Use a little trick: store scored flag as list element [2]
                if len(pipe) == 2:
                    pipe.append(True)    # mark as scored
                    score += 1
                    if score > best:
                        best = score

        # Collision with ground or ceiling
        if bird_y >= GROUND_Y or bird_y <= 0:
            state = "dead"

        # Collision with pipes
        bird_rect = get_bird_rect()
        for pipe in pipes:
            top_rect, bot_rect = get_pipe_rects(pipe[0], pipe[1])
            if bird_rect.colliderect(top_rect) or bird_rect.colliderect(bot_rect):
                state = "dead"

    # ── 3. Draw ────────────────────────────────────────────────────────────────

    # Background
    screen.blit(bg_img, (0, 0))

    # Draw pipes
    for pipe in pipes:
        px, gap_y = pipe[0], pipe[1]

        # Top pipe (flipped upside down)
        top_piece = pygame.transform.flip(pipe_img, False, True)
        screen.blit(top_piece, (px, gap_y - top_piece.get_height()))

        # Bottom pipe (normal)
        screen.blit(pipe_img, (px, gap_y + PIPE_GAP))

    # Ground bar
    pygame.draw.rect(screen, (120, 80, 40), (0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y))
    pygame.draw.rect(screen, (100, 170, 60), (0, GROUND_Y, WIDTH, 10))

    # Bird
    screen.blit(bird_img, (bird_x, bird_y))

    # ── 4. Draw UI depending on state ─────────────────────────────────────────

    if state == "menu":
        # Dark overlay box
        box = pygame.Surface((300, 110), pygame.SRCALPHA)
        box.fill((0, 0, 0, 130))
        screen.blit(box, (50, 200))
        draw_text_center("FLAPPY BIRD",   font_big,   (255, 220, 50), 208)
        draw_text_center("Press any key to start", font_small, (220, 220, 220), 264)

    elif state == "playing":
        # Score top-centre
        draw_text_center(str(score), font_big, (255, 255, 255), 50)

    elif state == "dead":
        # Dark overlay
        box = pygame.Surface((300, 160), pygame.SRCALPHA)
        box.fill((0, 0, 0, 150))
        screen.blit(box, (50, 190))
        draw_text_center("GAME OVER",        font_big,   (255, 80,  80),  198)
        draw_text_center(f"Score: {score}",  font_small, (255, 255, 255), 265)
        draw_text_center(f"Best:  {best}",   font_small, (255, 220, 50),  295)
        draw_text_center("Press any key",    font_small, (180, 180, 180), 330)

    # Show everything on screen
    pygame.display.flip()
