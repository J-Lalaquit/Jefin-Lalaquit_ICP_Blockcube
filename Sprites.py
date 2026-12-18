import pygame as pg
from pygame.sprite import Sprite
from Settings import *
from Utills import *
from os import path

from random import randint
from math import cos, sin, pi

vec = pg.math.Vector2

# create player class with Sprite as super Class

def collide_hit_rect(one, two):
    return one.hit_rect.colliderect(two.rect)

#Checks for collisons on x and y axis
def collide_with_walls(sprite, group, dir):
    if dir == 'x':

        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            if hits[0].rect.centerx > sprite.hit_rect.centerx:
                sprite.pos.x = hits[0].rect.left - sprite.hit_rect.width / 2
            if hits[0].rect.centerx < sprite.hit_rect.centerx:
                sprite.pos.x = hits[0].rect.right + sprite.hit_rect.width / 2 
            sprite.vel.x = 0
            sprite.hit_rect.centerx = sprite.pos.x
            return True
        
    if dir == 'y':

        hits = pg.sprite.spritecollide(sprite, group, False, collide_hit_rect)
        if hits:
            if hits[0].rect.centery > sprite.hit_rect.centery:
                sprite.pos.y = hits[0].rect.top - sprite.hit_rect.height / 2
            if hits[0].rect.centery < sprite.hit_rect.centery:
                sprite.pos.y = hits[0].rect.bottom + sprite.hit_rect.height / 2 
            sprite.vel.y = 0
            sprite.hit_rect.centery = sprite.pos.y

def collect_projectile_hits(target, projectiles, collided):
    # Keep projectiles alive during the check so lasers can pierce
    hits = pg.sprite.spritecollide(target, projectiles, False, collided)

    #Ignore laser bolts that have already damaged the target
    hits = [
        projectile for projectile in hits
        if not projectile.laser or target not in projectile.hit_targets
    ]
    for projectile in hits:
        if projectile.laser:
            #Records this target so the bolt doesn't re-hit the target
            projectile.hit_targets.add(target)
        else:
            #Non-laser projectiles still kill on impact
            projectile.kill()
    return hits

