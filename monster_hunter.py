import math
import random

import pgzrun

# ---------------------------------- Screen -----------------------------------

WIDTH = 1200
HEIGHT = 800

background = Actor('background')

# ----------------------------------- Menu -----------------------------------

MENU = 0
PLAYING = 1
GAME_OVER = 2
game_state = MENU

menu = Actor('menu')
menu.x = 1200
menu.y = 800

music.play('bgm')
music_state = True

def on_key_down(key):
    global game_state, hunter_hp, score, enemies, bullets, coins, music_state
    if game_state == MENU and key == keys.SPACE:
        sounds.sfx_select.play()
        game_state = PLAYING
        hunter_hp = hunter_max_hp
        score = 0
        enemies.clear()
        bullets.clear()
        coins.clear()
    elif game_state == MENU and key == keys.M:
        sounds.sfx_select.play()
        music.stop()
        music_state = not music_state
        if music_state:
            music.play('bgm')
    elif game_state == GAME_OVER and key == keys.R:
        sounds.sfx_select.play()
        game_state = MENU
        hunter.x = 600
        hunter.y = 400

# --------------------------------- Hunter -----------------------------------
hunter = Actor('hunter')
hunter.x = 600
hunter.y = 400
hunter_hp = 100
hunter_max_hp = 100

walk_frames = ['hunter_walk_a', 'hunter_walk_b']
frame_counter = 0
current_frame = 0
animation_speed = 5

def walk_animation():
    global current_frame, frame_counter
    frame_counter += 1
    if frame_counter >= animation_speed:
        current_frame = (current_frame + 1) % len(walk_frames)
        hunter.image = walk_frames[current_frame]
        frame_counter = 0
        clock.schedule_unique(set_hunter_normal, 1)

def set_hunter_normal():
    hunter.image = 'hunter'

def walk():
    if keyboard.A and hunter.x > 30:
        hunter.x = hunter.x - 5
        walk_animation()
    if keyboard.D and hunter.x < WIDTH - 30:
        hunter.x = hunter.x + 5
        walk_animation()
    if keyboard.W and hunter.y > 30:
        hunter.y = hunter.y - 5
        walk_animation()
    if keyboard.S and hunter.y < HEIGHT - 30:
        hunter.y = hunter.y + 5
        walk_animation()

def shoot():
    global bullet_cooldown
    if bullet_cooldown <= 0:
        if keyboard.UP:
            create_bullet(0, -1)
            sounds.sfx_throw.play()
        elif keyboard.DOWN:
            create_bullet(0, 1)
            sounds.sfx_throw.play()
        elif keyboard.LEFT:
            create_bullet(-1, 0)
            sounds.sfx_throw.play()
        elif keyboard.RIGHT:
            create_bullet(1, 0)
            sounds.sfx_throw.play()

# --------------------------------- Bullets -----------------------------------
bullets = []
bullet_speed = 10
bullet_cooldown = 0


def create_bullet(dx, dy):
    global bullet_cooldown
    bullet = Actor('bullet')
    bullet.x = hunter.x
    bullet.y = hunter.y
    bullet.dx = dx
    bullet.dy = dy
    bullets.append(bullet)
    bullet_cooldown = 15

def update_bullets():
    global bullet_cooldown
    if bullet_cooldown > 0:
        bullet_cooldown -= 1
    
    for bullet in bullets[:]:
        bullet.x += bullet.dx * bullet_speed
        bullet.y += bullet.dy * bullet_speed
        
        if bullet.x < 0 or bullet.x > WIDTH or bullet.y < 0 or bullet.y > HEIGHT:
            bullets.remove(bullet)

# ---------------------------------- Enemy ------------------------------------
enemies = []
enemy_walk_frames = ['monster_walk_a', 'monster']
enemy_spawn_timer = 0
enemy_spawn_delay = 120


def spawn_enemy():
    enemy = Actor('monster')
    side = random.randint(0, 3)
    if side == 0:
        enemy.x = random.randint(50, WIDTH - 50)
        enemy.y = 0
    elif side == 1: 
        enemy.x = WIDTH
        enemy.y = random.randint(50, HEIGHT - 50)
    elif side == 2:  
        enemy.x = random.randint(50, WIDTH - 50)
        enemy.y = HEIGHT
    else:  
        enemy.x = 0
        enemy.y = random.randint(50, HEIGHT - 50)
    
    enemy.hp = 30
    enemy.max_hp = 30
    enemies.append(enemy)



