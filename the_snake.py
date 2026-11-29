from random import randint

import pygame

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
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
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pygame.display.set_caption('Змейка')

# Настройка времени:
clock = pygame.time.Clock()


class GameObject:
    """Родительский класс для игровых объектов."""

    def __init__(
            self,
            position: tuple = (0, 0),
            body_color: tuple = BOARD_BACKGROUND_COLOR
    ) -> None:
        self.position = position
        self.body_color = body_color

    def draw(self) -> None:
        """Пустой метод отрисовки для переопределения дочерними классами."""
        pass


class Apple(GameObject):
    """Класс яблока."""

    def randomize_position(self, occupied_cells: list) -> None:
        """Генерация координат внутри игрового поля."""
        while True:
            x = GRID_SIZE * randint(0, GRID_WIDTH - 1)
            y = GRID_SIZE * randint(0, GRID_HEIGHT - 1)
            if (x, y) not in occupied_cells:
                self.position = (x, y)
                break

    def __init__(
            self,
            position: tuple = (0, 0),
            body_color: tuple = APPLE_COLOR
    ) -> None:
        super().__init__(position, body_color)
        self.randomize_position([(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)])

    def draw(self):
        """Отрисовка яблока."""
        rect = pygame.Rect(self.position, (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Snake(GameObject):
    """Класс змейки."""

    def __init__(
            self,
            position: tuple = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2),
            body_color: tuple = SNAKE_COLOR
    ) -> None:
        super().__init__(position, body_color)
        self.lenght: int = 1
        self.positions: list = []
        self.positions.append(self.position)
        self.direction: tuple = RIGHT
        self.next_direction: tuple | None = None
        self.last: tuple | None = None

    def reset(self) -> None:
        """Установка координатов змейки в центре экрана."""
        self.__init__()

    def get_head_position(self) -> tuple:
        """Возвращает координаты головы змейки."""
        return self.positions[0]

    def has_collision(self) -> bool:
        """Возвращает bool столкновения змейки."""
        return self.get_head_position() in self.positions[1:]

    def move(self) -> None:
        """Метод реализует движение змейки."""
        # Поиск новых координат головы змейки.
        self.update_direction()
        dx, dy = self.direction
        old_x, old_y = self.get_head_position()
        new_x = (old_x + dx * GRID_SIZE) % SCREEN_WIDTH
        new_y = (old_y + dy * GRID_SIZE) % SCREEN_HEIGHT

        # Добавление нового блока змейки и удаление старого.
        self.positions.insert(0, (new_x, new_y))
        if self.has_collision():
            self.reset()
        if len(self.positions) > self.lenght:
            self.last = self.positions.pop()

    def draw(self):
        """Отрисовка змейки."""
        # Отрисовка тела змейки.
        for position in self.positions[:-1]:
            rect = (pygame.Rect(position, (GRID_SIZE, GRID_SIZE)))
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1)

        # Отрисовка головы змейки.
        head_rect = pygame.Rect(self.positions[0], (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(screen, self.body_color, head_rect)
        pygame.draw.rect(screen, BORDER_COLOR, head_rect, 1)

        # Затирание последнего сегмента.
        if self.last:
            last_rect = pygame.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pygame.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)

    def update_direction(self):
        """Метод обновления направления после нажатия кнопки игроком."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None


def check_if_eaten(snake: Snake, apple: Apple):
    """Метод удлиняет змейку, когда она ест яблоко."""
    if apple.position == snake.get_head_position():
        snake.lenght += 1
        apple.randomize_position(snake.positions)


def handle_keys(game_object):
    """Метод обрабатывает ввод игрока."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP and game_object.direction != DOWN:
                game_object.next_direction = UP
            elif event.key == pygame.K_DOWN and game_object.direction != UP:
                game_object.next_direction = DOWN
            elif event.key == pygame.K_LEFT and game_object.direction != RIGHT:
                game_object.next_direction = LEFT
            elif event.key == pygame.K_RIGHT and game_object.direction != LEFT:
                game_object.next_direction = RIGHT


def main():
    """Основной функционал программы."""
    pygame.init()
    snake = Snake()
    apple = Apple()

    while True:
        clock.tick(SPEED)
        handle_keys(snake)

        # Отрисовка игры.
        screen.fill(BOARD_BACKGROUND_COLOR)
        snake.draw()
        apple.draw()

        check_if_eaten(snake, apple)
        snake.move()
        pygame.display.update()


if __name__ == '__main__':
    main()