#Player Class
class Player(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        self.game = game
        # this provides us wtih raster images
        self.spritesheet = SpriteSheet(path.join(self.game.img_dir, "Blocky-Spritesheet.png"))
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image = self.spritesheet.get_image(0, 0, 378, 260)
        self.image = pg.transform.scale(self.image, (TILESIZE, TILESIZE))
        # corner_color = self.image.get_at((0,0))
        # print(f"corner color: {corner_color}")
        # self.image.set_colorkey(Black)
        # self.image.fill(White)
        self.rect = self.image.get_rect()
        #player motion attributes:
        # self.vx, self.vy = 0,0
        self.vel = vec(0,0)
        self.accel = (0,0)
        self.pos = vec(x,y) * TILESIZE
        self.hit_rect = PLAYER_HIT_RECT.copy()
        self.current_frame = 0
        self.last_update = 0
        # The states of the player
        self.jumping = False
        self.moving = False
        # self.cofric = -0.1
        self.coins = 0
        self.max_health = PLAYER_MAX_HEALTH
        self.health = self.max_health
        self.Iframe_cooldown = 1.0
        self.Iframes = 0.0
        # Projectile stuff
        self.proj_color = Yellow
        self.effect_color = Yellow
        self.proj_damage = 1
        self.laser_mode = False
        self.homing_shots = False
        self.shoot_cooldown = 100
        self.last_shot = pg.time.get_ticks() - self.shoot_cooldown
        #Laser sound cooldown stuff so that the laser sound doesn't play too often when the player is holding down the shoot button
        self.laser_sound_cooldown = 500 # miliseconds btw
        self.last_laser_sound = -self.laser_sound_cooldown
        #Smoke and particle stuff:
        self.smoke_timer = 0
        self.smoke_direction = vec(1, 0)
        #Player instantiated:
        print("player instance created")
        self.load_images()

    #gets player inputs
    def get_keys(self):
        # self.vel = vec(0,0)
        # self.vx, self.vy = 0,0
        keys = pg.key.get_pressed()

        if keys[pg.K_a]:
            # self.vel.x = -PLAYER_SPEED
            self.accel.x = -PLAYER_SPEED

        if keys[pg.K_d]:
            # self.vel.x = PLAYER_SPEED
            self.accel.x = PLAYER_SPEED

        if keys[pg.K_w]:
            # self.vel.y = -PLAYER_SPEED
            self.accel.y = -PLAYER_SPEED

        if keys[pg.K_s]:
            # self.vel.y = PLAYER_SPEED
            self.accel.y = PLAYER_SPEED

        if keys[pg.K_LSHIFT]:

            now = pg.time.get_ticks()
            #Checks if the time since the last shot is greater than or equal to the shoot cooldown
            if now - self.last_shot >= self.shoot_cooldown:
                self.shoot()
                self.last_shot = now

    def shoot(self):
        x = self.hit_rect.centerx + 75
        y = self.hit_rect.centery + 20
        velocity = vec(16, 0) if self.laser_mode else vec(10, 0)

        Projectile(
            self.game, x, y, TILESIZE/2, TILESIZE/6, velocity,
            self.proj_color, self.proj_damage, self.homing_shots,
            laser=self.laser_mode)
        ShootStarEffect(self.game, x, y, self.effect_color)
        if self.laser_mode:
            now = pg.time.get_ticks()
            if now - self.last_laser_sound >= self.laser_sound_cooldown:
                self.game.laser_shoot_snd.play()
                self.last_laser_sound = now
        else:
            self.game.projshot02_snd.play()
    def jump(self):
        pass

    #Does player anims
    def load_images(self):
        player_width = PLAYER_WIDTH
        player_size = (player_width, round(player_width * 260/378))

        self.idle_frames = [self.spritesheet.get_image(row * 378, col * 260, 378, 260)
                            for col in range(6)
                            for row in range(4)]
        self.idle_frames = [pg.transform.scale(frame, player_size) for frame in self.idle_frames]

    def animate(self):
        now = pg.time.get_ticks()
        if not self.jumping and not self.moving:
            if now - self.last_update > 42:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                bottom = self.rect.bottom
                self.image = self.idle_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
        elif self.moving:
            if now - self.last_update > 42:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.moving_frames)
                bottom = self.rect.bottom
                self.image = self.moving_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom

    #Updates player inputs and animations also collison :/        
    def update(self):
        self.accel = vec(0,0)
        self.get_keys()
        #Physics code
        self.accel.x += self.vel.x * PLAYER_FRICTION
        self.accel.y += self.vel.y * PLAYER_FRICTION
        self.vel += self.accel
        self.animate()
        self.rect.center = self.pos
        self.hit_rect.center = self.pos
        # Move and resolve one axis at a time so wall hits don't push the player sideways.
        self.pos.x += self.vel.x + 0.5 * self.accel.x
        self.hit_rect.centerx = self.pos.x
        collide_with_walls(self, self.game.all_walls, 'x')
        self.pos.y += self.vel.y + 0.5 * self.accel.y
        self.hit_rect.centery = self.pos.y
        collide_with_walls(self, self.game.all_walls, 'y')
        self.rect.center = self.hit_rect.center

        # Collect Code
        collect = pg.sprite.spritecollide(self, self.game.all_coins, True, collide_hit_rect)
        if collect:
            #updates player's coins and score
            self.coins += 1
            self.game.score += 1
            #Play's coin pickup sound
            self.game.pickupcoin_snd.play()
            print(f"I have {self.coins} coins")

            #Spawns partickles when coin is collected
            for i in range(50): #changing the value in range changes how many partickles fly out
                Particle(self.game, collect[0].pos.x, collect[0].pos.y, Yellow)
                collect[0].kill()

        # Powerup collecion code
        powerups = pg.sprite.spritecollide(self, self.game.all_powerups, True, collide_hit_rect)
        # For each powerup collected, change the player's projectile color and damage based on the variant
        for powerup in powerups:
            #Laser powerup makes the projectile red and decreases the shot cooldown
            if powerup.variant == 'Laser_Powerup':
                self.proj_color = Red
                self.laser_mode = True
                self.proj_damage = 1
                self.shoot_cooldown = 50
                self.homing_shots = False
                self.particle_color = Red
                self.effect_color = Red
            #Strength powerup makes the projectile green and increases the damage to 2 and increases the shot cooldown
            elif powerup.variant == 'Strength_Powerup':
                self.proj_color = Purple
                self.proj_damage = 2
                self.laser_mode = False
                self.shoot_cooldown = 150
                self.homing_shots = False
                self.particle_color = Purple
                self.effect_color = Purple
            #Homing Projectile makes the projectile orange and tracks towards the enemy.
            elif powerup.variant == 'Homing_Powerup':
                self.proj_color = Orange
                self.homing_shots = True
                self.proj_damage = 1
                self.laser_mode = False
                self.shoot_cooldown = 100
                self.particle_color = Pumpkin_Orange
                self.effect_color = Orange
            else:
                continue

            self.game.collectpowerup_snd.play()

            for i in range(100): #changing the value in range changes how many partickles fly out
                Particle(self.game, powerup.pos.x, powerup.pos.y, self.particle_color)
            powerup.kill()

        #Makes sure the Iframe timer doesnt go beow zero and decreases the Iframe timer by the delta time
        self.Iframes = max(0.0, self.Iframes - self.game.dt)
        touching_enemy = any(self.hit_rect.colliderect(enemy.hit_rect) for enemy in self.game.all_enemys)
        touching_boss = any(self.hit_rect.colliderect(boss.hit_rect) for boss in self.game.all_bosses)

        if (touching_enemy or touching_boss) and self.Iframes <= 0 and self.health > 0:
            #Makes sure the player can't go below 0 health
            self.health = max(0, self.health - 1)
            self.Iframes = self.Iframe_cooldown

        boss_projectile_hits = pg.sprite.spritecollide(self, self.game.all_boss_projectiles, True, collide_hit_rect)
        if boss_projectile_hits and self.Iframes <= 0 and self.health > 0:
            damage = sum(projectile.damage for projectile in boss_projectile_hits)
            self.health = max(0, self.health - damage)
            self.Iframes = self.Iframe_cooldown

        #Smoke effect code
        self.smoke_timer += self.game.dt
        #Checks if the smoke timer is greater than or equal to 0.045 seconds, if it is then it will create a smoke effect and reset the smoke timer
        if self.smoke_timer >= 0.05:
            self.smoke_timer -= 0.075
            # Keep the smoke direction fixed behind the player, even while backing up.
            direction = self.smoke_direction
            #half_extent is the distance from the center of the player to the edge of the player in the direction of the smoke
            half_extent = (abs(direction.x) * self.rect.width / 2 + abs(direction.y) * self.rect.height / 2)
            offset = half_extent - 50
            player_velocity = self.vel / max(self.game.dt, 0.001)
            SmokeEffect(self.game, 
                        self.rect.centerx - direction.x * offset,
                        self.rect.centery - direction.y * offset,
                        direction,
                        player_velocity,
                        )

        tiles_touched = pg.sprite.spritecollide(self, self.game.all_tiles, False)
        #Teleporter code: If the player touches a tile with the variant 'teleporter' then it will load the next level based on the current level
        if any(tile.variant == 'teleporter' for tile in tiles_touched):
            level_links = {'level1.txt': 'The_Sea.txt', 
                           'The_Sea.txt': 'level3.txt',
                           'level3.txt': 'level1.txt'}
            self.game.next_level = level_links.get(self.game.current_level)

