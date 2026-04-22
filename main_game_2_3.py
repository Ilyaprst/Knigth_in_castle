# импорт библиотек


import pytmx
import sys
import math
import pygame
import os


# константы
pygame.init()
gravity = 0.25
FPS = 120
screen_size = 1440, 800
clock = pygame.time.Clock()
width, height = screen_size
screen = pygame.display.set_mode(screen_size)
game_font = pygame.font.Font(None, 72)

# звуки
pygame.mixer.set_num_channels(32)
pygame.mixer.pre_init(frequency=44100, size=16, channels=12, buffer=128)

victory_sound = pygame.mixer.Sound('sounds/victory.mp3')
victory_sound_channel = pygame.mixer.Channel(0)
pygame.mixer.music.load('sounds/music.mp3')
pygame.mixer.music.set_volume(0.15)


def check_collision(raw_rect, bloks: list):
    check_current_bottom_collision = False
    check_current_left_collision = False
    check_current_right_collision = False
    check_current_top_collision = False
    current_bottom_collision_fall = 0
    current_left_collision_fall = 0
    current_right_collision_fall = 0
    current_top_collision_fall = 0
    rect = raw_rect.copy()
    for blok in bloks:
        if rect.colliderect(blok):
            if ((pygame.Rect(rect.bottomleft[0] + 3, rect.midbottom[1] - 2,
                             rect.bottomright[0] - rect.bottomleft[0] - 6, 3).colliderect(blok))
                    and rect.centery < blok.centery):
                check_current_bottom_collision = True
                if rect.midbottom[1] - blok.midtop[1] > current_bottom_collision_fall:
                    current_bottom_collision_fall = rect.midbottom[1] - blok.midtop[1]
            if (pygame.Rect(rect.bottomleft[0], rect.midtop[1] + 3,
                            3, rect.midbottom[1] - rect.midtop[1] - 6).colliderect(blok)
                    and rect.centerx > blok.bottomright[0]):
                check_current_left_collision = True
                if blok.bottomright[0] - rect.bottomleft[0] > current_left_collision_fall:
                    current_left_collision_fall = blok.bottomright[0] - rect.bottomleft[0]
            if (pygame.Rect(rect.bottomright[0] - 2, rect.midtop[1] + 3,
                            3, rect.midbottom[1] - rect.midtop[1] - 6).colliderect(blok)
                    and rect.centerx < blok.bottomleft[0]):
                if rect.bottomright[0] - blok.bottomleft[0] > current_right_collision_fall:
                    current_right_collision_fall = rect.bottomright[0] - blok.bottomleft[0]
                check_current_right_collision = True
            if (pygame.Rect(rect.bottomleft[0] + 3, rect.midtop[1],
                            rect.bottomright[0] - rect.bottomleft[0] - 6, 3).colliderect(blok)
                    and rect.centery > blok.midbottom[1]):
                if blok.midbottom[1] - rect.midtop[1] > current_top_collision_fall:
                    current_top_collision_fall = blok.midbottom[1] - rect.midtop[1]
                check_current_top_collision = True
    return (check_current_bottom_collision, check_current_left_collision, check_current_right_collision,
            check_current_top_collision, current_bottom_collision_fall, current_left_collision_fall,
            current_right_collision_fall, current_top_collision_fall)


# таймер
def timer(start_time: int, target_time: int):
    if pygame.time.get_ticks() - start_time >= target_time:
        return True
    else:
        return False


# спрайты
def load_animation(catalog: str, animation_name: str):
    final_list = []
    animation_len = len(os.listdir(f'sprites/{catalog}/{animation_name}'))
    for current_sprite in range(animation_len):
        final_list.append(pygame.image.load(
            f'sprites/{catalog}/{animation_name}/{animation_name}_{current_sprite}.png').convert_alpha())
    return final_list


def load_sprites(file: str):
    return pygame.image.load(file).convert_alpha()


# анимация
def animate(maintenance: list, animation: list):
    current_sprite = maintenance[0]
    sprite_change_timer_state = maintenance[1]
    sprite_change_timer = maintenance[2]
    sprite_change_time = maintenance[3]
    cycled = maintenance[4]
    execution_state = True
    if not sprite_change_timer_state:
        sprite_change_timer = pygame.time.get_ticks()
        sprite_change_timer_state = True
        if cycled:
            return animation[current_sprite],  current_sprite, sprite_change_timer_state, sprite_change_timer
        else:
            return (animation[current_sprite], current_sprite, sprite_change_timer_state, sprite_change_timer,
                    execution_state)
    if sprite_change_timer_state and pygame.time.get_ticks() - sprite_change_timer >= sprite_change_time and\
            current_sprite < len(animation) - 1:
        current_sprite += 1
        sprite_change_timer_state = False
    elif sprite_change_timer_state and pygame.time.get_ticks() - sprite_change_timer >= sprite_change_time:
        if cycled:
            current_sprite = 0
            sprite_change_timer_state = False
        else:
            execution_state = False
            sprite_change_timer_state = False
    if cycled:
        return animation[current_sprite], current_sprite, sprite_change_timer_state, sprite_change_timer
    else:
        return (animation[current_sprite], current_sprite, sprite_change_timer_state, sprite_change_timer,
                execution_state)


def tight_rect(surf):
    mask = pygame.mask.from_surface(surf)
    if mask.count() == 0:
        return pygame.Rect(0, 0, 0, 0)
    x, y, w, h = mask.get_bounding_rects()[0]
    return pygame.Rect(x, y, w, h)


# уровни
levels = []
current_level = 0


class Level:
    def __init__(self, enemies: list, enemy_jump_state: bool, player_spawn_point: list):
        self.enemies = enemies
        self.enemy_jump_state = enemy_jump_state
        self.player_spawn_point = player_spawn_point
        self.tmx = pytmx.load_pygame('Levels/Level_'+str(len(levels))+'.tmx')


class Projectile:
    def __init__(self, projectile_spawn_point, projectile_speed, projectile_attack, projectile_enemies,
                 projectile_right_direction, projectile_spawn_image, projectile_fly_animation, projectile_hit_animation,
                 projectile_fly_animation_time, projectile_hit_animation_time, projectile_pure_attack,
                 projectile_fly_sound, projectile_hit_sound, projectile_fly_sound_channel):

        self.image = projectile_spawn_image
        self.rect = projectile_fly_animation[0].get_rect(center=projectile_spawn_point)
        self.speed = projectile_speed
        self.attack = projectile_attack
        self.enemies = projectile_enemies
        self.right_direction = projectile_right_direction
        self.fly_animation = projectile_fly_animation
        self.check_fly = True
        self.fly_animation_maintenance = [0, False, 0, projectile_fly_animation_time, True]
        self.check_hit = False
        self.pure_attack = projectile_pure_attack
        self.hit_animation = projectile_hit_animation
        self.hit_animation_maintenance = [0, False, 0, projectile_hit_animation_time, False]
        self.fly_sound = projectile_fly_sound
        self.hit_sound = projectile_hit_sound
        self.fly_sound_channel = projectile_fly_sound_channel

    def fly(self):
        if self.check_fly:
            if not self.check_hit:
                if self.right_direction:
                    self.rect.centerx += self.speed
                else:
                    self.rect.centerx -= self.speed

                (current_image,
                 self.fly_animation_maintenance[0],
                 self.fly_animation_maintenance[1],
                 self.fly_animation_maintenance[2]) = animate(self.fly_animation_maintenance, self.fly_animation)
                self.image = pygame.transform.flip(current_image, not self.right_direction, False)

                for blok in platforms:
                    if self.rect.colliderect(blok):
                        self.check_hit = True
                for enemy in self.enemies:
                    if (self.rect.colliderect(enemy.image.get_rect(center=(enemy.rect.centerx, enemy.rect.centery)))
                            and enemy.live and enemy.drawing):
                        enemy.hurt(self.attack, self.rect.centerx, self.pure_attack)
                        self.check_hit = True

                if not self.check_hit:
                    if not self.fly_sound_channel.get_busy():
                        self.fly_sound_channel.play(self.fly_sound)
                else:
                    self.hit_sound.play()
                    self.fly_sound_channel.stop()

                if not -50 < self.rect.centerx < 1500:
                    self.check_fly = False
                    self.fly_sound_channel.stop()

            else:
                (current_image,
                 self.hit_animation_maintenance[0],
                 self.hit_animation_maintenance[1],
                 self.hit_animation_maintenance[2],
                 self.check_fly) = animate(self.hit_animation_maintenance, self.hit_animation)
                self.image = pygame.transform.flip(current_image, not self.right_direction, False)

            screen.blit(self.image, (self.rect.topleft[0], self.rect.bottomleft[1] - self.image.get_height()))


