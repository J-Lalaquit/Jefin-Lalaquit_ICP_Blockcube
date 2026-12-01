import pygame as pg
from Settings import * 
from math import floor

class Map:
    def __init__(self, filename):
        self.data = []

        with open(filename, 'rt') as f:
            for line in f:
                self.data.append(line.strip())

        self.tilewidth = len(self.data[0])
        print(self.data)
        self.tileheight = len(self.data)
        self.width = self.tilewidth * TILESIZE
        self.height = self.tileheight * TILESIZE
        print('Map instantiated...')

class SpriteSheet:
    def __init__(self, filename):
        self.spritesheet = pg.image.load(filename).convert_alpha()
        print('Spritesheet dimensions:', self.spritesheet.get_size())

    def get_image(self, x, y, width, height):
        image = pg.Surface((width, height), pg.SRCALPHA)
        image.blit(self.spritesheet, (0,0), (x, y, width, height))
        #when applying pygame translation transformation & scale we need to pass the newley transformed object data
        new_image = pg.transform.scale(image, (width, height))
        image = new_image
        # adding colorkey here makes sure that the greenscreen on the sprites is transparent
        image.set_colorkey(Greenscreen)
        return image

class Cooldown:
    def __init__(self):
        self.event_time = 0
        self.delta = 0
        self.current_time = 0
    def tiki(self): #tiki is short for ticking
        self.current_time = floor((pg.time.get_ticks())/1000)
        self.delta = self.current_time - self.event_time
    def timer(self):
        self.current_time = floor((pg.time.get_ticks())/1000)