#Smoke Effect class
#Mostly copied from the ExplosionEffect class
class SmokeEffect(Sprite):
    def __init__(self, game, x, y, direction, player_velocity):
        self.groups = game.all_smoke_effects
        Sprite.__init__(self, self.groups)
        self.game = game
        self.pos = vec(x, y)
        backward_speed = max(0, -player_velocity.dot(direction))
        # Adds some random variation to the smoke speed and direction
        self.vel = -direction * (300 + backward_speed) + vec(randint(-12, 12), randint(-24, 24))
        self.age = 0
        self.duration = 1
        self.max_size = randint(68, 128)

        self.og_image = pg.Surface((32, 32), pg.SRCALPHA)
        pg.draw.circle(self.og_image, (155, 155, 155, 180), (12, 19), 10)
        # pg.draw.circle(self.og_image, (185, 185, 185, 115), (19, 17), 10)
        # pg.draw.circle(self.og_image, (170, 170, 170, 120), (15, 11), 8)
        self.image = self.og_image
        self.rect = self.image.get_rect(center=(x, y))

    def update(self):
        self.age += self.game.dt
        if self.age >= self.duration:
            self.kill()
            return

        #copied the code from the ExplosionEffect class to make the smoke effect grow and fade out over time
        progress = self.age / self.duration
        size = round(22 + (self.max_size - 22) * min(progress * 1.5, 1))
        self.image = pg.transform.smoothscale(self.og_image, (size, size))
        self.image.set_alpha(round(180 * (1 - progress) ** 1.5))
        self.pos += self.vel * self.game.dt
        self.rect = self.image.get_rect(center=(round(self.pos.x), round(self.pos.y)))

#Enemy Class
#Copied all the code from the Player class but changed some stuff
class Enemy(Sprite):
    #Added a flag to to turn off or on wall collisons for enemies
    collides_with_walls = True

    #Asked ChatGPT to help fix the game lagging issue when multiple enemies spawned. It sugested caching the idle frames so they aren't loaded multiple times for each enemy. I used the prompt: "In pygame, how can I fix the game lagging issue when multiple enemies are spawned?" to get this code.
    #Created a variable to cache the idle frames so that they are not loaded multiple times for each enemy
    idle_frames_cache = {}

    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_enemys
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE), pg.SRCALPHA)
        self.rect = self.image.get_rect()
        # self.vx, self.vy = 0,0
        self.speed = 250 # speed of the enemy
        self.vel = vec(0,0)
        self.pos = vec(x, y)
        self.hit_rect = ENEMY_HIT_RECT.copy()
        self.hit_rect.center = self.pos
        self.current_frame = 0
        self.last_update = 0
        self.health = ENEMY_HEALTH
        self.entered_screen = False
        # Flash effect stuff
        self.hit_flash_duration = 0.05
        self.hit_flash_timer = 0
        # The states of the enemy
        self.jumping = False
        self.moving = False
        print("enemy instance created")
        self.load_images()

    #Does Enenmy anims
    def load_images(self):
        self.enemy_width = TILESIZE * 4
        self.enemy_size = (self.enemy_width, round(self.enemy_width * 260 / 378))
        spritesheet_path = path.join(self.game.img_dir, "Chomp-Copter-Spritesheet.png")

        if spritesheet_path not in self.idle_frames_cache:
            self.spritesheet = SpriteSheet(spritesheet_path)
            frames = [
                self.spritesheet.get_image(row * 378, col * 260, 378, 260)
                for col in range(3)
                for row in range(4)
            ]
            
            self.idle_frames_cache[spritesheet_path] = [
                pg.transform.scale(frame, self.enemy_size) for frame in frames]

        self.idle_frames = self.idle_frames_cache[spritesheet_path]
        self.image = self.idle_frames[0]
        self.rect = self.image.get_rect(center=self.pos)
    def animate(self):
        now = pg.time.get_ticks()
        if not self.jumping and not self.moving:
            if now - self.last_update > 42:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.idle_frames)
                bottom = self.rect.bottom
                self.image = self.idle_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom
        elif self.moving:
            if now - self.last_update > 42:
                self.last_update = now
                self.current_frame = (self.current_frame + 1) % len(self.moving_frames)
                bottom = self.rect.bottom
                self.image = self.moving_frames[self.current_frame]
                self.rect = self.image.get_rect()
                self.rect.bottom = bottom

    def update_hit_flash(self):
        self.hit_flash_timer = max(0, self.hit_flash_timer - self.game.dt)
        frame = self.idle_frames[self.current_frame]
        if self.hit_flash_timer > 0:
            self.image = frame.copy()
            self.image.fill(White, special_flags=pg.BLEND_RGB_MAX)
            self.image.set_alpha(200) #Makes the flash a tiny bit transparent
        else:
            self.image = frame

    #Makes the enemy chase the player
    def follow(self, obj):
        Direction = vec(obj.rect.centerx - self.rect.centerx, obj.rect.centery - self.rect.centery)
        if Direction.length() > 0:
            Direction = Direction.normalize()
        self.vel = Direction

    def move(self):
        self.follow(self.game.player)
        self.pos += self.vel * self.speed * self.game.dt

    #Updates enemy pos, chasing, and collsion        
    def update(self):
        self.animate()
        self.update_hit_flash()
        self.move()
        self.hit_rect.center = self.pos
        self.rect.center = self.pos

        if (
            self.rect.left >= 0 and self.rect.right <= WIDTH
            and self.rect.top >= 0 and self.rect.bottom <= HEIGHT):
            self.entered_screen = True
        
        #Lets enemies pass the boundary wall while entering
        #Checks wall collisions only when inside the arena
        if self.collides_with_walls and self.entered_screen:
            self.hit_rect.centerx = self.pos.x
            collide_with_walls(self, self.game.all_walls, 'x')
            self.hit_rect.centery = self.pos.y
            collide_with_walls(self, self.game.all_walls, 'y')

        self.rect.center = self.hit_rect.center

        #Copied the code from the player class to make the enemy die when hit by a projectile
        hits = collect_projectile_hits(self, self.game.all_projectiles, collide_hit_rect)
        if hits:
            print(f"Enemy hit by projectile. Health: {self.health}")
            self.hit_flash_timer = self.hit_flash_duration
            #Decreases the health of the enemy by the number of hits it took
            self.health -= sum(projectile.damage for projectile in hits)
            #If the health of the enemy is less than or equal to 0 then it will die and play the death sound
            if self.health <= 0:
                self.health = 0
                self.game.enemydeath03_snd.play()
                self.explosion = ExplosionEffect(self.game, self.rect.centerx, self.rect.centery)
                self.game.enemies_defeated += 1

                #Has a chance to spawn a random powerup once an enmey dies
                if randint(1, 4) == 1:
                    powerup_variants = ('Homing_Powerup',
                                        'Strength_Powerup',
                                        'Laser_Powerup',)
                    PowerUps(self.game, self.pos.x / TILESIZE, self.pos.y / TILESIZE,
                             powerup_variants[randint(0, len(powerup_variants) - 1)],)
                    
                self.kill()

