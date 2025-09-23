import pygame
import math  # для розрахунку відстані

# --- кольори ---
black = (0,0,0)
white = (255,255,255)
blue = (0,0,255)
green = (0,255,0)
red = (255,0,0)
purple = (255,0,255)
yellow = (255, 255, 0)

Trollicon = pygame.image.load('images/pacman.png')
pygame.display.set_icon(Trollicon)

pygame.mixer.init()
# pygame.mixer.music.load('pacman.mp3')
# pygame.mixer.music.play(-1, 0.0)

# --- швидкість руху для всіх об'єктів ---
SPEED = 15

# --- клас стінки ---
class Wall(pygame.sprite.Sprite):
    def __init__(self,x,y,width,height, color):
        super().__init__()
        self.image = pygame.Surface([width, height])  # створюємо прямокутник
        self.image.fill(color)
        self.rect = self.image.get_rect()
        self.rect.top = y
        self.rect.left = x

# створюємо кімнату з усіма стінами
def setupRoomOne(all_sprites_list):
    wall_list = pygame.sprite.RenderPlain()
    walls = [ [0,0,6,600],[0,0,600,6],[0,600,606,6],[600,0,6,606],
              [300,0,6,66],[60,60,186,6],[360,60,186,6],[60,120,66,6],
              [60,120,6,126],[180,120,246,6],[300,120,6,66],[480,120,66,6],
              [540,120,6,126],[120,180,126,6],[120,180,6,126],[360,180,126,6],
              [480,180,6,126],[180,240,6,126],[180,360,246,6],[420,240,6,126],
              [240,240,42,6],[324,240,42,6],[240,240,6,66],[240,300,126,6],
              [360,240,6,66],[0,300,66,6],[540,300,66,6],[60,360,66,6],
              [60,360,6,186],[480,360,66,6],[540,360,6,186],[120,420,366,6],
              [120,420,6,66],[480,420,6,66],[180,480,246,6],[300,480,6,66],
              [120,540,126,6],[360,540,126,6] ]
    # додаємо кожну стінку до списку
    for item in walls:
        wall = Wall(item[0], item[1], item[2], item[3], blue)
        wall_list.add(wall)
        all_sprites_list.add(wall)
    return wall_list

# створюємо ворота, через які виходять привиди
def setupGate(all_sprites_list):
    gate = pygame.sprite.RenderPlain()
    gate.add(Wall(282,242,42,2,white))
    all_sprites_list.add(gate)
    return gate

# --- клас для точок, які збирає pacman ---
class Block(pygame.sprite.Sprite):
    def __init__(self, color, width, height):
        super().__init__()
        self.image = pygame.Surface([width, height])
        self.image.fill(white)
        self.image.set_colorkey(white)  # фон прозорий
        pygame.draw.ellipse(self.image,color,[0,0,width,height])  # малюємо кружечок
        self.rect = self.image.get_rect() 

# --- клас Пакмена ---
class Player(pygame.sprite.Sprite):
    change_x=0
    change_y=0
  
    def __init__(self, x, y, filename):
        super().__init__()
        self.original_image = pygame.image.load(filename).convert_alpha()
        self.image = self.original_image
        self.rect = self.image.get_rect()
        self.rect.top = y
        self.rect.left = x

    # змінюємо швидкість pacman
    def changespeed(self, x, y):
        self.change_x += x
        self.change_y += y
        self.update_direction()

    # повертаємо спрайт pacman у напрямку руху
    def update_direction(self):
        if self.change_x > 0: self.image = self.original_image
        elif self.change_x < 0: self.image = pygame.transform.flip(self.original_image, True, False)
        elif self.change_y < 0: self.image = pygame.transform.rotate(self.original_image, 90)
        elif self.change_y > 0: self.image = pygame.transform.rotate(self.original_image, -90)
          
    # оновлюємо позицію pacman з перевіркою на стіни і ворота
    def update(self,walls,gate):
        old_x=self.rect.left
        new_x=old_x+self.change_x
        self.rect.left = new_x
        
        old_y=self.rect.top
        new_y=old_y+self.change_y

        # перевірка зіткнення зі стінами по x
        x_collide = pygame.sprite.spritecollide(self, walls, False)
        if x_collide:
            self.rect.left = old_x
        else:
            self.rect.top = new_y
            # перевірка зіткнення по y
            y_collide = pygame.sprite.spritecollide(self, walls, False)
            if y_collide:
                self.rect.top = old_y

        # перевірка на ворота
        if gate != False and pygame.sprite.spritecollide(self, gate, False):
            self.rect.left=old_x
            self.rect.top=old_y