class Entity:
    # спайты
    knight_player_dead_animation = load_animation('knight_player', 'dead')
    knight_player_hurt_animation = load_animation('knight_player', 'hurt')
    knight_player_attack_animation = load_animation('knight_player', 'attack')
    knight_player_defend_image = pygame.image.load('sprites/knight_player/defend/defend.png').convert_alpha()
    knight_player_jump_start_animation = load_animation('knight_player/jump', 'jump_start')
    knight_player_jump_fly_animation = load_animation('knight_player/jump', 'jump_fly')
    knight_player_jump_end_animation = load_animation('knight_player/jump', 'jump_end')
    knight_player_walk_animation = load_animation('knight_player', 'walk')
    knight_player_idle_image = pygame.image.load('sprites/knight_player/idle/idle.png').convert_alpha()

    knight_enemy_dead_animation = load_animation('knight_enemy', 'dead')
    knight_enemy_hurt_animation = load_animation('knight_enemy', 'hurt')
    knight_enemy_attack_animation = load_animation('knight_enemy', 'attack')
    knight_enemy_defend_image = pygame.image.load('sprites/knight_enemy/defend/defend.png').convert_alpha()
    knight_enemy_jump_start_animation = load_animation('knight_enemy/jump', 'jump_start')
    knight_enemy_jump_fly_animation = load_animation('knight_enemy/jump', 'jump_fly')
    knight_enemy_jump_end_animation = load_animation('knight_enemy/jump', 'jump_end')
    knight_enemy_walk_animation = load_animation('knight_enemy', 'walk')
    knight_enemy_idle_image = pygame.image.load('sprites/knight_enemy/idle/idle.png').convert_alpha()

    mage_player_dead_animation = load_animation('mage_player', 'dead')
    mage_player_hurt_animation = load_animation('mage_player', 'hurt')
    mage_player_attack_animation = load_animation('mage_player', 'attack')
    mage_player_spell_animation = load_animation('mage_player', 'spell')
    mage_player_shoot_animation = load_animation('mage_player/fireball', 'shoot')
    mage_player_projectile_fly_animation = load_animation('mage_player/fireball', 'projectile_fly')
    mage_player_projectile_hit_animation = load_animation('mage_player/fireball', 'projectile_hit')
    mage_player_projectile_image = pygame.image.load('sprites/mage_player/fireball/projectile.png').convert_alpha()
    mage_player_jump_start_animation = load_animation('mage_player/jump', 'jump_start')
    mage_player_jump_fly_animation = load_animation('mage_player/jump', 'jump_fly')
    mage_player_jump_end_animation = load_animation('mage_player/jump', 'jump_end')
    mage_player_walk_animation = load_animation('mage_player', 'walk')
    mage_player_idle_image = pygame.image.load('sprites/mage_player/idle/idle.png').convert_alpha()

    mage_enemy_dead_animation = load_animation('mage_enemy', 'dead')
    mage_enemy_hurt_animation = load_animation('mage_enemy', 'hurt')
    mage_enemy_attack_animation = load_animation('mage_enemy', 'attack')
    mage_enemy_shoot_animation = load_animation('mage_enemy/mage_sphere', 'shoot')
    mage_enemy_projectile_fly_animation = load_animation('mage_enemy/mage_sphere', 'projectile_fly')
    mage_enemy_projectile_hit_animation = load_animation('mage_enemy/mage_sphere', 'projectile_hit')
    mage_enemy_projectile_image = pygame.image.load('sprites/mage_enemy/mage_sphere/projectile.png').convert_alpha()
    mage_enemy_jump_start_animation = load_animation('mage_enemy/jump', 'jump_start')
    mage_enemy_jump_fly_animation = load_animation('mage_enemy/jump', 'jump_fly')
    mage_enemy_jump_end_animation = load_animation('mage_enemy/jump', 'jump_end')
    mage_enemy_walk_animation = load_animation('mage_enemy', 'walk')
    mage_enemy_idle_image = pygame.image.load('sprites/mage_enemy/idle/idle.png').convert_alpha()

    skeleton_archer_enemy_dead_animation = load_animation('skeleton_archer_enemy', 'dead')
    skeleton_archer_enemy_hurt_animation = load_animation('skeleton_archer_enemy', 'hurt')
    skeleton_archer_enemy_attack_animation = load_animation('skeleton_archer_enemy', 'attack')
    skeleton_archer_enemy_shoot_animation = load_animation('skeleton_archer_enemy/shot', 'shoot')
    skeleton_archer_enemy_projectile_fly_animation = load_animation('skeleton_archer_enemy/shot', 'projectile_fly')
    skeleton_archer_enemy_projectile_hit_animation = load_animation('skeleton_archer_enemy/shot', 'projectile_hit')
    skeleton_archer_enemy_projectile_image = pygame.image.load(
        'sprites/skeleton_archer_enemy/shot/projectile.png').convert_alpha()
    skeleton_archer_enemy_walk_animation = load_animation('skeleton_archer_enemy', 'walk')
    skeleton_archer_enemy_idle_image = pygame.image.load('sprites/skeleton_archer_enemy/idle/idle.png').convert_alpha()

    skeleton_spearman_enemy_dead_animation = load_animation('skeleton_spearman_enemy', 'dead')
    skeleton_spearman_enemy_hurt_animation = load_animation('skeleton_spearman_enemy', 'hurt')
    skeleton_spearman_enemy_attack_animation = load_animation('skeleton_spearman_enemy', 'attack')
    skeleton_spearman_enemy_defend_image = pygame.image.load(
        'sprites/skeleton_spearman_enemy/defend/defend.png').convert_alpha()
    skeleton_spearman_enemy_walk_animation = load_animation('skeleton_spearman_enemy', 'walk')
    skeleton_spearman_enemy_idle_image = pygame.image.load(
        'sprites/skeleton_spearman_enemy/idle/idle.png').convert_alpha()

    skeleton_warrior_enemy_dead_animation = load_animation('skeleton_warrior_enemy', 'dead')
    skeleton_warrior_enemy_hurt_animation = load_animation('skeleton_warrior_enemy', 'hurt')
    skeleton_warrior_enemy_attack_animation = load_animation('skeleton_warrior_enemy', 'attack')
    skeleton_warrior_enemy_defend_image = pygame.image.load(
        'sprites/skeleton_warrior_enemy/defend/defend.png').convert_alpha()
    skeleton_warrior_enemy_walk_animation = load_animation('skeleton_warrior_enemy', 'walk')
    skeleton_warrior_enemy_idle_image = pygame.image.load(
        'sprites/skeleton_warrior_enemy/idle/idle.png').convert_alpha()

    # звуки
    knight_player_death_sound = pygame.mixer.Sound('sounds/hero_death.mp3')
    knight_player_hurt_sound = pygame.mixer.Sound('sounds/knight_hurt.wav')
    knight_player_attack_sound = pygame.mixer.Sound('sounds/attack.wav')
    knight_player_defend_sound = pygame.mixer.Sound('sounds/defend.wav')
    knight_player_jump_sound = pygame.mixer.Sound('sounds/knight_jump.wav')
    knight_player_walk_sound = pygame.mixer.Sound('sounds/walk.wav')

    knight_enemy_death_sound = pygame.mixer.Sound('sounds/enemy_death.wav')
    knight_enemy_hurt_sound = pygame.mixer.Sound('sounds/knight_hurt.wav')
    knight_enemy_attack_sound = pygame.mixer.Sound('sounds/attack.wav')
    knight_enemy_defend_sound = pygame.mixer.Sound('sounds/defend.wav')
    knight_enemy_jump_sound = pygame.mixer.Sound('sounds/knight_jump.wav')
    knight_enemy_walk_sound = pygame.mixer.Sound('sounds/walk.wav')

    mage_player_death_sound = pygame.mixer.Sound('sounds/hero_death.mp3')
    mage_player_hurt_sound = pygame.mixer.Sound('sounds/mage_hurt.wav')
    mage_player_attack_sound = pygame.mixer.Sound('sounds/attack.wav')
    mage_player_jump_sound = pygame.mixer.Sound('sounds/knight_jump.wav')
    mage_player_walk_sound = pygame.mixer.Sound('sounds/walk.wav')
    mage_player_spell_sound = pygame.mixer.Sound('sounds/mage_player_spell.wav')
    mage_player_shoot_sound = pygame.mixer.Sound('sounds/mage_player_shoot.wav')
    mage_player_projectile_fly_sound = pygame.mixer.Sound('sounds/mage_player_projectile_fly.wav')
    mage_player_projectile_hit_sound = pygame.mixer.Sound('sounds/mage_player_projectile_hit.wav')

    mage_enemy_death_sound = pygame.mixer.Sound('sounds/enemy_death.wav')
    mage_enemy_hurt_sound = pygame.mixer.Sound('sounds/mage_hurt.wav')
    mage_enemy_attack_sound = pygame.mixer.Sound('sounds/mage_enemy_attack.wav')
    mage_enemy_jump_sound = pygame.mixer.Sound('sounds/knight_jump.wav')
    mage_enemy_walk_sound = pygame.mixer.Sound('sounds/walk.wav')
    mage_enemy_shoot_sound = pygame.mixer.Sound('sounds/mage_enemy_shoot.wav')
    mage_enemy_projectile_fly_sound = pygame.mixer.Sound('sounds/mage_enemy_projectile_fly.wav')
    mage_enemy_projectile_hit_sound = pygame.mixer.Sound('sounds/mage_enemy_projectile_hit.wav')

    skeleton_archer_enemy_death_sound = pygame.mixer.Sound('sounds/enemy_death.wav')
    skeleton_archer_enemy_hurt_sound = pygame.mixer.Sound('sounds/skeleton_hurt.wav')
    skeleton_archer_enemy_attack_sound = pygame.mixer.Sound('sounds/attack.wav')
    skeleton_archer_enemy_walk_sound = pygame.mixer.Sound('sounds/skeleton_walk.wav')
    skeleton_archer_enemy_shoot_sound = pygame.mixer.Sound('sounds/skeleton_archer_enemy_shoot.wav')
    skeleton_archer_enemy_projectile_fly_sound = pygame.mixer.Sound('sounds/skeleton_archer_enemy_projectile_fly.wav')
    skeleton_archer_enemy_projectile_hit_sound = pygame.mixer.Sound('sounds/skeleton_archer_enemy_projectile_hit.wav')

    skeleton_spearman_enemy_death_sound = pygame.mixer.Sound('sounds/enemy_death.wav')
    skeleton_spearman_enemy_hurt_sound = pygame.mixer.Sound('sounds/skeleton_hurt.wav')
    skeleton_spearman_enemy_attack_sound = pygame.mixer.Sound('sounds/attack.wav')
    skeleton_spearman_enemy_defend_sound = pygame.mixer.Sound('sounds/defend.wav')
    skeleton_spearman_enemy_walk_sound = pygame.mixer.Sound('sounds/skeleton_walk.wav')

    skeleton_warrior_enemy_death_sound = pygame.mixer.Sound('sounds/enemy_death.wav')
    skeleton_warrior_enemy_hurt_sound = pygame.mixer.Sound('sounds/skeleton_hurt.wav')
    skeleton_warrior_enemy_attack_sound = pygame.mixer.Sound('sounds/attack.wav')
    skeleton_warrior_enemy_defend_sound = pygame.mixer.Sound('sounds/defend.wav')
    skeleton_warrior_enemy_walk_sound = pygame.mixer.Sound('sounds/skeleton_walk.wav')

    # каналы
    player_defend_sound_channel = pygame.mixer.Channel(1)
    player_walk_sound_channel = pygame.mixer.Channel(2)
    player_spell_sound_channel = pygame.mixer.Channel(3)
    player_projectile_fly_sound_channel = pygame.mixer.Channel(4)

    # селфы
    def __init__(self):
        self.image = self.knight_player_idle_image
        self.rect = self.knight_player_idle_image.get_rect(center=[0, 0])
        self.drawing = True
        self.max_hp = 100
        self.hp = 100
        self.min_hp = 0
        self.speed = 2
        self.movement_y = 0
        self.movement_x = 0
        self.jump_height = 9
        self.attack = 20
        self.spell_attack = 20
        self.projectile_attack = 40

        self.can_attack = True
        self.can_spell = False
        self.can_shoot = False
        self.can_defend = True
        self.can_jump = True
        self.can_walk = True

        self.live = True
        self.check_dead = False
        self.dead_animation_maintenance = [0, False, 0, 250, False]

        self.check_hurt = False
        self.check_hurt_end = False
        self.hurt_animation_maintenance = [0, False, 0, 250, False]
        self.hurt_end_timer = 0
        self.hurt_end_time = 500

        self.check_attack = False
        self.check_attack_end = False
        self.pure_attack = False
        self.attack_animation_maintenance = [0, False, 0, 150, False]
        self.attack_end_timer = 0
        self.attack_end_time = 150
        self.attacking_sprites_list = [2]
        self.enemies = []

        self.check_spell = False
        self.spell_animation_maintenance = [0, False, 0, 150, False]
        self.spell_attacking_sprites_list = [6, 7, 8]
        self.spell_pure_attack = False

        self.check_shoot = False
        self.shoot_animation_maintenance = [0, False, 0, 150, False]
        self.projectile_pure_attack = False
        self.projectile_speed = 5
        self.projectile_fly_animation_time = 175
        self.projectile_hit_animation_time = 100
        self.shoot_sprite = 7
        self.check_shooting = False

        self.check_defend = False
        self.defend = False

        self.check_jump_start = False
        self.jump_start_animation_maintenance = [0, False, 0, 150, False]
        self.check_jump_end = False
        self.jump_end_animation_maintenance = [0, False, 0, 50, False]

        self.walk_animation_maintenance = [0, False, 0, 175, True]

        self.check_bottom_collision = False
        self.check_top_collision = False
        self.check_right_collision = False
        self.check_left_collision = False

        self.right_direction = True

        self.dead_animation = self.knight_player_dead_animation
        self.hurt_animation = self.knight_player_hurt_animation
        self.attack_animation = self.knight_player_attack_animation
        self.spell_animation = self.mage_player_spell_animation
        self.shoot_animation = self.mage_player_shoot_animation
        self.projectile_image = self.mage_player_projectile_image
        self.projectile_fly_animation = self.mage_player_projectile_fly_animation
        self.projectile_hit_animation = self.mage_player_projectile_hit_animation
        self.defend_image = self.knight_player_defend_image
        self.jump_start_animation = self.knight_player_jump_start_animation
        self.jump_fly_animation = self.knight_player_jump_fly_animation
        self.jump_end_animation = self.knight_player_jump_end_animation
        self.walk_animation = self.knight_player_walk_animation
        self.idle_image = self.knight_player_idle_image

        self.death_sound = self.knight_player_death_sound
        self.hurt_sound = self.knight_player_hurt_sound
        self.attack_sound = self.knight_player_attack_sound
        self.spell_sound = self.mage_player_spell_sound
        self.shoot_sound = self.mage_player_shoot_sound
        self.projectile_fly_sound = self.mage_player_projectile_fly_sound
        self.projectile_hit_sound = self.mage_player_projectile_hit_sound
        self.defend_sound = self.knight_player_defend_sound
        self.jump_sound = self.knight_player_jump_sound
        self.walk_sound = self.knight_player_walk_sound

        self.spell_sound_channel = self.player_spell_sound_channel
        self.projectile_fly_sound_channel = self.player_projectile_fly_sound_channel
        self.defend_sound_channel = self.player_defend_sound_channel
        self.walk_sound_channel = self.player_walk_sound_channel

    # изображение
    def get_image(self):
        if not self.live:
            (current_image,
             self.dead_animation_maintenance[0],
             self.dead_animation_maintenance[1],
             self.dead_animation_maintenance[2],
             self.check_dead) = animate(self.dead_animation_maintenance, self.dead_animation)
            return pygame.transform.flip(current_image, not self.right_direction, False)

        if self.check_hurt:
            (current_image,
             self.hurt_animation_maintenance[0],
             self.hurt_animation_maintenance[1],
             self.hurt_animation_maintenance[2],
             self.check_hurt) = animate(self.hurt_animation_maintenance, self.hurt_animation)
            if not self.check_hurt:
                self.check_hurt_end = True
                self.hurt_end_timer = pygame.time.get_ticks()
            return pygame.transform.flip(current_image, not self.right_direction, False)

        if self.check_attack:
            (current_image,
             self.attack_animation_maintenance[0],
             self.attack_animation_maintenance[1],
             self.attack_animation_maintenance[2],
             self.check_attack) = animate(self.attack_animation_maintenance, self.attack_animation)
            if not self.check_attack:
                self.check_attack_end = True
                self.attack_end_timer = pygame.time.get_ticks()
            return pygame.transform.flip(current_image, not self.right_direction, False)

        if self.check_spell:
            (current_image,
             self.spell_animation_maintenance[0],
             self.spell_animation_maintenance[1],
             self.spell_animation_maintenance[2],
             self.check_spell) = animate(self.spell_animation_maintenance, self.spell_animation)
            if not self.check_spell:
                self.spell_sound_channel.stop()
                self.check_attack_end = True
                self.attack_end_timer = pygame.time.get_ticks()
            return pygame.transform.flip(current_image, not self.right_direction, False)

        if self.check_shoot:
            (current_image,
             self.shoot_animation_maintenance[0],
             self.shoot_animation_maintenance[1],
             self.shoot_animation_maintenance[2],
             self.check_shoot) = animate(self.shoot_animation_maintenance, self.shoot_animation)
            if ((self.shoot_animation_maintenance[0] == self.shoot_sprite and self.check_shooting) or
                    (self.shoot_sprite == -1 and not self.check_shoot)):
                if self.right_direction:
                    projectile_spawn_point = [self.rect.midright[0], self.rect.centery - 15]
                else:
                    projectile_spawn_point = [self.rect.midleft[0], self.rect.centery - 15]
                projectiles.append(Projectile(projectile_spawn_point, self.projectile_speed, self.projectile_attack,
                                              self.enemies, self.right_direction, self.projectile_image,
                                              self.projectile_fly_animation, self.projectile_hit_animation,
                                              self.projectile_fly_animation_time, self.projectile_hit_animation_time,
                                              self.projectile_pure_attack, self.projectile_fly_sound,
                                              self.projectile_hit_sound, self.projectile_fly_sound_channel))
                self.shoot_sound.play()
                self.check_shooting = False
                self.check_attack_end = True
                self.attack_end_timer = pygame.time.get_ticks()
            return pygame.transform.flip(current_image, not self.right_direction, False)

        if self.check_defend:
            return pygame.transform.flip(self.defend_image, not self.right_direction, False)

        if self.check_jump_start and self.can_jump:
            (current_image,
             self.jump_start_animation_maintenance[0],
             self.jump_start_animation_maintenance[1],
             self.jump_start_animation_maintenance[2],
             self.check_jump_start) = animate(self.jump_start_animation_maintenance, self.jump_start_animation)
            if not self.check_jump_start:
                self.check_jump_end = True
            return pygame.transform.flip(current_image, not self.right_direction, False)

        if round(self.movement_y) <= 0 and not self.check_bottom_collision and self.can_jump:
            return pygame.transform.flip(self.jump_fly_animation[0], not self.right_direction, False)

        if round(self.movement_y) > 0 and not self.check_bottom_collision and self.can_jump:
            return pygame.transform.flip(self.jump_fly_animation[1], not self.right_direction, False)

        if round(self.movement_y) == 0 and self.check_bottom_collision and self.check_jump_end and self.can_jump:
            (current_image,
             self.jump_end_animation_maintenance[0],
             self.jump_end_animation_maintenance[1],
             self.jump_end_animation_maintenance[2],
             self.check_jump_end) = animate(self.jump_end_animation_maintenance, self.jump_end_animation)
            return pygame.transform.flip(current_image, not self.right_direction, False)

        if round(self.movement_x, 2) != 0:
            (current_image,
             self.walk_animation_maintenance[0],
             self.walk_animation_maintenance[1],
             self.walk_animation_maintenance[2]) = animate(self.walk_animation_maintenance, self.walk_animation)
            return pygame.transform.flip(current_image, not self.right_direction, False)

        else:
            return pygame.transform.flip(self.idle_image, not self.right_direction, False)

    # прыжок
    def jump(self):
        if self.check_bottom_collision and not self.check_jump_end and not self.check_jump_start\
                and not self.check_top_collision and self.live and not victory and self.can_jump and self.drawing:
            self.movement_y -= self.jump_height
            self.jump_start_animation_maintenance[0] = 0
            self.check_jump_start = True
            self.jump_start_animation_maintenance[1] = False
            self.jump_sound.play()

    # ходьба
    def walk(self, right_moving_direction: bool, moving: bool):
        if moving and not self.check_defend and not self.check_attack and self.drawing and\
                self.live and not self.check_hurt and not victory and not self.check_shoot and not self.check_spell\
                and self.can_walk:
            if right_moving_direction:
                if not self.check_right_collision:
                    self.movement_x = self.speed
                    if self.check_bottom_collision:
                        if not self.walk_sound_channel.get_busy():
                            self.walk_sound_channel.play(self.walk_sound)
                    else:
                        self.walk_sound_channel.stop()
                else:
                    self.movement_x = 0
                    self.walk_sound_channel.stop()
            else:
                if not self.check_left_collision:
                    self.movement_x = -self.speed
                    if self.check_bottom_collision:
                        if not self.walk_sound_channel.get_busy():
                            self.walk_sound_channel.play(self.walk_sound)
                    else:
                        self.walk_sound_channel.stop()
                else:
                    self.movement_x = 0
                    self.walk_sound_channel.stop()
        else:
            self.movement_x = 0
            self.walk_sound_channel.stop()

        if self.check_shoot:
            self.right_direction = right_moving_direction

    def move(self):
        (self.check_bottom_collision, self.check_left_collision, self.check_right_collision,
         self.check_top_collision, current_bottom_collision_fall, current_left_collision_fall,
         current_right_collision_fall, current_top_collision_fall) = check_collision(self.rect, platforms)
        if not self.check_bottom_collision:
            self.movement_y += gravity
        if self.check_top_collision and self.movement_y < 0:
            self.movement_y = 0
        if self.check_bottom_collision and self.movement_y > 0:
            self.movement_y = 0
        if self.check_left_collision and self.movement_x < 0:
            self.movement_x = 0
        if self.check_right_collision and self.movement_x > 0:
            self.movement_x = 0

        future_rect = self.rect.copy()
        future_rect.x += self.movement_x

        if self.movement_y >= 9:
            for future_rect_test in range(math.ceil(self.movement_y / 9)):
                if check_collision(future_rect, platforms)[0]:
                    break
                future_rect.y += 9
                if future_rect.y > self.rect.y + self.movement_y:
                    future_rect.y = self.rect.y + self.movement_y
        else:
            future_rect.y += self.movement_y

        (check_future_bottom_collision, check_future_left_collision, check_future_right_collision,
         check_future_top_collision, future_bottom_collision_fall, future_left_collision_fall,
         future_right_collision_fall, future_top_collision_fall) = check_collision(future_rect, platforms)

        if check_future_bottom_collision and not self.check_bottom_collision:
            if round(future_bottom_collision_fall) > 1:
                future_rect.y -= future_bottom_collision_fall - 1
            if round(future_right_collision_fall) > 1 or round(future_left_collision_fall) > 1:
                future_additional_right_collision_fall = check_collision(future_rect, platforms)[6]
                future_additional_left_collision_fall = check_collision(future_rect, platforms)[5]
                if round(future_additional_right_collision_fall) > 1 and not round(
                        future_additional_left_collision_fall) > 1:
                    future_rect.x -= future_additional_right_collision_fall - 1
                    self.check_right_collision = check_future_right_collision
                    if self.movement_x > 0:
                        self.movement_x = 0
                elif round(future_additional_left_collision_fall) > 1 and not round(
                        future_additional_right_collision_fall) > 1:
                    future_rect.x += future_additional_right_collision_fall - 1
                    self.check_left_collision = check_future_left_collision
                    if self.movement_x < 0:
                        self.movement_x = 0
            self.check_bottom_collision = check_future_bottom_collision
            self.rect = future_rect
            if self.movement_y > 0:
                self.movement_y = 0

        elif check_future_top_collision and not self.check_top_collision:
            if round(future_top_collision_fall) > 1:
                future_rect.y += future_top_collision_fall - 1
            if round(future_right_collision_fall) > 1 or round(future_left_collision_fall) > 1:
                future_additional_right_collision_fall = check_collision(future_rect, platforms)[6]
                future_additional_left_collision_fall = check_collision(future_rect, platforms)[5]
                if round(future_additional_right_collision_fall) > 1 and not round(
                        future_additional_left_collision_fall) > 1:
                    future_rect.x -= future_additional_right_collision_fall - 1
                    self.check_right_collision = check_future_right_collision
                    if self.movement_x > 0:
                        self.movement_x = 0
                elif round(future_additional_left_collision_fall) > 1 and not round(
                        future_additional_right_collision_fall) > 1:
                    future_rect.x += future_additional_right_collision_fall - 1
                    self.check_left_collision = check_future_left_collision
                    if self.movement_x < 0:
                        self.movement_x = 0
            self.check_top_collision = check_future_top_collision
            self.rect = future_rect
            if self.movement_y < 0:
                self.movement_y = 0

        elif check_future_right_collision and not self.check_right_collision:
            if round(future_right_collision_fall) > 1:
                future_rect.x += 1
                future_rect.x -= future_right_collision_fall
            self.check_right_collision = check_future_right_collision
            self.rect = future_rect
            if self.check_right_collision and self.movement_x >= 0:
                self.movement_x = 0

        elif check_future_left_collision and not self.check_left_collision:
            if round(future_left_collision_fall) > 1:
                future_rect.x -= 1
                future_rect.x += future_left_collision_fall
            self.check_left_collision = check_future_left_collision
            self.rect = future_rect
            if self.check_left_collision and self.movement_x <= 0:
                self.movement_x = 0
        else:
            if self.check_top_collision and self.movement_y < 0:
                self.movement_y = 0
            if self.check_bottom_collision and self.movement_y > 0:
                self.movement_y = 0
            if self.check_left_collision and self.movement_x <= 0:
                self.movement_x = 0
            if self.check_right_collision and self.movement_x >= 0:
                self.movement_x = 0
            self.rect = future_rect
        if self.rect.centery > 800 and self.live:
            self.hurt(self.hp, 0, True)
        if round(self.movement_x) > 0:
            self.right_direction = True
        if round(self.movement_x) < 0:
            self.right_direction = False
        if self.check_top_collision and self.movement_y < 0:
            self.movement_y = 0
        if self.check_bottom_collision and self.movement_y > 0:
            self.movement_y = 0
        if self.check_left_collision and self.movement_x <= 0:
            self.movement_x = 0
        if self.check_right_collision and self.movement_x >= 0:
            self.movement_x = 0

    # отрисовка
    def draw(self):
        self.image = self.get_image()
        if self.right_direction:
            screen.blit(self.image, (self.rect.topleft[0], self.rect.bottomleft[1] - self.image.get_height()))
        else:
            screen.blit(self.image, (self.rect.topleft[0] - self.image.get_width() + self.rect.width, self.rect.bottomleft[1] - self.image.get_height()))

    # урон
    def hurt(self, damage: int, location: int, pure: bool):
        if ((not self.check_defend or (self.rect.centerx > location and self.right_direction)
                or (self.rect.centerx < location and not self.right_direction) or pure)
                and not self.check_hurt and not self.check_hurt_end and self.live and self.drawing):
            self.hp -= damage
            self.hurt_sound.play()
            if self.hp < self.min_hp:
                self.hp = self.min_hp
            self.hurt_animation_maintenance[0] = 0
            self.check_hurt = True
            self.check_attack = False
            self.check_spell = False
            self.check_shoot = False
            self.check_defend = False
            self.check_jump_start = False
            self.check_jump_end = False
            self.spell_sound_channel.stop()
            self.walk_sound_channel.stop()
            if round(self.hp) <= self.min_hp:
                self.live = False
                self.check_attack = False
                self.check_spell = False
                self.check_shoot = False
                self.check_defend = False
                self.check_hurt = False
                self.walk_sound_channel.stop()
                self.death_sound.play()
                self.spell_sound_channel.stop()
        elif self.check_defend and not self.defend_sound_channel.get_busy():
            self.defend_sound_channel.play(self.defend_sound)

    # атака
    def start_attack(self, enemies: list):
        if (not self.check_defend and not self.check_attack and not self.check_hurt and self.live and self.can_attack
                and not self.check_attack_end and not victory and not self.check_shoot and not self.check_spell
                and self.drawing):
            self.attack_animation_maintenance[0] = 0
            self.check_attack = True
            self.check_jump_start = False
            self.check_jump_end = False
            self.enemies = enemies
            self.attack_sound.play()

    def attacking(self):
        for enemy in self.enemies:
            if self.right_direction:
                attack_rect = self.image.get_rect(
                    topleft=(self.rect.topleft[0], self.rect.bottomleft[1] - self.image.get_height()))
            else:
                attack_rect = self.image.get_rect(topleft=(
                self.rect.topleft[0] - self.image.get_width() + self.rect.width,
                self.rect.bottomleft[1] - self.image.get_height()))
            if enemy.right_direction:
                enemy_rect = enemy.image.get_rect(
                    topleft=(enemy.rect.topleft[0], enemy.rect.bottomleft[1] - enemy.image.get_height()))
            else:
                enemy_rect = enemy.image.get_rect(topleft=(
                enemy.rect.topleft[0] - enemy.image.get_width() + enemy.rect.width,
                enemy.rect.bottomleft[1] - enemy.image.get_height()))

            if (attack_rect.colliderect(enemy_rect)
                    and self.attack_animation_maintenance[0] in self.attacking_sprites_list and self.live
                    and self.drawing):
                enemy.hurt(self.attack, self.rect.centerx, self.pure_attack)

    # защита
    def defending(self):
        if (not self.check_attack and not self.check_hurt and self.live and not victory and self.can_defend
                and not self.check_shoot and not self.check_spell and self.drawing):
            self.check_jump_start = False
            self.check_defend = True
        else:
            self.check_defend = False

    def shoot(self, enemies: list):
        if (not self.check_defend and not self.check_attack and not self.check_hurt and self.live
                and not self.check_shoot and not self.check_attack_end and not victory and not self.check_shoot
                and not self.check_spell and self.can_shoot and self.drawing):
            self.shoot_animation_maintenance[0] = 0
            self.check_shoot = True
            self.check_shooting = True
            self.check_jump_start = False
            self.check_jump_end = False
            self.enemies = enemies

    def spell(self, enemies: list):
        if (not self.check_defend and not self.check_attack and not self.check_hurt and self.live
                and not self.check_spell and not self.check_attack_end and not victory and not self.check_shoot
                and not self.check_spell and self.can_spell and self.drawing):
            self.spell_animation_maintenance[0] = 0
            self.check_spell = True
            self.check_jump_start = False
            self.check_jump_end = False
            self.enemies = enemies
            if not self.spell_sound_channel.get_busy():
                self.spell_sound_channel.play(self.spell_sound)

    def spell_attacking(self):
        for enemy in self.enemies:
            if self.right_direction:
                attack_rect = self.image.get_rect(
                    topleft=(self.rect.topleft[0], self.rect.bottomleft[1] - self.image.get_height()))
            else:
                attack_rect = self.image.get_rect(topleft=(
                self.rect.topleft[0] - self.image.get_width() + self.rect.width,
                self.rect.bottomleft[1] - self.image.get_height()))
            if enemy.right_direction:
                enemy_rect = enemy.image.get_rect(
                    topleft=(enemy.rect.topleft[0], enemy.rect.bottomleft[1] - enemy.image.get_height()))
            else:
                enemy_rect = enemy.image.get_rect(topleft=(
                enemy.rect.topleft[0] - enemy.image.get_width() + enemy.rect.width,
                enemy.rect.bottomleft[1] - enemy.image.get_height()))

            if (attack_rect.colliderect(enemy_rect)
                    and self.spell_animation_maintenance[0] in self.spell_attacking_sprites_list and self.live
                    and self.drawing):
                enemy.hurt(self.spell_attack, self.rect.centerx, self.spell_pure_attack)


