import pygame

pygame.init()

#Assets and Objects


#Utility Functions
def create_game_grid(rows, cols, cellsize, pos): 
    """
    Creats a game grid with coordianates for each cell
    """
    start_X = pos[0]
    start_Y = pos[1]
    coord_grid = []
    for row in range(rows): 
        row_X = []
        for col in range(cols): 
            row_X.append((start_X, start_Y))
            start_X += cellsize
        coord_grid.append(row_X)
        start_X = pos[0]
        start_Y += cellsize
    
    return coord_grid

def update_game_logic(rows, cols): 
    """
    Updates the game grid with logic, ie - space and x for ships
    """
    game_logic = []
    for row in range(rows): 
        row_x = []
        for col in range(cols): 
            row_x.append(' ')
        game_logic.append(row_x)
    return game_logic

def show_grid_screen(window, player_grid, computer_grid, cellsize): 
    """
    Draws player and computer grid to the screen
    """
    game_grid = [player_grid, computer_grid]
    for grid in game_grid:
        for row in grid: 
            for col in row: 
                pygame.draw.rect(window, (255, 255, 255), (col[0], col[1],  cellsize, cellsize), 1)

def print_game_logic(): 
    """
    Prints to terminal the game logic
    """
    print('Player Grid'.center(40, '#'))
    for _ in player_logic: 
        print(_)
    
    
    print('Computer Grid'.center(40, '#'))
    for _ in computer_logic: 
        print(_)

def update_game_screen(window): 
    window.fill((0, 0, 0))
    show_grid_screen(window, player_grid, comupter_grid, CELLSIZE)
    pygame.display.update()



#Game Settings/Variables
SCREENWIDTH = 1008 #(SCALE FACTOR BY 1.25!!!!)
SCREENHEIGHT = 768
ROWS = 10
COLUMNS = 10
CELLSIZE = 40

#Colors


#Pygame Display
GAMESCREEN = pygame.display.set_mode((SCREENWIDTH, SCREENHEIGHT))
pygame.display.set_caption('Battleship')

#Game Lists/Dictionaries


#Loading Game Variables
player_grid = create_game_grid(ROWS, COLUMNS, CELLSIZE, (40,40))
player_logic = update_game_logic(ROWS, COLUMNS)


comupter_grid = create_game_grid(ROWS, COLUMNS, CELLSIZE, (SCREENWIDTH - (ROWS * CELLSIZE), 40))
computer_logic = update_game_logic(ROWS, COLUMNS)

print_game_logic()

#Loading Game Sounds


#Initializing Player


#Main Game Loop
run_game = True

while run_game: 

    for event in pygame.event.get(): 
        if event.type == pygame.QUIT: 
            RUNGAME = False
            pygame.quit()

    update_game_screen(GAMESCREEN)     