# --- привиди: маршрути патрулювання ---
Pinky_directions = [[0,-SPEED,4],[SPEED,0,9],[0,SPEED,11],[-SPEED,0,23],[0,SPEED,7],
                    [SPEED,0,3],[0,-SPEED,3],[SPEED,0,19],[0,SPEED,3],[SPEED,0,3],
                    [0,SPEED,3],[SPEED,0,3],[0,-SPEED,15],[-SPEED,0,7],[0,SPEED,3],
                    [-SPEED,0,19],[0,-SPEED,11],[SPEED,0,9]]
Blinky_directions = [[0,-SPEED,4],[SPEED,0,9],[0,SPEED,11],[SPEED,0,3],[0,SPEED,7],
                     [-SPEED,0,11],[0,SPEED,3],[SPEED,0,15],[0,-SPEED,15],[SPEED,0,3],
                     [0,-SPEED,11],[-SPEED,0,3],[0,-SPEED,11],[-SPEED,0,3],[0,-SPEED,3],
                     [-SPEED,0,7],[0,-SPEED,3],[SPEED,0,15],[0,SPEED,15],[-SPEED,0,3],
                     [0,SPEED,3],[-SPEED,0,3],[0,-SPEED,7],[-SPEED,0,3],[0,SPEED,7],
                     [-SPEED,0,11],[0,-SPEED,7],[SPEED,0,5]]
Inky_directions = [[SPEED,0,2],[0,-SPEED,4],[SPEED,0,10],[0,SPEED,7],[SPEED,0,3],[0,-SPEED,3],
                   [SPEED,0,3],[0,-SPEED,15],[-SPEED,0,15],[0,SPEED,3],[SPEED,0,15],[0,SPEED,11],
                   [-SPEED,0,3],[0,-SPEED,7],[-SPEED,0,11],[0,SPEED,3],[-SPEED,0,11],[0,SPEED,7],
                   [-SPEED,0,3],[0,-SPEED,3],[-SPEED,0,3],[0,-SPEED,15],[SPEED,0,15],[0,SPEED,3],
                   [-SPEED,0,15],[0,SPEED,11],[SPEED,0,3],[0,-SPEED,11],[SPEED,0,11],[0,SPEED,3],
                   [SPEED,0,1]]
Clyde_directions = [[-SPEED,0,2],[0,-SPEED,4],[SPEED,0,5],[0,SPEED,7],[-SPEED,0,11],[0,-SPEED,7],
                    [-SPEED,0,3],[0,SPEED,7],[-SPEED,0,7],[0,SPEED,15],[SPEED,0,15],[0,-SPEED,3],
                    [-SPEED,0,11],[0,-SPEED,7],[SPEED,0,3],[0,-SPEED,11],[SPEED,0,9]]

