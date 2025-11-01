"""
This game is a spin-off from Zelda 2 where Error is the main character.
Error can be controlled with a game controller (recommended) or a keyboard.
It was programmed by Kristian Emanuelsen.
The game can be run from e.g. the Windows PowerShell terminal, naviagte to the AoE folder,
then type: python AoE.py 
On some Mac's and Linux you might have to type: python3 AoE.py
"""

import pygame
import sys, os
import math
import random

# Game variables and logic
TILE_SIZE = 64
TILE_SIZE2 = 128

ROW_COUNT = 11 
COLUMN_COUNT = 20 
GAME_WIDTH = TILE_SIZE * COLUMN_COUNT
GAME_HEIGHT = (TILE_SIZE * ROW_COUNT) + 16

GRAVITY = 0.75

PLAYER_X = GAME_WIDTH // 2 # (640)
PLAYER_WIDTH = 64
PLAYER_HEIGHT = 128
PLAYER_VELOCITY_X = 7
PLAYER_VELOCITY_Y = -14

PLAYER_ROCK_WIDTH = 28
PLAYER_ROCK_HEIGHT = 28
PLAYER_ROCK_VELOCITY_X = 12
PLAYER_ROCK_VELOCITY_Y = 1.2

# Enemy variables
BAT_WIDTH = 64
BAT_HEIGHT = 32
BAT_VELOCITY_X = 3
BAT_VELOCITY_Y = 4

BAT_POOP_WIDTH = 24
BAT_POOP_HEIGHT = 32
BAT_POOP_VELOCITY_Y = 2

HORSEHEAD_WIDTH = 128
HORSEHEAD_ATTACKING_WIDTH = 224
HORSEHEAD_HEIGHT = 252
HORSEHEAD_VELOCITY_X = 3.5

RED_KNIGHT_HEIGHT = 128
RED_KNIGHT_WIDTH = 64
RED_KNIGHT_ATTACKING_WIDTH = 128
RED_KNIGHT_VELOCITY_X = 2.5
RED_KNIGHT_GRAVITY = 1.2

SPIDER_WIDTH = 96
SPIDER_HEIGHT = 48
SPIDER_VELOCITY_X = 4
SPIDER_GRAVITY = 1.2

SPIDER_SLIME_WIDTH = 24
SPIDER_SLIME_HEIGHT = SPIDER_SLIME_WIDTH
SPIDER_SLIME_VELOCITY_X = 5
SPIDER_SLIME_VELOCITY_Y = SPIDER_SLIME_VELOCITY_X

# Door
DOOR_HEIGHT = 256
DOOR_WIDTH = 128
DOOR_VELOCITY_X = 0
DOOR_GRAVITY = 1.2

# Item variables
ITEM_VELOCITY_Y = -12

# Colors
AQUA = (10, 175, 165)
BLACK = (0, 0, 0)
RED = (210, 50, 110)
YELLOW = (240, 230, 10)
WHITE = (255, 255, 255)

