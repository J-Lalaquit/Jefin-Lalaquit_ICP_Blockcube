#This file was created by: Jefin Lalaquit
#Content inspired by: Chris Bradfield
#I do solemnly swear to create concise and informative comments

#funny comment #grrr mondays
 
"""
The game engine consists of four basic components:
 
Input: keys, buttons, voice, mouse, touch
Process: input processes direction of control
Output: draw pixels, sound, haptic
Store:
 
Goals: Defeat enemies and progress through the game while collecting power-ups to get better abilities
Rules: Avoid enemies and if you take too much damage you will die 
Feedback: Visual and audio feedback through projectiles, damage, and sound effects
Freedom: You can move freely around the battlefield and collect power-ups to get better abilities to defeat enemies and progress through the game.

"""

"""
To Do List (cuz i'm bored and forget stuff):
1. (Completed) Create a boss enemy that is bigger and stronger than the regular enemies. It should have more health and deal more damage. It should also have a unique attack pattern that the player has to learn in order to defeat it.
2. Create a results screen that shows the player's score, enemies defeated, remaining health, and overall performance. It should also have a button to restart the game or go back to the main menu.
3. Add more enemy variety with different attack patterns and behaviors.
4.Add character voicelines & dialogues

"""

#importing pygame as pg to give it the nickname "pg"
import pygame as pg
from Settings import *
from Sprites import *
from Utills import *

from os import path
from random import randint

