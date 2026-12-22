"""Игра «Змейка» на библиотеке Pygame."""

from random import choice

import pygame

# Константы игрового поля.
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения.
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвета.
BOARD_BACKGROUND_COLOR = (23, 35, 28)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)
ROCK_COLOR = (110, 110, 110)
TEXT_COLOR = (255, 255, 255)

# Положение счёта на экране.
SCORE_POSITION = (10, 10)

# Положение элементов экрана окончания игры.
GAME_OVER_TITLE_Y = 170
GAME_OVER_SCORE_Y = 231
GAME_OVER_RESTART_Y = 290
GAME_OVER_EXIT_Y = 330

SPEED = 10

pygame.init()

screen = pygame.display.set_mode(
    (SCREEN_WIDTH, SCREEN_HEIGHT)
)
pygame.display.set_caption('Змейка')

clock = pygame.time.Clock()

font = pygame.font.SysFont('Arial', 36)
small_font = pygame.font.SysFont('Arial', 22)


def get_random_position(occupied_positions):
    """Возвращает случайную свободную позицию на поле."""
    free_positions = [
        (x * GRID_SIZE, y * GRID_SIZE)
        for x in range(GRID_WIDTH)
        for y in range(GRID_HEIGHT)
        if (x * GRID_SIZE, y * GRID_SIZE)
        not in occupied_positions
    ]

    if not free_positions:
        return None

    return choice(free_positions)


class GameObject:
    """Базовый класс игровых объектов."""

    def __init__(
        self,
        position=(0, 0),
        body_color=BOARD_BACKGROUND_COLOR
    ):
        """Инициализирует игровой объект."""
        self.position = position
        self.body_color = body_color

    def draw(self):
        """Отрисовывает игровой объект."""


class Apple(GameObject):
    """Класс яблока."""

    def __init__(self, occupied_positions=None):
        """Создаёт яблоко в свободной ячейке."""
        super().__init__(body_color=APPLE_COLOR)

        if occupied_positions is None:
            occupied_positions = []

        self.randomize_position(occupied_positions)

    def randomize_position(self, occupied_positions):
        """Перемещает яблоко в свободную ячейку."""
        self.position = get_random_position(
            occupied_positions
        )

    def draw(self):
        """Отрисовывает яблоко."""
        if self.position is None:
            return

        rect = pygame.Rect(
            self.position, (GRID_SIZE, GRID_SIZE)
        )
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Rock(GameObject):
    """Класс препятствия в виде камня."""

    def __init__(self, occupied_positions=None):
        """Создаёт камень в свободной ячейке."""
        super().__init__(body_color=ROCK_COLOR)

        if occupied_positions is None:
            occupied_positions = []

        self.randomize_position(occupied_positions)

    def randomize_position(self, occupied_positions):
        """Перемещает камень в свободную ячейку."""
        self.position = get_random_position(
            occupied_positions
        )

    def draw(self):
        """Отрисовывает камень."""
        if self.position is None:
            return

        rect = pygame.Rect(
            self.position, (GRID_SIZE, GRID_SIZE)
        )
        pygame.draw.rect(screen, self.body_color, rect)
        pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


