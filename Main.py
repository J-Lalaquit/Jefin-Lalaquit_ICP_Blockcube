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
2. (Complete) Create a results screen that shows the player's score, enemies defeated, remaining health, and overall performance. It should also have a button to restart the game or go back to the main menu.
3. (Complete) Add more enemy variety with different attack patterns and behaviors.
4. (Complete) Add character voicelines & dialogues

To do list done!

"""

#Note: Sources are sited in `SOURCES.md`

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
        #Music channels & stuff
        pg.mixer.set_num_channels(16)
        pg.mixer.set_reserved(1)
        self.voice_channel = pg.mixer.Channel(0)
        self.voice_channel.set_volume(1)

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
        self.enemies_defeated = 0
        self.enemies_spawned = 0

        #Game controls text stuff
        self.controls_duration = 5.0
        self.controls_elapsed = 0.0

        #Music stuff
        self.music_volume = 0.5
        self.dialogue_music_factor = 0.2
        self.music_fade_speed = 1.5

        #Dialogue Box Stuff
        self.dialogue_box_height = 200
        self.dialogue_box_y = HEIGHT # Starts offscreen below the bottom edge
        self.dialogue_box_speed = 900 
        self.dialogue_active = False
        self.dialogue_elapsed = 0.0
        self.dialogue_duration = 0.0
        self.dialogue_text = ""
        self.dialogue_profile = None
        self.dialogue_queue = []
        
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

        # Dialogue profile portraits are four 256x256 cells across.
        dialogue_sheet = SpriteSheet(path.join(self.img_dir, "Dialgoue-Profiles-Spritesheet.png"))
        #Slices all three portraits and smooth scales them to 160x160
        self.dialogue_profiles = [
            pg.transform.smoothscale(dialogue_sheet.get_image(index * 256, 0, 256, 256), (160, 160))
            for index in range(3)
        ]

        self.dialogue_font = pg.font.Font(pg.font.match_font('Determination Regular'), 20)

        #Sound/sfx Handling
        self.snd_dir = path.join(self.game_dir, 'sounds_coolski')
        
        self.pickupcoin_snd = pg.mixer.Sound(path.join(self.snd_dir, "Coin_Collection.wav"))
        self.enemydeath_snd = pg.mixer.Sound(path.join(self.snd_dir, "enemy-explosion.wav"))
        self.playerdeath_snd = pg.mixer.Sound(path.join(self.snd_dir, "FW-death-player.wav"))
        self.enemydeath03_snd = pg.mixer.Sound(path.join(self.snd_dir, "Enemy-poof.wav"))
        self.projshot_snd = pg.mixer.Sound(path.join(self.snd_dir, "FW-Shot06.wav"))
        self.projshot02_snd = pg.mixer.Sound(path.join(self.snd_dir, "Fw-shot.wav"))
        self.laser_shoot_snd = pg.mixer.Sound(path.join(self.snd_dir, "Fire-Laser.wav"))
        self.collectpowerup_snd = pg.mixer.Sound(path.join(self.snd_dir, "FW-Powerup55.wav"))

        #Projectile Volume Stuff
        self.laser_shoot_snd.set_volume(self.music_volume*.15)
        self.projshot02_snd.set_volume(self.music_volume*.6)

        #Voicelines Handling
        self.voiceline_dir = path.join(self.snd_dir, "Voicelines")

        self.voicelines = {
            #Blockdozer's Voicelines
            "blockdozer_intro": pg.mixer.Sound(path.join(self.voiceline_dir, "Blockdozer", "BD-Voicelines-01.wav" )),
            "blockdozer_intro-2": pg.mixer.Sound(path.join(self.voiceline_dir, "Blockdozer", "BD-Voicelines-02.wav" )),
            "blockdozer_intro-3": pg.mixer.Sound(path.join(self.voiceline_dir, "Blockdozer", "BD-Voicelines-03.wav" )),

            "blockdozer_battleintro": pg.mixer.Sound(path.join(self.voiceline_dir, "Blockdozer", "BD-Voicelines-04.wav" )),
            "blockdozer_battleintro_cont": pg.mixer.Sound(path.join(self.voiceline_dir, "Blockdozer", "BD-Voicelines-05.wav" )),
            "blockdozer_death": pg.mixer.Sound(path.join(self.voiceline_dir, "Blockdozer", "BD-Voicelines-Death-V2.wav" )),
            "BD_death_cont": pg.mixer.Sound(path.join(self.voiceline_dir, "Blockdozer", "BD-Voicelines-06.wav")),
            #Blocky's Voicelines
            "blocky_intro": pg.mixer.Sound(path.join(self.voiceline_dir, "Blocky", "B-Voicelines-01.wav")),
            "blockdozer!": pg.mixer.Sound(path.join(self.voiceline_dir, "Blocky", "B-Voicelines-02.wav")),
            "blockdozer!-2": pg.mixer.Sound(path.join(self.voiceline_dir, "Blocky", "B-Voicelines-03.wav")),
            "blockdozer!-3": pg.mixer.Sound(path.join(self.voiceline_dir, "Blocky", "B-Voicelines-04.wav")),
            "blockdozer!-4": pg.mixer.Sound(path.join(self.voiceline_dir, "Blocky", "B-Voicelines-05.wav")),
            "Great_Job": pg.mixer.Sound(path.join(self.voiceline_dir, "Blocky", "B-Great-Job.wav")),
            "Victory!": pg.mixer.Sound(path.join(self.voiceline_dir, "Blocky", "B-Voicelines-06.wav")),
            #Jefin's (AKA Me) Voicelines
            "J_line_01": pg.mixer.Sound(path.join(self.voiceline_dir, "Jefin", "J-Voiceline-01.wav")),
            "J_line_02": pg.mixer.Sound(path.join(self.voiceline_dir, "Jefin", "J-Voiceline-02.wav")),
            "J_line_03": pg.mixer.Sound(path.join(self.voiceline_dir, "Jefin", "J-Voiceline-03.wav")),
            "J_line_04": pg.mixer.Sound(path.join(self.voiceline_dir, "Jefin", "J-Voiceline-04.wav")),
            "BARRELROLL!": pg.mixer.Sound(path.join(self.voiceline_dir, "Jefin", "DO-A-BARREL-ROLL.wav")),
            "Sorry!": pg.mixer.Sound(path.join(self.voiceline_dir, "Jefin", "J-Voiceline-05.wav"))
        }
        
        self.voice_channel.set_volume(1)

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
        self.boss_death_cutscene = False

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
        self.controls_elapsed = 0.0
        self.enemies_defeated = 0
        self.enemies_spawned = 0
        #Loads level 1 (I can change this to The Sea ot Level 3 if I want)
        self.load_level("level1.txt")

        # Main Music Theme of the game
        pg.mixer.music.load(path.join(self.snd_dir, "FW-Fearless-Fighter.wav"))
        pg.mixer.music.set_volume(self.music_volume)
        pg.mixer.music.play(loops=-1)

        #My Voicelines!!!1!!11!1!!!!
        self.show_dialogue("Whats this, a space shooter?", 0, self.voicelines["J_line_01"])
        self.show_dialogue("Wait... is that my voice?!", 0, self.voicelines["J_line_02"])
        self.show_dialogue("Voice acting ?! NOOOOO! WHY DID I EVEN ADD THIS TO MY GAME?!", 0, self.voicelines["J_line_03"])
        self.show_dialogue("Somebody shut this game down NOW!", 0, self.voicelines["J_line_04"])

        self.show_dialogue("Alright! Let's kick this party into high gear!", 2, self.voicelines["blocky_intro"])

    def run(self):
        while (self.running and self.player.health > 0
               and (not self.boss_defeated or self.boss_death_cutscene 
                    or self.dialogue_active or self.dialogue_queue)):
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
        self.controls_elapsed = min(self.controls_elapsed + self.dt, self.controls_duration)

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

        self.update_dialogue()
        self.update_enemy_waves()

    def show_dialogue(self, text, profile_index, voice=None):
        if self.dialogue_active:
            self.dialogue_queue.append((text, profile_index, voice))
            return
        self.start_dialogue(text, profile_index, voice)

    def start_dialogue(self, text, profile_index, voice=None):
        self.dialogue_text = text
        self.dialogue_profile = self.dialogue_profiles[profile_index]
        self.dialogue_elapsed = 0.0
        #Uses voice length + small buffer audio. Otherwise, it defaults to 4s
        self.dialogue_duration = voice.get_length() + 0.75 if voice else 4.0
        self.dialogue_active = True
        if voice:
            self.voice_channel.play(voice)

    def update_dialogue(self):
        #Counts dialogue time and hides when finished
        if self.dialogue_active:
            self.dialogue_elapsed += self.dt
            if self.dialogue_elapsed >= self.dialogue_duration:
                self.dialogue_active = False
                if self.dialogue_queue:
                    self.start_dialogue(*self.dialogue_queue.pop(0))

        #Starts at full music volume, then fades it when dialogue is playing
        target_music_volume = self.music_volume
        if self.dialogue_active:
            target_music_volume *= self.dialogue_music_factor

        current_music_volume = pg.mixer.music.get_volume()
        volume_step = self.music_fade_speed * self.dt

        #Slowly ramps up or fades down the Main theme music of the game 
        if current_music_volume < target_music_volume:
            current_music_volume = min(current_music_volume + volume_step, target_music_volume)
        else:
            current_music_volume = max(current_music_volume - volume_step, target_music_volume)
        pg.mixer.music.set_volume(current_music_volume)

        if self.music_volume > 0:
            target_sfx_volume = current_music_volume / self.music_volume
        else:
            target_sfx_volume = 1.0 if not self.dialogue_active else self.dialogue_music_factor

        for channel_id in range(1, pg.mixer.get_num_channels()):
            channel = pg.mixer.Channel(channel_id)
            channel.set_volume(target_sfx_volume)

        #Slides up into a visible position, or back below when hidden
        target_y = (HEIGHT - self.dialogue_box_height - 24
                    if self.dialogue_active else HEIGHT)
        
        distance = target_y - self.dialogue_box_y
        step = self.dialogue_box_speed * self.dt
        if abs(distance) <= step:
            self.dialogue_box_y = target_y
        else:
            self.dialogue_box_y += step if distance > 0 else -step
    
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
                        self.playing = True
                        return

    #Copied the start screen function
    def death_screen(self):
        #Stops the music/sfx + Plays player death sfx
        pg.mixer.music.stop()
        for channel_id in range(pg.mixer.get_num_channels()):
            pg.mixer.Channel(channel_id).stop(

            )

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

    def victory_screen(self):
        #Stops any sfx during the victory screen
        # pg.mixer.music.stop()
        for channel_id in range(pg.mixer.get_num_channels()):
            pg.mixer.Channel(channel_id).stop()

        max_health = self.player.max_health
        health_ratio = min(1.0, self.player.health / max_health) if max_health > 0 else 0
        defeat_ratio = min(1.0, self.enemies_defeated / max(1, self.enemies_spawned))
        performance = round((health_ratio * 0.5 + defeat_ratio * 0.5) * 100)

        #Gives you a letter grade based on performance thresholds (To get an S you need a full 100%)
        grade = "S" if performance == 100 else next(
            (letter for threshold, letter in ((90, "A"), (80, "B"), (70, "C"), (60, "D")) 
             if performance >= threshold),
            "F",)

        #Dictionary for each letters color (S is the RainbowColor instance)
        grade_color = {
            "S": Rainbow,
            "A": Green,
            "B": Blue,
            "C": Yellow,
            "D": Orange,
            "F": Red,
        }[grade]

        #Results text (text, font size, color, y pos)
        results = (
            ("VICTORY!", 64, Yellow, 105),
            ("Boss defeated!", 30, White, 195),
            (f"Enemies defeated: {self.enemies_defeated}", 30, White, 270),
            (f"Remaining health: {self.player.health} / {max_health}", 30, White, 330),
            (f"Performance: {performance}%", 26, White, 405),
            (f"Grade: {grade}", 64, grade_color, 455),
            ("Esc to End the Game", 24, White, 570),
        )

        # Timing/Scrolling background stuff
        reveal_interval = 1.5
        elapsed = 0.0
        background_x = self.background_x
        cloud_x = self.cloud_x

        while self.running:
            dt = self.clock.tick(FPS) / 1000
            elapsed += dt

            #Copied the code form the update function
            background_x = (background_x + self.background_speed * dt) % self.background.get_width()
            cloud_x = (cloud_x + self.cloud_speed * dt) % self.clouds.get_width()

            #Copied the code from draw function so scrolling background still works at the end of the game
            background_offset = round(background_x)
            self.screen.blit(self.background, (-background_offset, 0))
            self.screen.blit(self.background, (self.background.get_width() - background_offset, 0))
            cloud_offset = round(cloud_x)
            self.screen.blit(self.clouds, (-cloud_offset, 0))
            self.screen.blit(self.clouds, (self.clouds.get_width() - cloud_offset, 0))

            visible_results = min(len(results), int(elapsed / reveal_interval) + 1)

            for text, size, color, y in results[:visible_results]:
                self.draw_text(text, size, color, WIDTH // 2, y)
            pg.display.flip()

            for event in pg.event.get():
                if event.type == pg.QUIT:
                    self.running = False
                    self.playing = False
                    return
                if event.type == pg.KEYDOWN:
                    if event.key in (pg.K_m, pg.K_ESCAPE):
                        self.playing = False
                        self.running=False
                        return
                    if event.key == pg.K_F11:
                        self.fullscreen = not self.fullscreen
                        flags = pg.FULLSCREEN if self.fullscreen else 0
                        self.screen = pg.display.set_mode((WIDTH, HEIGHT), flags)

    def update_enemy_waves(self):
        if self.wave_number == 0 and (self.dialogue_active or self.dialogue_queue):
            self.next_wave_timer = None
            return

        if self.boss_spawned:
            return

        #Boss Wave
        if self.wave_number >= BOSS_WAVE-1 and not self.boss_spawned and not self.all_enemys:
            if self.next_wave_timer is None:
                self.next_wave_timer = 3.0

            self.next_wave_timer -= self.dt
            if self.next_wave_timer <= 0:
                #Where the Boss stops during the intro
                self.wave_number = BOSS_WAVE    
                Boss(self, WIDTH - BOSS_TARGET_OFFSET, HEIGHT // 2)
                self.enemies_spawned += 1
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

                wave_dialogues = {
                    2: [
                        ("Fools! How dare you challenge me!", 1, "blockdozer_intro"),
                        
                        ("Blockdozer! I should have known it was you!", 2, "blockdozer!"),
                        ("You're not even in the right game!", 2, "blockdozer!-2"),

                        ("I wasn't fully appreciated in my last outing...", 1, "blockdozer_intro-2"),
                        ("But now I'm back to show you my TRUE power!", 1, "blockdozer_intro-3"),

                        ("Well, we're here to take back what's ours!", 2, "blockdozer!-3"),
                        ("This will be your LAST cameo!", 2, "blockdozer!-4"),
                    ],
                    7: [("Do a barrel roll!", 0, "BARRELROLL!"),
                        ("Sorry, I'm not sure what came over me.", 0, "Sorry!")],
                }

                for text, profile, voiceline in wave_dialogues.get(self.wave_number, []):
                    self.show_dialogue(text, profile, self.voicelines[voiceline])

            #Clears da timer so it resets for the next wave
            self.next_wave_timer = None

    def spawn_enemies(self, enemy_count):
        if self.boss_spawned:
            return 0

        enemy_width = 128
        enemy_height = 88
        max_spawn_y = HEIGHT // 2 + enemy_height 
        #estimates how many enemies can fit in a column based on the height of the screen and the height of the enemy. This is used to determine how many columns of enemies can be spawned.
        slots_per_column = max(1, HEIGHT // enemy_height)
        #Copies the boxes of the enemies already on the screen so that new enemies don't spawn on top of them.
        occupied_rects = [enemy.rect.copy() for enemy in self.all_enemys]

        #Checks how many columns (vertical) of enemies can be spawned. At least 3 columns
        column_count = max(3, (enemy_count + slots_per_column - 1) // slots_per_column)
        #Candidates is basically a big bucket of possible coordinates where the enemies can spawn
        candidates = []
        for _ in range(enemy_count * 50):
            column = randint(0, column_count - 1)
            x = WIDTH + enemy_width // 2 + column * enemy_width
            y = randint(enemy_height // 2, max_spawn_y)
            candidates.append((x, y))

        spawned = 0
        for x, y in candidates:
            enemy_roll = randint(1, 6)
            if enemy_roll == 1:
                enemy_type = Parahound
                min_x = int(self.no_enemy_spawn_zone.right) + 1 + enemy_width // 2
                max_x = WIDTH - enemy_width // 2
                x = randint(min_x, max_x)
                y = -enemy_height
            elif enemy_roll <= 3:
                enemy_type = SolarSaucer
            else:
                enemy_type = Enemy

            spawn_rect = pg.Rect(0, 0, enemy_width, enemy_height)
            spawn_rect.center = (x, y)

            if spawn_rect.colliderect(self.no_enemy_spawn_zone):
                continue
            if any(spawn_rect.colliderect(rect) for rect in occupied_rects):
                continue

            enemy_type(self, x, y)
            self.enemies_spawned += 1
            occupied_rects.append(spawn_rect)
            spawned += 1
            if spawned == enemy_count:
                break

        if spawned < enemy_count:
            print(f"Only spawned {spawned} of {enemy_count} enemies; " 
                  "there are not enough safe spawn locations.")
        return spawned

    # makes text on the screen anywhere using x and y
    def draw_text(self, text, size, color, x, y, alpha=None, centered=True):

        #Checks if color parameter is an instance
        if isinstance(color, RainbowColor):
            color = color()
            
        #changes font of the text
        font_name = pg.font.match_font('Gontserrat ExtraBold')
        # instantiate the Font class
        font = pg.font.Font(font_name, size)
        text_surface = font.render(text, True, color)
        if alpha is not None:
            text_surface.set_alpha(alpha)
        text_rect = text_surface.get_rect()
        if centered:
            text_rect.midtop = (x,y)
        else:
            text_rect.topleft = (x,y)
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

    def draw_controls(self):
        for line, y in (("Move: WASD", 10), ("Shoot: Shift", 54)):
            self.draw_text(line, 40, White, 20, y, alpha=128, centered=False)

    def draw_boss_health_bar(self):
        if not self.all_bosses:
            return

        boss = self.all_bosses.sprites()[0]
        bar_width = 420
        bar_height = 18
        bar_x = (WIDTH - bar_width) // 2
        bar_y = min(HEIGHT - 40, round(self.dialogue_box_y) - 36)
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
        #Draw scrolling clouds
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
        if self.controls_elapsed < self.controls_duration:
            self.draw_controls()
        else:
            self.draw_health_bar()
        self.draw_text("Frames Per Second (FPS): " + str(floor(1/self.dt) ), 24, White, WIDTH/2, HEIGHT/32)
        # self.draw_text(f"Coins: {self.player.coins}", 24, Yellow, WIDTH/2, WIDTH/10)
        self.draw_boss_health_bar()
        # self.draw_text(f"Highscore: {self.highscore}", 24, Red, WIDTH/6, WIDTH/32)
        if self.enemy_spawn_count > 0:
            self.draw_text(f"Wave: {max(1, self.wave_number)}", 24, White, WIDTH * 5 / 6, HEIGHT / 32)

        self.draw_dialogue()
        pg.display.flip()

    def draw_dialogue(self):
        if self.dialogue_box_y >= HEIGHT:
            return

        #Main dialogue panel with a black fill and white border so it looks cool
        panel_x = 28
        panel_y = round(self.dialogue_box_y)
        panel_width = WIDTH - panel_x * 2
        panel_rect = pg.Rect(panel_x, panel_y, panel_width, self.dialogue_box_height)
        pg.draw.rect(self.screen, Black, panel_rect)
        pg.draw.rect(self.screen, White, panel_rect, 4)

        #portrait frame and speaker image
        portrait_rect = pg.Rect(panel_x + 18, panel_y + 20, 160, 160)
        pg.draw.rect(self.screen, White, portrait_rect.inflate(8, 8), 3)
        if self.dialogue_profile is not None:
            self.screen.blit(self.dialogue_profile, portrait_rect)

        #Renders and positions the dialogue text beside the portrait
        text_surface = self.dialogue_font.render(self.dialogue_text, True, White)
        self.screen.blit(text_surface, (panel_x + 210, panel_y + 32))

if __name__ == "__main__":
    g = Game()


while g.running:
    g.start_screen()

    while g.playing and g.running:
        g.new()
        g.run()
        
        if g.running and g.player.health <= 0:
            g.death_screen()
        elif g.running and g.boss_defeated:
            g.victory_screen()

pg.quit()