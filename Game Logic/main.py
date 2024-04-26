import pygame
import random

pygame.init()
pygame.mixer.init()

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
            update_game_screen(GAMESCREEN, GAMESTATE)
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
        Brings attention to which button is being focused on
        """
        if self.active: 
            if self.rect.collidepoint(pygame.mouse.get_pos()): 
                window.blit(self.image_larger, (self.rect[0] - 5, self.rect[1] - 5, self.rect[2], self.rect[3]))
            else:
                window.blit(self.image, self.rect)

    def action_on_press(self): 
        """
        Adds functionality to buttons
        """
        computer_selected = None
        if self.active:
            if self.name == 'Randomize':
                self.randomize_ship_positions(player_fleet, player_grid)
                self.randomize_ship_positions(computer_fleet, comupter_grid)
            elif self.name == 'Reset': 
                self.reset_ships(player_fleet)
            elif self.name == 'Deploy': 
                self.deployment_phase()
            elif self.name == 'Quit': 
                pass
            elif self.name == 'Redeploy': 
                self.restart_the_game()
            elif self.name == 'Easy Computer': 
                computer = Easy_Computer()
                computer_selected = 'Easy'
            elif self.name == 'Hard Computer': 
                computer = Hard_Computer()
                computer_selected = 'Hard'
        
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

    def update_buttons(self, game_status): 
        '''
        Update the buttons per game stage
        '''
        if self.name == 'Deploy' and game_status == False: 
            self.name = 'Redeploy'
        elif self.name == 'Redeploy' and game_status == True:
            self.name = 'Deploy'
        if self.name == 'Reset' and game_status == False: 
            self.name = 'Radar Scan'
        elif self.name == 'Radar Scan' and game_status == True: 
            self.name = 'Reset'
        if self.name == 'Randomize' and game_status == False: 
            self.name = 'Quit'
        elif self.name == 'Quit' and game_status == True: 
            self.name = 'Randomize'
        self.message = self.add_text(self.name)
        self.message_rect = self.message.get_rect(center = self.rect.center)
        
    def restart_the_game(self): 
        '''
        Restarts the game if redeploy button is hit
        '''
        TOKENS.clear()
        self.reset_ships(player_fleet)
        self.randomize_ship_positions(computer_fleet, comupter_grid)
        update_game_logic(comupter_grid, computer_fleet, computer_logic)
        update_game_logic(player_grid, player_fleet, player_logic)

    def draw(self, window):
        self.update_buttons(DEPLOYMENT)
        self.focus_on_button(window)
        window.blit(self.message, self.message_rect)

class Player: 
    def __init__(self): 
        self.turn = True
    
    def make_attack(self, grid, logic_grid): 
        '''
        When it's the player's turn, the player may select a grid to fire on
        '''
        pos_x, pos_y = pygame.mouse.get_pos()

        if pos_x >= grid[0][0][0] and pos_x <= grid[0][-1][0] + 40 and pos_y >= grid[0][0][1] and pos_y <= grid[-1][0][1] + 40: 
            for i, row_x in enumerate(grid): 
                for j, col_x in enumerate(row_x): 
                    if pos_x >= col_x[0] and pos_x < col_x[0] + 40 and pos_y >= col_x[1] and pos_y <= col_x[1] + 40: 
                        if logic_grid[i][j] != ' ':
                            if logic_grid[i][j] == 'o':
                               # print('Hit')
                                TOKENS.append(Tokens(REDTOKEN, grid[i][j], 'Hit', None, None, None))
                                logic_grid[i][j] = 'T' 
                                SHOTSOUND.play()
                                HITSOUND.play()
                                self.turn = False
                        else: 
                            logic_grid[i][j] = 'x'
                            #print('Miss')
                            SHOTSOUND.play()
                            MISSSOUND.play()
                            TOKENS.append(Tokens(GREENTOKEN, grid[i][j], 'Miss', None, None, None))
                            self.turn = False

class Easy_Computer:
    def __init__(self): 
        self.turn = False
        self.name = 'Easy Computer'
        self.status = self.computer_status('Thinking')
    
    def computer_status(self, message): 
        '''
        Logic for Computer
        '''
        image = pygame.font.SysFont('Stencil', 15)
        message = image.render(message, 1, (0, 0, 0))
        return message

    def make_attack(self, game_logic): 
   #     print('Computer Turn')
   #     print('Current Logic',  game_logic)
      #  COMPUTERTIMER = pygame.time.get_ticks()
        if self.turn: 
            valid_choice = False
            while not valid_choice: 
                row_x = random.randint(0, 9)
                col_x = random.randint(0, 9)

                if game_logic[row_x][col_x] == ' ' or game_logic[row_x][col_x] == 'o': 
                    valid_choice = True
     #       print("Computer chose row:", row_x, "column:", col_x)
           
            if game_logic[row_x][col_x] == 'o': 
     #           print('Hit Player Ship')
                TOKENS.append(Tokens(REDTOKEN, player_grid[row_x][col_x], 'Hit', FIRETOKENIMAGELIST, EXPLOSIONIMAGELIST, None))
                game_logic[row_x][col_x] = 'T'
                SHOTSOUND.play()
                HITSOUND.play()
                self.turn = False
            else: 
                game_logic[row_x][col_x] = 'x'
                print('Miss')
                TOKENS.append(Tokens(BLUETOKEN, player_grid[row_x][col_x], 'Miss', None, None, None))
                SHOTSOUND.play()
                MISSSOUND.play()
                self.turn = False
  #              print("Current game state after attack:", game_logic)
        else: 
            print("Computer's turn skipped due to time constraint")
     #   print('Computer Turn Ends')
       
        return self.turn
    
    def draw(self, window): 
        if self.turn: 
            window.blit(self.status, (comupter_grid[0][0][0] - CELLSIZE, comupter_grid[-1][-1][1] + CELLSIZE))

class Hard_Computer(Easy_Computer):
    def __init__(self):
        super().__init__()
        self.moves = []
        self.name = 'Hard Computer'


    def makeAttack(self, gamelogic):
   #     print("Current moves:", self.moves)
        if len(self.moves) == 0:
         #   COMPTURNTIMER = pygame.time.get_ticks()
     #       print("No moves available. Selecting random attack.")
            if self.turn:
                validChoice = False
                while not validChoice:
                    rowX = random.randint(0, 9)
                    rowY = random.randint(0, 9)

                    if gamelogic[rowX][rowY] == ' ' or gamelogic[rowX][rowY] == 'o':
                        validChoice = True

                if gamelogic[rowX][rowY] == 'o':
                    TOKENS.append(
                        Tokens(REDTOKEN, player_grid[rowX][rowY], 'Hit', FIRETOKENIMAGELIST, EXPLOSIONIMAGELIST, None))
                    gamelogic[rowX][rowY] = 'T'
                    SHOTSOUND.play()
                    HITSOUND.play()
                    self.generate_moves((rowX, rowY), gamelogic)
                    self.turn = False
                else:
                    gamelogic[rowX][rowY] = 'x'
                    TOKENS.append(Tokens(BLUETOKEN, player_grid[rowX][rowY], 'Miss', None, None, None))
                    SHOTSOUND.play()
                    MISSSOUND.play()
                    self.turn = False

        elif len(self.moves) > 0:
            #COMPTURNTIMER = pygame.time.get_ticks()
        #    print("Using stored moves to attack.")
            if self.turn:
                rowX, rowY = self.moves[0]
                TOKENS.append(Tokens(REDTOKEN, player_grid[rowX][rowY], 'Hit', FIRETOKENIMAGELIST, EXPLOSIONIMAGELIST, None))
                gamelogic[rowX][rowY] = 'T'
                SHOTSOUND.play()
                HITSOUND.play()
                self.moves.remove((rowX, rowY))
                self.turn = False
        return self.turn


    def generate_moves(self, coords, grid, lstDir=None):
        x, y = coords
       # print("Generating moves for coords:", coords, "Direction:", lstDir)
        nx, ny = 0, 0
        for direction in ['North', 'South', 'East', 'West']:
            if direction == 'North' and lstDir != 'North':
                nx = x - 1
                ny = y
                if not (nx > 9 or ny > 9 or nx < 0 or ny < 0):
                    if (nx, ny) not in self.moves and grid[nx][ny] == 'o':
                        self.moves.append((nx, ny))
                        self.generate_moves((nx, ny), grid, 'South')

            if direction == 'South' and lstDir != 'South':
                nx = x + 1
                ny = y
                if not (nx > 9 or ny > 9 or nx < 0 or ny < 0):
                    if (nx, ny) not in self.moves and grid[nx][ny] == 'o':
                        self.moves.append((nx, ny))
                        self.generate_moves((nx, ny), grid, 'North')

            if direction == 'East' and lstDir != 'East':
                nx = x
                ny = y + 1
                if not (nx > 9 or ny > 9 or nx < 0 or ny < 0):
                    if (nx, ny) not in self.moves and grid[nx][ny] == 'o':
                        self.moves.append((nx, ny))
                        self.generate_moves((nx, ny), grid, 'West')

            if direction == 'West' and lstDir != 'West':
                nx = x
                ny = y - 1
                if not (nx > 9 or ny > 9 or nx < 0 or ny < 0):
                    if (nx, ny) not in self.moves and grid[nx][ny] == 'o':
                        self.moves.append((nx, ny))
                        self.generate_moves((nx, ny), grid, 'East')
        return

class Tokens: 
    def __init__(self, image, pos, action, image_list = None, explosion_list = None, sound_file = None): 
        self.image = image
        self.rect = self.image.get_rect()
        self.pos = pos
        self.rect.topleft = self.pos
        self.image_list = image_list
        self.explosion_list = explosion_list
        self.action = action 
        self.sound_file = sound_file
        self.timer = pygame.time.get_ticks()
        self.image_index = 0
        self.explosion_index = 0
        self.explosion = False

    def animate_explosion(self): 
        '''
        Animates Explosion sequence
        '''
        self.explosion_index += 1
        if self.explosion_index < len(self.explosion_list):
            return self.explosion_list[self.explosion_index]
        else: 
            return self.animate_fire()
    
    def animate_fire(self):
        '''
        Animates fire sequence
        '''
        if pygame.time.get_ticks() - self.timer >= 100: 
             self.timer = pygame.time.get_ticks()
             self.image_index += 1
        if self.image_index < len(self.image_list):
            return self.image_list[self.image_index]
        else:
            self.image_index = 0
            return self.image_list[self.image_index]
        
    def draw(self, window): 
        '''
        Draws Tokens to screen
        '''
        if not self.image_list: 
            window.blit(self.image, self.rect)
        else: 
            self.image = self.animate_explosion()
            self.rect = self.image.get_rect(topleft = self.pos)
            self.rect[1] = self.pos[1] - 10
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

def create_game_logic(rows, cols): 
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

def deployment_screen(window): 
    window.fill((0, 0, 0))

    window.blit(BACKGROUND, (0, 0))
    window.blit(PGAMEGRIDIMG, (0, 0))
    window.blit(CGAMEGRIDIMG, (comupter_grid[0][0][0] - 40, comupter_grid[0][0][1] - 40))

    #Draws Player and Computer Grids
    #show_grid_screen(window, player_grid, comupter_grid, CELLSIZE)
  
    #Draws ship to screen
    for ship in player_fleet: 
        ship.draw(window)
        ship.snap_to_grid_edge(player_grid)
        ship.snap_to_grid(player_grid)
    
    display_ship_names(window)

    for ship in computer_fleet:
        ship.draw(window)
        ship.snap_to_grid_edge(comupter_grid)
        ship.snap_to_grid(comupter_grid)

    for button in BUTTONS:
        if button.name in ['Randomize', 'Reset', 'Deploy', 'Quit', 'Radar Scan', 'Redeploy']:
            button.active = True
            button.draw(window)
        else:
            button.active = False
    
    computer.draw(window)

    for token in TOKENS: 
        token.draw(window)

    radar_scan = display_radar_scanner(RADARGRIDIMAGES, INDEXNUM, SCANNER)
    if not radar_scan: 
        pass
    else:
        window.blit(radar_scan, (comupter_grid[0][0][0], comupter_grid[0][-1][1]))
        window.blit(RADARGRID, (comupter_grid[0][0][0], comupter_grid[0][-1][1]))

    RBlip = display_radar_blip(INDEXNUM, BLIPPOSITION)
    if RBlip: 
        window.blit(RBlip, (comupter_grid[BLIPPOSITION[0]] [BLIPPOSITION[1]][0], 
                            comupter_grid[BLIPPOSITION[0]][BLIPPOSITION[1]][1]))

    update_game_logic(player_grid, player_fleet, player_logic)
    update_game_logic(comupter_grid, computer_fleet, computer_logic)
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

def load_animation_images(path, ani_num, size): 
    '''
    Load in a number of images to memory
    '''
    image_list = []
    for num in range(ani_num): 
        if num < 10: 
            image_list.append(load_image(f'{path}00{num}.png', size))
        elif num < 100: 
            image_list.append(load_image(f'{path}0{num}.png', size))
        else: 
            image_list.append(load_image(f'{path}{num}.png', size))
    return image_list

def load_sprite_sheet_images(sprite_sheet, rows, cols, new_size, size): 
    image = pygame.Surface((128, 128))
    image.blit(sprite_sheet, (0, 0), (rows * size[0], cols * size[1], size[0], size[1]))
    image = pygame.transform.scale(image, (new_size[0], new_size[1]))
    image.set_colorkey((0, 0, 0))
    return image

def increase_animation_image(image_list, ind): 
    return image_list[ind]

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

def display_ship_names(window):
    """Posting the ship labels to the screen in the correct positions"""
    shipLabels = []
    for ship in ['carrier', 'battleship', 'cruiser', 'destroyer', 'submarine', 'patrol boat', 'rescue boat']:
        shipLabels.append(ship_label_maker(ship))
    startPos = 25
    for item in shipLabels:
        window.blit(item, (startPos, 600))
        startPos += 75

def main_menu_screen(window):
    window.fill((0, 0, 0))
    window.blit(MAINMENUIMAGE, (0, 0))

    for button in BUTTONS:
        if button.name in ['Easy Computer', 'Hard Computer']:
            button.active = True
            button.draw(window)
        else:
            button.active = False

def deployment_phase(deployment): 
    if deployment == True: 
        return False
    else:
        return True 

def pick_random_ship_location(game_logic): 
    valid_choice = False
    while not valid_choice: 
        pos_x = random.randint(0, 9)
        pos_y = random.randint(0, 9)
        if game_logic[pos_x][pos_y] == 'o': 
            valid_choice = True
    return (pos_x, pos_y)

def display_radar_scanner(image_list, index_num, SCANNER):
    if SCANNER == True and index_num <= 359: 
        image = increase_animation_image(image_list, index_num)
        return image
    else: 
        return False

def display_radar_blip(num, position): 
    if SCANNER: 
        image = None
        if position[0] >= 5 and position[1] >= 5:
            if num >= 0 and num <= 90: 
                image = increase_animation_image(RADARBLIPIMAGES, num // 10)
        elif position[0] < 5 and position[1] >= 5: 
            if num > 270 and num <= 360: 
                image = increase_animation_image(RADARBLIPIMAGES, (num // 4) // 10)
        elif position[0] < 5 and position[1] < 5:
            if num > 180 and num <= 270: 
                image = increase_animation_image(RADARBLIPIMAGES, (num // 3) // 10)
        elif position[0] >= 5 and position[1] < 5: 
            if num > 90 and num <= 180: 
                image = increase_animation_image(RADARBLIPIMAGES, (num // 2) // 10)
        return image

def update_game_logic(coord_grid, ship_list, game_logic): 
    """
    Updates the game grid with the position of the ships.
    """
    for i, row_x in enumerate(coord_grid):
        for j, col_x in enumerate(row_x):
            if game_logic[i][j] == 'T' or game_logic[i][j] == 'x':
                continue
            else: 
                game_logic[i][j] = ' '
                for ship in ship_list:
                    if pygame.rect.Rect(col_x[0], col_x[1], CELLSIZE, CELLSIZE).colliderect(ship.rect):
                        game_logic[i][j] = 'o'

def check_for_winners(grid):
    for row in grid:
        for cell in row:
            if cell == 'o':
                return False  # Found at least one ship, not all ships are sunk
    return True  # All ships are sunk

def ship_label_maker(msg):
    """Makes the ship labels to display on the screen"""
    textMessage = pygame.font.SysFont('Stencil', 15)
    textMessage = textMessage.render(msg, 1, (0, 17, 167))
    textMessage = pygame.transform.rotate(textMessage, 90)
    return textMessage

def take_turns(p1, p2):
  #  print(f'Player: {p1.turn}\nComputer:{p2.turn}')
    if p1.turn:
        p2.turn = False
    else:
    # print(p2.name)
        p2.turn = True
        if p2.name == 'Easy Computer':
            p2.make_attack(player_logic)
        elif p2.name == 'Hard Computer': 
            p2.makeAttack(player_logic)
    #    print('Attempted Attack')
        p1.turn = True


def end_screen(window):
    window.fill((0, 0, 0))

    window.blit(ENDSCREENIMAGE, (0, 0))

    for button in BUTTONS:
        if button.name in ['Easy Computer', 'Hard Computer', 'Quit']:
            button.active = True
            button.draw(window)
        else:
            button.active = False

def update_game_screen(window, GAMESTATE):
    if GAMESTATE == 'Main Menu':
        main_menu_screen(window)
    elif GAMESTATE == 'Deployment':
        deployment_screen(window)
    elif GAMESTATE == 'Game Over':
        end_screen(window)

    pygame.display.update()

#Game Settings/Variables
SCREENWIDTH = 1008 #(SCALE FACTOR BY 1.25!!!!)
SCREENHEIGHT = 768
ROWS = 10
COLUMNS = 10
CELLSIZE = 40
DEPLOYMENT = True
SCANNER = False
INDEXNUM = 0 
BLIPPOSITION = None
TURNTIMER = pygame.time.get_ticks()
GAMESTATE = 'Main Menu'

#Colors


#Pygame Display
GAMESCREEN = pygame.display.set_mode((SCREENWIDTH, SCREENHEIGHT))
pygame.display.set_caption('Battleship')
icon_image = pygame.image.load('assets/images/icon/icon.png')
pygame.display.set_icon(icon_image)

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
STAGE = ['Main Menu', 'Deployment', 'Game Over']

#Loading Game Variables
player_grid = create_game_grid(ROWS, COLUMNS, CELLSIZE, (40,40))
player_logic = create_game_logic(ROWS, COLUMNS)
player_fleet = create_fleet()


comupter_grid = create_game_grid(ROWS, COLUMNS, CELLSIZE, (SCREENWIDTH - (ROWS * CELLSIZE), 40))
computer_logic = create_game_logic(ROWS, COLUMNS)
computer_fleet = create_fleet()
random_ship_location(computer_fleet, comupter_grid)

print_game_logic()

#Loading Game Images and Sounds
MAINMENUIMAGE = load_image('assets/images/background/Battleship.jpg', (SCREENWIDTH // 3 * 2, SCREENHEIGHT))
ENDSCREENIMAGE = load_image('assets/images/background/Carrier.jpg', (SCREENWIDTH, SCREENHEIGHT))
BACKGROUND = load_image('assets/images/background/gamebg.png', (SCREENWIDTH, SCREENHEIGHT))
PGAMEGRIDIMG = load_image('assets/images/grids/player_grid.png', ((ROWS + 1) * CELLSIZE, (COLUMNS + 1) * CELLSIZE))
CGAMEGRIDIMG = load_image('assets/images/grids/comp_grid.png', ((ROWS + 1) * CELLSIZE, (COLUMNS + 1) * CELLSIZE))
BUTTONIMAGE1 = load_image('assets/images/buttons/button.png', (200, 80))
BUTTON_IMAGE = load_image('assets/images/buttons/button.png', (120, 40))
BUTTONS = [
    Button(BUTTON_IMAGE, (120, 40), (15, 700), 'Randomize'),
    Button(BUTTON_IMAGE, (120, 40), (150, 700), 'Reset'),
    Button(BUTTON_IMAGE, (120, 40), (285, 700), 'Deploy'),
    Button(BUTTONIMAGE1, (200, 80), (750, SCREENHEIGHT // 2 - 150), 'Easy Computer'),
    Button(BUTTONIMAGE1, (200, 80), (750, SCREENHEIGHT // 2 + 150), 'Hard Computer')
]

REDTOKEN  = load_image('assets/images/tokens/redtoken.png', (CELLSIZE, CELLSIZE))
GREENTOKEN = load_image('assets/images/tokens/greentoken.png', (CELLSIZE, CELLSIZE))
BLUETOKEN = load_image('assets/images/tokens/bluetoken.png', (CELLSIZE, CELLSIZE))
FIRETOKENIMAGELIST = load_animation_images('assets/images/tokens/fireloop/fire1_ ', 13, (CELLSIZE, CELLSIZE))
EXPLOSIONSPRITESHEET = pygame.image.load('assets/images/tokens/explosion/explosion.png').convert_alpha()
EXPLOSIONIMAGELIST = []
for row in range(8): 
    for col in range(8): 
        EXPLOSIONIMAGELIST.append(load_sprite_sheet_images(EXPLOSIONSPRITESHEET, col, row, (CELLSIZE, CELLSIZE), (128, 128)))

TOKENS = []

RADARGRIDIMAGES = load_animation_images('assets/images/radar_base/radar_anim',360, (ROWS * CELLSIZE, COLUMNS * CELLSIZE))
RADARBLIPIMAGES = load_animation_images('assets/images/radar_blip/blip_', 11, (40, 40))
RADARGRID = load_image('assets/images/grids/grid_faint.png', ((ROWS) * CELLSIZE, (COLUMNS) * CELLSIZE))

HITSOUND = pygame.mixer.Sound('assets/sounds/explosion.wav')
HITSOUND.set_volume(0.05)

SHOTSOUND = pygame.mixer.Sound('assets/sounds/gunshot.wav')
SHOTSOUND.set_volume(0.05)

MISSSOUND = pygame.mixer.Sound('assets/sounds/splash.wav')
MISSSOUND.set_volume(0.05)

VICTORYSOUND = pygame.mixer.Sound('assets/sounds/victory.mp3')
VICTORYSOUND.set_volume(0.5)
#VICTORYSOUND.play()

DEFEATSOUND = pygame.mixer.Sound('assets/sounds/defeat.mp3')
DEFEATSOUND.set_volume(0.5)
#DEFEATSOUND.play()

BACKGROUNDMUSIC = pygame.mixer.music.load('assets/sounds/background.mp3')
pygame.mixer.music.set_volume(0.2)
pygame.mixer.music.play(loops = -1)

#Initializing Player
player_1 = Player()
computer = Easy_Computer()

#Main Game Loop
run_game = True

while run_game: 
    for event in pygame.event.get(): 
       # print("Current game state:", GAMESTATE)
        if event.type == pygame.QUIT: 
            run_game = False
            pygame.quit()
        elif event.type == pygame.MOUSEBUTTONDOWN: 
            if event.button == 1:
               # print("Left mouse button clicked")
                if DEPLOYMENT == True:
                    for ship in player_fleet: 
                        if ship.rect.collidepoint(pygame.mouse.get_pos()):
                            ship.active = True
                            sort_fleet(ship, player_fleet)
                            ship.select_ship_and_move()

                else: 
                    if player_1.turn == True:
                       player_1.make_attack(comupter_grid, computer_logic)
                       if player_1.turn == False: 
                           TURNTIMER = pygame.time.get_ticks()
                
                for button in BUTTONS:
                    if button.rect.collidepoint(pygame.mouse.get_pos()): 
                #        print("Clicked on button:", button.name)
                 #       print("Button active:", button.active)
                        if button.name == 'Deploy' and button.active == True: 
                  #          print("Deploy button clicked and active")
                            status = deployment_phase(DEPLOYMENT)
                            DEPLOYMENT = status
                   #         print("Deployment status:", DEPLOYMENT)
                        elif button.name == 'Redeploy' and button.active == True: 
                            status = deployment_phase(DEPLOYMENT)
                            DEPLOYMENT = status
                        elif button.name == 'Quit' and button.active == True: 
                            run_game = False
                        elif button.name == 'Radar Scan' and button.active == True: 
                            SCANNER = True
                            INDEXNUM = 0
                            BLIPPOSITION = pick_random_ship_location(computer_logic)
                        elif (button.name == 'Easy Computer' or button.name == 'Hard Computer') and button.active == True: 
                            if button.name == 'Easy Computer':
                                computer = Easy_Computer()
                                print('Easy Computer Selected')

                            elif button.name == 'Hard Computer':
                                computer = Hard_Computer()
                                print('Hard Computer Selected')
                            if GAMESTATE == 'Game Over':
                                TOKENS.clear()
                                for ship in player_fleet:
                                    ship.return_to_default_position()
                                random_ship_location(computer_fleet, comupter_grid)
                                player_logic = create_game_logic(ROWS, COLUMNS)
                                update_game_logic(player_grid, player_fleet, player_logic)
                                computer_logic = create_game_logic(ROWS, COLUMNS)
                                update_game_logic(comupter_grid, computer_fleet, computer_logic)
                                status = deployment_phase(DEPLOYMENT)
                                DEPLOYMENT = status
                            GAMESTATE = STAGE[1]
                        button.action_on_press()


            elif event.button == 2:
                print_game_logic()

            elif event.button == 3: 
                if DEPLOYMENT == True: 
                    for ship in player_fleet: 
                        if ship.rect.collidepoint(pygame.mouse.get_pos()) and not ship.check_for_rotate_collisions(player_fleet): 
                            ship.rotate_ship(True)
    take_turns(player_1, computer)

  #  if player_1.turn:
  #      print("Player's turn")
  #  else:
  #      print("Computer's turn")

    update_game_screen(GAMESCREEN, GAMESTATE)    
    if SCANNER == True: 
        INDEXNUM += 1
    
    if GAMESTATE == 'Deployment' and DEPLOYMENT != True:
        player1Wins = check_for_winners(computer_logic)
        computerWins = check_for_winners(player_logic)
#        print("Player 1 wins:", player1Wins)
 #       print("Computer wins:", computerWins)
        if player1Wins == True: 
            GAMESTATE = STAGE[2]
            VICTORYSOUND.play()
            print('Playing VICTORY sound')
        elif computerWins == True:
            GAMESTATE = STAGE[2]
            DEFEATSOUND.play()
            print('Playing DEFEAT sound')
  #          print("Winner condition triggered")