class KnightPlayer(Entity):
    def __init__(self, location: list, drawing=False, max_hp=100, hp=100, min_hp=0, speed=2, movement_y=0,
                 movement_x=0, jump_height=9, attack=25, can_attack=True,
                 can_spell=False, can_shoot=False, can_defend=True, can_jump=True, can_walk=True, live=True,
                 check_dead=False, dead_animation_time=250, check_hurt=False, check_hurt_end=False,
                 hurt_animation_time=250, hurt_end_timer=0, hurt_end_time=400, check_attack=False,
                 check_attack_end=False, pure_attack=False, attack_animation_time=150, attack_end_timer=0,
                 attack_end_time=150, attacking_sprites_tuple=(2,), check_defend=False,
                 defend=False, check_jump_start=False, jump_start_animation_time=75, check_jump_end=False,
                 jump_end_animation_time=75, walk_animation_time=175, check_bottom_collision=False,
                 check_top_collision=False, check_right_collision=False, check_left_collision=False,
                 right_direction=True):
        super().__init__()
        self.image = self.knight_player_idle_image
        self.rect = self.knight_player_idle_image.get_rect(center=location)
        self.drawing = drawing
        self.max_hp = max_hp
        self.hp = hp
        self.min_hp = min_hp
        self.speed = speed
        self.movement_y = movement_y
        self.movement_x = movement_x
        self.jump_height = jump_height
        self.attack = attack

        self.can_attack = can_attack
        self.can_spell = can_spell
        self.can_shoot = can_shoot
        self.can_defend = can_defend
        self.can_jump = can_jump
        self.can_walk = can_walk

        self.live = live
        self.check_dead = check_dead
        self.dead_animation_maintenance = [0, False, 0, dead_animation_time, False]

        self.check_hurt = check_hurt
        self.check_hurt_end = check_hurt_end
        self.hurt_animation_maintenance = [0, False, 0, hurt_animation_time, False]
        self.hurt_end_timer = hurt_end_timer
        self.hurt_end_time = hurt_end_time

        self.check_attack = check_attack
        self.check_attack_end = check_attack_end
        self.pure_attack = pure_attack
        self.attack_animation_maintenance = [0, False, 0, attack_animation_time, False]
        self.attack_end_timer = attack_end_timer
        self.attack_end_time = attack_end_time
        self.attacking_sprites_list = attacking_sprites_tuple
        self.enemies = []

        self.check_defend = check_defend
        self.defend = defend

        self.check_jump_start = check_jump_start
        self.jump_start_animation_maintenance = [0, False, 0, jump_start_animation_time, False]
        self.check_jump_end = check_jump_end
        self.jump_end_animation_maintenance = [0, False, 0, jump_end_animation_time, False]

        self.walk_animation_maintenance = [0, False, 0, walk_animation_time, True]

        self.check_bottom_collision = check_bottom_collision
        self.check_top_collision = check_top_collision
        self.check_right_collision = check_right_collision
        self.check_left_collision = check_left_collision

        self.right_direction = right_direction

        self.dead_animation = self.knight_player_dead_animation
        self.hurt_animation = self.knight_player_hurt_animation
        self.attack_animation = self.knight_player_attack_animation
        self.defend_image = self.knight_player_defend_image
        self.jump_start_animation = self.knight_player_jump_start_animation
        self.jump_fly_animation = self.knight_player_jump_fly_animation
        self.jump_end_animation = self.knight_player_jump_end_animation
        self.walk_animation = self.knight_player_walk_animation
        self.idle_image = self.knight_player_idle_image

        self.death_sound = self.knight_player_death_sound
        self.hurt_sound = self.knight_player_hurt_sound
        self.attack_sound = self.knight_player_attack_sound
        self.defend_sound = self.knight_player_defend_sound
        self.jump_sound = self.knight_player_jump_sound
        self.walk_sound = self.knight_player_walk_sound

        self.defend_sound_channel = self.player_defend_sound_channel
        self.walk_sound_channel = self.player_walk_sound_channel


