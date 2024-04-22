import pygame
import random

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
                    if not self.check_for_collisions(player_fleet): 
                        if event.button == 1: 
                            self.horiz_image_rect.center = self.vert_image_rect.center = self.rect.center
                            self.active = False
                    if event.button == 3: 
                        self.rotate_ship()

    def rotate_ship(self, doRotation=False):
        """switch ship between vertical and horizontal"""
        if self.active or doRotation == True:
            if self.rotation == False:
                self.rotation = True
            else:
                self.rotation = False
            self.switch_image_and_rect()

    def switch_image_and_rect(self):
        """Switches from Horizontal to Vertical and vice versa"""
        if self.rotation == True:
            self.image = self.horiz_image
            self.rect = self.horiz_image_rect
        else:
            self.image = self.vert_image
            self.rect = self.vert_image_rect
        self.horiz_image_rect.center = self.vert_image_rect.center = self.rect.center

    def check_for_collisions(self, ship_list): 
        '''
        Makes sure ships do not collide with other ships
        '''
        s_list = ship_list.copy()
        s_list.remove(self)
        for item in s_list: 
            if self.rect.colliderect(item.rect):
                return True
        return False

    def check_for_rotate_collisions(self, shiplist):
        """Check to make sure the ship is not going to collide with any other ship before rotating"""
        slist = shiplist.copy()
        slist.remove(self)
        for ship in slist:
            if self.rotation == True:
                if self.vert_image_rect.colliderect(ship.rect):
                    return True
            else:
                if self.horiz_image_rect.colliderect(ship.rect):
                    return True
        return False

    def return_to_default_position(self):
        """Returns the ship to its default position"""
        if self.rotation == True:
            self.rotate_ship(True)

        self.rect.topleft = self.pos
        self.horiz_image_rect.center = self.vert_image_rect.center = self.rect.center

    def snap_to_grid_edge(self, gridCoords):
        '''
        Checks to see if ship is on edge of grid
        '''
        if self.rect.topleft != self.pos:

            #  Check to see if the ships position is outside of the grid:
            if self.rect.left > gridCoords[0][-1][0] + 40 or \
                    self.rect.right < gridCoords[0][0][0] or \
                    self.rect.top > gridCoords[-1][0][1] + 40 or \
                    self.rect.bottom < gridCoords[0][0][1]:
                self.return_to_default_position()

            elif self.rect.right > gridCoords[0][-1][0] + 40:
                self.rect.right = gridCoords[0][-1][0] + 40
            elif self.rect.left < gridCoords[0][0][0]:
                self.rect.left = gridCoords[0][0][0]
            elif self.rect.top < gridCoords[0][0][1]:
                self.rect.top = gridCoords[0][0][1]
            elif self.rect.bottom > gridCoords[-1][0][1] + 40:
                self.rect.bottom = gridCoords[-1][0][1] + 40
            self.vert_image_rect.center = self.horiz_image_rect.center = self.rect.center

    def snap_to_grid(self, gridCoords): 
        '''
        Allows for ship placement within the cells
        '''
        for rowX in gridCoords:
            for cell in rowX:
                if self.rect.left >= cell[0] and self.rect.left < cell[0] + CELLSIZE \
                        and self.rect.top >= cell[1] and self.rect.top < cell[1] + CELLSIZE:
                    if self.rotation == False:
                        self.rect.topleft = (cell[0] + (CELLSIZE - self.image.get_width()) // 2, cell[1])
                    else:
                        self.rect.topleft = (cell[0], cell[1] + (CELLSIZE - self.image.get_height()) // 2)

        self.horiz_image_rect.center = self.vert_image_rect.center = self.rect.center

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
    
    def _update_image(self, angle):
        self.image = pygame.transform.rotate(self.orig_image, -angle)
        self.rect = self.image.get_rect(center=self.rect.center)


    def rotate_guns(self, ship):
        """Rotates the guns in relation to direction of the mouse cursor"""
        direction = pygame.math.Vector2(pygame.mouse.get_pos()) - pygame.math.Vector2(self.rect.center)
        radius, angle = direction.as_polar()
        if not ship.rotation:
            if self.rect.centery <= ship.vert_image_rect.centery and angle <= 0:
                self._update_image(angle)
            if self.rect.centery >= ship.vert_image_rect.centery and angle > 0:
                self._update_image(angle)
        else:
            if self.rect.centerx <= ship.horiz_image_rect.centerx and (angle <= -90 or angle >= 90):
                self._update_image(angle)
            if self.rect.centerx >= ship.horiz_image_rect.centerx and (angle >= -90 and angle <= 90):
                self._update_image(angle)

    def update(self, ship): 
        """
        Updating the guns Positions on the Ship
        """
        self.rotate_guns(ship)
        if ship.rotation == False: 
            self.rect.center = (ship.rect.centerx, ship.rect.centery + (ship.image.get_height()//2 * self.offset))
        else: 
            self.rect.center = (ship.rect.centerx + (ship.image.get_width()//2 * -self.offset), ship.rect.centery)

    def draw(self, window, ship): 
        self.update(ship)
        window.blit(self.image, self.rect)

class Button: 
    def __init__(self, image, size, pos, message):
        self.name = message
        self.image = image
        self.image_larger = self.image
        self.image_larger = pygame.transform.scale(self.image_larger, (size[0] + 10, size[1] + 10)) 
        self.rect = self.image.get_rect()
        self.rect.topleft = pos
        self.radar_used = 0
        self.active = False

        self.message = self.add_text(message)
        self.message_rect = self.message.get_rect(center = self.rect.center)

    def add_text(self, message):
        '''
        Add font to a button image
        '''
        font = pygame.font.SysFont('Stencil', 15)
        message = font.render(message, 1, (255, 255, 255))
        return message

    def focus_on_button(self, window): 
        """
        Brings attentino to which button is being focused on
        """
        if self.rect.collidepoint(pygame.mouse.get_pos()): 
            window.blit(self.image_larger, (self.rect[0] - 5, self.rect[1] - 5, self.rect[2], self.rect[3]))
        else:
            window.blit(self.image, self.rect)

    def action_on_press(self): 
        """
        Adds functionality to buttons
        """
        if self.name == 'Randomize':
            self.randomize_ship_positions(player_fleet, player_grid)
            self.randomize_ship_positions(computer_fleet, comupter_grid)
        elif self.name == 'Reset': 
            self.reset_ships(player_fleet)
        elif self.name == 'Deploy': 
            self.deployment_phase()

    def reset_ships(self, ship_list): 
        '''
        Resets ships to original location
        '''
        if DEPLOYMENT == True: 
            for ship in ship_list: 
                ship.return_to_default_position()

    def randomize_ship_positions(self, ship_list, game_grid):
        if DEPLOYMENT == True:
            random_ship_location(ship_list, game_grid)

    def deployment_phase(self): 
        pass

    def draw(self, window):
        self.focus_on_button(window)
        window.blit(self.message, self.message_rect)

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
        ship.snap_to_grid_edge(player_grid)
        ship.snap_to_grid(player_grid)
    
    for ship in computer_fleet:
        ship.draw(window)
        ship.snap_to_grid_edge(comupter_grid)
        ship.snap_to_grid(comupter_grid)

    for button in BUTTONS:
        button.draw(window)
  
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

def random_ship_location(ship_list, game_grid): 
    """
    Selects random locations on the game grid for the battleships
    """
    place_ships = []
    for i, ship in enumerate(ship_list): 
        valid_position = False
        while valid_position == False: 
            ship.return_to_default_position()
            rotate_ship = random.choice([True, False])
            if rotate_ship == True: 
                y_axis = random.randint(0, 9)
                x_axis = random.randint(0, 9 - (ship.horiz_image.get_width()//40))
                ship.rotate_ship(True)
                ship.rect.topleft = game_grid[y_axis][x_axis]
            else: 
                y_axis = random.randint(0, 9 - (ship.vert_image.get_height()//40))
                x_axis = random.randint(0, 9)
                ship.rect.topleft = game_grid[y_axis][x_axis]
            
            if len(place_ships) > 0: 
                for item in place_ships:
                    if ship.rect.colliderect(item.rect): 
                        valid_position = False
                        break
                    else: 
                        valid_position = True
            else: 
                valid_position = True
        place_ships.append(ship)

def deployment_phase(deployment): 
    if deployment == True: 
        return False
    else:
        return True 

#Game Settings/Variables
SCREENWIDTH = 1008 #(SCALE FACTOR BY 1.25!!!!)
SCREENHEIGHT = 768
ROWS = 10
COLUMNS = 10
CELLSIZE = 40
DEPLOYMENT = True

#Colors


#Pygame Display
GAMESCREEN = pygame.display.set_mode((SCREENWIDTH, SCREENHEIGHT))
pygame.display.set_caption('Battleship')

#Game Lists/Dictionaries
FLEET = {
    # name, image, position, size, number of guns, gun file path, gun size, gun coordinate offset
    'battleship': ['battleShip', 'assets/images/ships/battleship/battleship.png',(100, 450),(32, 156), 
                   4, 'assets/images/ships/battleship/battleshipgun.png',(0.4, 0.125) ,[-0.525, -0.34, 0.67, 0.49]],
    'cruiser': ['cruiser', 'assets/images/ships/cruiser/cruiser.png', (160, 450), (32, 156),
                2, 'assets/images/ships/cruiser/cruisergun.png', (0.4, 0.125), [-0.36, 0.64]],
    'destroyer': ['destroyer', 'assets/images/ships/destroyer/destroyer.png', (220, 450), (24, 116),
                  2, 'assets/images/ships/destroyer/destroyergun.png', (0.5, 0.15), [-0.52, 0.71]],
    'patrol boat': ['patrol boat', 'assets/images/ships/patrol boat/patrol boat.png', (340, 450), (16, 76),
                    0, '', None, None],
    'submarine': ['submarine', 'assets/images/ships/submarine/submarine.png', (280, 450), (24, 116),
                  1, 'assets/images/ships/submarine/submarinegun.png', (0.25, 0.125), [-0.45]],
    'carrier': ['carrier', 'assets/images/ships/carrier/carrier.png', (40, 450), (36, 196),
                0, '', None, None],
    'rescue ship': ['rescue ship', 'assets/images/ships/rescue ship/rescue ship.png', (400, 450), (16, 76),
                    0, '', None, None]
}


#Loading Game Variables
player_grid = create_game_grid(ROWS, COLUMNS, CELLSIZE, (40,40))
player_logic = update_game_logic(ROWS, COLUMNS)
player_fleet = create_fleet()


comupter_grid = create_game_grid(ROWS, COLUMNS, CELLSIZE, (SCREENWIDTH - (ROWS * CELLSIZE), 40))
computer_logic = update_game_logic(ROWS, COLUMNS)
computer_fleet = create_fleet()
random_ship_location(computer_fleet, comupter_grid)

print_game_logic()

#Loading Game Images and Sounds
BUTTON_IMAGE = load_image('assets/images/buttons/button.png', (120, 40))
BUTTONS = [
    Button(BUTTON_IMAGE, (120, 40), (15, 700), 'Randomize'),
    Button(BUTTON_IMAGE, (120, 40), (150, 700), 'Reset'),
    Button(BUTTON_IMAGE, (120, 40), (285, 700), 'Deploy')
]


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
                if DEPLOYMENT == True:
                    for ship in player_fleet: 
                        if ship.rect.collidepoint(pygame.mouse.get_pos()):
                            ship.active = True
                            sort_fleet(ship, player_fleet)
                            ship.select_ship_and_move()
                
                for button in BUTTONS:
                    if button.rect.collidepoint(pygame.mouse.get_pos()): 
                        button.action_on_press()
                        if button.name == 'Deploy': 
                            status = deployment_phase(DEPLOYMENT)
                            DEPLOYMENT = status

            elif event.button == 3: 
                if DEPLOYMENT == True: 
                    for ship in player_fleet: 
                        if ship.rect.collidepoint(pygame.mouse.get_pos()) and not ship.check_for_rotate_collisions(player_fleet): 
                            ship.rotate_ship(True)

    update_game_screen(GAMESCREEN)     