class Parahound(Enemy):
    collides_with_walls = False
    idle_frames_cache = {}

    def __init__(self, game, x, y):
        super().__init__(game, x, y)
        self.speed = PARAHOUND_SPEED
        self.health = PARAHOUND_HEALTH
        self.shot_timer = 0.0
        # self.hit_rect = PARHOUND_HIT_RECT

    def load_images(self):
        self.enemy_width = TILESIZE * 6
        self.enemy_size = (self.enemy_width, round(self.enemy_width * 260 / 378))
        spritesheet_path = path.join(self.game.img_dir, "Parahound-Spritesheet.png")

        if spritesheet_path not in self.idle_frames_cache:
            spritesheet = SpriteSheet(spritesheet_path)
            frames = [
                spritesheet.get_image(col * 378, row * 260, 378, 260)
                for row in range(6)
                for col in range(4)
            ]
            self.idle_frames_cache[spritesheet_path] = [
                pg.transform.scale(frame, self.enemy_size) for frame in frames]

        self.idle_frames = self.idle_frames_cache[spritesheet_path]
        self.image = self.idle_frames[0]
        self.rect = self.image.get_rect(center=self.pos)

    def move(self):
        self.pos.y += self.speed * self.game.dt

    def update(self):
        super().update()
        if not self.alive():
            return

        if self.rect.top < HEIGHT and self.rect.bottom > 0:
            self.shot_timer += self.game.dt
            if self.shot_timer >= PARAHOUND_SHOT_COOLDOWN:
                self.shoot()
                self.shot_timer = 0.0

        if self.rect.top >= HEIGHT:
            self.kill()

    def shoot(self):
        mouth = vec(self.rect.left + self.rect.width * 0.2,
                    self.rect.centery + self.rect.height * 0.08)
        direction = vec(self.game.player.rect.center) - mouth
        if direction.length_squared() == 0:
            direction = vec(-1, 0)
        velocity = direction.normalize() * PARAHOUND_PROJECTILE_SPEED
        ParahoundStar(self.game, mouth.x, mouth.y, velocity,
                      PARAHOUND_PROJECTILE_DAMAGE)

class SolarSaucer(Enemy):
    idle_frames_cache = {}

    def __init__(self, game, x, y):
        # Calls Enemy init so base enemy stats/setup exists before adding the saucer orbiting movement stuff
        super().__init__(game, x, y)
        # Orbit Stuff
        self.orbit_radius = 60
        self.orbit_angle = 0.0
        self.orbit_center = vec(x - self.orbit_radius, y)
        self.orbit_speed = 2.5
        self.orbit_drift_speed = 50

        self.shot_timer = 0.0
        self.health = SOLAR_SAUCER_HEALTH

        self.has_entered_screen = False
        self.offscreen_timer = 0.0
        self.offscreen_grace_period = 3.0

    def load_images(self):
        self.enemy_width = TILESIZE * 4
        self.enemy_size = (self.enemy_width, round(self.enemy_width * 260 / 378))
        spritesheet_path = path.join(self.game.img_dir, "Solar-Saucer-Spritesheet.png")

        if spritesheet_path not in self.idle_frames_cache:
            spritesheet = SpriteSheet(spritesheet_path)
            frames = [
                #Grabs 22 frames (4 per row for 5 rows, then 2 on the last row) and caches them
                spritesheet.get_image(col * 378, row * 260, 378, 260)
                for row in range(6)
                for col in range(4 if row < 5 else 2)
            ]
            self.idle_frames_cache[spritesheet_path] = [
                pg.transform.scale(frame, self.enemy_size) for frame in frames]

        self.idle_frames = self.idle_frames_cache[spritesheet_path]
        self.image = self.idle_frames[0]
        self.rect = self.image.get_rect(center=self.pos)

    def move(self):
        self.orbit_angle = (self.orbit_angle + self.orbit_speed * self.game.dt) % (2 * pi)
        self.orbit_center.x -= self.orbit_drift_speed * self.game.dt
        self.pos = self.orbit_center + vec(
            cos(self.orbit_angle) * self.orbit_radius,
            sin(self.orbit_angle) * self.orbit_radius,
        )

    def update(self):
        super().update()
        #Stops early if enemy update already killed the saucer
        if not self.alive():
            return

        #Despawns when it's off the screen
        if self.rect.colliderect(pg.Rect(0, 0, WIDTH, HEIGHT)):
            self.has_entered_screen = True
            self.offscreen_timer = 0.0
        elif self.has_entered_screen:
            self.offscreen_timer += self.game.dt
            if self.offscreen_timer >= self.offscreen_grace_period:
                self.kill()
                return

        self.shot_timer += self.game.dt
        if self.shot_timer >= SOLAR_SAUCER_SHOT_COOLDOWN:
            self.shoot()
            self.shot_timer = 0.0

    def shoot(self):
        #Laser spawn spots offsets from the saucer's rect
        barrel_positions = (
            (self.rect.left + 8, self.rect.top + 72),
            (self.rect.left + 20, self.rect.top + 79),
        )
        player_position = vec(self.game.player.rect.center)

        #Aims laser toward the player's center
        for x, y in barrel_positions:
            direction = player_position - vec(x, y)
            if direction.length_squared() == 0:
                direction = vec(-1, 0)
            velocity = direction.normalize() * SOLAR_SAUCER_PROJECTILE_SPEED
            SolarSaucerLaser(self.game, x, y, velocity, SOLAR_SAUCER_PROJECTILE_DAMAGE,)