class KnightEnemy(Entity):
    def __init__(self, location: list, defend_sound_channel, walk_sound_channel, drawing=False, max_hp=100, hp=100,
                 min_hp=0, speed=2, movement_y=0, movement_x=0, jump_height=9, attack=20, can_attack=True,
                 can_spell=False, can_shoot=False, can_defend=True, can_jump=True, can_walk=True, live=True,
                 check_dead=False, dead_animation_time=250, check_hurt=False, check_hurt_end=False,
                 hurt_animation_time=250, hurt_end_timer=0, hurt_end_time=100, check_attack=False,
                 check_attack_end=False, pure_attack=False, attack_animation_time=150, attack_end_timer=0,
                 attack_end_time=150, attacking_sprites_tuple=(2,), check_defend=False,
                 defend=False, check_jump_start=False, jump_start_animation_time=75, check_jump_end=False,
                 jump_end_animation_time=75, walk_animation_time=175, check_bottom_collision=False,
                 check_top_collision=False, check_right_collision=False, check_left_collision=False,
                 right_direction=False):
        super().__init__()
        self.image = self.knight_enemy_idle_image
        self.rect = self.knight_enemy_idle_image.get_rect(center=location)
        self.drawing = drawing
        self.max_hp = max_hp
        self.hp = hp
        self.min_hp = min_hp
        self.speed = speed
        self.movement_y = movement_y
        self.movement_x = movement_x
        self.jump_height = jump_height
        self.attack = attack

        self.can_attack = can_attack
        self.can_spell = can_spell
        self.can_shoot = can_shoot
        self.can_defend = can_defend
        self.can_jump = can_jump
        self.can_walk = can_walk

        self.live = live
        self.check_dead = check_dead
        self.dead_animation_maintenance = [0, False, 0, dead_animation_time, False]

        self.check_hurt = check_hurt
        self.check_hurt_end = check_hurt_end
        self.hurt_animation_maintenance = [0, False, 0, hurt_animation_time, False]
        self.hurt_end_timer = hurt_end_timer
        self.hurt_end_time = hurt_end_time

        self.check_attack = check_attack
        self.check_attack_end = check_attack_end
        self.pure_attack = pure_attack
        self.attack_animation_maintenance = [0, False, 0, attack_animation_time, False]
        self.attack_end_timer = attack_end_timer
        self.attack_end_time = attack_end_time
        self.attacking_sprites_list = attacking_sprites_tuple
        self.enemies = []
        self.check_defend = check_defend
        self.defend = defend

        self.check_jump_start = check_jump_start
        self.jump_start_animation_maintenance = [0, False, 0, jump_start_animation_time, False]
        self.check_jump_end = check_jump_end
        self.jump_end_animation_maintenance = [0, False, 0, jump_end_animation_time, False]

        self.walk_animation_maintenance = [0, False, 0, walk_animation_time, True]

        self.check_bottom_collision = check_bottom_collision
        self.check_top_collision = check_top_collision
        self.check_right_collision = check_right_collision
        self.check_left_collision = check_left_collision

        self.right_direction = right_direction

        self.dead_animation = self.knight_enemy_dead_animation
        self.hurt_animation = self.knight_enemy_hurt_animation
        self.attack_animation = self.knight_enemy_attack_animation
        self.defend_image = self.knight_enemy_defend_image
        self.jump_start_animation = self.knight_enemy_jump_start_animation
        self.jump_fly_animation = self.knight_enemy_jump_fly_animation
        self.jump_end_animation = self.knight_enemy_jump_end_animation
        self.walk_animation = self.knight_enemy_walk_animation
        self.idle_image = self.knight_enemy_idle_image

        self.death_sound = self.knight_enemy_death_sound
        self.hurt_sound = self.knight_enemy_hurt_sound
        self.attack_sound = self.knight_enemy_attack_sound
        self.defend_sound = self.knight_enemy_defend_sound
        self.jump_sound = self.knight_enemy_jump_sound
        self.walk_sound = self.knight_enemy_walk_sound

        self.defend_sound_channel = pygame.mixer.Channel(defend_sound_channel)
        self.walk_sound_channel = pygame.mixer.Channel(walk_sound_channel)


