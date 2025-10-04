import pygame as pg
import random

pg.init()
pg.font.init()

font = pg.font.Font(None, 36)

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 800
screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
SCREEN_CENTER_X = SCREEN_WIDTH // 2
SCREEN_CENTER_Y = SCREEN_HEIGHT // 2
pg.display.set_caption("Snake Game")
CELL_SIZE = 50
CELL_WIDTH = SCREEN_WIDTH // CELL_SIZE
CELL_HEIGHT = SCREEN_HEIGHT // CELL_SIZE

FPS = 10
clock = pg.time.Clock()

# Colors
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLACK = (0, 0, 0)
LIGHT_GRAY = (100, 100, 100)
GRAY = (25, 25, 25)
DARK_GRAY = (15, 15, 15)
ORANGE = (255, 165, 0)
PURPLE = (100, 0, 220)
DARK_GREEN = (0, 100, 0)
YELLOW = (255, 255, 0)

def draw_text(surface: pg.surface.Surface, text: str, position: tuple[int, int] = (0, 0), color: tuple[int, int, int] = WHITE):
    text_surface = font.render(text, True, color)
    surface.blit(source=text_surface, dest=position)

class Fruit:
    def __init__(self, name = "Fruit", color=RED):
        self.name = name
        self.color = color
        self.position = (0, 0)
        self.randomize_position()

    def randomize_position(self, occupied_positions=set()):
        while True:
            self.position = (random.randint(0, CELL_WIDTH - 1) * CELL_SIZE,
                             random.randint(0, CELL_HEIGHT - 1) * CELL_SIZE)
            if self.position not in occupied_positions:
                break

    def draw(self, surface):
        pg.draw.rect(surface, self.color, (*self.position, CELL_SIZE, CELL_SIZE))

    def __repr__(self):
        return f"Fruit(name={self.name}, position={self.position})"

    def __str__(self):
        return f"Fruit with name {self.name} at position {self.position}"

class Snake:
    def __init__(self):
        self.positions = [(SCREEN_CENTER_X, SCREEN_CENTER_Y)]
        self.direction = (0, -CELL_SIZE)
        self.can_turn = False
        self.can_die = False

    def get_head_position(self):
        return self.positions[0]
    
    def turn(self, dir: tuple[int, int]):
        if (dir[0] * -1, dir[1] * -1) != self.direction and self.can_turn:
            self.direction = dir
            self.can_turn = False

    def move(self):
        cur = self.get_head_position()
        x, y = self.direction
        new = ((cur[0] + x) % SCREEN_WIDTH, (cur[1] + y) % SCREEN_HEIGHT)

        if new in self.positions[2:]:
            if self.can_die:
                self.reset()
            self.can_die = True
        else:
            self.positions.insert(0, new)
            self.positions.pop()
            self.can_die = False

        self.can_turn = True

    def reset(self):
        global score, game_over, running
        game_over_loop()
        self.positions = [(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)]
        self.direction = (0, -CELL_SIZE)
        score = 0
        self.can_die = False

    def grow(self):
        tail = self.positions[-1]
        self.positions.append(tail)

    def draw(self, surface):
        for p in self.positions:
            pg.draw.rect(surface, GREEN, (*p, CELL_SIZE, CELL_SIZE))

    def check_keybinds(self, event):
        if event.type == pg.KEYDOWN:
            match event.key:
                case pg.K_w:
                    self.turn((0, -CELL_SIZE))

                case pg.K_s:
                    self.turn((0, CELL_SIZE))

                case pg.K_a:
                    self.turn((-CELL_SIZE, 0))

                case pg.K_d:
                    self.turn((CELL_SIZE, 0))

    def check_collision(self, fruit: Fruit = None):
        if fruit and self.get_head_position() == fruit.position:
            self.grow()
            fruit.randomize_position({*self.positions})
            return True
        return False
    
    def __repr__(self):
        return f"Snake(length={len(self.positions)})"
    
    def __str__(self):
        return f"Snake with {len(self.positions)} segments"

running = True

def game_over_loop():
    global running
    while running:
        clock.tick(30)
        screen.fill(BLACK)
        draw_text(screen, "Game over!", (SCREEN_CENTER_X - CELL_SIZE, SCREEN_CENTER_Y - CELL_SIZE), WHITE)
        draw_text(screen, "Press R or Space to reset.", (SCREEN_CENTER_X - CELL_SIZE * 2.5, SCREEN_CENTER_Y), LIGHT_GRAY)
        for ev in pg.event.get():
            if ev.type == pg.QUIT:
                running = False
            if ev.type == pg.KEYDOWN:
                if ev.key == pg.K_r or ev.key == pg.K_SPACE:
                    main_loop()

        pg.display.flip()

def main_loop():
    global running
    is_dark = False
    snake = Snake()
    apple = Fruit("Apple", RED)
    carrot = Fruit("Carrot", ORANGE)
    blueberry = Fruit("Blueberry", PURPLE)
    avocado = Fruit("Avocado", DARK_GREEN)
    banana = Fruit("Banana", YELLOW)

    fruits = [apple, carrot, blueberry, avocado, banana]
    score = 0
    while running:
        clock.tick(FPS)
        screen.fill(BLACK)
        for i in range(CELL_WIDTH):
            is_dark = not is_dark
            for j in range(CELL_HEIGHT):
                if not is_dark:
                    pg.draw.rect(screen, GRAY, (i * CELL_SIZE, j * CELL_SIZE, CELL_SIZE, CELL_SIZE))
                else:
                    pg.draw.rect(screen, DARK_GRAY, (i * CELL_SIZE, j * CELL_SIZE, CELL_SIZE, CELL_SIZE))
                    
                is_dark = not is_dark

        snake.draw(screen)
        for fruit in fruits:
            fruit.draw(screen)

        for ev in pg.event.get():
            if ev.type == pg.QUIT:
                running = False
            snake.check_keybinds(ev)

        snake.move()
        for fruit in fruits:
            ate = snake.check_collision(fruit)
            if ate:
                score += 1
                
        draw_text(screen, f"Score: {score}", (10, 10))
        pg.display.flip()

if __name__ == '__main__':
    game_over_loop()

    pg.quit()