#this is the Game class. it's pretty much runs the whole game ( which is why it's called game :) )
class Game:
    def __init__(self):
        pg.init()
        pg.mixer.init()
        #whether fullscreen is enabled or not. in this case, it's on (True) but if it's off it would be False.
        self.fullscreen = True
        #Changes to fullscreen mode
        self.screen = pg.display.set_mode((WIDTH, HEIGHT), pg.FULLSCREEN)
        print('game class initialized')
        pg.display.set_caption(TITLE)
        self.clock = pg.time.Clock()
        self.running = True
        self.playing = True
        self.score = 0
        self.highscore = 0
        #Next Level set to None so that it doesn't load a level when the game starts (I can switch it to level2.txt if I want to test the next level feature)
        self.next_level = "Test_level.txt"

    def load_data(self):
        self.game_dir = path.dirname(__file__)
        self.game_save_dir = path.join(self.game_dir, "highscore.txt")

        self.img_dir = path.join(self.game_dir, 'images')

        #Background Handling
        self.background = pg.image.load(path.join(self.img_dir, "Starfield-&-Cloudscape-BG.png")).convert()
        self.background_width = round(self.background.get_width() * HEIGHT / self.background.get_height())
        self.background = pg.transform.smoothscale(self.background, (self.background_width, HEIGHT))
        self.background_x = 0.0
        self.background_speed = 40

        #Clouds Handling
        #copied from the background handling code and changed to work with clouds
        self.clouds = pg.image.load(path.join(self.img_dir, "Cloud-Overlay.png")).convert_alpha()
        self.clouds_height = round(self.clouds.get_height() * HEIGHT / self.clouds.get_height()*1.5)
        self.clouds_width = round(self.clouds.get_width() * self.clouds_height / self.clouds.get_height())
        self.clouds = pg.transform.smoothscale(self.clouds, (self.clouds_width, self.clouds_height))
        self.cloud_x = 0.0
        self.cloud_speed = 120


        #Sound Handling
        self.snd_dir = path.join(self.game_dir, 'sounds_coolski')
        
        self.pickupcoin_snd = pg.mixer.Sound(path.join(self.snd_dir, "Coin_Collection.wav"))
        self.enemydeath_snd = pg.mixer.Sound(path.join(self.snd_dir, "enemy-explosion.wav"))
        self.playerdeath_snd = pg.mixer.Sound(path.join(self.snd_dir, "FW-death-player.wav"))
        self.enemydeath03_snd = pg.mixer.Sound(path.join(self.snd_dir, "Enemy-poof.wav"))
        self.projshot_snd = pg.mixer.Sound(path.join(self.snd_dir, "FW-Shot06.wav"))
        self.projshot02_snd = pg.mixer.Sound(path.join(self.snd_dir, "Fw-shot.wav"))
        self.laser_shoot_snd = pg.mixer.Sound(path.join(self.snd_dir, "Fire-Laser.wav"))
        self.laser_shoot_snd.set_volume(0.5) # Turned down the volum of tehe laser by 50% because it was too loud
        self.collectpowerup_snd = pg.mixer.Sound(path.join(self.snd_dir, "FW-Powerup55.wav"))

    #Checks if the file exists and if it doesn't it makes one
        try:
            with open(self.game_save_dir, "x", encoding="utf-8") as file:
                file.write("Hello 67!")
            print("file created succesfully")
        except FileExistsError:
            print("File already exists. no action taken")

        with open(self.game_save_dir, 'r') as f:
            try:
                self.highscore = int(f.read())
                print("Highscore Created")
            except:
                self.highscore = 0
                # print("Dunno but this is commented out")

    def load_level(self, level_name):
        #Checks if the player exist and if it doesnt the coins are set to 0
        if getattr(self, "player", None) != None:
            player_coins = self.player.coins
        else:
            player_coins = 0
        #Pretty straightforward. It sets the current level to the level name and loads the map from the file. (For example, if the level name is level1.txt then it will load the map from level1.txt)
        self.current_level = level_name
        self.map = Map(path.join(self.game_dir, level_name))

        #Sprite Groups
        self.all_sprites = pg.sprite.Group()
        self.all_walls = pg.sprite.Group()
        self.all_enemys = pg.sprite.Group()
        self.all_coins = pg.sprite.Group()
        self.all_partickles = pg.sprite.Group()
        self.all_tiles = pg.sprite.Group()
        self.all_projectiles = pg.sprite.Group()
        self.all_powerups = pg.sprite.Group()
        self.all_smoke_effects = pg.sprite.Group()
        self.all_bosses = pg.sprite.Group()
        self.all_boss_projectiles = pg.sprite.Group()
        self.all_boss_bullets = pg.sprite.Group()
        self.all_boss_missiles = pg.sprite.Group()

        #Wave Stuff
        self.enemy_spawn_points = []
        self.enemy_spawn_count = 0
        self.wave_number = 0
        self.next_wave_timer = None
        self.no_enemy_spawn_zone = pg.Rect(0, 0, WIDTH/2.5, HEIGHT)

        #Boss Stuff
        self.boss_spawned = False
        self.boss_defeated = False

        if level_name == 'level1.txt':
            self.wall = Wall(self,6,7)

            #Block of coins
            self.coin = Coin(self,3,2)
            self.coin = Coin(self,3,1)
            self.coin = Coin(self,2,1)
            self.coin = Coin(self,2,2)

        if level_name == 'The_Sea.txt':
            self.coin = Coin(self,12,12)

        print(self.map.data)

        # Create objects listed in the level map.
        for row, tiles in enumerate(self.map.data):
            for col, tile in enumerate(tiles):
                if tile == '1':
                    Wall(self, col, row)
                elif tile == 'C':
                    Coin(self,col,row)
                elif tile == 'M':
                    #Count's how many enemy spawn points there are
                    self.enemy_spawn_count += 1
                elif tile == 'I':
                    floor = FloorTile(self,col,row, Black)
                    floor.variant = 'ice'
                elif tile == 'T':
                    floor = FloorTile(self,col,row, Yellow)
                    floor.variant = 'teleporter'
                elif tile == 'R':
                    PowerUps(self, col, row, 'Laser_Powerup')
                elif tile == 'S':
                    PowerUps(self, col, row, 'Strength_Powerup')
                elif tile == 'H':
                    PowerUps(self, col, row, 'Homing_Powerup')
                elif tile == 'P':
                    self.player = Player(self, col, row)
                    self.player.coins = player_coins

    def new(self):
        self.load_data()
        self.player = None
        #Loads level 1 (I can change this to The Sea ot Level 3 if I want)
        self.load_level("level1.txt")

        # Main Music Theme of the game
        pg.mixer.music.load(path.join(self.snd_dir, "FW-Fearless-Fighter.wav"))
        pg.mixer.music.set_volume(2)
        pg.mixer.music.play(loops=-1)

    def run(self):
        while self.running and self.player.health > 0:
            self.dt = self.clock.tick(FPS) / 1000
            self.events() # this gets player input
            self.update() # this updates the game
            self.draw() # this draws sprites
    
    def events(self):
        #found this code from this website called zenva: https://gamedevacademy.org/pygame-fullscreen-tutorial-complete-guide/
        for event in pg.event.get():
            if event.type == pg.KEYDOWN:
                if event.key == pg.K_ESCAPE:
                    self.fullscreen = False
                elif event.key == pg.K_F11:
                    self.fullscreen = not self.fullscreen

                if event.key in (pg.K_ESCAPE, pg.K_F11):
                    #Did some research for this one. Flags helps changes the display setup. If fullscreen is true then it will be fullscreen if not then it will be normal
                    flags = pg.FULLSCREEN if self.fullscreen == True else 0
                    self.screen = pg.display.set_mode((WIDTH, HEIGHT), flags)

            if event.type == pg.QUIT:

                #Checks if score/coins is greater than previous highscore
                if self.score > self.highscore:
                    with open(path.join(self.game_dir, self.game_save_dir), 'w') as f:
                        f.write(str(self.score))
                    
                if self.playing:
                    self.playing = False
                self.running = False
    # this block of code handles changes based on input

    def update(self):
        #Updates background positon
        self.background_x = (self.background_x + self.background_speed * self.dt) % self.background.get_width()
        #Updates clouds position
        self.cloud_x = (self.cloud_x + self.cloud_speed * self.dt) % self.clouds.get_width()

        self.all_sprites.update()
        self.all_smoke_effects.update()
        self.all_projectiles.update()
        self.all_boss_projectiles.update()
        if self.next_level is not None:
            next_level = self.next_level
            self.next_level = None
            self.load_level(next_level)
            return

        self.update_enemy_waves()
    
    def start_screen(self):
        self.screen.fill(Bg_Color)
        self.draw_text(f"{TITLE}", 64, White, WIDTH / 2, HEIGHT / 4)
        self.draw_text("Press E to start", 32, White, WIDTH / 2, HEIGHT / 2)
        pg.display.flip()

        while self.running:
            self.clock.tick(FPS)
            for event in pg.event.get():
                if event.type == pg.QUIT:
                    self.running = False
                    return
                if event.type == pg.KEYDOWN:
                    if event.key == pg.K_ESCAPE:
                        self.running = False
                        return
                    if event.key == pg.K_e:
                        return

    #Copied the start screen function
    def death_screen(self):
        #Stops the music + Plays player death sfx
        pg.mixer.music.stop()
        self.playerdeath_snd.play()
        
        self.screen.fill(Black)
        self.draw_text("Mission failed", 64, Red, WIDTH / 2, HEIGHT / 2)
        pg.display.flip()

        #Shows for three seconds then ends the game
        end_time = pg.time.get_ticks() + 3000
        while self.running and pg.time.get_ticks() < end_time:
            self.clock.tick(FPS)
            self.events()

        self.running = False

    def update_enemy_waves(self):
        if self.boss_spawned:
            return

        if (self.wave_number >= 5 and not self.boss_spawned):
            #Kills all enemies on the Boss Wave so it's only the Boss
            for enemy in list(self.all_enemys):
                enemy.kill()
            #Where the Boss stops during the intro
            Boss(self, WIDTH - BOSS_TARGET_OFFSET, HEIGHT // 2)
            self.boss_spawned = True
            self.next_wave_timer = None
            return

        if self.enemy_spawn_count == 0 or self.all_enemys:
            self.next_wave_timer = None
            return

        # Checks if the next wave timer is None and if it is, it sets it to 3 seconds. This way, the player has 3 seconds to prepare for the next wave of enemies.
        if self.next_wave_timer is None:
            self.next_wave_timer = 3.0

        self.next_wave_timer -= self.dt
        if self.next_wave_timer <= 0:
            # Next wave checks what the next wave is :p
            next_wave_number = self.wave_number + 1
            # The number of enemies grows with each successfully started wave.
            enemy_count = self.enemy_spawn_count + next_wave_number - 1
            if self.spawn_enemies(enemy_count) > 0:
                self.wave_number = next_wave_number
            #Clears da timer so it resets for the next wave
            self.next_wave_timer = None

    def spawn_enemies(self, enemy_count):
        if self.boss_spawned:
            return 0

        enemy_width = 128
        enemy_height = 88
        #estimates how many enemies can fit in a column based on the height of the screen and the height of the enemy. This is used to determine how many columns of enemies can be spawned.
        slots_per_column = max(1, HEIGHT // enemy_height)
        #Copies the boxes of the enemies already on the screen so that new enemies don't spawn on top of them.
        occupied_rects = [enemy.rect.copy() for enemy in self.all_enemys]

        #Checks how many columns (vertical) of enemies can be spawned. At least 2 columns
        column_count = max(2, (enemy_count + slots_per_column - 1) // slots_per_column)
        #Candidates is basically a big bucket of possible coordinates where the enemies can spawn
        candidates = []
        for _ in range(enemy_count * 50):
            column = randint(0, column_count - 1)
            x = WIDTH + enemy_width // 2 + column * enemy_width
            y = randint(enemy_height // 2, HEIGHT - enemy_height // 2)
            candidates.append((x, y))

        spawned = 0
        for x, y in candidates:
            spawn_rect = pg.Rect(0, 0, enemy_width, enemy_height)
            spawn_rect.center = (x, y)

            if spawn_rect.colliderect(self.no_enemy_spawn_zone):
                continue
            if any(spawn_rect.colliderect(rect) for rect in occupied_rects):
                continue

            enemy_type = SolarSaucer if randint(1, 3) == 1 else Enemy
            enemy_type(self, x, y)
            occupied_rects.append(spawn_rect)
            spawned += 1
            if spawned == enemy_count:
                break

        if spawned < enemy_count:
            print(f"Only spawned {spawned} of {enemy_count} enemies; " 
                  "there are not enough safe spawn locations.")
        return spawned

    # makes text on the screen anywhere using x and y
    def draw_text(self, text, size, color, x, y):
        #changes font of the text
        font_name = pg.font.match_font('Lemon Milk Bold')
        # instantiate the Font class
        font = pg.font.Font(font_name, size)
        text_surface = font.render(text, True, color)
        text_rect = text_surface.get_rect()
        text_rect.midtop = (x,y)
        self.screen.blit(text_surface, text_rect)

    #Health bar drawing function
    def draw_health_bar(self):
        bar_width = 220
        bar_height = 24
        bar_x = WIDTH // 4 - bar_width
        bar_y = HEIGHT // 32
        bar_rect = pg.Rect(bar_x, bar_y, bar_width, bar_height)

        max_health = getattr(self.player, "max_health", 10)
        health = max(0, min(self.player.health, max_health))
        health_ratio = health / max_health if max_health > 0 else 0
        health_width = round(bar_width * health_ratio)

        pg.draw.rect(self.screen, Black, bar_rect)
        #Stops drawing the red bar when the width is less than zero so it doesn't look weird
        if health_width > 0:
            pg.draw.rect(self.screen, Red, (bar_x, bar_y, health_width, bar_height))
        pg.draw.rect(self.screen, White, bar_rect, 3)

    def draw_boss_health_bar(self):
        if not self.all_bosses:
            return

        boss = self.all_bosses.sprites()[0]
        bar_width = 420
        bar_height = 18
        bar_x = (WIDTH - bar_width) // 2
        bar_y = HEIGHT - 40
        bar_rect = pg.Rect(bar_x, bar_y, bar_width, bar_height)
        health_ratio = max(0, boss.health) / boss.max_health
        health_width = round(bar_width * health_ratio)

        pg.draw.rect(self.screen, Black, bar_rect)
        if health_width > 0:
            pg.draw.rect(self.screen, Pumpkin_Orange, (bar_x, bar_y, health_width, bar_height))
        pg.draw.rect(self.screen, White, bar_rect, 3)
        self.draw_text("BOSS", 20, White, WIDTH // 2, bar_y - 24)

    def draw(self):
        #Draw scrolling background
        background_offset = round(self.background_x)
        #Makes the background scroll by drawing it twice and offsetting it by the width of the background. This way, when the first background is off the screen, the second one is already there to take its place.
        self.screen.blit(self.background, (-background_offset, 0))
        self.screen.blit(self.background,(self.background.get_width() - background_offset, 0))
        #Draw scrolling cloudse
        #Copied from the background scrolling code and changed to work with clouds.
        cloud_offset = round(self.cloud_x)
        self.screen.blit(self.clouds, (-cloud_offset, 0))
        self.screen.blit(self.clouds,(self.clouds.get_width() - cloud_offset, 0))

        self.all_tiles.draw(self.screen)
        # Made the walls invissible by not drawing them. This way, the player can see the background and clouds behind the walls.
        self.all_projectiles.draw(self.screen) # Draws first so player can cover it
        self.all_boss_bullets.draw(self.screen)
        self.all_smoke_effects.draw(self.screen)
        self.all_sprites.draw(self.screen)
        self.all_boss_missiles.draw(self.screen)
        # pg.draw.rect(self.screen, Red, self.no_enemy_spawn_zone, 0)
        # if level_name == "level1.txt":
        self.draw_text("Frames Per Second (FPS): " + str(floor(1/self.dt) ), 24, White, WIDTH/2, HEIGHT/32)
        # self.draw_text(f"Coins: {self.player.coins}", 24, Yellow, WIDTH/2, WIDTH/10)
        self.draw_health_bar()
        self.draw_boss_health_bar()
        # self.draw_text(f"Highscore: {self.highscore}", 24, Red, WIDTH/6, WIDTH/32)
        if self.enemy_spawn_count > 0:
            self.draw_text(f"Wave: {max(1, self.wave_number)}", 24, White, WIDTH * 5 / 6, HEIGHT / 32)

        pg.display.flip()

if __name__ == "__main__":
    g = Game()


while g.running:
    g.start_screen()

    while g.playing and g.running:
        g.new()
        g.run()
        
        if g.player.health <= 0:
            g.death_screen()

pg.quit()