class MagePlayer(Entity):
    def __init__(self, location: list, drawing=False, max_hp=100, hp=100, min_hp=0, speed=2, movement_y=0,
                 movement_x=0, jump_height=9, attack=20, spell_attack=30, projectile_attack=40, can_attack=True,
                 can_spell=True, can_shoot=True, can_defend=False, can_jump=True, can_walk=True, live=True,
                 check_dead=False, dead_animation_time=250, check_hurt=False, check_hurt_end=False,
                 hurt_animation_time=250, hurt_end_timer=0, hurt_end_time=400, check_attack=False,
                 check_attack_end=False, pure_attack=False, attack_animation_time=140, attack_end_timer=0,
                 attack_end_time=150, attacking_sprites_tuple=(2,), check_spell=False,
                 spell_animation_time=90, spell_attacking_sprites_tuple=(4, 5, 6, 7, 8, 9, 10, 11),
                 spell_pure_attack=False, check_shoot=False, check_shooting=False,
                 shoot_animation_time=135, projectile_pure_attack=False,
                 projectile_speed=5, projectile_fly_animation_time=175, projectile_hit_animation_time=100, 
                 check_jump_start=False, jump_start_animation_time=50,
                 check_jump_end=False, jump_end_animation_time=75, walk_animation_time=175,
                 check_bottom_collision=False, check_top_collision=False, check_right_collision=False,
                 check_left_collision=False, right_direction=True, shoot_sprite=-1):
        super().__init__()
        self.image = self.mage_player_idle_image
        self.rect = self.mage_player_idle_image.get_rect(center=location)
        self.drawing = drawing
        self.max_hp = max_hp
        self.hp = hp
        self.min_hp = min_hp
        self.speed = speed
        self.movement_y = movement_y
        self.movement_x = movement_x
        self.jump_height = jump_height
        self.attack = attack
        self.spell_attack = spell_attack
        self.projectile_attack = projectile_attack

        self.can_attack = can_attack
        self.can_spell = can_spell
        self.can_shoot = can_shoot
        self.can_defend = can_defend
        self.can_jump = can_jump
        self.can_walk = can_walk

        self.live = live
        self.check_dead = check_dead
        self.dead_animation_maintenance = [0, False, 0, dead_animation_time, False]

        self.check_hurt = check_hurt
        self.check_hurt_end = check_hurt_end
        self.hurt_animation_maintenance = [0, False, 0, hurt_animation_time, False]
        self.hurt_end_timer = hurt_end_timer
        self.hurt_end_time = hurt_end_time

        self.check_attack = check_attack
        self.check_attack_end = check_attack_end
        self.pure_attack = pure_attack
        self.attack_animation_maintenance = [0, False, 0, attack_animation_time, False]
        self.attack_end_timer = attack_end_timer
        self.attack_end_time = attack_end_time
        self.attacking_sprites_list = attacking_sprites_tuple
        self.enemies = []

        self.check_spell = check_spell
        self.spell_animation_maintenance = [0, False, 0, spell_animation_time, False]
        self.spell_attacking_sprites_tuple = spell_attacking_sprites_tuple
        self.spell_pure_attack = spell_pure_attack

        self.check_shoot = check_shoot
        self.check_shooting = check_shooting
        self.shoot_animation_maintenance = [0, False, 0, shoot_animation_time, False]
        self.projectile_pure_attack = projectile_pure_attack
        self.projectile_speed = projectile_speed
        self.projectile_fly_animation_time = projectile_fly_animation_time
        self.projectile_hit_animation_time = projectile_hit_animation_time
        self.shoot_sprite = shoot_sprite

        self.check_jump_start = check_jump_start
        self.jump_start_animation_maintenance = [0, False, 0, jump_start_animation_time, False]
        self.check_jump_end = check_jump_end
        self.jump_end_animation_maintenance = [0, False, 0, jump_end_animation_time, False]

        self.walk_animation_maintenance = [0, False, 0, walk_animation_time, True]

        self.check_bottom_collision = check_bottom_collision
        self.check_top_collision = check_top_collision
        self.check_right_collision = check_right_collision
        self.check_left_collision = check_left_collision

        self.right_direction = right_direction

        self.dead_animation = self.mage_player_dead_animation
        self.hurt_animation = self.mage_player_hurt_animation
        self.attack_animation = self.mage_player_attack_animation
        self.spell_animation = self.mage_player_spell_animation
        self.shoot_animation = self.mage_player_shoot_animation
        self.projectile_image = self.mage_player_projectile_image
        self.projectile_fly_animation = self.mage_player_projectile_fly_animation
        self.projectile_hit_animation = self.mage_player_projectile_hit_animation
        self.jump_start_animation = self.mage_player_jump_start_animation
        self.jump_fly_animation = self.mage_player_jump_fly_animation
        self.jump_end_animation = self.mage_player_jump_end_animation
        self.walk_animation = self.mage_player_walk_animation
        self.idle_image = self.mage_player_idle_image

        self.death_sound = self.mage_player_death_sound
        self.hurt_sound = self.mage_player_hurt_sound
        self.attack_sound = self.mage_player_attack_sound
        self.spell_sound = self.mage_player_spell_sound
        self.shoot_sound = self.mage_player_shoot_sound
        self.projectile_fly_sound = self.mage_player_projectile_fly_sound
        self.projectile_hit_sound = self.mage_player_projectile_hit_sound
        self.jump_sound = self.mage_player_jump_sound
        self.walk_sound = self.mage_player_walk_sound

        self.spell_sound_channel = self.player_spell_sound_channel
        self.projectile_fly_sound_channel = self.player_projectile_fly_sound_channel
        self.walk_sound_channel = self.player_walk_sound_channel


