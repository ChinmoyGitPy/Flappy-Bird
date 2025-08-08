import pygame as py
from sys import exit
import random

# Game initialization
py.init()
clock = py.time.Clock()

# Screen setup
screen = py.display.set_mode((288, 512))
py.display.set_caption("Flappy Bird")

# Game surfaces
surface = py.image.load(r"Flappy_Bird_assets by kosresetr55\Game Objects\background-day.png").convert()

# Bird animation frames
bird_up = py.image.load("Flappy_Bird_assets by kosresetr55/Game Objects/yellowbird-upflap.png").convert_alpha()
bird_mid = py.image.load("Flappy_Bird_assets by kosresetr55/Game Objects/yellowbird-midflap.png").convert_alpha()
bird_down = py.image.load("Flappy_Bird_assets by kosresetr55/Game Objects/yellowbird-downflap.png").convert_alpha()
bird_frames = [bird_up, bird_mid, bird_down]
bird_index = 0
bird_surface = bird_frames[bird_index]
bird_rect = bird_surface.get_rect(center=(50, 256))

# Bird movement
bird_movement = 0
gravity = 0.25
flap_strength = -7

# Pipes
pipe = py.image.load("Flappy_Bird_assets by kosresetr55/Game Objects/pipe-green.png").convert_alpha()
pipe_inverted = py.transform.rotozoom(pipe, 180, 1)
pipe_list = []
SPAWNPIPE = py.USEREVENT
py.time.set_timer(SPAWNPIPE, 1500)  # every 1.5 seconds
pipe_height = [200, 250, 300, 350, 400]

# Base
base = py.image.load("Flappy_Bird_assets by kosresetr55/Game Objects/base.png").convert_alpha()
base_x = 0

# Messages
message = py.image.load("Flappy_Bird_assets by kosresetr55/UI/message.png").convert_alpha()
message_rect = message.get_rect(center=(144, 180))

game_over = py.image.load("Flappy_Bird_assets by kosresetr55/UI/gameover.png").convert_alpha()
game_over_rect = game_over.get_rect(center=(144, 180))

# Score numbers
numbers = {
    0: py.image.load("Flappy_Bird_assets by kosresetr55/UI/Numbers/0.png").convert_alpha(),
    1: py.image.load("Flappy_Bird_assets by kosresetr55/UI/Numbers/1.png").convert_alpha(),
    2: py.image.load("Flappy_Bird_assets by kosresetr55/UI/Numbers/2.png").convert_alpha(),
    3: py.image.load("Flappy_Bird_assets by kosresetr55/UI/Numbers/3.png").convert_alpha(),
    4: py.image.load("Flappy_Bird_assets by kosresetr55/UI/Numbers/4.png").convert_alpha(),
    5: py.image.load("Flappy_Bird_assets by kosresetr55/UI/Numbers/5.png").convert_alpha(),
    6: py.image.load("Flappy_Bird_assets by kosresetr55/UI/Numbers/6.png").convert_alpha(),
    7: py.image.load("Flappy_Bird_assets by kosresetr55/UI/Numbers/7.png").convert_alpha(),
    8: py.image.load("Flappy_Bird_assets by kosresetr55/UI/Numbers/8.png").convert_alpha(),
    9: py.image.load("Flappy_Bird_assets by kosresetr55/UI/Numbers/9.png").convert_alpha()
}

# Sound effects
hit = py.mixer.Sound("Flappy_Bird_assets by kosresetr55/Sound Efects/hit.wav")
die = py.mixer.Sound("Flappy_Bird_assets by kosresetr55/Sound Efects/die.wav")
point = py.mixer.Sound("Flappy_Bird_assets by kosresetr55/Sound Efects/point.wav")
swoosh = py.mixer.Sound("Flappy_Bird_assets by kosresetr55/Sound Efects/swoosh.wav")

# Game status
game_active = False
score = 0
high_score = 0
score_sound_countdown = 100
BIRD_ANIMATION = py.USEREVENT + 1
py.time.set_timer(BIRD_ANIMATION, 200)  # bird animation every 200ms