#Boss Class
#Boss inherits from Enemy so it starts as an enemy type, then sets its own stats,
#sprites, movement, and attacks instead of using Enemy's default behavior 
class Boss(Enemy):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_bosses
        Sprite.__init__(self, self.groups)
        self.game = game
        self.intro_target = vec(x, y)
        self.pos = vec(WIDTH + BOSS_INTRO_START_OFFSET, y)
        self.introducing = True
        #Boss Health
        self.max_health = BOSS_MAX_HEALTH
        self.health = self.max_health

        self.current_frame = 0
        self.last_update = 0
        #Flash effect stuff
        self.hit_flash_duration = .08
        self.hit_flash_timer = 0
        self.jumping = False
        self.moving = False
        #Boss attack
        self.attack_timer = 0.0
        self.radial_timer = BOSS_RADIAL_INITIAL_DELAY
        self.missile_timer = BOSS_MISSILE_INITIAL_DELAY
        self.load_images()
        #Boss hitbox
        self.hit_rect = pg.Rect(0, 0,
            round(self.rect.width * BOSS_HIT_RECT_WIDTH_RATIO),
            round(self.rect.height * BOSS_HIT_RECT_HEIGHT_RATIO))
        self.hit_rect.center = self.pos
        print("boss instance created")
        self.game.show_dialogue("Fools! Turn back now and I'll spare your lives!", 1, self.game.voicelines["blockdozer_battleintro"])
        self.game.show_dialogue("Or, more likely, I'll just chase you around and destroy you anyway!", 1, self.game.voicelines["blockdozer_battleintro_cont"])

    def load_images(self):
        boss_width = BOSS_WIDTH
        boss_size = (boss_width, round(boss_width * 520 / 756))
        spritesheet_path = path.join(self.game.img_dir, "Blockdozer-Spritesheet-V02.png")
        spritesheet = SpriteSheet(spritesheet_path)

        frames = [
            spritesheet.get_image(row*756, col*520, 756, 520)
            for col in range(3)
            for row in range(4)
        ]
        self.idle_frames = [pg.transform.scale(frame, boss_size) for frame in frames]
        self.idle_masks = []

        # Asked ChatGPT on how to create pixel perfect hitboxes.
        # I used the prompt "How can I create pixel perfect hitboxes in pygame?" to get this code.
        for frame in self.idle_frames:
            mask_surface = frame.copy()
            mask_surface.set_colorkey(None)
            self.idle_masks.append(pg.mask.from_surface(mask_surface))
        self.image = self.idle_frames[0]
        self.mask = self.idle_masks[0]
        self.rect = self.image.get_rect(center=(round(self.pos.x), round(self.pos.y)))

    def aimed_burst(self):
        direction = vec(self.game.player.rect.center) - vec(self.rect.center)
        if direction.length_squared() == 0:
            direction = vec(-1, 0)
        else:
            direction = direction.normalize()

        for angle_offset in (-18, 0, 18):
            angle = direction.as_polar()[1] + angle_offset
            velocity = vec(1, 0).rotate(angle) * BOSS_AIMED_PROJECTILE_SPEED
            BossProjectile(self.game, self.rect.centerx - 40,
                           self.rect.centery, velocity, BOSS_AIMED_PROJECTILE_DAMAGE)

    def radial_burst(self):
        #Fires projectiles evenly in a full circle every 30 degrees.
        for angle in range(0, 360, 30):
            direction = vec(1, 0).rotate(angle)
            BossProjectile(self.game, self.rect.centerx,
                           self.rect.centery,
                           direction * BOSS_RADIAL_PROJECTILE_SPEED,
                           BOSS_RADIAL_PROJECTILE_DAMAGE)

    #i learned salvo is a cooler way to say "multiple missle attacks."
    def missile_salvo(self):
        spawn_x = WIDTH - BOSS_MISSILE_WIDTH // 2

        for lane_ratio in BOSS_MISSILE_LANE_RATIOS:
            BossMissile(self.game, spawn_x, round(HEIGHT * lane_ratio), 
                        vec(-BOSS_MISSILE_SPEED, 0), BOSS_MISSILE_DAMAGE)

    def update(self):
        self.animate()
        self.update_hit_flash()

        if self.introducing:
            direction = self.intro_target - self.pos
            if direction.length() > 6:
                self.pos += direction.normalize() * BOSS_INTRO_SPEED * self.game.dt
            else:
                self.pos = self.intro_target
                self.introducing = False
                self.attack_timer = BOSS_AIMED_ATTACK_COOLDOWN
                self.radial_timer = BOSS_RADIAL_INITIAL_DELAY
                self.missile_timer = BOSS_MISSILE_INITIAL_DELAY

        self.rect.center = (round(self.pos.x), round(self.pos.y))
        self.hit_rect.center = self.rect.center
        self.mask = self.idle_masks[self.current_frame]

        if not self.introducing:
            self.attack_timer -= self.game.dt
            if self.attack_timer <= 0:
                self.aimed_burst()
                self.attack_timer = BOSS_AIMED_ATTACK_COOLDOWN

            self.radial_timer -= self.game.dt
            if self.radial_timer <= 0:
                self.radial_burst()
                self.radial_timer = BOSS_RADIAL_ATTACK_COOLDOWN

            self.missile_timer -= self.game.dt
            if self.missile_timer <= 0:
                self.missile_salvo()
                self.missile_timer = BOSS_MISSILE_ATTACK_COOLDOWN

        hits = collect_projectile_hits(self, self.game.all_projectiles, pg.sprite.collide_mask)
        if hits:
            self.hit_flash_timer = self.hit_flash_duration
            self.health -= sum(projectile.damage for projectile in hits)
            if self.health <= 0:
                self.health = 0
                self.game.boss_defeated = True
                self.game.boss_death_cutscene = True
                self.game.enemies_defeated += 1
                #Death dialogue :(
                self.game.show_dialogue("IMPOSSIBLE! You haven't seen the last of me!", 1, self.game.voicelines["blockdozer_death"])
                self.game.show_dialogue("Well, actually, yes. This is the last you'll see of me.", 1, self.game.voicelines["BD_death_cont"])
                
                # self.game.show_dialogue("IMPOSSIBLE! You haven't seen the last of me!", 1, self.game)
                self.game.enemydeath_snd.play()
                # TODO: Switch to the dedicated boss explosion sound when its file is added.
                BossDeathEffect(self.game, self.image, self.rect.center)
                self.kill()