class MageEnemy(Entity):
    def __init__(self, location: list, projectile_fly_sound_channel, walk_sound_channel, drawing=False, max_hp=200,
                 hp=200, min_hp=0, speed=2, movement_y=0, movement_x=0, jump_height=9, attack=20, projectile_attack=40,
                 can_attack=True, can_spell=False, can_shoot=True, can_defend=False, can_jump=True, can_walk=True,
                 live=True, check_dead=False, dead_animation_time=250, check_hurt=False, check_hurt_end=False,
                 hurt_animation_time=250, hurt_end_timer=0, hurt_end_time=250, check_attack=False,
                 check_attack_end=False, pure_attack=True, attack_animation_time=100, attack_end_timer=0,
                 attack_end_time=125, attacking_sprites_tuple=(3,),
                 check_shoot=False, check_shooting=False,
                 shoot_animation_time=95, projectile_pure_attack=True, projectile_speed=5,
                 projectile_fly_animation_time=175, projectile_hit_animation_time=100,
                 check_jump_start=False, jump_start_animation_time=50, check_jump_end=False,
                 jump_end_animation_time=75, walk_animation_time=175, check_bottom_collision=False,
                 check_top_collision=False, check_right_collision=False, check_left_collision=False,
                 right_direction=False, shoot_sprite=13):
        super().__init__()
        self.image = self.mage_enemy_idle_image
        self.rect = self.mage_enemy_idle_image.get_rect(center=location)
        self.drawing = drawing
        self.max_hp = max_hp
        self.hp = hp
        self.min_hp = min_hp
        self.speed = speed
        self.movement_y = movement_y
        self.movement_x = movement_x
        self.jump_height = jump_height
        self.attack = attack
        self.projectile_attack = projectile_attack

        self.can_attack = can_attack
        self.can_spell = can_spell
        self.can_shoot = can_shoot
        self.can_defend = can_defend
        self.can_jump = can_jump
        self.can_walk = can_walk

        self.live = live
        self.check_dead = check_dead
        self.dead_animation_maintenance = [0, False, 0, dead_animation_time, False]

        self.check_hurt = check_hurt
        self.check_hurt_end = check_hurt_end
        self.hurt_animation_maintenance = [0, False, 0, hurt_animation_time, False]
        self.hurt_end_timer = hurt_end_timer
        self.hurt_end_time = hurt_end_time

        self.check_attack = check_attack
        self.check_attack_end = check_attack_end
        self.pure_attack = pure_attack
        self.attack_animation_maintenance = [0, False, 0, attack_animation_time, False]
        self.attack_end_timer = attack_end_timer
        self.attack_end_time = attack_end_time
        self.attacking_sprites_list = attacking_sprites_tuple
        self.enemies = []

        self.check_shoot = check_shoot
        self.check_shooting = check_shooting
        self.shoot_animation_maintenance = [0, False, 0, shoot_animation_time, False]
        self.projectile_pure_attack = projectile_pure_attack
        self.projectile_speed = projectile_speed
        self.projectile_fly_animation_time = projectile_fly_animation_time
        self.projectile_hit_animation_time = projectile_hit_animation_time
        self.shoot_sprite = shoot_sprite
        
        self.check_jump_start = check_jump_start
        self.jump_start_animation_maintenance = [0, False, 0, jump_start_animation_time, False]
        self.check_jump_end = check_jump_end
        self.jump_end_animation_maintenance = [0, False, 0, jump_end_animation_time, False]

        self.walk_animation_maintenance = [0, False, 0, walk_animation_time, True]

        self.check_bottom_collision = check_bottom_collision
        self.check_top_collision = check_top_collision
        self.check_right_collision = check_right_collision
        self.check_left_collision = check_left_collision

        self.right_direction = right_direction

        self.dead_animation = self.mage_enemy_dead_animation
        self.hurt_animation = self.mage_enemy_hurt_animation
        self.attack_animation = self.mage_enemy_attack_animation
        self.shoot_animation = self.mage_enemy_shoot_animation
        self.projectile_image = self.mage_enemy_projectile_image
        self.projectile_fly_animation = self.mage_enemy_projectile_fly_animation
        self.projectile_hit_animation = self.mage_enemy_projectile_hit_animation
        self.jump_start_animation = self.mage_enemy_jump_start_animation
        self.jump_fly_animation = self.mage_enemy_jump_fly_animation
        self.jump_end_animation = self.mage_enemy_jump_end_animation
        self.walk_animation = self.mage_enemy_walk_animation
        self.idle_image = self.mage_enemy_idle_image

        self.death_sound = self.mage_enemy_death_sound
        self.hurt_sound = self.mage_enemy_hurt_sound
        self.attack_sound = self.mage_enemy_attack_sound
        self.shoot_sound = self.mage_enemy_shoot_sound
        self.projectile_fly_sound = self.mage_enemy_projectile_fly_sound
        self.projectile_hit_sound = self.mage_enemy_projectile_hit_sound
        self.jump_sound = self.mage_enemy_jump_sound
        self.walk_sound = self.mage_enemy_walk_sound

        self.projectile_fly_sound_channel = pygame.mixer.Channel(projectile_fly_sound_channel)
        self.walk_sound_channel = pygame.mixer.Channel(walk_sound_channel)


class SkeletonArcherEnemy(Entity):
    def __init__(self, location: list, projectile_fly_sound_channel, walk_sound_channel, drawing=False, max_hp=80,
                 hp=80, min_hp=0, speed=2, movement_y=0, movement_x=0, jump_height=0, attack=10, projectile_attack=20,
                 can_attack=True, can_spell=False, can_shoot=True, can_defend=False, can_jump=False, can_walk=True,
                 live=True, check_dead=False, dead_animation_time=250, check_hurt=False, check_hurt_end=False,
                 hurt_animation_time=400, hurt_end_timer=0, hurt_end_time=250, check_attack=False,
                 check_attack_end=False, pure_attack=False, attack_animation_time=125, attack_end_timer=0,
                 attack_end_time=150, attacking_sprites_tuple=(2,), check_shoot=False, check_shooting=False,
                 shoot_animation_time=110, projectile_pure_attack=False, projectile_speed=5,
                 projectile_fly_animation_time=175, projectile_hit_animation_time=100, walk_animation_time=175,
                 check_bottom_collision=False, check_top_collision=False, check_right_collision=False,
                 check_left_collision=False, right_direction=False, shoot_sprite=12):
        super().__init__()
        self.image = self.knight_player_idle_image
        self.rect = self.knight_player_idle_image.get_rect(center=location)
        self.drawing = drawing
        self.max_hp = max_hp
        self.hp = hp
        self.min_hp = min_hp
        self.speed = speed
        self.movement_y = movement_y
        self.movement_x = movement_x
        self.jump_height = jump_height
        self.attack = attack
        self.projectile_attack = projectile_attack

        self.can_attack = can_attack
        self.can_spell = can_spell
        self.can_shoot = can_shoot
        self.can_defend = can_defend
        self.can_jump = can_jump
        self.can_walk = can_walk

        self.live = live
        self.check_dead = check_dead
        self.dead_animation_maintenance = [0, False, 0, dead_animation_time, False]

        self.check_hurt = check_hurt
        self.check_hurt_end = check_hurt_end
        self.hurt_animation_maintenance = [0, False, 0, hurt_animation_time, False]
        self.hurt_end_timer = hurt_end_timer
        self.hurt_end_time = hurt_end_time

        self.check_attack = check_attack
        self.check_attack_end = check_attack_end
        self.pure_attack = pure_attack
        self.attack_animation_maintenance = [0, False, 0, attack_animation_time, False]
        self.attack_end_timer = attack_end_timer
        self.attack_end_time = attack_end_time
        self.attacking_sprites_list = attacking_sprites_tuple
        self.enemies = []

        self.check_shoot = check_shoot
        self.check_shooting = check_shooting
        self.shoot_animation_maintenance = [0, False, 0, shoot_animation_time, False]
        self.projectile_pure_attack = projectile_pure_attack
        self.projectile_speed = projectile_speed
        self.projectile_fly_animation_time = projectile_fly_animation_time
        self.projectile_hit_animation_time = projectile_hit_animation_time
        self.shoot_sprite = shoot_sprite

        self.walk_animation_maintenance = [0, False, 0, walk_animation_time, True]

        self.check_bottom_collision = check_bottom_collision
        self.check_top_collision = check_top_collision
        self.check_right_collision = check_right_collision
        self.check_left_collision = check_left_collision

        self.right_direction = right_direction

        self.dead_animation = self.skeleton_archer_enemy_dead_animation
        self.hurt_animation = self.skeleton_archer_enemy_hurt_animation
        self.attack_animation = self.skeleton_archer_enemy_attack_animation
        self.shoot_animation = self.skeleton_archer_enemy_shoot_animation
        self.projectile_image = self.skeleton_archer_enemy_projectile_image
        self.projectile_fly_animation = self.skeleton_archer_enemy_projectile_fly_animation
        self.projectile_hit_animation = self.skeleton_archer_enemy_projectile_hit_animation
        self.walk_animation = self.skeleton_archer_enemy_walk_animation
        self.idle_image = self.skeleton_archer_enemy_idle_image

        self.death_sound = self.skeleton_archer_enemy_death_sound
        self.hurt_sound = self.skeleton_archer_enemy_hurt_sound
        self.attack_sound = self.skeleton_archer_enemy_attack_sound
        self.shoot_sound = self.skeleton_archer_enemy_shoot_sound
        self.projectile_fly_sound = self.skeleton_archer_enemy_projectile_fly_sound
        self.projectile_hit_sound = self.skeleton_archer_enemy_projectile_hit_sound
        self.walk_sound = self.skeleton_archer_enemy_walk_sound

        self.projectile_fly_sound_channel = pygame.mixer.Channel(projectile_fly_sound_channel)
        self.walk_sound_channel = pygame.mixer.Channel(walk_sound_channel)