def draw_base():
    screen.blit(base, (base_x, 450))
    screen.blit(base, (base_x + 288, 450))


def create_pipe():
    random_pipe_pos = random.choice(pipe_height)
    bottom_pipe = pipe.get_rect(midtop=(350, random_pipe_pos))
    top_pipe = pipe_inverted.get_rect(midbottom=(350, random_pipe_pos - 150))
    return [bottom_pipe, top_pipe]  # Return as a list of two rects


def move_pipes(pipes):
    for pipe_pair in pipes:
        pipe_pair[0].centerx -= 3  # Bottom pipe
        pipe_pair[1].centerx -= 3  # Top pipe
    return [pipe_pair for pipe_pair in pipes if pipe_pair[0].centerx > -50]


def draw_pipes(pipes):
    for pipe_pair in pipes:
        screen.blit(pipe, pipe_pair[0])  # Bottom pipe
        screen.blit(pipe_inverted, pipe_pair[1])  # Top pipe


def check_collision(pipes):
    # Check if bird hits ground or ceiling
    if bird_rect.top <= -50 or bird_rect.bottom >= 450:
        hit.play()
        return False

    # Check if bird hits pipes
    for pipe_pair in pipes:
        if bird_rect.colliderect(pipe_pair[0]) or bird_rect.colliderect(pipe_pair[1]):
            hit.play()
            return False

    return True


def rotate_bird(bird):
    new_bird = py.transform.rotozoom(bird, -bird_movement * 3, 1)
    return new_bird


def bird_animation():
    new_bird = bird_frames[bird_index]
    new_bird_rect = new_bird.get_rect(center=(50, bird_rect.centery))
    return new_bird, new_bird_rect


def update_score(score, pipes):
    global score_sound_countdown
    for pipe_pair in pipes:
        if 50 > pipe_pair[0].centerx > 45:
            score += 1
            if score_sound_countdown <= 0:
                point.play()
                score_sound_countdown = 100
        score_sound_countdown -= 1
    return score


def display_score(score, game_state):
    score_str = str(int(score))
    x_pos = 144 - (len(score_str) * 8)

    for digit in score_str:
        screen.blit(numbers[int(digit)], (x_pos, 50))
        x_pos += 16

    if game_state == 'game_over':
        high_score_str = str(int(high_score))
        x_pos = 144 - (len(high_score_str) * 8)

        for digit in high_score_str:
            screen.blit(numbers[int(digit)], (x_pos, 350))
            x_pos += 16


# Game loop
while True:
    for event in py.event.get():
        if event.type == py.QUIT:
            py.quit()
            exit()

        if event.type == py.KEYDOWN:
            if event.key == py.K_SPACE and game_active:
                bird_movement = 0
                bird_movement += flap_strength
                swoosh.play()

            if event.key == py.K_SPACE and not game_active:
                game_active = True
                pipe_list.clear()
                bird_rect.center = (50, 256)
                bird_movement = 0
                score = 0
                score_sound_countdown = 100

        if event.type == SPAWNPIPE and game_active:
            pipe_list.append(create_pipe())  # Changed from extend to append

        if event.type == BIRD_ANIMATION:
            bird_index += 1
            if bird_index >= len(bird_frames):
                bird_index = 0
            bird_surface, bird_rect = bird_animation()

    # Background
    screen.blit(surface, (0, 0))

    if game_active:
        # Bird movement
        bird_movement += gravity
        rotated_bird = rotate_bird(bird_surface)
        bird_rect.centery += bird_movement
        screen.blit(rotated_bird, bird_rect)

        # Pipes
        pipe_list = move_pipes(pipe_list)
        draw_pipes(pipe_list)

        # Score
        score = update_score(score, pipe_list)
        display_score(score, 'active')

        # Collision
        game_active = check_collision(pipe_list)
    else:
        # Game over screen
        if score > high_score:
            high_score = score

        screen.blit(message, message_rect)
        display_score(score, 'game_over')

    # Base
    base_x -= 1
    if base_x <= -288:
        base_x = 0
    draw_base()

    py.display.update()
    clock.tick(60)
