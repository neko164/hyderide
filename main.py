import pygame
import random

# --- Constants ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
WINDOW_TITLE = "Hydlide-like Game"
FPS = 60
TILE_SIZE = 32

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREY = (100, 100, 100)
DARKGREY = (40, 40, 40)

# Properties
PLAYER_SPEED = 5
PLAYER_HP = 20
PLAYER_REGEN_DELAY = 1000
PLAYER_REGEN_RATE = 500
PLAYER_REGEN_AMOUNT = 1
ENEMY_SPEED = 2
ENEMY_HP = 5
DAMAGE_COOLDOWN = 1000

# UI
HEALTH_BAR_LENGTH = 100
HEALTH_BAR_HEIGHT = 10

# Map layout
MAP = [
    "WWWWWWWWWWWWWWWWWWWWWWWWW",
    "W E                       W",
    "W      WWWWWW             W",
    "W         W      E        W",
    "W         W      WWWW     W",
    "W                         W",
    "W  E                      W",
    "W    WWWW                 W",
    "W      W                  W",
    "W      W          E       W",
    "W              WWWWW      W",
    "W                         W",
    "W                         W",
    "W E                       W",
    "W     WWWWWWWWW           W",
    "W                         W",
    "WWWWWWWWWWWWWWWWWWWWWWWWW",
]

class Player(pygame.sprite.Sprite):
    # ... (Player class remains mostly the same)
    def __init__(self, x, y, walls):
        super().__init__()
        self.image = pygame.Surface([TILE_SIZE, TILE_SIZE])
        self.rect = self.image.get_rect(topleft=(x, y))
        self.walls = walls
        self.attack_mode = False
        self.hp = PLAYER_HP
        self.last_damage_time = 0
        self.last_move_time = pygame.time.get_ticks()
        self.last_regen_time = 0
        self.update_color()

    def update(self):
        now = pygame.time.get_ticks()
        # Movement
        speed_x, speed_y = 0, 0
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]: speed_x = -PLAYER_SPEED
        if keys[pygame.K_RIGHT]: speed_x = PLAYER_SPEED
        if keys[pygame.K_UP]: speed_y = -PLAYER_SPEED
        if keys[pygame.K_DOWN]: speed_y = PLAYER_SPEED

        is_moving = speed_x != 0 or speed_y != 0
        if is_moving:
            self.last_move_time = now

        # Collision
        self.rect.x += speed_x
        self.collide_with_walls('x')
        self.rect.y += speed_y
        self.collide_with_walls('y')

        # Auto-regeneration
        if not is_moving and now - self.last_move_time > PLAYER_REGEN_DELAY:
            if now - self.last_regen_time > PLAYER_REGEN_RATE:
                self.last_regen_time = now
                self.hp += PLAYER_REGEN_AMOUNT
                if self.hp > PLAYER_HP:
                    self.hp = PLAYER_HP

        self.update_color()

    def collide_with_walls(self, direction):
        block_hit_list = pygame.sprite.spritecollide(self, self.walls, False)
        for block in block_hit_list:
            if direction == 'x':
                if self.rect.centerx > block.rect.centerx: self.rect.left = block.rect.right
                else: self.rect.right = block.rect.left
            if direction == 'y':
                if self.rect.centery > block.rect.centery: self.rect.top = block.rect.bottom
                else: self.rect.bottom = block.rect.top

    def toggle_mode(self):
        self.attack_mode = not self.attack_mode

    def update_color(self):
        self.image.fill(RED if self.attack_mode else GREEN)

    def take_damage(self, amount):
        now = pygame.time.get_ticks()
        if now - self.last_damage_time > DAMAGE_COOLDOWN:
            self.hp -= amount
            self.last_damage_time = now
            if self.hp < 0: self.hp = 0

