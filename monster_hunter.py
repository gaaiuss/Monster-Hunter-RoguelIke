import math

import pgzrun

# Screen
WIDTH = 1200
HEIGHT = 800

# Background
background = Actor('background')

# Menu
menu = Actor('menu')
menu.x = 1200
menu.y = 800

# Hunter
hunter = Actor('hunter')
hunter.x = 600
hunter.y = 400

# Hunter animations
walk_frames = ['hunter_walk_a', 'hunter_walk_b']
frame_counter = 0
current_frame = 0
animation_speed = 5


def set_hunter_hurt():
    hunter.image = 'hurt'


def walk_animation():
    global current_frame, frame_counter
    frame_counter += 1
    if frame_counter >= animation_speed:
        current_frame = (current_frame + 1) % len(walk_frames)
        hunter.image = walk_frames[current_frame]
        frame_counter = 0
        clock.schedule_unique(set_hunter_normal, 0.1)


def set_hunter_normal():
    hunter.image = 'hunter'


def walk():
    if keyboard.A:
        hunter.x = hunter.x - 5
        walk_animation()
    if keyboard.D:
        hunter.x = hunter.x + 5
        walk_animation()
    if keyboard.W:
        hunter.y = hunter.y - 5
        walk_animation()
    if keyboard.S:
        hunter.y = hunter.y + 5
        walk_animation()


# Enemy
enemy = Actor('monster')
enemy.y = 25
enemy.x = 550


def enemy_hit():
    if hunter.colliderect(enemy):
        hunter.image = 'hunter_hit'
        clock.schedule_unique(set_hunter_normal, 0.5)


# Itens
zenny_gold = Actor('zenny_gold')
zenny_gold.x = 350


def update():
    walk()
    enemy_hit()


def draw():
    background.draw()
    zenny_gold.draw()
    enemy.draw()
    hunter.draw()
    menu.draw()


pgzrun.go()