# --- клас привида ---
class Ghost(Player):
    def __init__(self, x, y, filename, ghost_type, difficulty):
        super().__init__(x, y, filename)
        self.ghost_type = ghost_type
        self.difficulty = difficulty
        
        self.exit_target = (287, 199)  # куди виходить привид з будинку
        self.state = "in_house" if self.ghost_type != "blinky" else "free"

        self.patrol_routes = {"blinky": Blinky_directions, "pinky": Pinky_directions, 
                              "inky": Inky_directions, "clyde": Clyde_directions}
        self.directions = self.patrol_routes.get(ghost_type, [])
        self.dir_len = len(self.directions) - 1
        self.turn = 0
        self.steps = 0

    # перевіряємо, чи привид бачить pacman
    def can_see_pacman(self, pacman):
        dist = math.hypot(self.rect.left - pacman.rect.left, self.rect.top - pacman.rect.top)
        if self.difficulty == 1:
            return dist <= 7 * SPEED
        if self.difficulty == 2:
            return dist <= 12 * SPEED
        return True  # рівень 3 - завжди бачить

    # отримуємо ціль для руху привида
    def get_target(self, pacman, blinky=None):
        if not self.can_see_pacman(pacman): return None
        
        if self.difficulty == 1 and self.ghost_type == "blinky":
            return (pacman.rect.left, pacman.rect.top)

        if self.difficulty == 2:
            if self.ghost_type == "blinky": return (pacman.rect.left, pacman.rect.top)
            if self.ghost_type == "pinky": return (pacman.rect.left + pacman.change_x * 4, pacman.rect.top + pacman.change_y * 4)

        if self.difficulty == 3:
            if self.ghost_type == "blinky": return (pacman.rect.left, pacman.rect.top)
            if self.ghost_type == "pinky": return (pacman.rect.left + pacman.change_x * 4, pacman.rect.top + pacman.change_y * 4)
            if self.ghost_type == "inky": return (606 - pacman.rect.left, 606 - pacman.rect.top)
            if self.ghost_type == "clyde":
                dist = math.hypot(self.rect.left - pacman.rect.left, self.rect.top - pacman.rect.top)
                return (30, 30) if dist < 8 * SPEED else (pacman.rect.left, pacman.rect.top)
        
        return None

    # патруль за маршрутом, якщо немає цілі
    def patrol(self):
        try:
            z = self.directions[self.turn][2]
            if self.steps < z:
                self.change_x, self.change_y = self.directions[self.turn][0], self.directions[self.turn][1]
                self.steps += 1
            else:
                self.turn = (self.turn + 1) % (self.dir_len + 1)
                self.change_x, self.change_y = self.directions[self.turn][0], self.directions[self.turn][1]
                self.steps = 0
        except IndexError:
            return

    # рух привида до цілі з перевіркою стін
    def _pathfind_to_target(self, target, walls):
        possible_moves = []
        directions = [[0, -SPEED], [0, SPEED], [-SPEED, 0], [SPEED, 0]]
        
        # не можна рухатись назад
        if self.change_x != 0: directions.remove([-self.change_x, 0])
        if self.change_y != 0: directions.remove([0, -self.change_y])

        for move_x, move_y in directions:
            self.rect.left += move_x
            self.rect.top += move_y
            if not pygame.sprite.spritecollide(self, walls, False):
                dist = abs(self.rect.left - target[0]) + abs(self.rect.top - target[1])
                possible_moves.append(((move_x, move_y), dist))
            self.rect.left -= move_x
            self.rect.top -= move_y

        if not possible_moves:
            self.change_x, self.change_y = -self.change_x, -self.change_y
            return

        possible_moves.sort(key=lambda x: x[1])
        self.change_x, self.change_y = possible_moves[0][0]

    # оновлюємо логіку привида кожен кадр
    def update_ai(self, pacman, walls, blinky_ref=None):
        if self.state == "in_house":
            self._pathfind_to_target(self.exit_target, walls)
            if abs(self.rect.left - self.exit_target[0]) < SPEED and abs(self.rect.top - self.exit_target[1]) < SPEED:
                self.rect.topleft = self.exit_target
                self.state = "free"
        elif self.state == "free":
            target = self.get_target(pacman, blinky_ref)
            if target is None: 
                self.patrol()
            else: 
                self._pathfind_to_target(target, walls)

# --- ініціалізація pygame ---
pygame.init()
screen = pygame.display.set_mode([606, 606])
pygame.display.set_caption('Pacman')
background = pygame.Surface(screen.get_size()).convert()
background.fill(black)
clock = pygame.time.Clock()
font = pygame.font.Font("freesansbold.ttf", 24)

# --- координати стартових позицій ---
w, p_h = 303 - 16, (7 * 60) + 19
m_h, b_h = (4 * 60) + 19, (3 * 60) + 19
i_w, c_w = 303 - 16 - 32, 303 + (32 - 16)

