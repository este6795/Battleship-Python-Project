import pygame

pygame.init()

#Assets and Objects


#Utility Functions


#Game Settings/Variables
SCREENWIDTH = 800
SCREENHEIGHT = 680

#Colors


#Pygame Display
GAMESCREEN = pygame.display.set_mode((SCREENWIDTH, SCREENHEIGHT))
pygame.display.set_caption('Battleship')

#Game Lists/Dictionaries


#Loading Game Variables


#Loading Game Sounds


#Initializing Player


#Main Game Loop
run_game = True

while run_game: 

    for event in pygame.event.get(): 
        if event.type == pygame.QUIT: 
            RUNGAME = False

    pygame.display.update()
pygame.quit()