class Enemy(pygame.sprite.Sprite):
    # ... (Enemy class remains the same)
    def __init__(self, x, y, walls):
        super().__init__()
        self.image = pygame.Surface([TILE_SIZE, TILE_SIZE])
        self.image.fill(BLUE)
        self.rect = self.image.get_rect(topleft=(x,y))
        self.walls = walls
        self.hp = ENEMY_HP
        self.direction = random.choice(['left', 'right', 'up', 'down'])
        self.move_timer = 0
        self.move_interval = 500

    def update(self):
        now = pygame.time.get_ticks()
        if now - self.move_timer > self.move_interval:
            self.move_timer = now
            self.direction = random.choice(['left', 'right', 'up', 'down', 'stop'])

        speed_x, speed_y = 0, 0
        if self.direction == 'left': speed_x = -ENEMY_SPEED
        elif self.direction == 'right': speed_x = ENEMY_SPEED
        elif self.direction == 'up': speed_y = -ENEMY_SPEED
        elif self.direction == 'down': speed_y = ENEMY_SPEED

        self.rect.x += speed_x
        self.collide_with_walls('x')
        self.rect.y += speed_y
        self.collide_with_walls('y')

    def collide_with_walls(self, direction):
        block_hit_list = pygame.sprite.spritecollide(self, self.walls, False)
        for block in block_hit_list:
            if direction == 'x':
                if self.rect.x > block.rect.x: self.rect.left = block.rect.right
                else: self.rect.right = block.rect.left
            if direction == 'y':
                if self.rect.y > block.rect.y: self.rect.top = block.rect.bottom
                else: self.rect.bottom = block.rect.top
            self.direction = random.choice(['left', 'right', 'up', 'down'])

    def take_damage(self, amount):
        self.hp -= amount
        if self.hp <= 0:
            self.kill()

class Wall(pygame.sprite.Sprite):
    # ... (Wall class remains the same)
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface([TILE_SIZE, TILE_SIZE])
        self.image.fill(GREY)
        self.rect = self.image.get_rect(topleft=(x,y))

def draw_ui(screen, player, font):
    # ... (draw_ui function remains the same)
    hp_percent = player.hp / PLAYER_HP
    bar_fill = hp_percent * HEALTH_BAR_LENGTH
    outline_rect = pygame.Rect(10, 10, HEALTH_BAR_LENGTH, HEALTH_BAR_HEIGHT)
    fill_rect = pygame.Rect(10, 10, bar_fill, HEALTH_BAR_HEIGHT)
    pygame.draw.rect(screen, RED, outline_rect)
    pygame.draw.rect(screen, GREEN, fill_rect)
    pygame.draw.rect(screen, WHITE, outline_rect, 2)
    hp_text = font.render(f"HP: {player.hp} / {PLAYER_HP}", True, WHITE)
    screen.blit(hp_text, (10, 25))

def draw_end_screen(screen, message, font):
    screen.fill(BLACK)
    text = font.render(message, True, WHITE)
    text_rect = text.get_rect(center=(SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2))
    screen.blit(text, text_rect)

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(WINDOW_TITLE)
    clock = pygame.time.Clock()
    ui_font = pygame.font.Font(None, 24)
    end_font = pygame.font.Font(None, 74)

    all_sprites = pygame.sprite.Group()
    walls = pygame.sprite.Group()
    enemies = pygame.sprite.Group()

    player_start_pos = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
    for r, row in enumerate(MAP):
        for c, tile in enumerate(row):
            pos = (c * TILE_SIZE, r * TILE_SIZE)
            if tile == 'W':
                wall = Wall(*pos)
                all_sprites.add(wall)
                walls.add(wall)
            elif tile == 'E':
                enemy = Enemy(*pos, walls)
                all_sprites.add(enemy)
                enemies.add(enemy)

    player = Player(*player_start_pos, walls)
    all_sprites.add(player)

    running = True
    game_state = 'playing' # 'playing', 'won', 'lost'

    while running:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if game_state == 'playing':
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    player.toggle_mode()

        if game_state == 'playing':
            all_sprites.update()

            # Combat
            enemy_hits = pygame.sprite.spritecollide(player, enemies, False)
            if enemy_hits:
                if player.attack_mode:
                    enemy_hits[0].take_damage(1)
                else:
                    player.take_damage(1)

            # Check for game end conditions
            if player.hp <= 0:
                game_state = 'lost'
            if not enemies:
                game_state = 'won'

        # Drawing
        screen.fill(DARKGREY)
        if game_state == 'playing':
            all_sprites.draw(screen)
            draw_ui(screen, player, ui_font)
        elif game_state == 'won':
            draw_end_screen(screen, "You Win!", end_font)
        elif game_state == 'lost':
            draw_end_screen(screen, "Game Over", end_font)

        pygame.display.flip()

    pygame.quit()

if __name__ == '__main__':
    main()