# --- головна функція гри ---
def startGame(difficulty=None):
    if difficulty is None:
        new_difficulty = 0
        while new_difficulty not in [1, 2, 3]:
            try:
                new_difficulty = int(input("оберіть рівень складності (1-легкий, 2-середній, 3-складний): "))
                if new_difficulty not in [1, 2, 3]: print("будь ласка, введіть число 1, 2, або 3.")
            except ValueError:
                print("це не число. будь ласка, введіть 1, 2, або 3.")
        difficulty = new_difficulty

    all_sprites_list, block_list = pygame.sprite.Group(), pygame.sprite.Group()
    monsta_list, pacman_collide = pygame.sprite.Group(), pygame.sprite.Group()
  
    wall_list = setupRoomOne(all_sprites_list)
    gate = setupGate(all_sprites_list)

    Pacman = Player(w, p_h, "images/pacman.png")
    all_sprites_list.add(Pacman); pacman_collide.add(Pacman)
   
    Blinky = Ghost(w, b_h, "images/Blinky.png", "blinky", difficulty)
    Pinky = Ghost(w, m_h, "images/Pinky.png", "pinky", difficulty)
    Inky = Ghost(i_w, m_h, "images/Inky.png", "inky", difficulty)
    Clyde = Ghost(c_w, m_h, "images/Clyde.png", "clyde", difficulty)
  
    ghosts = [Blinky, Pinky, Inky, Clyde]
    for ghost in ghosts:
        monsta_list.add(ghost); all_sprites_list.add(ghost)

    # розставляємо точки
    for row in range(19):
        for column in range(19):
            if (row in [7, 8]) and (column in [8, 9, 10]): continue
            block = Block(yellow, 4, 4)
            block.rect.x, block.rect.y = (30*column+6)+26, (30*row+6)+26
            if not pygame.sprite.spritecollide(block, wall_list, False) and not pygame.sprite.spritecollide(block, pacman_collide, False):
                block_list.add(block); all_sprites_list.add(block)

    bll = len(block_list)
    score = 0
    done = False

    while not done:
        # обробка подій клавіатури
        for event in pygame.event.get():
            if event.type == pygame.QUIT: done=True
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT: Pacman.changespeed(-SPEED,0)
                if event.key == pygame.K_RIGHT: Pacman.changespeed(SPEED,0)
                if event.key == pygame.K_UP: Pacman.changespeed(0,-SPEED)
                if event.key == pygame.K_DOWN: Pacman.changespeed(0,SPEED)
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_LEFT: Pacman.changespeed(SPEED,0)
                if event.key == pygame.K_RIGHT: Pacman.changespeed(-SPEED,0)
                if event.key == pygame.K_UP: Pacman.changespeed(0,SPEED)
                if event.key == pygame.K_DOWN: Pacman.changespeed(0,-SPEED)
          
        Pacman.update(wall_list,gate)

        # оновлюємо привидів
        Blinky.update_ai(Pacman, wall_list)
        Pinky.update_ai(Pacman, wall_list)
        Inky.update_ai(Pacman, wall_list, Blinky)
        Clyde.update_ai(Pacman, wall_list)
        for ghost in ghosts: ghost.update(wall_list, False)
      
        # рахунок
        score += len(pygame.sprite.spritecollide(Pacman, block_list, True))
      
        screen.fill(black)
        wall_list.draw(screen)
        gate.draw(screen)
        all_sprites_list.draw(screen)
        text=font.render("score: "+str(score)+"/"+str(bll), True, red)
        screen.blit(text, [10, 10])

        # перемога
        if score == bll:
            doNext("congratulations, you won!",145, difficulty); done = True 
        # поразка
        if pygame.sprite.spritecollide(Pacman, monsta_list, False):
            doNext("game over",235, difficulty); done = True 
      
        pygame.display.flip()
        clock.tick(10)

# екран після гри
def doNext(message, left, difficulty):
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: pygame.quit(); exit() 
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: pygame.quit(); exit()
                if event.key == pygame.K_RETURN: startGame(difficulty); return 

        w = pygame.Surface((400,200)); w.set_alpha(10); w.fill((128,128,128)); screen.blit(w, (100,200))
        text1=font.render(message, True, white); screen.blit(text1, [left, 233])
        text2=font.render("to play again, press enter.", True, white); screen.blit(text2, [135, 303])
        text3=font.render("to quit, press escape.", True, white); screen.blit(text3, [165, 333])
        pygame.display.flip()
        clock.tick(10)

startGame()
pygame.quit()
