#Pygame

import pygame as pg

#Heights, Widths, & More !

WIDTH = 1024
HEIGHT = 768
TITLE = "Blocky Fighters (WIP)"
TILESIZE = 32
FPS = 60

#Colors

Bg_Color = (255, 50, 50)
Greenscreen = (15, 255, 0)
Red = (255, 0, 0)
Pumpkin_Orange = (255, 117, 24)
Orange = (255, 165, 0)
Yellow = (255, 255, 0)
Green = (50, 255, 50)
Blue = (50, 50, 255)
Purple = (169, 0, 248)
Black = (0, 0, 0)
White = (255,255,255)

class RainbowColor:
    #Able to call the class like a function
    def __call__(self):
        color = pg.Color(0)
        #Simple rainbow color loop
        color.hsva = (pg.time.get_ticks() / 10 % 360, 100, 100, 100)
        return color

Rainbow = RainbowColor()

#Player Settings:

#Player Stats
# PLAYER_SPEED = 300
PLAYER_SPEED = 1
PLAYER_FRICTION = -0.1
PLAYER_MAX_HEALTH = 30

PLAYER_WIDTH = 260 * .75

#Player Hitbox Size
PLAYER_HIT_RECT = pg.Rect(0, 0, PLAYER_WIDTH * .6, PLAYER_WIDTH * .4)

#Enemy Settings:

ENEMY_SPEED = 300
ENEMY_HIT_RECT = pg.Rect(0, 0, TILESIZE * 2, TILESIZE * 2.75)
ENEMY_HEALTH = 10

#Solar Saucer Attack
SOLAR_SAUCER_SHOT_COOLDOWN = 2.0
SOLAR_SAUCER_PROJECTILE_SPEED = 500
SOLAR_SAUCER_HEALTH = 20
SOLAR_SAUCER_PROJECTILE_DAMAGE = 1

#Boss Settings:

BOSS_WAVE = 5
BOSS_MAX_HEALTH = 500
BOSS_WIDTH = 520 * 1.5

#Boss Hitbox Size
BOSS_HIT_RECT_WIDTH_RATIO = 0.75
BOSS_HIT_RECT_HEIGHT_RATIO = 0.75

#Boss Attack Stuff:
BOSS_AIMED_ATTACK_COOLDOWN = 1.5
#Radial Attack Settings
BOSS_RADIAL_ATTACK_COOLDOWN = 4.0
BOSS_RADIAL_INITIAL_DELAY = 2.0

#Boss Death Animation
BOSS_DEATH_DURATION = 12
BOSS_DEATH_SPEED = 25
BOSS_DEATH_BURST_INTERVAL = 0.1

#Boss Intro
BOSS_INTRO_SPEED = 300
BOSS_INTRO_START_OFFSET = 300
BOSS_TARGET_OFFSET = 200

#Boss Projectile Stuff
BOSS_AIMED_PROJECTILE_SPEED = 300 * 1.5
BOSS_RADIAL_PROJECTILE_SPEED = 240 * 2
BOSS_AIMED_PROJECTILE_DAMAGE = 2
BOSS_RADIAL_PROJECTILE_DAMAGE = 1
BOSS_PROJECTILE_SIZE = 18

#Boss Missile Attack
BOSS_MISSILE_INITIAL_DELAY = 4.0
BOSS_MISSILE_ATTACK_COOLDOWN = 8.0
BOSS_MISSILE_SPEED = 420 * 2
BOSS_MISSILE_DAMAGE = 2
BOSS_MISSILE_LANE_RATIOS = (0.12, 0.5, 0.88)
BOSS_MISSILE_WIDTH = 108
BOSS_MISSILE_HEIGHT = 42
BOSS_MISSILE_TRAIL_INTERVAL = 0.06