class Snake(GameObject):
    """Класс змейки."""

    def __init__(self):
        """Создаёт змейку."""
        super().__init__(body_color=SNAKE_COLOR)
        self.reset()

    def reset(self):
        """Возвращает змейку в исходное состояние."""
        self.length = 1
        self.positions = [
            (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        ]
        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def update_direction(self):
        """Обновляет направление движения змейки."""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
        """Перемещает змейку на одну ячейку."""
        head_x, head_y = self.get_head_position()
        dx, dy = self.direction

        new_position = (
            (head_x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (head_y + dy * GRID_SIZE) % SCREEN_HEIGHT
        )

        self.positions.insert(0, new_position)

        if len(self.positions) > self.length:
            self.last = self.positions.pop()
        else:
            self.last = None

    def get_head_position(self):
        """Возвращает координаты головы змейки."""
        return self.positions[0]

    def get_body(self):
        """Возвращает координаты тела змейки."""
        return self.positions[1:]

    def draw(self):
        """Отрисовывает все сегменты змейки."""
        for position in self.positions:
            rect = pygame.Rect(
                position, (GRID_SIZE, GRID_SIZE)
            )
            pygame.draw.rect(screen, self.body_color, rect)
            pygame.draw.rect(screen, BORDER_COLOR, rect, 1)


def handle_keys(snake):
    """Обрабатывает нажатия клавиш управления."""
    directions = {
        pygame.K_UP: (UP, DOWN),
        pygame.K_DOWN: (DOWN, UP),
        pygame.K_LEFT: (LEFT, RIGHT),
        pygame.K_RIGHT: (RIGHT, LEFT)
    }

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

        if event.type == pygame.KEYDOWN:
            if event.key in directions:
                new_direction, opposite = directions[event.key]

                if snake.direction != opposite:
                    snake.next_direction = new_direction


def draw_score(score):
    """Отображает количество съеденных яблок."""
    score_text = small_font.render(
        f'Счёт: {score}', True, TEXT_COLOR
    )
    screen.blit(score_text, SCORE_POSITION)


def game_over_screen(score):
    """Отображает экран окончания игры и результат."""
    screen.fill(BOARD_BACKGROUND_COLOR)

    texts = [
        (font, 'ИГРА ОКОНЧЕНА', APPLE_COLOR,
         GAME_OVER_TITLE_Y),
        (small_font, f'Ваш результат: {score}', TEXT_COLOR,
         GAME_OVER_SCORE_Y),
        (small_font, 'R - новая игра', TEXT_COLOR,
         GAME_OVER_RESTART_Y),
        (small_font, 'ESC - выход', TEXT_COLOR,
         GAME_OVER_EXIT_Y)
    ]

    for current_font, message, color, y in texts:
        text = current_font.render(message, True, color)
        screen.blit(
            text,
            text.get_rect(
                center=(SCREEN_WIDTH // 2, y)
            )
        )

    pygame.display.update()


def handle_game_over_events():
    """Обрабатывает клавиши на экране окончания игры."""
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                return True

            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                raise SystemExit

    return False


def update_game(snake, apple, rock, score):
    """Обновляет игровое состояние и проверяет столкновения."""
    snake.update_direction()
    snake.move()

    # Проверка столкновения змейки с собственным телом.
    if snake.get_head_position() in snake.get_body():
        return score, True

    head = snake.get_head_position()

    # Столкновение с яблоком.
    if head == apple.position:
        snake.length += 1
        score += 1
        apple.randomize_position(
            snake.positions + [rock.position]
        )

    # Столкновение с камнем.
    if head == rock.position:
        snake.reset()
        rock.randomize_position(
            snake.positions + [apple.position]
        )

    return score, False


def draw_game(snake, apple, rock, score):
    """Отрисовывает игровое поле и все объекты."""
    screen.fill(BOARD_BACKGROUND_COLOR)

    apple.draw()
    rock.draw()
    snake.draw()

    draw_score(score)

    pygame.display.update()


def create_game_objects():
    """Создаёт игровые объекты и размещает их на поле."""
    snake = Snake()
    rock = Rock(snake.positions)

    apple = Apple(
        snake.positions + [rock.position]
    )

    return snake, apple, rock


def main():
    """Запускает основной игровой цикл."""
    snake, apple, rock = create_game_objects()
    score = 0
    game_over = False

    while True:
        clock.tick(SPEED)

        if game_over:
            game_over_screen(score)

            if handle_game_over_events():
                snake, apple, rock = create_game_objects()
                score = 0
                game_over = False

            continue

        handle_keys(snake)

        score, game_over = update_game(
            snake, apple, rock, score
        )

        if not game_over:
            draw_game(snake, apple, rock, score)


if __name__ == '__main__':
    main()
