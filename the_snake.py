from random import randint

import pygame as pg

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
SCREEN_CENTER = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвет фона - черный:
BOARD_BACKGROUND_COLOR = (0, 0, 0)

# Цвет границы ячейки
BORDER_COLOR = (93, 216, 228)

# Цвет яблока
APPLE_COLOR = (255, 0, 0)

# Цвет змейки
SNAKE_COLOR = (0, 255, 0)

# Скорость движения змейки:
SPEED = 20

# Настройка игрового окна:
screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pg.display.set_caption('Змейка')

# Настройка времени:
clock = pg.time.Clock()


class GameObject:
    """Родительский класс для игровых объектов."""

    def __init__(
            self,
            body_color: tuple = BOARD_BACKGROUND_COLOR,
            position: tuple = SCREEN_CENTER
    ) -> None:
        self.body_color = body_color
        self.position = position

    def draw_cell(self, position=None, color=None):
        """Отрисовка одной клетки цвета тела."""
        position = position or self.position
        color = color or self.body_color
        rect = pg.Rect(position, (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, color, rect)
        if color != BOARD_BACKGROUND_COLOR:
            pg.draw.rect(screen, BORDER_COLOR, rect, 1)

    def erase_cell(self, position=None, color=None):
        """Затирание одной клетки."""
        position = position or self.position
        color = color or self.body_color
        rect = pg.Rect(position, (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, color, rect)

    def draw(self) -> None:
        """Пустой метод отрисовки для переопределения дочерними классами."""
        raise NotImplementedError('Отсутствует имплементация функции')


class Apple(GameObject):
    """Класс яблока."""

    def __init__(
            self,
            body_color: tuple = APPLE_COLOR,
            occupied_cells: tuple = (SCREEN_CENTER)
    ) -> None:
        super().__init__(body_color=body_color)
        self.occupied_cells = (SCREEN_CENTER)
        self.randomize_position(occupied_cells)

    def randomize_position(self, occupied_cells) -> None:
        """Генерация координат внутри игрового поля."""
        while True:
            x = GRID_SIZE * randint(0, GRID_WIDTH - 1)
            y = GRID_SIZE * randint(0, GRID_HEIGHT - 1)
            if (x, y) not in occupied_cells:
                self.position = (x, y)
                break

    def draw(self):
        """Отрисовка яблока."""
        self.draw_cell()


class Snake(GameObject):
    """Класс змейки."""

    def __init__(
            self,
            position: tuple = SCREEN_CENTER,
            body_color: tuple = SNAKE_COLOR
    ) -> None:
        super().__init__(position=position)
        super().__init__(body_color=body_color)
        self.lenght: int = 1
        self.positions: list = [self.position]
        self.direction: tuple = RIGHT
        self.next_direction: tuple | None = None
        self.last: tuple | None = None

    def reset(self) -> None:
        """Установка координатов змейки в центре экрана."""
        self.lenght = 1
        self.positions = [self.position]

    def get_head_position(self) -> tuple:
        """Возвращает координаты головы змейки."""
        return self.positions[0]

    def has_collision(self) -> bool:
        """Возвращает bool столкновения змейки."""
        return self.get_head_position() in self.positions[1:]

    def move(self) -> None:
        """Метод реализует движение змейки."""
        # Поиск новых координат головы змейки.
        dx, dy = self.direction
        old_x, old_y = self.get_head_position()
        new_x = (old_x + dx * GRID_SIZE) % SCREEN_WIDTH
        new_y = (old_y + dy * GRID_SIZE) % SCREEN_HEIGHT

        # Добавление нового блока змейки и удаление старого.
        self.positions.insert(0, (new_x, new_y))
        if len(self.positions) > self.lenght:
            self.last = self.positions.pop()

    def draw(self):
        """Отрисовка змейки."""
        self.draw_cell(self.get_head_position())
        if self.last:
            self.erase_cell(self.last, BOARD_BACKGROUND_COLOR)

    def update_direction(self):
        """Метод обновления направления после нажатия кнопки игроком."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None


def handle_keys(game_object):
    """Метод обрабатывает ввод игрока."""
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            raise SystemExit
        elif event.type == pg.KEYDOWN:
            if event.key == pg.K_UP and game_object.direction != DOWN:
                game_object.next_direction = UP
            elif event.key == pg.K_DOWN and game_object.direction != UP:
                game_object.next_direction = DOWN
            elif event.key == pg.K_LEFT and game_object.direction != RIGHT:
                game_object.next_direction = LEFT
            elif event.key == pg.K_RIGHT and game_object.direction != LEFT:
                game_object.next_direction = RIGHT


def main():
    """Основной функционал программы."""
    pg.init()
    snake = Snake()
    apple = Apple()

    # Отрисовка фона.
    screen.fill(BOARD_BACKGROUND_COLOR)

    while True:
        clock.tick(SPEED)
        handle_keys(snake)
        snake.update_direction()
        snake.move()
        if snake.has_collision():
            screen.fill(BOARD_BACKGROUND_COLOR)
            snake.reset()
            apple.randomize_position(apple.occupied_cells)
        # Проверка съедания яблока змейкой.
        elif apple.position == snake.get_head_position():
            snake.lenght += 1
            apple.randomize_position(snake.positions)

        # Отрисовка игровых объектов.
        snake.draw()
        apple.draw()
        pg.display.update()


if __name__ == '__main__':
    main()