def enemy_walk_animation(enemy):
    global current_frame, frame_counter
    frame_counter += 1
    if frame_counter >= animation_speed:
        current_frame = (current_frame + 1) % len(enemy_walk_frames)
        enemy.image = enemy_walk_frames[current_frame]
        frame_counter = 0


def update_enemies():
    global enemy_spawn_timer, hunter_hp, game_state
    
    enemy_spawn_timer += 1
    if enemy_spawn_timer >= enemy_spawn_delay:
        spawn_enemy()
        enemy_spawn_timer = 0
    
    for enemy in enemies[:]:
        dx = hunter.x - enemy.x
        dy = hunter.y - enemy.y
        dist = math.sqrt(dx**2 + dy**2)
        enemy_walk_animation(enemy)
        
        if dist > 0:
            enemy.x += (dx / dist) * 2
            enemy.y += (dy / dist) * 2
        
        if hunter.colliderect(enemy):
            hunter_hp -= 1
            hunter.image = 'hunter_hit'
            sounds.sfx_hurt.play()
            clock.schedule_unique(set_hunter_normal, 0.3)
            if hunter_hp <= 0:
                game_state = GAME_OVER
        
        for bullet in bullets[:]:
            if enemy.colliderect(bullet):
                enemy.hp -= 10
                bullets.remove(bullet)
                sounds.sfx_bump.play()
                if enemy.hp <= 0:
                    drop_coin(enemy.x, enemy.y)
                    enemies.remove(enemy)
                    sounds.sfx_disappear.play()
                break


# ----------------------------- Score and coins ------------------------------
score = 0
coins = []

def drop_coin(x, y):
    global score
    coin = Actor('zenny_gold')
    coin.x = x
    coin.y = y
    coins.append(coin)

def update_coins():
    global score
    for coin in coins[:]:
        if hunter.colliderect(coin):
            score += 10
            coins.remove(coin)
            sounds.sfx_coin.play()

# ---------------------------------- Main ------------------------------------

def update():
    if game_state == PLAYING:
        walk()
        shoot()
        update_bullets()
        update_enemies()
        update_coins()

def draw():
    background.draw()
    
    if game_state == MENU:
        menu.draw()
        screen.draw.text("MONSTER HUNTER ROGUELIKE", center=(WIDTH/2, HEIGHT/2 - 50), 
                        fontsize=60, color="black")
        screen.draw.text("Press SPACE to Start", center=(WIDTH/2, HEIGHT/2 + 50), 
                        fontsize=40, color="black")
        screen.draw.text("Press M to Turn ON/OFF the sound", center=(WIDTH/2, HEIGHT/2 + 100), 
                        fontsize=40, color="black")
        screen.draw.text("Arrow Keys to Shoot | WASD to Move", center=(WIDTH/2, HEIGHT/2 + 150), 
                        fontsize=30, color="black")
    
    elif game_state == PLAYING:
        for coin in coins:
            coin.draw()
        for enemy in enemies:
            enemy.draw()
            bar_width = 40
            bar_height = 5
            hp_ratio = enemy.hp / enemy.max_hp
            screen.draw.filled_rect(Rect(enemy.x - bar_width/2, enemy.y - 30, bar_width, bar_height), (255, 0, 0))
            screen.draw.filled_rect(Rect(enemy.x - bar_width/2, enemy.y - 30, bar_width * hp_ratio, bar_height), (0, 255, 0))
        
        for bullet in bullets:
            bullet.draw()
        
        hunter.draw()
        
        screen.draw.text(f"HP: {hunter_hp}/{hunter_max_hp}", topleft=(10, 10), 
                        fontsize=30, color="white")
        hp_bar_width = 200
        hp_ratio = hunter_hp / hunter_max_hp
        screen.draw.filled_rect(Rect(10, 45, hp_bar_width, 20), (100, 0, 0))
        screen.draw.filled_rect(Rect(10, 45, hp_bar_width * hp_ratio, 20), (0, 255, 0))
        
        screen.draw.text(f"Score: {score}", topright=(WIDTH - 10, 10), 
                        fontsize=30, color="black")
    
    elif game_state == GAME_OVER:
        screen.draw.text("GAME OVER", center=(WIDTH/2, HEIGHT/2 - 50), 
                        fontsize=80, color="red")
        screen.draw.text(f"Final Score: {score}", center=(WIDTH/2, HEIGHT/2 + 30), 
                        fontsize=50, color="black")
        screen.draw.text("Press R to Return to Menu", center=(WIDTH/2, HEIGHT/2 + 100), 
                        fontsize=40, color="yellow")

pgzrun.go()