class BossDeathEffect(Sprite):
    def __init__(self, game, image, center):
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        self.game = game
        self.original_image = image.copy()
        self.image = self.original_image
        self.pos = vec(center)
        self.rect = self.image.get_rect(center=center)
        self.age = 0.0
        self.burst_timer = 0.0

    def update(self):
        self.age += self.game.dt
        #Makes the boss sink down
        self.pos.y += BOSS_DEATH_SPEED * self.game.dt
        self.rect = self.image.get_rect(
            center=(round(self.pos.x), round(self.pos.y)))

        self.burst_timer -= self.game.dt
        if self.burst_timer <= 0:
            #Keeps mini explosions inside the boss sprite 
            padding_x = self.rect.width // 5
            padding_y = self.rect.height // 5
            x = randint(self.rect.left + padding_x, self.rect.right - padding_x)
            y = randint(self.rect.top + padding_y, self.rect.bottom - padding_y)
            ExplosionEffect(self.game, x, y, scale=.7)
            #Spawns a bunch of orange particles with each burst
            for _ in range(16):
                Particle(self.game, x, y, Pumpkin_Orange)
            self.burst_timer = BOSS_DEATH_BURST_INTERVAL

        #Final explosion + removes effects once time is up
        if self.age >= BOSS_DEATH_DURATION:
            ExplosionEffect(self.game, self.rect.centerx, self.rect.centery, scale = 5)
            self.kill()
            self.game.boss_death_cutscene = False
            self.game.show_dialogue("Great Job!", 2, self.game.voicelines["Great_Job"])
            self.game.show_dialogue("I see the processing core! Let's blow it up and get out of here!", 2, self.game.voicelines["Victory!"])
            return

        #Starts fading out in the last 0.75 seconds
        fade_start = BOSS_DEATH_DURATION - 0.75
        if self.age > fade_start:
            self.image = self.original_image.copy()
            self.image.set_alpha(round(
                255 * (BOSS_DEATH_DURATION - self.age)
                / (BOSS_DEATH_DURATION - fade_start)))

