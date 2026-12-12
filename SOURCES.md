# Resources

## Websites:
- Zenva (GameDev Academy), “Pygame Fullscreen Tutorial - Complete Guide”: https://gamedevacademy.org/pygame-fullscreen-tutorial-complete-guide/
    - Used for fullscreen toggle code in `Main.py`.

## Audio/SFX:
- [The Sounds Resource](https://sounds.spriters-resource.com/)
    - Downloaded the enemy death SFX, powerup collection SFX, shooting sound, and main theme music for `sounds_coolski/`.

- [OpenGameArt.org](https://opengameart.org/)
    - Downloaded the coin collect SFX for `sounds_coolski/`.

- [The Spriters Resource](https://www.spriters-resource.com/)
    - Downloaded the cloud overlay and the starfield & clouds background for `images/`.

## 3D Models:
- Modeled Blocky in Blockbench and exported as a PNG Sequence `Blocky-Spritesheet.png` for game sprites

- Modeled Chomp Copter in Blockbench and exported as a PNG Sequence `Chomp-Copter-Spritesheet.png` for game sprites

-Modeled Blockdozer in Blockbench and exported as a PNG Sequence `Blockdozer-Spritesheet-V02` for game sprites

## AI / Code Help:
- “Make a homing projectile in pygame that homes in on the nearest enemy. If there are no enemies, it should continue moving in its original direction.” prompt ChatGPT, https://chatgpt.com/.
    - Used for `Projectile.update()` in `Sprites.py`.
    - What I learned: This taught me that vectors can aim a projectile toward the nearest enemy, while a fallback keeps it moving if there is no target.

- “Make a shooting star effect in pygame that rotates and flashes.” prompt ChatGPT https://chatgpt.com/.
    - Used for `ShootStarEffect` in `Sprites.py`.
    - What I learned: This taught me that elapsed time can control an effect's rotation and transparency to make it look animated.

- “In pygame, how can I fix the game lagging issue when multiple enemies are spawned?” prompt ChatGPT https://chatgpt.com/.
    - Used for caching the enemy idle frames in `Enemy.load_images()` in `Sprites.py`.
    - What I learned: This taught me that caching uses some memory to keep prepared frames available, which can reduce lag by reusing them instead of reloading and resizing them each time.

-"How can I create pixel perfect hitboxes in pygame?" prompy ChatGPT https://chatgpt.com/.
    - Used for `self.idle_mask` and `self.mask` in `Boss.load_images`.
    - What I learned: This taught me how I can use masks in pygame to track solid and transparent pixels so
    I can create hit detection that matches the shape of the sprite instead of just using a rect

