import pygame

pygame.init()

#Assets and Objects
class Ship: 
    def __init__(self, name, image, pos, size, num_guns = 0, gun_path = None, gun_size = None, gun_coord_offset = None):
        self.name = name
        self.pos = pos
        
        # Load the vertical image
        self.vert_image = load_image(image, size)
        self.vert_image_width = self.vert_image.get_width()
        self.vert_image_height = self.vert_image.get_height()
        self.vert_image_rect = self.vert_image.get_rect()
        self.vert_image_rect.topleft = pos

        #Load the horizontal image
        self.horiz_image = pygame.transform.rotate(self.vert_image, -90)
        self.horiz_image_width = self.horiz_image.get_width()
        self.horiz_image_height = self.horiz_image.get_height()
        self.horiz_image_rect = self.horiz_image.get_rect()
        self.horiz_image_rect.topleft = pos

        #Image and Rectangle
        self.image = self.vert_image
        self.rect = self.vert_image_rect
        self.rotation = False

        #  Ship is current selection
        self.active = False
       
        #  Load gun Images
        self.gunslist = []
        if num_guns > 0:
            self.gunCoordsOffset = gun_coord_offset
            for num in range(num_guns):
                self.gunslist.append(
                    Guns(gun_path,
                         self.rect.center,
                         (size[0] * gun_size[0],
                          size[1] * gun_size[1]),
                         self.gunCoordsOffset[num])
                )
    
    def select_ship_and_move(self): 
        """
        Selects the ship and moves it 
        """
        while self.active == True: 
            self.rect.center = pygame.mouse.get_pos()
            update_game_screen(GAMESCREEN)
            for event in pygame.event.get():
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1: 
                        self.horiz_image_rect.center = self.vert_image_rect.center = self.rect.center
                        self.active = False

    def draw(self, window): 
        """
        Draw the ship to screen
        """
        window.blit(self.image, self.rect)
        for guns in self.gunslist:
            guns.draw(window, self)
class Guns: 
    
    def __init__(self, image_path, pos, size, offset): 
        self.orig_image = load_image(image_path, size, True)
        self.image = self.orig_image
        self.offset = offset
        self.rect = self.image.get_rect(center = pos)
    
    def update(self, ship): 
        """
        Updating the guns Positions on the Ship
        """
        self.rect.center = (ship.rect.centerx, ship.rect.centery + (ship.image.get_height()//2 * self.offset))

    def draw(self, window, ship): 
        self.update(ship)
        window.blit(self.image, self.rect)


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

def create_fleet():
    """
    Creates the fleet of ships
    """
    fleet = []
    for name in FLEET.keys():
        fleet.append(
            Ship(name, 
                 FLEET[name][1], #Name
                 FLEET[name][2], #Image Path
                 FLEET[name][3], #Position
                 FLEET[name][4], #Size
                 FLEET[name][5], #Number of Guns
                 FLEET[name][6], #Gun Path
                 FLEET[name][7] ) #Gun size
        )
    return fleet

def update_game_screen(window): 
    window.fill((0, 0, 0))

    #Draws Player and Computer Grids
    show_grid_screen(window, player_grid, comupter_grid, CELLSIZE)
  
    #Draws ship to screen
    for ship in player_fleet: 
        ship.draw(window)
  
    pygame.display.update()

def load_image(path, size, rotate=False): 
    """
    A function that imports ships into game
    """
    image = pygame.image.load(path).convert_alpha()
    image = pygame.transform.scale(image, size)
    if rotate == True: 
        image = pygame.transform.rotate(image, -90)
    return image 

def sort_fleet(ship, ship_list):
    """
    Rearranges the list of ships
    """
    ship_list.remove(ship)
    ship_list.append(ship)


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
FLEET = {
    # name, image, position, size, number of guns, gun file path, gun size, gun coordinate offset
    'battleship': ['battleShip', 'assets/images/ships/battleship/battleship.png',(100, 500),(32, 156), 
                   4, 'assets/images/ships/battleship/battleshipgun.png',(0.4, 0.125) ,[-0.525, -0.34, 0.67, 0.49]],
    'cruiser': ['cruiser', 'assets/images/ships/cruiser/cruiser.png', (160, 500), (32, 156),
                2, 'assets/images/ships/cruiser/cruisergun.png', (0.4, 0.125), [-0.36, 0.64]],
    'destroyer': ['destroyer', 'assets/images/ships/destroyer/destroyer.png', (220, 500), (24, 116),
                  2, 'assets/images/ships/destroyer/destroyergun.png', (0.5, 0.15), [-0.52, 0.71]],
    'patrol boat': ['patrol boat', 'assets/images/ships/patrol boat/patrol boat.png', (340, 500), (16, 76),
                    0, '', None, None],
    'submarine': ['submarine', 'assets/images/ships/submarine/submarine.png', (280, 500), (24, 116),
                  1, 'assets/images/ships/submarine/submarinegun.png', (0.25, 0.125), [-0.45]],
    'carrier': ['carrier', 'assets/images/ships/carrier/carrier.png', (40, 500), (36, 196),
                0, '', None, None],
    'rescue ship': ['rescue ship', 'assets/images/ships/rescue ship/rescue ship.png', (400, 500), (16, 76),
                    0, '', None, None]
}


#Loading Game Variables
player_grid = create_game_grid(ROWS, COLUMNS, CELLSIZE, (40,40))
player_logic = update_game_logic(ROWS, COLUMNS)
player_fleet = create_fleet()


comupter_grid = create_game_grid(ROWS, COLUMNS, CELLSIZE, (SCREENWIDTH - (ROWS * CELLSIZE), 40))
computer_logic = update_game_logic(ROWS, COLUMNS)
computer_fleet = None

print_game_logic()

#Loading Game Images and Sounds



#Initializing Player


#Main Game Loop
run_game = True

while run_game: 

    for event in pygame.event.get(): 
        if event.type == pygame.QUIT: 
            RUNGAME = False
            pygame.quit()
        elif event.type == pygame.MOUSEBUTTONDOWN: 
            if event.button == 1:
                for ship in player_fleet: 
                    if ship.rect.collidepoint(pygame.mouse.get_pos()):
                        ship.active = True
                        sort_fleet(ship, player_fleet)
                        ship.select_ship_and_move()

    update_game_screen(GAMESCREEN)     