class SkeletonSpearmanEnemy(Entity):
    def __init__(self, location: list, defend_sound_channel, walk_sound_channel, drawing=False, max_hp=100, hp=80,
                 min_hp=0, speed=2, movement_y=0, movement_x=0, jump_height=0, attack=40, can_attack=True,
                 can_spell=False, can_shoot=False, can_defend=True, can_jump=False, can_walk=True, live=True,
                 check_dead=False, dead_animation_time=250, check_hurt=False, check_hurt_end=False,
                 hurt_animation_time=200, hurt_end_timer=0, hurt_end_time=100, check_attack=False,
                 check_attack_end=False, pure_attack=False, attack_animation_time=110, attack_end_timer=0,
                 attack_end_time=250, attacking_sprites_tuple=(2,), check_defend=False,
                 defend=False, walk_animation_time=175, check_bottom_collision=False,
                 check_top_collision=False, check_right_collision=False, check_left_collision=False,
                 right_direction=False):
        super().__init__()
        self.image = self.knight_player_idle_image
        self.rect = self.knight_player_idle_image.get_rect(center=location)
        self.drawing = drawing
        self.max_hp = max_hp
        self.hp = hp
        self.min_hp = min_hp
        self.speed = speed
        self.movement_y = movement_y
        self.movement_x = movement_x
        self.jump_height = jump_height
        self.attack = attack

        self.can_attack = can_attack
        self.can_spell = can_spell
        self.can_shoot = can_shoot
        self.can_defend = can_defend
        self.can_jump = can_jump
        self.can_walk = can_walk

        self.live = live
        self.check_dead = check_dead
        self.dead_animation_maintenance = [0, False, 0, dead_animation_time, False]

        self.check_hurt = check_hurt
        self.check_hurt_end = check_hurt_end
        self.hurt_animation_maintenance = [0, False, 0, hurt_animation_time, False]
        self.hurt_end_timer = hurt_end_timer
        self.hurt_end_time = hurt_end_time

        self.check_attack = check_attack
        self.check_attack_end = check_attack_end
        self.pure_attack = pure_attack
        self.attack_animation_maintenance = [0, False, 0, attack_animation_time, False]
        self.attack_end_timer = attack_end_timer
        self.attack_end_time = attack_end_time
        self.attacking_sprites_list = attacking_sprites_tuple
        self.enemies = []

        self.check_defend = check_defend
        self.defend = defend

        self.walk_animation_maintenance = [0, False, 0, walk_animation_time, True]

        self.check_bottom_collision = check_bottom_collision
        self.check_top_collision = check_top_collision
        self.check_right_collision = check_right_collision
        self.check_left_collision = check_left_collision

        self.right_direction = right_direction

        self.dead_animation = self.skeleton_spearman_enemy_dead_animation
        self.hurt_animation = self.skeleton_spearman_enemy_hurt_animation
        self.attack_animation = self.skeleton_spearman_enemy_attack_animation
        self.defend_image = self.skeleton_spearman_enemy_defend_image
        self.walk_animation = self.skeleton_spearman_enemy_walk_animation
        self.idle_image = self.skeleton_spearman_enemy_idle_image

        self.death_sound = self.skeleton_spearman_enemy_death_sound
        self.hurt_sound = self.skeleton_spearman_enemy_hurt_sound
        self.attack_sound = self.skeleton_spearman_enemy_attack_sound
        self.defend_sound = self.skeleton_spearman_enemy_defend_sound
        self.walk_sound = self.skeleton_spearman_enemy_walk_sound

        self.defend_sound_channel = pygame.mixer.Channel(defend_sound_channel)
        self.walk_sound_channel = pygame.mixer.Channel(walk_sound_channel)


class SkeletonWarriorEnemy(Entity):
    def __init__(self, location: list, defend_sound_channel, walk_sound_channel, drawing=False, max_hp=120, hp=120,
                 min_hp=0, speed=2, movement_y=0, movement_x=0, jump_height=0, attack=20, can_attack=True,
                 can_spell=False, can_shoot=False, can_defend=True, can_jump=False, can_walk=True, live=True,
                 check_dead=False, dead_animation_time=250, check_hurt=False, check_hurt_end=False,
                 hurt_animation_time=225, hurt_end_timer=0, hurt_end_time=100, check_attack=False,
                 check_attack_end=False, pure_attack=False, attack_animation_time=125, attack_end_timer=0,
                 attack_end_time=150, attacking_sprites_tuple=(3,), check_defend=False,
                 defend=False, walk_animation_time=175, check_bottom_collision=False,
                 check_top_collision=False, check_right_collision=False, check_left_collision=False,
                 right_direction=False):
        super().__init__()
        self.image = self.knight_player_idle_image
        self.rect = self.knight_player_idle_image.get_rect(center=location)
        self.drawing = drawing
        self.max_hp = max_hp
        self.hp = hp
        self.min_hp = min_hp
        self.speed = speed
        self.movement_y = movement_y
        self.movement_x = movement_x
        self.jump_height = jump_height
        self.attack = attack

        self.can_attack = can_attack
        self.can_spell = can_spell
        self.can_shoot = can_shoot
        self.can_defend = can_defend
        self.can_jump = can_jump
        self.can_walk = can_walk

        self.live = live
        self.check_dead = check_dead
        self.dead_animation_maintenance = [0, False, 0, dead_animation_time, False]

        self.check_hurt = check_hurt
        self.check_hurt_end = check_hurt_end
        self.hurt_animation_maintenance = [0, False, 0, hurt_animation_time, False]
        self.hurt_end_timer = hurt_end_timer
        self.hurt_end_time = hurt_end_time

        self.check_attack = check_attack
        self.check_attack_end = check_attack_end
        self.pure_attack = pure_attack
        self.attack_animation_maintenance = [0, False, 0, attack_animation_time, False]
        self.attack_end_timer = attack_end_timer
        self.attack_end_time = attack_end_time
        self.attacking_sprites_list = attacking_sprites_tuple
        self.enemies = []

        self.check_defend = check_defend
        self.defend = defend

        self.walk_animation_maintenance = [0, False, 0, walk_animation_time, True]

        self.check_bottom_collision = check_bottom_collision
        self.check_top_collision = check_top_collision
        self.check_right_collision = check_right_collision
        self.check_left_collision = check_left_collision

        self.right_direction = right_direction

        self.dead_animation = self.skeleton_warrior_enemy_dead_animation
        self.hurt_animation = self.skeleton_warrior_enemy_hurt_animation
        self.attack_animation = self.skeleton_warrior_enemy_attack_animation
        self.defend_image = self.skeleton_warrior_enemy_defend_image
        self.walk_animation = self.skeleton_warrior_enemy_walk_animation
        self.idle_image = self.skeleton_warrior_enemy_idle_image

        self.death_sound = self.skeleton_warrior_enemy_death_sound
        self.hurt_sound = self.skeleton_warrior_enemy_hurt_sound
        self.attack_sound = self.skeleton_warrior_enemy_attack_sound
        self.defend_sound = self.skeleton_warrior_enemy_defend_sound
        self.walk_sound = self.skeleton_warrior_enemy_walk_sound

        self.defend_sound_channel = pygame.mixer.Channel(defend_sound_channel)
        self.walk_sound_channel = pygame.mixer.Channel(walk_sound_channel)


levels.append(Level([SkeletonWarriorEnemy([1220, 380], 5, 6)], False, [150, 500]))
levels.append(Level([SkeletonSpearmanEnemy([1220, 575], 7, 8)], False, [150, 380]))
levels.append(Level([], True, [150, 530]))
levels.append(Level([SkeletonArcherEnemy([860, 285], 9, 10)], True, [150, 380]))
levels.append(Level([SkeletonArcherEnemy([1180, 445], 11, 12)], False, [150, 500]))
levels.append(
    Level([SkeletonArcherEnemy([1240, 500], 13, 14), SkeletonSpearmanEnemy([1200, 500], 15, 16)], False,
          [150, 445]))
levels.append(Level([SkeletonWarriorEnemy([680, 380], 17, 18), MageEnemy([720, 380], 19, 20),
                     SkeletonWarriorEnemy([770, 380], 21, 22)], False, [150, 500]))

player = MagePlayer(levels[current_level].player_spawn_point)

exit_open = False
no_mercy = True
victory = False
draw_enemy = False
intelligence = True
choosing = True
projectiles = []
platforms = []
tiles = []
movement_state = 0


# РАБОТА
def load_level():
    platforms.clear()
    if no_mercy and len(levels[current_level].enemies) != 0:
        platforms.append(pygame.Rect(1440, 0, 3, 800))
    platforms.append(pygame.Rect(-3, 0, 3, 800))
    tiles.clear()
    for layer in levels[current_level].tmx.visible_layers:
        if isinstance(layer, pytmx.TiledTileLayer):
            for x, y, gid in layer:
                tile = levels[current_level].tmx.get_tile_image_by_gid(gid)
                if tile:
                    tile = levels[current_level].tmx.get_tile_image_by_gid(gid).convert_alpha()
                    bounds = tight_rect(tile)
                    screen.blit(tile, (x * levels[current_level].tmx.tilewidth, y * levels[current_level].tmx.tileheight))
                    tiles.append([tile, x * levels[current_level].tmx.tilewidth, y * levels[current_level].tmx.tileheight])
                    if layer == levels[current_level].tmx.get_layer_by_name("Слой тайлов 3"):
                        platforms.append(pygame.Rect(x * levels[current_level].tmx.tilewidth, y * levels[current_level].tmx.tileheight, bounds.width, bounds.height))


load_level()