# Explosion Effect class
class ExplosionEffect(Sprite):
    def __init__(self, game, x, y, scale=1):
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        self.game = game
        self.x, self.y = x, y
        self.age = 0
        self.duration = 0.25  # The explosion lasts for 0.25 seconds.
        self.scale = scale
        self.size = TILESIZE * 4 * scale
        self.image = pg.Surface((self.size, self.size), pg.SRCALPHA)
        self.rect = self.image.get_rect(center=(x, y))

    def update(self):
        #Tracks how long the effect has been alive and kills it after the duration is up
        self.age += self.game.dt
        if self.age >= self.duration:
            self.kill()
            return

        progress = self.age / self.duration
        radius = round(3 + TILESIZE * 3 * self.scale * progress* (1 - progress))  # The radius grows and then shrinks
        alpha = round(255 * (1 - progress)) # The alpha fades out over time
        center = (self.size // 2, self.size // 2) 

        self.image.fill((0, 0, 0, 0)) 
        pg.draw.circle(self.image, (255, 60, 0, alpha), center, radius)
        pg.draw.circle(self.image, (255, 180, 0, alpha), center, round(radius * 0.7))
        pg.draw.circle(self.image, (255, 250, 180, alpha), center, round(radius * 0.3))
        self.rect = self.image.get_rect(center=(self.x, self.y))

#Wall Class
class Wall(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_walls
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        # self.image.fill(Green) #changes color of wall :)
        self.image.fill(Blue) #Made walls invisible
        self.rect = self.image.get_rect()
        self.vel = vec(0,0)
        self.pos = vec(x,y) * TILESIZE
        self.rect.center = self.pos
        print("wall instance created")

#Projectile Class
class Projectile(Sprite):
    def __init__(self, game, x, y, W, H, velocity, color, damage, homing=False, laser=False):
        self.groups = game.all_projectiles
        Sprite.__init__(self, self.groups)
        self.game = game
        self.damage = damage
        self.homing = homing
        self.laser = laser
        self.initial_velocity = vec(velocity)
        self.velocity = self.initial_velocity.copy()
        self.speed = self.velocity.length()
        self.fired = False

        #Checks if it's laser mode and replaces the reguar projectile with the laser bolt projectile
        if self.laser:
            bolt_width = 36
            bolt_height = 16
            self.image = pg.Surface((bolt_width, bolt_height), pg.SRCALPHA)
            
            # Stakced a bunch of translucent pink and red rounded rects with a white core in the center of course
            pg.draw.rect(self.image, (255, 0, 32, 55), (0, 1, bolt_width, 14), border_radius=7)
            pg.draw.rect(self.image, (255, 24, 40, 120), (0, 3, bolt_width, 10), border_radius=5)
            pg.draw.rect(self.image, (255, 45, 55, 210), (1, 5, bolt_width - 2, 6), border_radius=3)
            pg.draw.rect(self.image, (255, 205, 215, 245), (3, 6, bolt_width - 8, 4), border_radius=2)
            pg.draw.line(self.image, White, (5, 8), (bolt_width - 6, 8), 2)

            self.rect = self.image.get_rect(midleft=(round(x), round(y)))
            self.hit_targets = set() #Removes enemies already hit by the laser
        else:
            self.image = pg.Surface((W, H), pg.SRCALPHA)
            self.rect = self.image.get_rect()
            self.radius = TILESIZE/8

            # Draw the colored outer part, then the bright center.
            pg.draw.ellipse(self.image, color, self.image.get_rect())
            # .inflate() makes it smaller than the outer part.
            self.core_glow = self.image.get_rect().inflate(-int(W * 0.35),-int(H * 0.5))
            pg.draw.ellipse(self.image, (255, 255, 255), self.core_glow)
            self.rect.center = (x, y)

        self.pos = vec(self.rect.center)

    def update(self):
        """
        Asked ChatGPT to make the projectile home in on the nearest enemy if the homing is set to True. It will find the nearest enemy and adjust its velocity towards that enemy. 
        If there are no enemies, it will continue moving in its original direction. 
        I used the prompt: "Make a homing projectile in pygame that homes in on the nearest enemy. If there are no enemies, it should continue moving in its original direction." to get this code.
        """
        if self.homing:
            self.velocity = self.initial_velocity.copy()
            enemies = (
                self.game.all_enemys.sprites()
                + self.game.all_bosses.sprites()
            )
            if enemies:
                target = min(
                    enemies,
                    key=lambda enemy: (vec(enemy.rect.center) - self.pos).length_squared()
                )
                direction = vec(target.rect.center) - self.pos
                if direction.length_squared() > 0:
                    self.velocity = direction.normalize() * self.speed

        self.pos += self.velocity
        self.rect.center = (round(self.pos.x), round(self.pos.y))

        if self.rect.y < 0 or self.rect.y > HEIGHT or self.rect.x < 0 or self.rect.x > WIDTH:
            self.kill()

class SolarSaucerLaser(Sprite):
    def __init__(self, game, x, y, velocity, damage):
        self.groups = game.all_boss_projectiles, game.all_boss_bullets
        Sprite.__init__(self, self.groups)
        self.game = game
        self.pos = vec(x, y)
        self.velocity = velocity
        self.damage = damage

        beam = pg.Surface((28, 8), pg.SRCALPHA)
        pg.draw.ellipse(beam, Orange, beam.get_rect())
        pg.draw.ellipse(beam, Yellow, beam.get_rect().inflate(-8, -4))
        pg.draw.ellipse(beam, White, beam.get_rect().inflate(-18, -6))
        angle = -self.velocity.as_polar()[1]
        self.image = pg.transform.rotate(beam, angle)
        self.rect = self.image.get_rect(center=(round(x), round(y)))

    def update(self):
        self.pos += self.velocity * self.game.dt
        self.rect.center = (round(self.pos.x), round(self.pos.y))
        if (self.rect.right < 0 or self.rect.left > WIDTH
                or self.rect.bottom < 0 or self.rect.top > HEIGHT):
            self.kill()

class ParahoundStar(Sprite):
    def __init__(self, game, x, y, velocity, damage):
        self.groups = game.all_boss_projectiles, game.all_boss_bullets
        Sprite.__init__(self, self.groups)
        self.game = game
        self.pos = vec(x, y)
        self.velocity = velocity
        self.damage = damage
        self.angle = 0.0
        self.rotation_speed = 540

        #Copied the code from the ShootStarEffect class
        self.original_image = pg.Surface((28, 28), pg.SRCALPHA)
        points = []
        #Changed so it the star has 4 points instead of 5
        for i in range(8):
            angle = -pi / 2 + i * pi / 4
            radius = 13 if i % 2 == 0 else 4
            points.append((round(14 + cos(angle) * radius),
                           round(14 + sin(angle) * radius)))
        pg.draw.polygon(self.original_image, Yellow, points)
        pg.draw.circle(self.original_image, White, (14, 14), 3)
        self.image = self.original_image
        self.rect = self.image.get_rect(center=(round(x), round(y)))

    def update(self):
        self.pos += self.velocity * self.game.dt
        self.angle = (self.angle + self.rotation_speed * self.game.dt) % 360
        self.image = pg.transform.rotate(self.original_image, self.angle)
        self.rect = self.image.get_rect(center=(round(self.pos.x), round(self.pos.y)))
        if (self.rect.right < 0 or self.rect.left > WIDTH
                or self.rect.bottom < 0 or self.rect.top > HEIGHT):
            self.kill()

class BossProjectile(Sprite):
    def __init__(self, game, x, y, velocity, damage):
        self.groups = game.all_boss_projectiles, game.all_boss_bullets
        Sprite.__init__(self, self.groups)
        self.game = game
        center = BOSS_PROJECTILE_SIZE // 2
        self.image = pg.Surface((BOSS_PROJECTILE_SIZE, BOSS_PROJECTILE_SIZE), pg.SRCALPHA)
        
        pg.draw.circle(self.image, Red, (center, center),BOSS_PROJECTILE_SIZE // 2 - 1)
        pg.draw.circle(self.image, White, (center, center),BOSS_PROJECTILE_SIZE // 6)
        self.rect = self.image.get_rect(center=(x, y))
        self.pos = vec(x, y)
        self.velocity = velocity
        self.damage = damage

    def update(self):
        self.pos += self.velocity * self.game.dt
        self.rect.center = (round(self.pos.x), round(self.pos.y))
        if (self.rect.right < 0
                or self.rect.bottom < 0 or self.rect.top > HEIGHT):
            self.kill()

class BossMissile(Sprite):
    def __init__(self, game, x, y, velocity, damage):
        self.groups = game.all_boss_projectiles, game.all_boss_missiles
        Sprite.__init__(self, self.groups)
        self.game = game
        self.pos = vec(x, y)
        self.velocity = velocity
        self.damage = damage
        self.trail_timer = 0.0

        #Drawn on a fixed design grid so scaling/rotating is easier
        width = BOSS_MISSILE_WIDTH
        height = BOSS_MISSILE_HEIGHT
        design_width, design_height = 72, 28
        missile_image = pg.Surface((design_width, design_height), pg.SRCALPHA)
        center_y = design_height // 2

        #Note: it took me so long to draw the missle correctly :(
        # Outer orange exhaust flame at the back of the missile.
        pg.draw.polygon(missile_image, Pumpkin_Orange, [(0, center_y), (17, 3), (12, center_y), (17, design_height - 3)])
        # Yellow inner flame, layered over the orange exhaust.
        pg.draw.polygon(missile_image, Yellow, [(2, center_y), (13, 8), (10, center_y), (13, design_height - 8)])

        # Red tail section that connects the exhaust to the missile body.
        pg.draw.polygon(missile_image, Red, [(15, 2), (25, 7), (22, center_y), (25, design_height - 7),  (15, design_height - 2)])
        pg.draw.rect(missile_image, (45, 45, 55), (18, 7, design_width - 38, design_height - 14), border_radius=4)
        pg.draw.rect(missile_image, (45, 45, 55), (18, 7, design_width - 38, design_height - 14), border_radius=4)

        # Pointed red nose cone at the front of the missile.
        pg.draw.polygon(missile_image, Red, [(design_width - 23, 3), (design_width - 2, center_y), (design_width - 23, design_height - 3)])

        #rotates missle to match angle veloity
        angle = self.velocity.as_polar()[1]
        #scales missle
        self.original_image = pg.transform.scale(missile_image, (width, height))
        self.image = pg.transform.rotate(self.original_image, angle)
        self.rect = self.image.get_rect(center=(round(x), round(y)))

    def update(self):
        self.pos += self.velocity * self.game.dt
        self.rect.center = (round(self.pos.x), round(self.pos.y))

        #Makes an orange trail particle behind the missle with a timer
        self.trail_timer -= self.game.dt
        if self.trail_timer <= 0:
            direction = self.velocity.normalize()
            trail_pos = self.pos - direction * (BOSS_MISSILE_WIDTH // 2)
            Particle(self.game, trail_pos.x, trail_pos.y, Pumpkin_Orange)
            #resets the timer
            self.trail_timer = BOSS_MISSILE_TRAIL_INTERVAL

        #Removes the missle once it leaves the screen
        if (self.rect.right < 0 or self.rect.left > WIDTH
                or self.rect.bottom < 0 or self.rect.top > HEIGHT):
            self.kill()

#Asked ChatGPT to make a shooting star effect that rotates and flashes. 
#I used the prompt: "Make a shooting star effect in pygame that rotates and flashes." to get this code.
class ShootStarEffect(Sprite):
    def __init__(self, game, x, y, color):
        # Add the effect to the group that the game already updates and draws.
        self.groups = game.all_sprites
        Sprite.__init__(self, self.groups)
        self.game = game
        self.pos = vec(x, y)
        self.age = 0
        self.duration = 0.2  # The star lasts for 0.2 seconds.

        # Draw the star once on a transparent surface so it can be rotated later.
        self.original_image = pg.Surface((28, 28), pg.SRCALPHA)
        points = []
        for i in range(10):
            angle = -pi / 2 + i * pi / 5
            # Alternate outer and inner points to create a five-point star.
            radius = 12 if i % 2 == 0 else 5
            points.append((
                round(14 + cos(angle) * radius),
                round(14 + sin(angle) * radius)
            ))

        # Use a yellow star with a white center for a bright shooting flash.
        pg.draw.polygon(self.original_image, color, points)
        pg.draw.circle(self.original_image, (255, 255, 255), (14, 14), 3)
        self.image = self.original_image
        self.rect = self.image.get_rect(center=(x, y))

    def update(self):
        # Track elapsed time so the effect ends consistently at any frame rate.
        self.age += self.game.dt
        if self.age >= self.duration:
            self.kill()
            return

        # Rotate the original star and vary its transparency to make it flash.
        self.image = pg.transform.rotate(self.original_image, self.age * 720)
        fade = 1 - self.age / self.duration
        flash = abs(sin(self.age * 2 * pi * 12))
        self.image.set_alpha(round(255 * fade * (0.35 + 0.65 * flash)))
        # Keep the rotated image centered at the projectile's starting position.
        self.rect = self.image.get_rect(
            center=(round(self.pos.x), round(self.pos.y)))
        
#Partickle class
class Particle(Sprite):
    def __init__(self, game, x, y, color):
        self.groups = game.all_sprites, game.all_partickles
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE/4, TILESIZE/4))
        self.image.fill(color) #changes color of partickle
        self.rect = self.image.get_rect()

        #Makes the particle go in random directions
        self.vel = vec(randint(-180,180), randint(-180,180))
        self.pos = vec(x,y)
        self.speed = 5
        self.rect.center = self.pos
        #sets a cooldown when to kill the partickle
        self.countdown = Cooldown()
        self.countdown.event_time = floor(pg.time.get_ticks()/1000)

    def update(self):
        self.countdown.tiki()
        self.pos += self.vel * self.speed * self.game.dt  
        #Removes partickle after half a second     
        if self.countdown.delta > 0.1:
            self.kill()
        self.rect.x = self.pos.x
        self.rect.y = self.pos.y

#Coin Class
class Coin(Sprite):
    def __init__(self, game, x, y):
        self.groups = game.all_sprites, game.all_coins
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        pg.draw.circle(self.image, (Yellow), (TILESIZE/2, TILESIZE/2), TILESIZE/2)
        self.image.set_colorkey(Black)
        
        #self.image.fill(Yellow) #changes color of coin :)
        
        #setup the rect/pos
        self.rect = self.image.get_rect()
        self.vel = vec(0,0)
        self.pos = vec(x,y) * TILESIZE
        self.rect.center = self.pos
        print("Coin instance created")

#PowerUps Class
#Copied the coin class and chnaged some stuff
class PowerUps(Sprite):
    def __init__(self, game, x, y, variant):
        self.groups = game.all_sprites, game.all_powerups
        Sprite.__init__(self, self.groups)
        self.game = game
        self.variant = variant
        self.spritesheet = SpriteSheet(path.join(self.game.img_dir, "FW-Powerup-Icons.png"))

        if variant == 'Laser_Powerup':
            row = 0
        elif variant == 'Strength_Powerup':
            row = 1
        else:
            row = 2

        powerup_frames = []
        for col in range(10):
            frame = self.spritesheet.get_image(col * 44 + 3, row * 45 + 3, 38, 38)
            frame.set_colorkey((0, 148, 255))
            powerup_frames.append(pg.transform.scale(frame, (TILESIZE * 1.1, TILESIZE* 1.1))
            )

        self.frames = powerup_frames
        self.current_frame = 0
        self.last_update = pg.time.get_ticks()
        self.image = self.frames[self.current_frame]
        
        #setup the rect/pos
        self.rect = self.image.get_rect()
        self.vel = vec(0,0)
        self.pos = vec(x,y) * TILESIZE
        self.rect.center = self.pos

        self.speed = 120
        print(f"{variant} powerup instance created")

    def update(self):
        #Copied the animate function
        now = pg.time.get_ticks()
        if now - self.last_update > 42:
            self.last_update = now
            self.current_frame = (self.current_frame + 1) % len(self.frames)
            self.image = self.frames[self.current_frame]
            center = self.rect.center
            self.rect = self.image.get_rect()
            self.rect.center = center

        self.pos.x -= self.speed * self.game.dt
        self.rect.center = (round(self.pos.x), round(self.pos.y))
        if self.rect.right <= 0:
            self.kill()


#FloorTile Class
#Copied the code from the Wall
class FloorTile(Sprite):
    def __init__(self, game, x, y, color): 
        self.groups = game.all_tiles
        Sprite.__init__(self, self.groups)
        self.game = game
        self.image = pg.Surface((TILESIZE, TILESIZE))
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.vel = vec(0,0)
        self.pos = vec(x, y) * TILESIZE
        self.rect.center = self.pos
        self.variant = ""