# Check if we are running the game from a bundled exe or from source
def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller .exe"""
    try:
        base_path = sys._MEIPASS  # Temporary folder used by PyInstaller
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

# Path to the soundFX files
argh_sound_file_path = resource_path("assets/ARGHsoundFX1.wav")
collect_heart_sound_file_path = resource_path("assets/Collect_Heart.wav")
collect_heart2_sound_file_path = resource_path("assets/Collect_Heart2.wav")
evil_laugh_sound_file_path = resource_path("assets/Evil_Laugh.wav")
horse_sound_file_path = resource_path("assets/Horse_Sound.wav")
jump_sound_file_path = resource_path("assets/jump2.wav")
knight_sound_file_path = resource_path("assets/KnightYell.wav")
metal_clank_sound_file_path = resource_path("assets/Metal_Clank.wav")
ouch_sound_file_path = resource_path("assets/OuchSoundFX6.wav")
points_sound_file_path = resource_path("assets/Collect_Points.wav")
poop_sound_file_path = resource_path("assets/Poop.wav")
rock_sound_file_path = resource_path("assets/Rock_Sound.wav")
slime_sound_file_path = resource_path("assets/Slime_Sound2.wav")
smash_sound_file_path = resource_path("assets/Impact_Smash.wav")

# Path to the music files
intro_error_boss_file_path = resource_path("assets/IntroBossMaster2.ogg")
intro_error_file_path = resource_path("assets/IntroError16bitMaster7.ogg")
sunset_riders_file_path = resource_path("assets/SunsetRiders16bitMaster5.ogg")

# Initializing pygame and game controller
pygame.init()
# Fine-tuning audio settings
pygame.mixer.pre_init(44100, -16, 2, 512)
# Explicitly initialize the mixer
pygame.mixer.init()
# Initialize game controllers
pygame.joystick.init()
joysticks = []
for i in range(pygame.joystick.get_count()):
    joystick = pygame.joystick.Joystick(i)
    #print(f"Controller connected: {joystick.get_name()}")
    joysticks.append(joystick)

# Keep track of which song is playing
current_song = None

def play_music(song_path):
    global current_song
    # Only switches song if a *different* song is playing
    if current_song != song_path:
        pygame.mixer.music.load(song_path)
        pygame.mixer.music.play(-1, 0.0)
        # remember which song is playing
        current_song = song_path  

# Screen/window/surface variable, setting width and height of window 
window = pygame.display.set_mode((GAME_WIDTH, GAME_HEIGHT))

# Two fonts in 36 and 48
font_text36 = pygame.font.Font(None, 36)
font_text48 = pygame.font.Font(None, 48)

# Clock variable: For setting frames per second etc.
clock = pygame.time.Clock()

# Setting up fx sounds
argh_sound = pygame.mixer.Sound(argh_sound_file_path)
collect_heart_sound = pygame.mixer.Sound(collect_heart_sound_file_path)
evil_laugh_sound = pygame.mixer.Sound(evil_laugh_sound_file_path)
horse_sound = pygame.mixer.Sound(horse_sound_file_path)
jump_sound = pygame.mixer.Sound(jump_sound_file_path)
knight_sound = pygame.mixer.Sound(knight_sound_file_path)
metal_clank_sound = pygame.mixer.Sound(metal_clank_sound_file_path)
ouch_sound = pygame.mixer.Sound(ouch_sound_file_path)
points_sound = pygame.mixer.Sound(points_sound_file_path)
poop_sound = pygame.mixer.Sound(poop_sound_file_path)
power_up = pygame.mixer.Sound(collect_heart2_sound_file_path)
rock_sound = pygame.mixer.Sound(rock_sound_file_path)
slime_sound = pygame.mixer.Sound(slime_sound_file_path)
smash_sound = pygame.mixer.Sound(smash_sound_file_path)

# Lowering the volume for the argh_sound and jump_sound (0.0 = lowest, 1.0 = highest) #753title
argh_sound.set_volume(0.5)
collect_heart_sound.set_volume(0.4)
horse_sound.set_volume(0.6)
jump_sound.set_volume(0.25)
knight_sound.set_volume(0.08)
metal_clank_sound.set_volume(0.3)
points_sound.set_volume(0.3)
poop_sound.set_volume(0.09)
power_up.set_volume(0.3)
rock_sound.set_volume(0.8)
slime_sound.set_volume(0.2)
smash_sound.set_volume(0.2)

# Images, function for loading images (can be scaled by inserting width and height) 
def load_image(image_name, scale=None):
    image_path = resource_path(os.path.join("images", image_name))
    image = pygame.image.load(image_path)

    if scale is not None:
        image = pygame.transform.scale(image, scale)

    return image

# Images
title_image = load_image("753titlescreenEdit.png", (1280, 704))

bat1 = load_image("Bat.png", (BAT_WIDTH*1.5, BAT_HEIGHT*1.5))
bat2 = load_image("Bat2.png", (BAT_WIDTH*1.5, BAT_HEIGHT*1.5))
bat_upsidedown = load_image("Bat_Upsidedown.png", (BAT_WIDTH*1.5, BAT_HEIGHT*1.5))
bat_poop = load_image("Poop.png", (BAT_POOP_WIDTH, BAT_POOP_HEIGHT))

# Error images 
error_end_image2 = load_image("Error_End2.png", (576, 522))
error_pondering1 = load_image("Error_Left_Pondering.png", (80, 160))
error_pondering2 = load_image("Error_Left_Pondering2.png", (80, 160))

player_image_blank = load_image("Error_Image_Right1.png", (64,128))
player_image_left1_new = load_image("Error_Image_Left0.png", (64,128))
player_image_left2_new = load_image("Error_Image_Left2.png", (64,128))
player_image_right1_new = load_image("Error_Image_Right0.png", (64,128)) 
player_image_right2_new = load_image("Error_Image_Right2.png", (64,128))
player_image_left_jump1 = load_image("Error_Left_Jump64x1282.png", (64,128))
player_image_right_jump1 = load_image("Error_Right_Jump64x128.png", (64,128))
player_drowning1 = load_image("Error_Drowning643.png")
player_drowning2 = load_image("Error_Drowning644.png")
player_throwing_left = load_image("Error_Left_Throwing.png")
player_throwing_right = load_image("Error_Right_Throwing.png")
player_dying1 = load_image("Error_Dying1.png")
player_dying2 = load_image("Error_Dying2.png")
player_rock = load_image("Rock.png", (PLAYER_ROCK_WIDTH, PLAYER_ROCK_HEIGHT))

# Forest images
background_forest_image = load_image("ForestA1280x704.png")
background_parapa_image = load_image("Parapa_Palace_Final.png", (3500, 704))

horsehead_left1 = load_image("Horsehead_Left1.png")
horsehead_left2 = load_image("Horsehead_Left2.png")
horsehead_attacking_left1 = load_image("Horsehead_Attacking_Left1.png")
horsehead_attacking_left2 = load_image("Horsehead_Attacking_Left2.png")
horsehead_right1 = load_image("Horsehead_Right1.png")
horsehead_right2 = load_image("Horsehead_Right2.png")
horsehead_attacking_right1 = load_image("Horsehead_Attacking_Right1.png")
horsehead_attacking_right2 = load_image("Horsehead_Attacking_Right2.png")
horsehead_upsidedown_left = load_image("Horsehead_Left_upsidedown.png")
horsehead_upsidedown_right = load_image("Horsehead_Right_upsidedown.png")

old_wizard = load_image("Old_Wizard1.png", (84, 100))

red_knight_left1 = load_image("Red_Knight_Left2.png")
red_knight_left2 = load_image("Red_Knight_Left.png")
red_knight_attacking_left = load_image("Red_Knight_Attacking_Left.png")
red_knight_attacking_left2 = load_image("Red_Knight_Attacking_Left2.png")
red_knight_right1 = load_image("Red_Knight_Right2.png")
red_knight_right2 = load_image("Red_Knight_Right.png")
red_knight_attacking_right = load_image("Red_Knight_Attacking_Right.png")
red_knight_attacking_right2 = load_image("Red_Knight_Attacking_Right2.png")
red_knight_upsidedown = load_image("Red_Knight_Upsidedown.png")
red_knight_upsidedown2 = load_image("Red_Knight_Upsidedown2.png")

spider_left = load_image("Spider_Left.png", (SPIDER_WIDTH, SPIDER_HEIGHT))
spider_left2 = load_image("Spider_Left2.png", (SPIDER_WIDTH, SPIDER_HEIGHT))
spider_left_guarding = load_image("Spider_Left_Guarding.png", (SPIDER_WIDTH, SPIDER_HEIGHT))
spider_left_guarding2 = load_image("Spider_Left_Guarding2.png", (SPIDER_WIDTH, SPIDER_HEIGHT))
spider_left_upsidedown = load_image("Spider_Left_Upsidedown.png", (SPIDER_WIDTH, SPIDER_HEIGHT))
spider_right = load_image("Spider_Right.png", (SPIDER_WIDTH, SPIDER_HEIGHT))
spider_right2 = load_image("Spider_Right2.png", (SPIDER_WIDTH, SPIDER_HEIGHT))
spider_right_guarding = load_image("Spider_Right_Guarding.png", (SPIDER_WIDTH, SPIDER_HEIGHT))
spider_right_guarding2 = load_image("Spider_Right_Guarding2.png", (SPIDER_WIDTH, SPIDER_HEIGHT))
spider_right_upsidedown = load_image("Spider_Right_Upsidedown.png", (SPIDER_WIDTH, SPIDER_HEIGHT))
spider_slime = load_image("Slime.png", (SPIDER_SLIME_WIDTH, SPIDER_SLIME_HEIGHT))

# Enemy and player lists with 2 images toggled
bat_flying_list = [bat1, bat2]

horsehead_moving_left_list = [horsehead_left1, horsehead_left2]
horsehead_attacking_moving_left_list = [horsehead_attacking_left1, horsehead_attacking_left2]
horsehead_moving_right_list = [horsehead_right1, horsehead_right2]
horsehead_attacking_moving_right_list = [horsehead_attacking_right1, horsehead_attacking_right2]

player_left_list = [player_image_left1_new, player_image_left2_new] 
player_right_list = [player_image_right1_new, player_image_right2_new] 
player_drowning_list = [player_drowning1, player_drowning2]
player_dying_list = [player_dying1, player_dying2]
player_blink_right_list = [player_image_right1_new, player_image_blank] 
player_blink_left_list = [player_image_left1_new, player_image_blank]

red_knight_moving_left_list = [red_knight_left2, red_knight_left1]
red_knight_attacking_moving_left_list = [red_knight_attacking_left, red_knight_attacking_left2]
red_knight_moving_right_list = [red_knight_right2, red_knight_right1]
red_knight_attacking_moving_right_list = [red_knight_attacking_right, red_knight_attacking_right2]
red_knight_drowning_list = [red_knight_upsidedown, red_knight_upsidedown2]

spider_moving_left_list = [spider_left, spider_left2]
spider_moving_right_list = [spider_right, spider_right2]
spider_guarding_moving_left_list = [spider_left_guarding, spider_left_guarding2]
spider_guarding_moving_right_list = [spider_right_guarding, spider_right_guarding2]
spider_drowning_list = [spider_left_upsidedown, spider_right_upsidedown]

# Tiles and items images
crystal = load_image("Crystal.png")
door_tile_image = load_image("door-tile.png", (128, 256))
error_1up = load_image("Error_1UP.png")
glitch_wood_tile_image = load_image("glitch-wood-tile.png", (TILE_SIZE, TILE_SIZE))
grass_tile_image = load_image("grass-tile.png", (TILE_SIZE, TILE_SIZE))
heart = load_image("Heart.png")
magic_tile_image = load_image("magic-tile.png", (TILE_SIZE, TILE_SIZE))
parapa_tile_image = load_image("parapa-tile.png", (TILE_SIZE2, TILE_SIZE2))
parapa_tile_image2 = load_image("parapa-tile2.png", (TILE_SIZE2, TILE_SIZE2))
rock_weapon = load_image("Rock.png", (PLAYER_ROCK_WIDTH*2, PLAYER_ROCK_HEIGHT*2)) 
swamp_tile_top_image = load_image("swamp-tile-top64.png", (TILE_SIZE, TILE_SIZE))
water_tile_top_image = load_image("water-tile-top64.png", (TILE_SIZE, TILE_SIZE))

# Title of the window print
pygame.display.set_caption("The Adventure of Error")
pygame.display.set_icon(player_image_right1_new)

# Custom user events (max 9)
INVINCIBLE_END = pygame.USEREVENT + 0
THROWING_END = pygame.USEREVENT + 1

# Creating stars and glitter to appear and disappear on the title screen and end screen
def create_star_surface(size, opacity):
    surface = pygame.Surface((size, size), pygame.SRCALPHA)  # Enable transparency
    pygame.draw.rect(surface, (255, 255, 255, opacity), surface.get_rect())
    return surface

def create_glitter_surface(size, opacity):
    surface = pygame.Surface((size, size), pygame.SRCALPHA)  # Enable transparency
    pygame.draw.rect(surface, (250, 230, 0, opacity), surface.get_rect())
    return surface

# Player starting position y (window height)
player_y = 448

# Player class, inherits from pygame.Rect 
class Player(pygame.Rect):
    class Rock(pygame.Rect):
        def __init__(self):
            if player.direction == "left":
                pygame.Rect.__init__(self, player.x, player.y + 40, PLAYER_ROCK_WIDTH, PLAYER_ROCK_HEIGHT)
                self.velocity_x = - PLAYER_ROCK_VELOCITY_X
                self.velocity_y = + PLAYER_ROCK_VELOCITY_Y
            elif player.direction == "right":
                pygame.Rect.__init__(self, player.x + player.width, player.y + 38, PLAYER_ROCK_WIDTH, PLAYER_ROCK_HEIGHT)
                self.velocity_x = PLAYER_ROCK_VELOCITY_X
                self.velocity_y = + PLAYER_ROCK_VELOCITY_Y
            self.image = player_rock
            self.used = False

    def __init__(self): 
        pygame.Rect.__init__(self, PLAYER_X, player_y, PLAYER_WIDTH, PLAYER_HEIGHT)
        self.image = player_image_right1_new
        self.velocity_x = 0
        self.velocity_y = 0
        self.jumping = False
        self.direction = "right"
        self.health = 4
        self.max_health = 8
        self.invincible = False
        self.throwing = False
        self.weapon = False
        self.rocks = []
        self.crystal = 0
        self.points = 0
        self.lives = 3
        self.player_y = player_y
        self.walking = False
        self.dead = False
        self.drowning = False
        self.sinking = False
        self.dying = False
        # For timing and indexing images
        self.last_drown_change_time = 0 # To track time for image change
        self.last_walk_change_time = 0 # To track time for image change
        self.last_blink_change_time = 0 
        self.image_index = 0 
        # Blinking when damage taken
        self.blinking = False
        self.last_blink_change_time = 0
        # Knockback
        self.knockback = False
        self.knockback_direction = None  # 'left' or 'right'
        self.knockback_start_time = 0
        self.knockback_duration = 500  # milliseconds
        self.knockback_speed = 3

    # Updating the player image
    def update_image(self):
        # self is dead, show drowning logic animation
        if self.dead and self.drowning: 
            current_time = pygame.time.get_ticks()

            # If it's time to change the drowning image (100ms delay)
            if current_time - self.last_drown_change_time >= 100:
                self.image_index = 1 - self.image_index # Toggle between 0 and 1
                self.last_drown_change_time = current_time # Resets the time

            # Set the current image based on the drawn_image_index
            self.image = player_drowning_list[player.image_index]
            lore_text7 = font_text48.render("(Ganon laughing...)", True, "yellow")
            lore_text7_rect = lore_text7.get_rect(center=(GAME_WIDTH // 2, 280))
            window.blit(lore_text7, lore_text7_rect)

        elif self.dead:
            self.weapon = False
            if self.y < 428:
                self.y += 20
            current_time = pygame.time.get_ticks()

            # If it's time to change the dying image (100ms delay)
            if current_time - self.last_drown_change_time >= 100:
                self.image_index = 1 - self.image_index # Toggle between 0 and 1
                self.last_drown_change_time = current_time # Resets the time

            # Set the current image based on the drawn_image_index
            self.image = player_dying_list[self.image_index]
            lore_text7 = font_text48.render("(Ganon laughing...)", True, "yellow")
            lore_text7_rect = lore_text7.get_rect(center=(GAME_WIDTH // 2, 280))
            window.blit(lore_text7, lore_text7_rect)
       
        elif self.throwing and self.jumping:
            if self.direction == "right":
                self.image = player_throwing_right

            elif self.direction == "left":
                self.image = player_throwing_left

        elif self.throwing:
            if self.direction == "right":
                self.image = player_throwing_right

            elif self.direction == "left":
                self.image = player_throwing_left

        elif self.jumping:
            if self.direction == "right":
                self.image = player_image_right_jump1

            elif self.direction == "left":
                self.image = player_image_left_jump1

        else:
            if self.direction == "right":
                # If standing still (not walking), show only the first frame 
                if self.walking == False:
                    self.image = player_image_right1_new
                else:
                    current_time = pygame.time.get_ticks()

                    # If it's time to change the walking right image (170 ms delay)
                    if current_time - self.last_walk_change_time >= 170:
                        self.image_index = 1 - self.image_index
                        self.last_walk_change_time = current_time # Reset
                    
                    # Set the current image based on the image_index
                    self.image = player_right_list[self.image_index]
                              
            elif self.direction == "left":
                # If standing still, show only the first frame
                if self.walking == False:
                    self.image = player_image_left1_new
                else:
                    current_time = pygame.time.get_ticks()

                    # If it's time to change the walking left image (200 ms delay)
                    if current_time - self.last_walk_change_time >= 180:
                        self.image_index = 1 - self.image_index
                        self.last_walk_change_time = current_time # Reset
                    
                    # Set the current image based on the image_index
                    self.image = player_left_list[self.image_index]

    def set_invincible(self, milliseconds=1000):
        self.invincible = True
        self.blinking = True
        self.last_blink_change_time = pygame.time.get_ticks()
        pygame.time.set_timer(INVINCIBLE_END, milliseconds, 1)   

    def set_throwing(self):
        if not self.throwing and self.weapon == True:
            self.throwing = True
            rock_sound.play()
            self.rocks.append(Player.Rock())
            pygame.time.set_timer(THROWING_END, 500, 1)

    def start_knockback(self, direction):
        self.knockback = True
        self.knockback_start_time = pygame.time.get_ticks()
        self.knockback_direction = direction

# Class Bat emeny 
class Bat(pygame.Rect):
    class Poop(pygame.Rect):
        def __init__(self, bat):
            pygame.Rect.__init__(self, bat.x, bat.y + BAT_HEIGHT, BAT_POOP_WIDTH, BAT_POOP_HEIGHT)
            self.velocity_y = + BAT_POOP_VELOCITY_Y
            self.image = bat_poop
            self.used = False
            self.health = 1
                
    def __init__(self, x, y):
        pygame.Rect.__init__(self, x, y, BAT_WIDTH, BAT_HEIGHT)
        self.image = bat1
        self.direction = "right"
        self.health = 2
        self.velocity_x = BAT_VELOCITY_X
        self.velocity_y = BAT_VELOCITY_Y
        self.start_x = x
        self.start_y = y
        self.max_range_x = TILE_SIZE*4
        self.max_range_y = TILE_SIZE*3
        self.poops = []
        self.last_pooped = pygame.time.get_ticks()
        self.last_image_change_time = 0
        self.image_index = 0 

    def update_image(self):
        current_time = pygame.time.get_ticks()

        # If it's time to change the bat image (each 150ms)
        if current_time - self.last_image_change_time >= 150:
            self.image_index = 1 - self.image_index # Toggles between 0 and 1
            self.last_image_change_time = current_time # Resets the time

        # Set the current image based on the drawn_image_index
        self.image = bat_flying_list[self.image_index]

    def set_pooping(self):
        x_distance = abs(self.x - player.x)
        y_distance = abs(self.y - player.y)

        if x_distance <= TILE_SIZE * 9 and y_distance <= TILE_SIZE * 7:
            now = pygame.time.get_ticks()
            if now - self.last_pooped > 6000:
                poop_sound.play()
                self.last_pooped = now
                self.poops.append(Bat.Poop(self))

# Class Spider enemy
class Spider(pygame.Rect):  
    class Slime(pygame.Rect):
        def __init__(self, spider, velocity_y):
            if spider.direction == "left":
                pygame.Rect.__init__(self, spider.x, spider.y + 16, SPIDER_SLIME_WIDTH, SPIDER_SLIME_HEIGHT)
                self.velocity_x = - SPIDER_SLIME_VELOCITY_X
                self.velocity_y = + SPIDER_SLIME_VELOCITY_Y
            elif spider.direction == "right":
                pygame.Rect.__init__(self, spider.x + spider.width, spider.y + 20, SPIDER_SLIME_WIDTH, SPIDER_SLIME_HEIGHT)
                self.velocity_x = SPIDER_SLIME_VELOCITY_X
            self.velocity_y = velocity_y
            self.image = spider_slime
            self.used = False
            
    def __init__(self, x, y):
        pygame.Rect.__init__(self, x, y, SPIDER_WIDTH, SPIDER_HEIGHT)
        self.image = spider_left
        self.velocity_y = 0
        self.velocity_x = SPIDER_VELOCITY_X
        self.direction = "left"
        self.jumping = False
        self.health = 1
        self.slimes = []
        self.last_slimed = pygame.time.get_ticks()
        self.guarding = False

        self.start_x = x
        self.max_range_x = 100
        self.last_image_change_time = 0
        self.image_index = 0 

        self.dead = False
        self.drowning = False
        self.sinking = False
        self.last_drown_change_time = 0 # To track time for image change
        self.image_index = 0 

    # Updating the spider image
    def update_image(self):
        if self.direction == "right":
            current_time = pygame.time.get_ticks()
            if self.guarding:
                # If it's time to change the spider image (each 100ms)
                if current_time - self.last_image_change_time >= 100:
                    self.image_index = 1 - self.image_index # Toggles between 0 and 1
                    self.last_image_change_time = current_time # Resets the time

                    # Set the current image based on the drawn_image_index
                    self.image = spider_guarding_moving_right_list[self.image_index]
            else:
                # If it's time to change the spider image (each 100ms)
                if current_time - self.last_image_change_time >= 100:
                    self.image_index = 1 - self.image_index # Toggles between 0 and 1
                    self.last_image_change_time = current_time # Resets the time

                    # Set the current image based on the drawn_image_index
                    self.image = spider_moving_right_list[self.image_index]

        elif self.direction == "left":
            current_time = pygame.time.get_ticks()
            if self.guarding:
                # If it's time to change the spider image (each 100ms)
                if current_time - self.last_image_change_time >= 100:
                    self.image_index = 1 - self.image_index # Toggles between 0 and 1
                    self.last_image_change_time = current_time # Resets the time

                    # Set the current image based on the drawn_image_index
                    self.image = spider_guarding_moving_left_list[self.image_index]
            else:
                # If it's time to change the spider image (each 100ms)
                if current_time - self.last_image_change_time >= 100:
                    self.image_index = 1 - self.image_index # Toggles between 0 and 1
                    self.last_image_change_time = current_time # Resets the time

                    # Set the current image based on the drawn_image_index
                    self.image = spider_moving_left_list[self.image_index]

        # Spider is dead and drowning, show drowning animation
        if self.dead and self.drowning: 
            current_time = pygame.time.get_ticks()

            # If it's time to change the drowning image (180ms delay)
            if current_time - self.last_drown_change_time >= 180:
                self.image_index = 1 - self.image_index # Toggle between 0 and 1
                self.last_drown_change_time = current_time # Resets the time

            # Set the current image based on the drawn_image_index
            self.image = spider_drowning_list[self.image_index]

    def set_sliming(self):
        if abs(self.x - player.x) <= TILE_SIZE*3.5 and abs(self.y - player.y) <= TILE_SIZE*2:
            self.guarding = False
            now = pygame.time.get_ticks()
            if now - self.last_slimed > 2000:
                slime_sound.play()
                self.last_slimed = now            
                self.slimes.append(Spider.Slime(self, 0)) 
        else:
            self.guarding = True

# Class Red_Knight
class Red_Knight(pygame.Rect):  
    def __init__(self, x, y, red_knight_width):
        self.red_knight_width = red_knight_width

        pygame.Rect.__init__(self, x, y, red_knight_width, RED_KNIGHT_HEIGHT)
        self.image = red_knight_left1
        self.red_knight_width = red_knight_width
        self.velocity_y = 0
        self.velocity_x = RED_KNIGHT_VELOCITY_X
        self.direction = "left"
        self.jumping = False
        self.health = 5
        self.attacking = False
        self.last_attacked = pygame.time.get_ticks()
        
        self.start_x = x
        self.max_range_x = 220
        self.last_image_change_time = 0
        self.image_index = 0 

        self.dead = False
        self.drowning = False
        self.sinking = False
        self.last_drown_change_time = 0 # To track time for image change
        self.image_index = 0 

    # Updating the red_knight image window.blit
    def update_image(self):
        if self.direction == "right":
            if self.attacking == True:
                current_time = pygame.time.get_ticks()
                # If it's time to change the red knight image (each 200ms)
                if current_time - self.last_image_change_time >= 200:
                    self.image_index = 1 - self.image_index # Toggles between 0 and 1
                    self.last_image_change_time = current_time # Resets the time

                    # Set the current image based on the drawn_image_index
                self.image = red_knight_attacking_moving_right_list[self.image_index]
            else:
                current_time = pygame.time.get_ticks()
                # If it's time to change the red knight image (each 150ms)
                if current_time - self.last_image_change_time >= 150:
                    self.image_index = 1 - self.image_index # Toggles between 0 and 1
                    self.last_image_change_time = current_time # Resets the time

                    # Set the current image based on the drawn_image_index
                    self.image = red_knight_moving_right_list[self.image_index]

        elif self.direction == "left": 
            if self.attacking == True:
                current_time = pygame.time.get_ticks()
                # If it's time to change the red knight image (each 200ms)
                if current_time - self.last_image_change_time >= 200:
                    self.image_index = 1 - self.image_index # Toggles between 0 and 1
                    self.last_image_change_time = current_time # Resets the time

                    # Set the current image based on the drawn_image_index
                self.image = red_knight_attacking_moving_left_list[self.image_index]
            else:
                current_time = pygame.time.get_ticks()
                # If it's time to change the red knight image (each 150ms)
                if current_time - self.last_image_change_time >= 150:
                    self.image_index = 1 - self.image_index # Toggles between 0 and 1
                    self.last_image_change_time = current_time # Resets the time

                    # Set the current image based on the drawn_image_index
                    self.image = red_knight_moving_left_list[self.image_index]

        # Red knight is dead and drowning, show drowning animation
        if self.dead and self.drowning: 
            knight_sound.play()
            current_time = pygame.time.get_ticks()
            
            # If it's time to change the drowning image (150ms delay)
            if current_time - self.last_drown_change_time >= 150:
                self.image_index = 1 - self.image_index # Toggle between 0 and 1
                self.last_drown_change_time = current_time # Resets the time

            # Set the current image based on the drawn_image_index
            self.image = red_knight_drowning_list[self.image_index]
        
    def get_attack_rect(self):
        attack_rect = self.copy()
        if self.direction == "left":
            attack_rect.width = RED_KNIGHT_ATTACKING_WIDTH
        else:
            diff = RED_KNIGHT_ATTACKING_WIDTH - RED_KNIGHT_WIDTH
            attack_rect.x += diff    
        return attack_rect
    
    def set_attacking(self):
        if self.direction == "left":
            if abs(self.x - player.x) <= TILE_SIZE*1.93 and abs(self.y - player.y) <= TILE_SIZE*2:
                knight_sound.play()
                self.attacking = True
                self.red_knight_width = RED_KNIGHT_ATTACKING_WIDTH
                now = pygame.time.get_ticks()
                if now - self.last_attacked > 1200:
                    knight_sound.play()
                    self.last_attacked = now          
            else:
                self.attacking = False
        elif self.direction == "right":
            if abs(self.x - player.x) <= TILE_SIZE*2.95 and abs(self.y - player.y) <= TILE_SIZE*2:
                knight_sound.play()
                self.attacking = True
                self.red_knight_width = RED_KNIGHT_ATTACKING_WIDTH
                now = pygame.time.get_ticks()
                if now - self.last_attacked > 1200:
                    knight_sound.play()
                    self.last_attacked = now 
            else:
                self.attacking = False
            
# Class Horsehead
class Horsehead(pygame.Rect):  
    def __init__(self, x, y, horsehead_width):
        self.horsehead_width = horsehead_width

        pygame.Rect.__init__(self, x, y, horsehead_width, HORSEHEAD_HEIGHT)
        self.image = horsehead_left1
        self.horsehead_width = horsehead_width
        self.velocity_y = 0
        self.velocity_x = HORSEHEAD_VELOCITY_X
        self.direction = "left"
        self.jumping = False
        self.max_health = 8
        self.health = 8
        self.attacking = False
        self.last_attacked = pygame.time.get_ticks()
        
        self.start_x = x
        self.max_range_x = 400
        self.last_image_change_time = 0
        self.image_index = 0 
        self.dead = False
        
    # Updating the horsehead image window.blit
    def update_image(self):
        if self.direction == "right":
            if self.attacking == True:
                current_time = pygame.time.get_ticks()
                # If it's time to change the horsehead image (each 200ms)
                if current_time - self.last_image_change_time >= 200:
                    self.image_index = 1 - self.image_index # Toggles between 0 and 1
                    self.last_image_change_time = current_time # Resets the time

                    # Set the current image based on the drawn_image_index
                self.image = horsehead_attacking_moving_right_list[self.image_index]
                if self.image_index == 1:
                    smash_sound.play()
                else:
                    horse_sound.play()
            else:
                current_time = pygame.time.get_ticks()
                # If it's time to change the horsehead image (each 200ms)
                if current_time - self.last_image_change_time >= 200:
                    self.image_index = 1 - self.image_index # Toggles between 0 and 1
                    self.last_image_change_time = current_time # Resets the time

                    # Set the current image based on the drawn_image_index
                    self.image = horsehead_moving_right_list[self.image_index]

        elif self.direction == "left": 
            if self.attacking == True:
                current_time = pygame.time.get_ticks()
                # If it's time to change the horsehead image (each 200ms)
                if current_time - self.last_image_change_time >= 200:
                    self.image_index = 1 - self.image_index # Toggles between 0 and 1
                    self.last_image_change_time = current_time # Resets the time

                    # Set the current image based on the drawn_image_index
                self.image = horsehead_attacking_moving_left_list[self.image_index]
                if self.image_index == 1:
                    smash_sound.play()
                else:
                    horse_sound.play()
            else:
                current_time = pygame.time.get_ticks()
                # If it's time to change the horsehead image (each 200ms)
                if current_time - self.last_image_change_time >= 200:
                    self.image_index = 1 - self.image_index # Toggles between 0 and 1
                    self.last_image_change_time = current_time # Resets the time

                    # Set the current image based on the drawn_image_index
                    self.image = horsehead_moving_left_list[self.image_index]
        
    def get_attack_rect(self):
        attack_rect = self.copy()
        if self.direction == "left":
            attack_rect.width = HORSEHEAD_ATTACKING_WIDTH
        else:
            diff = HORSEHEAD_ATTACKING_WIDTH - HORSEHEAD_WIDTH
            attack_rect.x += diff    
        return attack_rect
    
    def set_attacking(self):
        if self.direction == "left":
            if abs(self.x - player.x) <= TILE_SIZE*1.79:
                self.attacking = True
                self.horsehead_width = HORSEHEAD_ATTACKING_WIDTH
                now = pygame.time.get_ticks()
                if now - self.last_attacked > 1200:
                    self.last_attacked = now          
            else:
                self.attacking = False
        elif self.direction == "right":
            if abs(self.x - player.x) <= TILE_SIZE*4.05:
                self.attacking = True
                self.horsehead_width = HORSEHEAD_ATTACKING_WIDTH
                now = pygame.time.get_ticks()
                if now - self.last_attacked > 1200:
                    self.last_attacked = now 
            else:
                self.attacking = False

    def should_show_healthbar(self, player):
        return (
            abs(self.x - player.x) <= TILE_SIZE * 9 and
            not self.dead
        )
    
    def should_play_boss_music(self, player):
        return (abs(self.x - player.x) <= TILE_SIZE * 10)
      
# Class Door
class Door(pygame.Rect):  
    def __init__(self, x, y, door_width):
        self.door_width = door_width

        pygame.Rect.__init__(self, x, y, door_width, DOOR_HEIGHT)
        self.image = door_tile_image
        self.door_width = door_width
        self.velocity_y = 0
        self.velocity_x = DOOR_VELOCITY_X
        self.jumping = False

    # Updating the door image window.blit
    def update_image(self):
        self.image = door_tile_image

    def should_speak(self, player):
        return (
            abs(self.x - player.x) <= TILE_SIZE * 2.5 and
            abs(self.y - player.y) <= TILE_SIZE * 2 and
            player.crystal == 0
        )

# Class Tile, inherits from pygame.Rect
class Tile(pygame.Rect):
    def __init__(self, x, y, image, width=TILE_SIZE, height=TILE_SIZE):
        pygame.Rect.__init__(self, x, y, width, height)
        self.image = image
        self.used = False

# Class Item, inherits from pygame.Rect item.used
class Item(pygame.Rect):
    def __init__(self, x, y, image):
        pygame.Rect.__init__(self, x, y, image.get_width(), image.get_height())
        self.image = image
        self.jumping = False
        self.velocity_y = ITEM_VELOCITY_Y
        self.used = False

# Class Wizard
class Wizard(pygame.Rect):
       
    def __init__(self, x, y):
        pygame.Rect.__init__(self, x, y, 84, 100)
        self.image = old_wizard
        self.start_x = x
        self.start_y = y
        self.velocity_y = 0

    def should_speak(self, player):
        return (
            abs(self.x - player.x) <= TILE_SIZE * 1.5 and
            abs(self.y - player.y) <= TILE_SIZE * 2 and
            not player.weapon
        )
    
# Initializing new game
player = Player()
tiles = []
doors = []
spiders = []
bats = []
red_knights = []
horseheads = []
wizards = []
items = []

# Creating the map of tiles and enemies to be drawn
def create_map():
    # Upper platform Grass/Magic tiles
    magic_tile = Tile(512, 352, magic_tile_image)
    tiles.append(magic_tile)

    magic_tile = Tile(576, 352, magic_tile_image)
    tiles.append(magic_tile) # magic_tile

    for i in range(0, 2):
        grass_tile_lower = Tile(TILE_SIZE*i, 576, grass_tile_image)
        tiles.append(grass_tile_lower)
        grass_tile_upper = Tile(TILE_SIZE*i, 640, grass_tile_image)
        tiles.append(grass_tile_upper)

    for i in range(4, 12):
        grass_tile_lower = Tile(TILE_SIZE*i, 576, grass_tile_image)
        tiles.append(grass_tile_lower)
        grass_tile_upper = Tile(TILE_SIZE*i, 640, grass_tile_image)
        tiles.append(grass_tile_upper)

    for i in range(0, 2):
        grass_tile_top = Tile(TILE_SIZE*4, 448 + TILE_SIZE*i, grass_tile_image)
        tiles.append(grass_tile_top)

    for i in range(0, 7):
        grass_tile_top = Tile(0, 512 - TILE_SIZE*i, grass_tile_image)
        tiles.append(grass_tile_top)
    
    for i in range(15, 50):
        grass_tile_upper = Tile(TILE_SIZE*i, 576, grass_tile_image)
        tiles.append(grass_tile_upper)
        grass_tile_lower = Tile(TILE_SIZE*i, 640, grass_tile_image)
        tiles.append(grass_tile_lower)

    for i in range(51, 54):
        grass_tile = Tile(TILE_SIZE * i, 448, grass_tile_image)
        tiles.append(grass_tile)

    for i in range(57, 60):
        grass_tile = Tile(TILE_SIZE * i, 384, grass_tile_image)
        tiles.append(grass_tile)

    for i in range(63, 66):
        grass_tile = Tile(TILE_SIZE * i, 320, grass_tile_image)
        tiles.append(grass_tile)

    for i in range(69, 72):
        grass_tile = Tile(TILE_SIZE * i, 256, grass_tile_image)
        tiles.append(grass_tile)

    for i in range(75, 78):
        grass_tile = Tile(TILE_SIZE * i, 192, grass_tile_image)
        tiles.append(grass_tile)

    for i in range(84, 100):
        grass_tile_upper = Tile(TILE_SIZE*i, 576, grass_tile_image)
        tiles.append(grass_tile_upper)
        grass_tile_lower = Tile(TILE_SIZE*i, 640, grass_tile_image)
        tiles.append(grass_tile_lower)

    for i in range(88,90):
        grass_tile_upper = Tile(TILE_SIZE*i, 352, grass_tile_image)
        tiles.append(grass_tile_upper)

    # Glitchwood grass tiles
    for i in range(-50, 0):
        grass_tile_upper = Tile(TILE_SIZE*i, 576, grass_tile_image)
        tiles.append(grass_tile_upper)
        grass_tile_lower = Tile(TILE_SIZE*i, 640, grass_tile_image)
        tiles.append(grass_tile_lower)

    for i in range(-55, -53):
        grass_tile = Tile(TILE_SIZE * i, 448, grass_tile_image)
        tiles.append(grass_tile)

    for i in range(-60, -58):
        grass_tile = Tile(TILE_SIZE * i, 384, grass_tile_image)
        tiles.append(grass_tile)

    for i in range(-66, -63):
        grass_tile = Tile(TILE_SIZE * i, 320, grass_tile_image)
        tiles.append(grass_tile)

    for i in range(-74, -70):
        grass_tile = Tile(TILE_SIZE * i, 384, grass_tile_image)
        tiles.append(grass_tile)

    # Swamp tiles
    for i in range(2):
        swamp_tile = Tile(128 + TILE_SIZE*i, 640, swamp_tile_top_image)
        tiles.append(swamp_tile)

    for i in range(50, 84):
        swamp_tile = Tile(TILE_SIZE * i, 640, swamp_tile_top_image)
        tiles.append(swamp_tile)

    # Water tiles
    for i in range(3):
        water_tile = Tile(768 + TILE_SIZE*i, 640, water_tile_top_image)
        tiles.append(water_tile)

    # Glitchwood water tiles
    for i in range(-100, -50):
        water_tile = Tile(TILE_SIZE * i, 640, water_tile_top_image)
        tiles.append(water_tile)

    # Parapa tiles
    for i in range(100, 121):
        parapa_tile = Tile(TILE_SIZE*i, 576, parapa_tile_image)
        tiles.append(parapa_tile)
        
    parapa_palace_end = Tile(TILE_SIZE*120, 0, background_parapa_image)
    tiles.append(parapa_palace_end)

    for i in range(120, 201):
        parapa_tile2 = Tile(TILE_SIZE*i, 576, parapa_tile_image2)
        tiles.append(parapa_tile2)

    tiles.append(Tile(-200, 512, glitch_wood_tile_image))

    # door_tile_image
    doors.append(Door(11108, 0, DOOR_WIDTH)) 
    
    # Enemies, Spiders:
    for i in range(10, 14, 3):
        spider = Spider(TILE_SIZE*(5.5+i*2.75), TILE_SIZE*1)
        spiders.append(spider)

    spiders.append(Spider(TILE_SIZE*57, 64))
    spiders.append(Spider(TILE_SIZE*64, 64))
    spiders.append(Spider(TILE_SIZE*70, 64))

    # Glitchwood spiders
    for i in range(-45, -20, 5):
        spider = Spider(TILE_SIZE*i, TILE_SIZE*1)
        spiders.append(spider)
    
    # Bats
    bats.append(Bat(TILE_SIZE*71, TILE_SIZE*2))
    bats.append(Bat(TILE_SIZE*83, TILE_SIZE*2))

    for i in range(5, 65, 20):
        bats.append(Bat(TILE_SIZE*i, TILE_SIZE*4))

    # Glitchwood bats
    for i in range(-80, -26, 11):
        bats.append(Bat(TILE_SIZE*i, TILE_SIZE*4))

    # Red knights
    red_knights.append(Red_Knight(TILE_SIZE*25, 196, RED_KNIGHT_WIDTH))
    red_knights.append(Red_Knight(TILE_SIZE*93, 196, RED_KNIGHT_WIDTH))
    red_knights.append(Red_Knight(TILE_SIZE*115, 196, RED_KNIGHT_WIDTH))

    # Horsehead
    horseheads.append(Horsehead(TILE_SIZE*140, 196, HORSEHEAD_WIDTH)) 

    # Wizards
    wizards.append(Wizard(TILE_SIZE*15, 576))

def reset_game():
    global player, tiles, spiders, bats, red_knights, horseheads, items, wizards, doors
    current_lives = player.lives
    current_points = player.points
    player = Player()
    tiles = []
    doors = []
    spiders = []
    bats = []
    wizards = []
    red_knights = []
    horseheads = []
    items = []  
    if current_lives > 0:
        player.lives = current_lives
        player.points = current_points
        create_map()
        play_music(sunset_riders_file_path)
    else:
        show_title_screen()
        
def check_tile_collision(character): 
    for tile in tiles:
        # If character rectangle collides with a tile rectangle, the tile is returned
        if character.colliderect(tile):
            return tile
    return None

def check_tile_collision_x(character): 
    tile = check_tile_collision(character)
    
    if tile is not None:
        if tile.image in (grass_tile_image, magic_tile_image, parapa_tile_image, parapa_tile_image2):
            if character.velocity_x < 0: # Error was moving left
                character.x = tile.x + tile.width # Position Error to the right of the tile
            elif character.velocity_x > 0: # Error was moving right
                character.x = tile.x - character.width # Position Error to the left of the tile
            character.velocity_x = 0

        elif tile.image in (swamp_tile_top_image, water_tile_top_image): # Pits
            # Do not adjust x if Error is near water or swamp, allow falling into pit logic
            character.velocity_x = 0

def check_tile_collision_y(character):
    for spider in spiders:
        if character == spider and spider.sinking:
            return
        
    for red_knight in red_knights:
        if character == red_knight and red_knight.sinking:
            return

    tile = check_tile_collision(character) 
    if tile is not None:
        # Check if the tile is a solid one (not swamp or water)
        if tile.image in (grass_tile_image, parapa_tile_image, parapa_tile_image2):
            if character.velocity_y < 0:  # Moving up
                character.y = tile.y + tile.height
                if character == player:
                    ouch_sound.play()

            elif character.velocity_y > 0:  # Falling down
                character.y = tile.y - character.height 
                character.jumping = False
            character.velocity_y = 0

        elif tile.image == magic_tile_image:
            if character.velocity_y < 0:  # Moving up
                character.y = tile.y + tile.height
                if character == player and tile.used == False:
                    items.append(Item(tile.x, tile.y-TILE_SIZE, rock_weapon))
                    tile.used = True
                    points_sound.play()
                    pygame.mixer.Channel(3).play(pygame.mixer.Sound(ouch_sound))
                else:
                    ouch_sound.play()

            elif character.velocity_y > 0:  # Falling down
                character.y = tile.y - character.height 
                character.jumping = False
            character.velocity_y = 0

        # Drowning logic for player
        if tile.image in (swamp_tile_top_image, water_tile_top_image) and character == player:
            pygame.mixer.Channel(1).play(pygame.mixer.Sound(evil_laugh_sound))
            player.dead = True
            player.lives -= 1
            player.drowning = True
            player.sinking = True
            player.weapon = False
            player.velocity_x = 0
            player.velocity_y = 0

            argh_sound.play()

            draw()
            pygame.display.update()

        # Drowning logic for spider
        for spider in spiders:
            if tile.image in (swamp_tile_top_image, water_tile_top_image) and character == spider:
                spider.dead = True
                spider.drowning = True
                spider.sinking = True
                spider.velocity_x = 0
                spider.velocity_y = 0

                draw()
                pygame.display.update()

        # Drowning logic for red knight
        for red_knight in red_knights:
            if tile.image in (swamp_tile_top_image, water_tile_top_image) and character == red_knight:
                red_knight.dead = True
                red_knight.drowning = True
                red_knight.sinking = True
                red_knight.velocity_x = 0
                red_knight.velocity_y = 0
                
                draw()
                pygame.display.update()

def drop_crystal(horsehead):
    items.append(Item(horsehead.x, horsehead.y, crystal))
    for horsehead in horseheads:
        if horsehead.direction == "left":
            items.append(Item(horsehead.x, horsehead.y, horsehead_upsidedown_left))
            player.points += 1000
            points_sound.play()
        else:
            items.append(Item(horsehead.x, horsehead.y, horsehead_upsidedown_right))
            player.points += 1000
            points_sound.play()

def drop_item(character):
    random_n = random.randint(1, 100)
    if 0 < random_n <= 5:
        items.append(Item(character.x, character.y, error_1up))
    elif 5 < random_n <= 15:
        items.append(Item(character.x, character.y, heart))
    else:
        for spider in spiders:
            if character == spider:
                items.append(Item(character.x, character.y, spider_right_upsidedown))
                player.points += 10
                points_sound.play()

        for bat in bats:
            if character == bat:
                items.append(Item(character.x, character.y, bat_upsidedown))
                player.points += 10
                points_sound.play()

        for red_knight in red_knights:
            if character == red_knight:
                items.append(Item(character.x, character.y, red_knight_upsidedown))
                player.points += 100
                points_sound.play()

        for horsehead in horseheads:
            if character == horsehead:
                if character.direction == "left":
                    items.append(Item(character.x, character.y, horsehead_upsidedown_left))
                    player.points += 1000
                    points_sound.play()
                else:
                    items.append(Item(character.x, character.y, horsehead_upsidedown_right))
                    player.points += 1000
                    points_sound.play()

def move_player_x(input_velocity):
    # Handle knockback first
    if player.knockback:
        current_time = pygame.time.get_ticks()
        if current_time - player.knockback_start_time >= player.knockback_duration:
            player.knockback = False
            if input_velocity == 0:
                player.walking = False
            # Exit, no movement needed
            return  
        else:
            if player.knockback_direction == "left":
                move_map_x(player.knockback_speed)
            elif player.knockback_direction == "right":
                move_map_x(-player.knockback_speed)
            # Still in knockback, don't process input
            return  

    # Only move on input if not in knockback (otherwise, move based on user input)
    if input_velocity != 0:
        move_map_x(input_velocity)
        tile = check_tile_collision(player)
        if tile is not None:
            move_map_x(-input_velocity)

def move_map_x(velocity_x):
    for tile in tiles:
        tile.x += velocity_x

    for spider in spiders:
        spider.start_x += velocity_x
        spider.x += velocity_x
        for slime in spider.slimes:
            slime.x += velocity_x

    for bat in bats:
        bat.start_x += velocity_x
        bat.x += velocity_x
        for poop in bat.poops:
            poop.x += velocity_x

    for item in items:
        item.x += velocity_x

    for wizard in wizards:
        wizard.x += velocity_x

    for red_knight in red_knights:
        red_knight.start_x += velocity_x
        red_knight.x += velocity_x

    for horsehead in horseheads:
        horsehead.start_x += velocity_x
        horsehead.x += velocity_x

    for door in doors:
        door.x += velocity_x

def move(): 
    global spiders, items, bats, red_knights, horseheads, wizards, tiles, doors

    # If spider sinking, apply downward movement
    for spider in spiders:
        if spider.sinking:
            spider.velocity_y = 0.9
            spider.velocity_y += 0.005
            spider.y += spider.velocity_y

    # If red_knight sinking, apply downward movement clean
    for red_knight in red_knights:
        if red_knight.sinking:
            red_knight.velocity_y = 0.9
            red_knight.velocity_y += 0.005
            red_knight.y += red_knight.velocity_y

    # If player sinking, apply downward movement points
    if player.sinking:
        player.velocity_y += 0.013
        player.y += player.velocity_y

        if player.y > GAME_HEIGHT - 80:
            player.sinking = False
            player.dead = False
            reset_game()

    # If player dying, apply slow downward movement to let animation show
    elif player.dying and not player.sinking:
        start_player_y = player.y 
        player.velocity_y += 0.005
        player.y += player.velocity_y

        if player.y >= start_player_y + 0.5:
            player.dying = False
            player.dead = False
            reset_game()
    else:
        check_tile_collision_x(player) 

        # y movement
        player.velocity_y += GRAVITY
        player.y += player.velocity_y

        check_tile_collision_y(player)

        if player.y + player.height > (GAME_HEIGHT-16) - player.height:
            player.y = (GAME_HEIGHT-16) - player.height
            player.jumping = False

        # Checking rock collisions with spiders
        for rock in player.rocks:
            rock.x += rock.velocity_x
            rock.y += rock.velocity_y
            for spider in spiders:
                if spider.health > 0 and not rock.used and rock.colliderect(spider):
                    rock.used = True
                    if not spider.guarding:
                        spider.health -= 1
                        if spider.health <= 0:
                            drop_item(spider)

            # Checking rock collision with bat
            for bat in bats:
                # Checking rock collision with poop
                for poop in bat.poops:
                    if poop.health > 0 and not rock.used and rock.colliderect(poop):
                        rock.used = True        
                        poop.health -= 1
                        if poop.health <= 0:
                            bat.poops.remove(poop)
                            player.points += 5
                if bat.health > 0 and not rock.used and rock.colliderect(bat):
                    rock.used = True
                    bat.health -= 1
                    points_sound.play()
                    if bat.health <= 0:
                        drop_item(bat)

            # Checking rock collision with red knights
            for red_knight in red_knights:
                if red_knight.health > 0 and not rock.used and rock.colliderect(red_knight):
                    metal_clank_sound.play()
                    rock.used = True
                    if red_knight.attacking:
                        pygame.mixer.Channel(4).play(pygame.mixer.Sound(points_sound))
                        red_knight.health -= 1
                        if red_knight.health <= 0:
                            drop_item(red_knight)

            # Checking rock collision with horseheads
            for horsehead in horseheads:
                horsehead_upper_half = pygame.Rect(horsehead.x, horsehead.y, horsehead.width, horsehead.height // 2)
                if horsehead.health > 0 and not rock.used and rock.colliderect(horsehead_upper_half):
                    metal_clank_sound.play()
                    rock.used = True
                    if horsehead.attacking:
                        pygame.mixer.Channel(4).play(pygame.mixer.Sound(points_sound))
                        horsehead.health -= 1
                        if horsehead.health <= 0:
                            drop_crystal(horsehead)
                            # Load Sunset Riders song then play it
                            play_music(sunset_riders_file_path)
                    
                elif horsehead.health > 0 and not rock.used and rock.colliderect(horsehead):
                    metal_clank_sound.play()
                    rock.used = True

        # List comprehension: Copies the list of rocks that are not used
        player.rocks = [rock for rock in player.rocks if not rock.used \
                        and rock.x + rock.width > 0 and rock.x < GAME_WIDTH]
        
        # Clean-up (y < z to delete enemies that are drowning/falling)
        bats = [bat for bat in bats if bat.health > 0]
        horseheads = [horsehead for horsehead in horseheads if horsehead.health > 0 and horsehead.y < 440]
        red_knights = [red_knight for red_knight in red_knights if red_knight.health > 0 and red_knight.y < 568]
        spiders = [spider for spider in spiders if spider.health > 0 and spider.y < 646] 
        wizards = [wizard for wizard in wizards if wizard.y < 700]

        # Enemy x and y movement
        # Spiders
        for spider in spiders:
            if abs(spider.x + spider.velocity_x - spider.start_x) >= spider.max_range_x:
                spider.velocity_x *= -1
            else:
                spider.x += spider.velocity_x
            if player.x < spider.x:
                spider.direction = "left"
            else:
                spider.direction = "right"
            
            spider.velocity_y += SPIDER_GRAVITY
            spider.y += spider.velocity_y 
            check_tile_collision_y(spider)

            # When colliding with spiders clean
            if not player.invincible and player.colliderect(spider):
                player.health -= 1
                ouch_sound.play()
                player.set_invincible()
                if player.x < spider.x:
                    player.start_knockback('left')
                else:
                    player.start_knockback('right')

            # Enemy slimes
            spider.set_sliming()
            for slime in spider.slimes:
                slime.x += slime.velocity_x
                check_tile_collision_x(slime)
                if not player.invincible and player.colliderect(slime):
                    slime.used = True
                    player.health -= 0.5
                    ouch_sound.play()
                    if slime.velocity_x < 0:
                        player.start_knockback('left')
                    else:
                        player.start_knockback('right')
                    player.set_invincible()

            # If the slime isn't used, and the slime is on screen, we keep it in the list
            spider.slimes = [slime for slime in spider.slimes if not slime.used \
                             and slime.x + slime.width > 0 and slime.x < GAME_WIDTH] 
        # Bats
        for bat in bats:  
            if abs(bat.x + bat.velocity_x - bat.start_x) >= bat.max_range_x:
                bat.velocity_x *= -1
            else:
                bat.x += bat.velocity_x

            if abs(bat.y + bat.velocity_y - bat.start_y) >= bat.max_range_y:
                bat.velocity_y *= -1
            else:
                bat.y += bat.velocity_y

            if not player.invincible and player.colliderect(bat):
                player.health -= 1
                player.set_invincible() 
                ouch_sound.play()
                if player.x < bat.x:
                    player.start_knockback('left')
                else:
                    player.start_knockback('right')
                
            # Enemy poops
            bat.set_pooping()
            for poop in bat.poops:
                poop.y += poop.velocity_y

                tile = check_tile_collision(poop)
                if tile is not None:
                    # Check if the tile is a solid one (not swamp or water)
                    if tile.image in (grass_tile_image, magic_tile_image):
                        poop.y = tile.y - poop.height     
                    
                if not player.invincible and player.colliderect(poop):
                    player.health -= 0.5
                    argh_sound.play()
                    poop.used = True
                    player.set_invincible()

            # If the poop isn't used, and the poop is on screen, we keep it in the list
            bat.poops = [poop for poop in bat.poops if not poop.used \
                             and poop.y + poop.height > 0 and poop.y < (GAME_HEIGHT - 46)]

        # Red knights
        for red_knight in red_knights:
            if abs(red_knight.x + red_knight.velocity_x - red_knight.start_x) >= red_knight.max_range_x:
                red_knight.velocity_x *= -1
            else:
                red_knight.x += red_knight.velocity_x
            if player.x < red_knight.x:
                red_knight.direction = "left"
            else:
                red_knight.direction = "right"

            red_knight.velocity_y += RED_KNIGHT_GRAVITY
            red_knight.y += red_knight.velocity_y 
            check_tile_collision_y(red_knight)

            # When colliding with red_knights
            red_knight.set_attacking()
            attack_rect = red_knight.get_attack_rect()
            if not player.invincible and player.colliderect(attack_rect):
                player.health -= 1
                pygame.mixer.Channel(2).play(pygame.mixer.Sound(ouch_sound))
                player.set_invincible()
                if player.x < red_knight.x:
                    player.start_knockback("left")
                else:
                    player.start_knockback("right")

        # Horseheads
        for horsehead in horseheads:
            if abs(horsehead.x + horsehead.velocity_x - horsehead.start_x) >= horsehead.max_range_x:
                horsehead.velocity_x *= -1
            else:
                horsehead.x += horsehead.velocity_x
            if player.x < horsehead.x:
                horsehead.direction = "left"
            else:
                horsehead.direction = "right"

            horsehead.velocity_y += RED_KNIGHT_GRAVITY
            horsehead.y += horsehead.velocity_y 
            check_tile_collision_y(horsehead)

            # When colliding with horseheads
            horsehead.set_attacking()
            attacking_rect = horsehead.get_attack_rect()
            if not player.invincible and player.colliderect(attacking_rect):
                player.health -= 1
                pygame.mixer.Channel(2).play(pygame.mixer.Sound(ouch_sound))
                player.set_invincible()
                if player.x < horsehead.x:
                    player.start_knockback("left")
                else:
                    player.start_knockback("right")

        # Doors
        for door in doors:
            door.velocity_y += DOOR_GRAVITY
            door.y += door.velocity_y 
            check_tile_collision_y(door)
            door.should_speak(player)

            # When colliding with doors knockback
            if player.colliderect(door):
                if player.x < door.x and player.crystal > 0:
                    show_end_screen()
                else:
                    player.x = door.x - player.width # Position Error to the left of the door points
                    player.start_knockback('left')
                    
        # Items 
        for item in items:
            item.velocity_y += GRAVITY
            item.y += item.velocity_y
            if item.image == bat_upsidedown and item.y > 636:
                item.used = True

            elif item.y > 584 and (item.image == red_knight_upsidedown or item.image == red_knight_upsidedown2):
                item.used = True

            elif item.y > 652 and (item.image == spider_left_upsidedown or item.image == spider_right_upsidedown):
                item.used = True

            elif item.y > 460 and (item.image == horsehead_upsidedown_left or item.image == horsehead_upsidedown_right):
                item.used = True

            elif item.image == heart:
                check_tile_collision_y(item)
                if player.colliderect(item):
                    item.used = True
                    player.health = min(player.health + 1, player.max_health)
                    collect_heart_sound.play()
                elif item.y > 668:
                    item.used = True

            elif item.image == error_1up: # fill
                check_tile_collision_y(item)
                if player.colliderect(item):
                    item.used = True
                    player.lives += 1
                    collect_heart_sound.play()
                elif item.y > 660:
                    item.used = True

            elif item.image == crystal:
                check_tile_collision_y(item)
                if player.colliderect(item):
                    item.used = True
                    player.crystal += 1
                    power_up.play()

            elif item.image == rock_weapon:
                check_tile_collision_y(item)
                if player.colliderect(item):
                    item.used = True
                    player.weapon = True
                    power_up.play()
    
        items = [item for item in items if not item.used]

        for wizard in wizards:
            wizard.velocity_y += RED_KNIGHT_GRAVITY
            wizard.y += wizard.velocity_y 
            check_tile_collision_y(wizard)
            wizard.should_speak(player)

        # Player logic when health is less than 0, player.dead
        if player.health <= 0 or player.y > (GAME_HEIGHT-16):
            pygame.mixer.Channel(5).play(pygame.mixer.Sound(ouch_sound))
            pygame.mixer.Channel(1).play(pygame.mixer.Sound(evil_laugh_sound))
            player.dead = True
            player.lives -= 1
            player.dying = True
            player.velocity_x = 0
            player.velocity_y = 0

            draw()
            pygame.display.update()
                   
        if player.lives < 0:
            pygame.mixer.Channel(1).play(pygame.mixer.Sound(evil_laugh_sound))
            reset_game()

# Draw world and player clean-up       
def draw():
    window.blit(background_forest_image, (0, 0))

    for tile in tiles:
        window.blit(tile.image, tile)

    player.update_image()
    # Blinking effect
    if not player.blinking:
        window.blit(player.image, player)
    else:
        current_time = pygame.time.get_ticks()

        # Toggle every 150 ms
        if current_time - player.last_blink_change_time >= 150:
            player.last_blink_change_time = current_time
            # Toggle visibility
            player.image_visible = not getattr(player, "image_visible", True)

        if getattr(player, "image_visible", True):
            window.blit(player.image, player)

    for rock in player.rocks:
        window.blit(rock.image, rock)

    for spider in spiders: 
        spider.update_image()    
        window.blit(spider.image, spider)
        for slime in spider.slimes:
            window.blit(slime.image, slime)

    for bat in bats:
        bat.update_image()
        window.blit(bat.image, bat)
        for poop in bat.poops:
            window.blit(poop.image, poop)

    for red_knight in red_knights:
        red_knight.update_image()
        window.blit(red_knight.image, red_knight)

    for horsehead in horseheads:
        horsehead.update_image()
        window.blit(horsehead.image, horsehead)

        if horsehead.should_show_healthbar(player):
            # Draws healthbar red and black
            pygame.draw.rect(window, "black", (TILE_SIZE + 30, TILE_SIZE*1.5, 40 * horsehead.max_health, 30))
            pygame.draw.rect(window, "red", (TILE_SIZE + 30, TILE_SIZE*1.5, 40 * horsehead.health, 30))
            # Draws white rectangles around the health containers in the health bar
            for i in range(9):
                pygame.draw.rect(window, "white", (TILE_SIZE + 30, TILE_SIZE*1.5, 40 * i, 30), width=4)
            
            pygame.draw.rect(window, "black", (17, TILE_SIZE*1.5, 80, 30))
            pygame.draw.rect(window, "white", (17, TILE_SIZE*1.5, 80, 30), width=4)

            health_text2 = font_text36.render("Horsy:", True, "red")
            health_text2_rect = health_text2.get_rect(center=(57, 112))
            window.blit(health_text2, health_text2_rect)

        elif horsehead.should_play_boss_music(player):
            play_music(intro_error_boss_file_path)
            
    for door in doors:
        door.update_image()
        window.blit(door.image, door)
        if door.should_speak(player):
            lore_text15 = font_text48.render("You need a crystal to pass through here.", True, YELLOW)
            lore_text15_rect = lore_text15.get_rect(center=(GAME_WIDTH // 2, 280))
            window.blit(lore_text15, lore_text15_rect)

    for item in items:
        window.blit(item.image, item)

    for wizard in wizards: 
        window.blit(wizard.image, wizard)
        if wizard.should_speak(player):
            lore_text4 = font_text48.render("Wise Wizard: You should turn back.", True, WHITE)
            lore_text4_rect = lore_text4.get_rect(center=(GAME_WIDTH // 2, 230))
            window.blit(lore_text4, lore_text4_rect)

            lore_text5 = font_text48.render("Ancient legends tell of powerful weapons hidden in the hills ...", True, WHITE)
            lore_text5_rect = lore_text5.get_rect(center=(GAME_WIDTH // 2, 280))
            window.blit(lore_text5, lore_text5_rect)

            lore_text6 = font_text48.render("Haven't you played Super Mario Bros. before???", True, WHITE)
            lore_text6_rect = lore_text6.get_rect(center=(GAME_WIDTH // 2, 330))
            window.blit(lore_text6, lore_text6_rect)
        
    # Draws healthbar red and black
    pygame.draw.rect(window, "black", (TILE_SIZE + 30, TILE_SIZE // 4, 40 * player.max_health, 30))
    pygame.draw.rect(window, "red", (TILE_SIZE + 30, TILE_SIZE // 4, 40 * player.health, 30))
    # Draws white rectangles around the health containers in the health bar
    for i in range(9):
        pygame.draw.rect(window, "white", (TILE_SIZE + 30, TILE_SIZE // 4, 40 * i, 30), width=4)
    
    pygame.draw.rect(window, "black", (17, TILE_SIZE // 4, 80, 30))
    pygame.draw.rect(window, "white", (17, TILE_SIZE // 4, 80, 30), width=4)

    health_text1 = font_text36.render("Error:", True, "purple")
    health_text1_rect = health_text1.get_rect(center=(56, 33))
    window.blit(health_text1, health_text1_rect)

    # Draws number of lives bar
    pygame.draw.rect(window, "black", (TILE_SIZE*6.95, TILE_SIZE // 4, 136, 30))
    pygame.draw.rect(window, "white", (TILE_SIZE*6.95, TILE_SIZE // 4, 136, 30), width=4)

    lives_text1 = font_text36.render("Errors: " + str(player.lives), True, "purple")
    lives_text1_rect = lives_text1.get_rect(center=(500, 33))
    window.blit(lives_text1, lives_text1_rect)

    # Draws points bar
    pygame.draw.rect(window, "black", (TILE_SIZE*9.5, TILE_SIZE // 4, 250, 30))
    pygame.draw.rect(window, "white", (TILE_SIZE*9.5, TILE_SIZE // 4, 250, 30), width=4)

    points_text1 = font_text36.render("Points: " + str(player.points), True, "purple")
    points_text1_rect = health_text1.get_rect(center=(650, 33))
    window.blit(points_text1, points_text1_rect)

    # Draws crystal bar
    pygame.draw.rect(window, "black", (TILE_SIZE*13.85, TILE_SIZE // 4, 180, 30))
    pygame.draw.rect(window, "white", (TILE_SIZE*13.85, TILE_SIZE // 4, 180, 30), width=4)

    crystal_text1 = font_text36.render("Crystals: " + str(player.crystal), True, "purple")
    crystal_text1_rect = crystal_text1.get_rect(center=(956, 33))
    window.blit(crystal_text1, crystal_text1_rect)

def show_end_screen():
    start_text2 = font_text48.render("Press any keyboard key or mouse button to restart the game.", True, RED)
    start_text2_rect = start_text2.get_rect(center=(GAME_WIDTH // 2, 150))
    lore_text8 = font_text48.render("Thank you for playing The Adventure of Error demo!", True, WHITE)
    lore_text8_rect = lore_text8.get_rect(center=(GAME_WIDTH // 2, 40))
    lore_text9 = font_text48.render("Support Kristian Emanuelsen for more AoE in the future.", True, WHITE)
    lore_text9_rect = lore_text9.get_rect(center=(GAME_WIDTH // 2, 95))

    # List of glitter (adding a dictionary for each list element glitter)
    glitters = []  
    
    running = True
    while running:
        clock.tick(60)
        now = pygame.time.get_ticks()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
    
            # Starts game if mouse-button or key is pressed
            elif event.type in [pygame.MOUSEBUTTONDOWN, pygame.KEYDOWN]:
                pygame.mixer.music.stop() 
                window.fill(BLACK)
                running = False
                global player, tiles, spiders, bats, red_knights, horseheads, items, wizards, doors
                player = Player()
                tiles = []
                doors = []
                spiders = []
                bats = []
                wizards = []
                red_knights = []
                horseheads = []
                items = []  
                show_title_screen()

        # Occasionally add a new glitter
        range1 = range(0, 361)
        range2 = range(870, 1281)
        combined_range_list = list(range1) + list(range2)

        
        glitters.append({
            'x': random.choice(combined_range_list),
            'y': random.randint(170, 695),
            'size': 4,
            'base_size': 8,
            'opacity': 255,
            'age': 0,
            'lifetime': 500 + random.randint(0, 1500),  # Lifetime between 0.5–2s
            'birth_time': now
        })

        # Update glitter
        updated_glitters = []
        for glitter in glitters:
            age = now - glitter['birth_time']
            if age >= glitter['lifetime']:
                # Skip dead stars
                continue  

            # Twinkle effect: size oscillates with time
            glitter['size'] = glitter['base_size'] + 1 * (math.sin(age / 40) + 1) / 2

            # Fade out: reduce opacity gradually
            glitter['opacity'] = max(0, 255 - int(255 * (age / glitter['lifetime'])))
            updated_glitters.append(glitter)

        # Remove dead stars
        glitters = updated_glitters
        window.fill(BLACK)
        window.blit(error_end_image2, (320, 204))

        # Draw stars
        for glitter in glitters:
            glitter_surface = create_glitter_surface(int(glitter['size']), int(glitter['opacity']))
            window.blit(glitter_surface, (glitter['x'], glitter['y']))

        window.blit(start_text2, start_text2_rect)
        window.blit(lore_text8, lore_text8_rect)
        window.blit(lore_text9, lore_text9_rect)

        pygame.display.flip()
    
def show_title_screen():
    # Loads theme song music included in the folder then plays it
    play_music(intro_error_file_path)
    start_text1 = font_text48.render("Press any key to start", True, RED)
    start_text1_rect = start_text1.get_rect(center=(GAME_WIDTH // 2, 158))

    lore_text1 = font_text48.render("After eavesdropping on Impa and Link,", True, WHITE)
    lore_text1_rect = lore_text1.get_rect(center=(GAME_WIDTH // 2, 25))
    lore_text2 = font_text48.render("Error knows how to awaken his secret love Princess Zelda!", True, WHITE)
    lore_text2_rect = lore_text2.get_rect(center=(GAME_WIDTH // 2, 70))
    lore_text3 = font_text48.render("Error set out on his most ambitious quest yet...", True, WHITE)
    lore_text3_rect = lore_text3.get_rect(center=(GAME_WIDTH // 2, 118))

    shadow_lore_text1 = font_text48.render("After eavesdropping on Impa and Link,", True, AQUA)
    shadow_lore_text1_rect = shadow_lore_text1.get_rect(center=(GAME_WIDTH // 2 - 2, 27))

    shadow_lore_text2 = font_text48.render("Error knows how to awaken his secret love Princess Zelda!", True, AQUA)
    shadow_lore_text2_rect = shadow_lore_text2.get_rect(center=(GAME_WIDTH // 2 - 2, 72))

    shadow_lore_text3 = font_text48.render("Error set out on his most ambitious quest yet...", True, AQUA)
    shadow_lore_text3_rect = shadow_lore_text3.get_rect(center=(GAME_WIDTH // 2 - 2, 120))

    current_error_image = error_pondering1
    switch_interval = 240  # milliseconds
    last_switch_time = pygame.time.get_ticks()

    # List of stars (adding a dictionary for each list element star)
    stars = []  

    running = True
    while running:
        clock.tick(60)
        now = pygame.time.get_ticks()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
    
            # Starts game if any keyboard key, mouse button, or controller input is pressed
            elif event.type in [
                pygame.MOUSEBUTTONDOWN,
                pygame.KEYDOWN,
                pygame.JOYBUTTONDOWN,
                pygame.JOYHATMOTION,
                pygame.JOYAXISMOTION
            ]:
                start_game()

        # Alternate error_pondering image every 250 ms
        if now - last_switch_time >= switch_interval:
            current_error_image = error_pondering2 if current_error_image == error_pondering1 else error_pondering1
            last_switch_time = now

        # Occasionally add a new star
        if random.randint(0, 5) == 0:  # Roughly once every few frames
            stars.append({
                'x': random.randint(0, GAME_WIDTH - 90),
                'y': random.randint(0, 307),
                'size': 4,
                'base_size': 4,
                'opacity': 255,
                'age': 0,
                'lifetime': 500 + random.randint(0, 1500),  # Lifetime between 0.5–2s
                'birth_time': now
            })

        # Update stars
        updated_stars = []
        for star in stars:
            age = now - star['birth_time']
            if age >= star['lifetime']:
                # Skip dead stars
                continue  

            # Twinkle effect: size oscillates with time
            star['size'] = star['base_size'] + 1 * (math.sin(age / 40) + 1) / 2

            # Fade out: reduce opacity gradually
            star['opacity'] = max(0, 255 - int(255 * (age / star['lifetime'])))

            updated_stars.append(star)

        # Remove dead stars
        stars = updated_stars  

        # Draw background and UI
        window.blit(title_image, (0, 0))

        # Draw stars
        for star in stars:
            star_surface = create_star_surface(int(star['size']), int(star['opacity']))
            window.blit(star_surface, (star['x'], star['y']))

        # Draw title texts and error pondering images
        window.blit(current_error_image, (750, 390))

        window.blit(start_text1, start_text1_rect)

        window.blit(shadow_lore_text1, shadow_lore_text1_rect)
        window.blit(shadow_lore_text2, shadow_lore_text2_rect)
        window.blit(shadow_lore_text3, shadow_lore_text3_rect)
        window.blit(lore_text1, lore_text1_rect)
        window.blit(lore_text2, lore_text2_rect)
        window.blit(lore_text3, lore_text3_rect)
        
        pygame.display.flip()
     
def start_game():
    # Stop music Intro Error
    pygame.mixer.music.stop() 

    # Load Sunset Riders song then play it
    play_music(sunset_riders_file_path)
    create_map()

    # Main Game Loop
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: 
                pygame.quit()
                sys.exit()

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_x or event.key == pygame.K_SPACE:
                    player.set_throwing()
                    
            elif event.type == pygame.KEYUP:
                if event.key == pygame.K_RIGHT or event.key == pygame.K_d or event.key == pygame.K_LEFT or event.key == pygame.K_a:
                    player.walking = False 

            # --- Controller Events ---
            elif event.type == pygame.JOYBUTTONDOWN:
                # X or A button pressed
                if event.button == 0 or event.button == 1 or event.button == 3:  # A or B or Y button
                    if not player.jumping and not player.dead:
                        player.velocity_y = PLAYER_VELOCITY_Y
                        jump_sound.play()
                        player.jumping = True
                elif event.button == 2:  # X 
                    player.set_throwing()

            elif event.type == pygame.JOYHATMOTION:
                # D-pad moved (left/right)
                hat_x, hat_y = event.value
                if hat_x == -1:
                    player.direction = "left"
                    player.walking = True
                    input_velocity = PLAYER_VELOCITY_X
                elif hat_x == 1:
                    player.direction = "right"
                    player.walking = True
                    input_velocity = -PLAYER_VELOCITY_X
                else:
                    player.walking = False
                    input_velocity = 0

            if event.type == INVINCIBLE_END:
                player.invincible = False
                player.blinking = False
            elif event.type == THROWING_END:
                player.throwing = False

        # Enabling continous movement for the player holdig down keys    
        keys = pygame.key.get_pressed()
        
        if (keys[pygame.K_UP] or keys[pygame.K_w]) and not player.jumping and not player.dead:
            player.velocity_y = PLAYER_VELOCITY_Y
            jump_sound.play()
            player.jumping = True

        # Determine horizontal input velocity
        input_velocity = 0
        if not player.dead:
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                input_velocity = PLAYER_VELOCITY_X
                player.direction = "left"
            elif keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                input_velocity = -PLAYER_VELOCITY_X
                player.direction = "right"

        # --- Controller D-pad polling (so player can hold it down) and analog stick ---
        if not player.dead and joysticks:
            for j in joysticks:
                # D-pad
                hat_x, _ = j.get_hat(0)

                # Analog stick (axis 0 = horizontal)
                axis_x = j.get_axis(0)
                deadzone = 0.6  # prevent drift
                if abs(axis_x) < deadzone:
                    axis_x = 0

                # Decide direction priority: analog stick > D-pad if both used
                if axis_x < -deadzone:
                    input_velocity = PLAYER_VELOCITY_X
                    player.direction = "left"
                    player.walking = True
                elif axis_x > deadzone:
                    input_velocity = -PLAYER_VELOCITY_X
                    player.direction = "right"
                    player.walking = True
                elif hat_x != 0:
                    # fallback to D-pad
                    input_velocity = -PLAYER_VELOCITY_X if hat_x > 0 else PLAYER_VELOCITY_X
                    player.direction = "right" if hat_x > 0 else "left"
                    player.walking = True
                else:
                    player.walking = False

        # Determine if player is walking
        player.walking = input_velocity != 0

        # Always call move_player_x, even when input_velocity is 0
        move_player_x(input_velocity)
        
        move()   
        draw()
        pygame.display.update()
        
        # Updating 60 frames per second (fps) player.dead ganon
        clock.tick(60) 

show_title_screen()