while True:
    if player.check_hurt_end:
        if timer(player.hurt_end_timer, player.hurt_end_time):
            player.check_hurt_end = False

    if player.check_attack_end:
        if timer(player.attack_end_timer, player.attack_end_time):
            player.check_attack_end = False

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1 and not player.check_hurt and player.live:
                player.start_attack(levels[current_level].enemies)
            if event.button == 2 and not player.check_hurt and player.live:
                player.spell(levels[current_level].enemies)
            if event.button == 3:
                if player.can_defend:
                    player.defend = True
                else:
                    player.shoot(levels[current_level].enemies)
        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 3:
                player.defend = False
                player.check_defend = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if player.live and not victory and player.drawing:
                    player.jump()
                elif not choosing:
                    choosing = True
            if event.key == pygame.K_1 and choosing:
                current_level = 0
                projectiles.clear()
                levels.clear()
                levels.append(Level([SkeletonWarriorEnemy([1220, 380], 5, 6)], False, [150, 500]))
                levels.append(Level([SkeletonSpearmanEnemy([1220, 575], 7, 8)], False, [150, 380]))
                levels.append(Level([], True, [150, 530]))
                levels.append(Level([SkeletonArcherEnemy([860, 285], 9, 10)], True, [150, 380]))
                levels.append(Level([SkeletonArcherEnemy([1180, 445], 11, 12)], False, [150, 500]))
                levels.append(
                    Level([SkeletonArcherEnemy([1240, 500], 13, 14), SkeletonSpearmanEnemy([1200, 500], 15, 16)], False,
                          [150, 445]))
                levels.append(Level([SkeletonWarriorEnemy([680, 380], 17, 18), MageEnemy([720, 380], 19, 20),
                                     SkeletonWarriorEnemy([770, 380], 21, 22)], False, [150, 500]))
                load_level()
                player = KnightPlayer(levels[current_level].player_spawn_point)
                player.drawing = True
                exit_open = False
                victory = False
                pygame.mixer.music.play(loops=-1, start=0.0)
                victory_sound_channel.stop()
                choosing = False

            if event.key == pygame.K_2 and choosing:
                current_level = 0
                projectiles.clear()
                levels.clear()
                levels.append(Level([SkeletonWarriorEnemy([1220, 380], 5, 6)], False, [150, 500]))
                levels.append(Level([SkeletonSpearmanEnemy([1220, 575], 7, 8)], False, [150, 380]))
                levels.append(Level([], True, [150, 530]))
                levels.append(Level([SkeletonArcherEnemy([860, 285], 9, 10)], True, [150, 380]))
                levels.append(Level([SkeletonArcherEnemy([1180, 445], 11, 12)], False, [150, 500]))
                levels.append(
                    Level([SkeletonArcherEnemy([1240, 500], 13, 14), SkeletonSpearmanEnemy([1200, 500], 15, 16)], False,
                          [150, 445]))
                levels.append(Level([SkeletonWarriorEnemy([680, 380], 17, 18), MageEnemy([720, 380], 19, 20),
                                     SkeletonWarriorEnemy([770, 380], 21, 22)], False, [150, 500]))
                load_level()
                player = MagePlayer(levels[current_level].player_spawn_point)
                player.drawing = True
                exit_open = False
                victory = False
                pygame.mixer.music.play(loops=-1, start=0.0)
                victory_sound_channel.stop()
                choosing = False

            if event.key == pygame.KMOD_SHIFT and player.can_defend:
                player.shoot(levels[current_level].enemies)
            if event.key == pygame.K_h:
                player.hurt(100, 0, True)
            if event.key == pygame.K_i:
                if intelligence:
                    intelligence = False
                elif not intelligence:
                    intelligence = True

    keys = pygame.key.get_pressed()

    if keys[pygame.K_d]:
        player_right_moving_direction = True
        player_moving = True
        future_player_walk_rect = player.rect.copy()
        future_player_walk_rect.centerx += 3
        future_player_walk_rect.centery -= 32
        if (not check_collision(future_player_walk_rect, platforms)[2]
                and check_collision(player.rect, platforms)[0] and player.check_right_collision):
            player.rect.center = future_player_walk_rect.center

    elif keys[pygame.K_a]:
        player_right_moving_direction = False
        player_moving = True
        future_player_walk_rect = player.rect.copy()
        future_player_walk_rect.centerx -= 3
        future_player_walk_rect.centery -= 32
        if (not player_right_moving_direction and not check_collision(future_player_walk_rect, platforms)[1]
                and check_collision(player.rect, platforms)[0] and player.check_left_collision):
            player.rect.center = future_player_walk_rect.center

    else:
        player_right_moving_direction = player.right_direction
        player_moving = False
    player.walk(player_right_moving_direction, player_moving)

    for tile in tiles:
        screen.blit(tile[0], (tile[1], tile[2]))

    if movement_state < 4:
        movement_state += 1
    else:
        movement_state = 0

    # логика врага
    for enemy in levels[current_level].enemies:
        if round(enemy.rect.centerx) - round(player.rect.centerx) < 450:
            enemy.drawing = True

        if enemy.check_hurt_end:
            if timer(enemy.hurt_end_timer, enemy.hurt_end_time):
                enemy.check_hurt_end = False
        if enemy.check_attack_end:
            if timer(enemy.attack_end_timer, enemy.attack_end_time):
                enemy.check_attack_end = False

        enemy_moving = False
        if enemy.live:
            if intelligence and player.live and enemy.drawing:
                if round(enemy.rect.centerx) > round(
                        player.rect.centerx) and not enemy.check_attack and enemy.right_direction:
                    enemy.defend = False
                    enemy.right_direction = False
                elif round(enemy.rect.centerx) < round(
                        player.rect.centerx) and not enemy.check_attack and not enemy.right_direction:
                    enemy.defend = False
                    enemy.right_direction = True
                if player.rect.colliderect(enemy.rect):
                    if ((player.check_hurt_end or player.check_attack or player.check_hurt or player.check_spell)
                            and enemy.can_defend):
                        enemy.defend = True
                    else:
                        enemy.defend = False
                        enemy.check_defend = False
                        if enemy.can_attack:
                            enemy.start_attack([player])
                        elif enemy.can_spell:
                            enemy.spell()
                        else:
                            enemy.shoot()
                else:
                    enemy.defend = False
                    if (player.rect.midtop[1] < enemy.rect.centery - 20 < player.rect.midbottom[1]
                            and not enemy.check_attack and not -200 < player.rect.centerx - enemy.rect.centerx < 125):
                        if (enemy.right_direction and pygame.Rect(enemy.rect.midright[0], enemy.rect.centery + 20,
                                                                 player.rect.midleft[0] - enemy.rect.midright[0],
                                                                 1).collidelist(platforms) == -1) or (not
                            enemy.right_direction and pygame.Rect(player.rect.midright[0], enemy.rect.centery + 20,
                                                                 enemy.rect.midleft[0] - player.rect.midright[0],
                                                                 1).collidelist(platforms) == -1):
                            enemy.shoot([player])

                    if ((enemy.right_direction and not enemy.check_right_collision) or (
                            not enemy.right_direction and not enemy.check_left_collision)) and (
                            (not player.rect.colliderect(enemy.rect) and
                             (enemy.rect.midright[0] < player.rect.centerx - (player.rect.width / 4) or
                              enemy.rect.midleft[0] > player.rect.centerx + (player.rect.width / 4))) or
                            enemy.rect.centery < player.rect.centery):
                        enemy_moving = True
                    else:
                        if (enemy.right_direction and enemy.check_right_collision) or (not enemy.right_direction
                                                                                       and enemy.check_left_collision):
                            future_enemy_walk_rect = enemy.rect.copy()
                            if enemy.right_direction:
                                future_enemy_walk_rect.centerx += 3
                            else:
                                future_enemy_walk_rect.centerx -= 3
                            future_enemy_walk_rect.centery -= 32
                            if (((enemy.right_direction and not check_collision(future_enemy_walk_rect, platforms)[2]) or (
                                    not enemy.right_direction and not check_collision(future_enemy_walk_rect, platforms)[1]))
                                    and check_collision(enemy.rect, platforms)[0]):
                                enemy.rect.center = future_enemy_walk_rect.center
                            else:
                                enemy.jump()
                        else:
                            enemy.jump()

                    if enemy.right_direction:
                        future_enemy_jump_rect = enemy.rect.copy()
                        future_enemy_jump_rect.centerx += enemy.speed * 15
                        if (not check_collision(future_enemy_jump_rect, platforms)[0]
                            and check_collision(enemy.rect, platforms)[0]) or enemy.check_right_collision:
                            if enemy.can_jump and levels[current_level].enemy_jump_state:
                                enemy.jump()
                            else:
                                future_enemy_jump_rect.centery += 32
                                if not check_collision(future_enemy_jump_rect, platforms)[0]:
                                    enemy_moving = False
                                    print(1)

                    else:
                        future_enemy_jump_rect = enemy.rect.copy()
                        future_enemy_jump_rect.centerx -= enemy.speed * 15
                        if (not check_collision(future_enemy_jump_rect, platforms)[0]
                            and check_collision(enemy.rect, platforms)[0]) or enemy.check_left_collision:
                            if enemy.can_jump:
                                if enemy.can_jump and levels[current_level].enemy_jump_state:
                                    enemy.jump()
                            else:
                                future_enemy_jump_rect.centery += 32
                                if not check_collision(future_enemy_jump_rect, platforms)[0]:
                                    enemy_moving = False
                                    print(1)
        else:
            enemy.walk_sound_channel.stop()

        enemy.walk(enemy.right_direction, enemy_moving)

        if enemy.defend:
            enemy.defending()
        else:
            enemy.check_defend = False

        if enemy.check_attack:
            enemy.attacking()

        if enemy.drawing:
            if movement_state == 0 and round(enemy.movement_x) != 0:
                enemy.movement_x = 0.1
            enemy.move()
            enemy.draw()

    for projectile in projectiles:
        projectile.fly()

    if player.defend:
        player.defending()
    else:
        player.check_defend = False

    if player.check_attack:
        player.attacking()

    if player.check_spell:
        player.spell_attacking()

    if not victory and player.drawing:
        player.move()
        player.draw()

    if not player.live:
        pygame.mixer.music.stop()

    if no_mercy and all(not enemy.live for enemy in levels[current_level].enemies) and not exit_open:
        platforms.pop(0)
        exit_open = True

    hp_surface = game_font.render(str(player.hp), True, (255, 255, 255))
    hp_rect = hp_surface.get_rect(center=(1340, 60))
    screen.blit(hp_surface, hp_rect)

    if choosing:
        choose_surface = game_font.render('выбор персонажа', True, (255, 255, 255))
        choose_rect = choose_surface.get_rect(center=(700, 160))
        screen.blit(choose_surface, choose_rect)

        character_1_surface = pygame.transform.scale2x(Entity.knight_player_idle_image)
        character_1_rect = character_1_surface.get_rect(center=(450, 300))
        screen.blit(character_1_surface, character_1_rect)

        character_2_surface = pygame.transform.scale2x(Entity.mage_player_idle_image)
        character_2_rect = character_2_surface.get_rect(center=(950, 300))
        screen.blit(character_2_surface, character_2_rect)

        character_1_num_surface = game_font.render('1', True, (255, 255, 255))
        character_1_num_rect = character_1_num_surface.get_rect(center=(450, 400))
        screen.blit(character_1_num_surface, character_1_num_rect)

        character_2_num_surface = game_font.render('2', True, (255, 255, 255))
        character_2_num_rect = character_2_num_surface.get_rect(center=(950, 400))
        screen.blit(character_2_num_surface, character_2_num_rect)

    if not player.live and not choosing:
        loose_surface = game_font.render('смерть', True, (255, 255, 255))
        loose_rect = loose_surface.get_rect(center=(700, 400))
        screen.blit(loose_surface, loose_rect)

    if not player.live and not choosing:
        loose_surface = game_font.render('пробел - рестарт', True, (255, 255, 255))
        loose_rect = loose_surface.get_rect(center=(700, 160))
        screen.blit(loose_surface, loose_rect)

    if victory and not choosing:
        loose_surface = game_font.render('победа', True, (255, 255, 255))
        loose_rect = loose_surface.get_rect(center=(700, 380))
        screen.blit(loose_surface, loose_rect)

    if (player.live and any(enemy.live for enemy in levels[current_level].enemies) and
            len(levels[current_level].enemies) != 0 and round(player.rect.centerx) > 1000 and no_mercy):
        loose_surface = game_font.render('сбежать не выйдет', True, (255, 255, 255))
        loose_rect = loose_surface.get_rect(center=(700, 160))
        screen.blit(loose_surface, loose_rect)

    if player.rect.centerx > 1440:
        if current_level < len(levels) - 1:
            for enemy in levels[current_level].enemies:
                enemy.walk_sound_channel.stop()
            for projectile in projectiles:
                projectile.fly_sound_channel.stop()
            projectiles.clear()
            player.rect.centerx = 10
            player.hp += len(levels[current_level].enemies) * 20
            if player.hp > player.max_hp:
                player.hp = player.max_hp
            levels[current_level].enemies.clear()
            current_level += 1
            load_level()
            exit_open = False
        else:
            if not victory:
                pygame.mixer.music.stop()
                victory = True
                victory_sound_channel.play(victory_sound)

    pygame.display.update()
    clock.tick(FPS)






