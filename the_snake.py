
from random import choice

import pygame

# Константы игрового поля:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE

# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвета:
BOARD_BACKGROUND_COLOR = (0, 0, 0)
BORDER_COLOR = (93, 216, 228)
APPLE_COLOR = (255, 0, 0)
SNAKE_COLOR = (0, 255, 0)
ROCK_COLOR = (110, 110, 110)
TEXT_COLOR = (255, 255, 255)

# Скорость:
SPEED = 10

# Инициализация PyGame:
pygame.init()

screen = pygame.display.set_mode(
    (SCREEN_WIDTH, SCREEN_HEIGHT)
)
pygame.display.set_caption('Змейка')

clock = pygame.time.Clock()

font = pygame.font.SysFont('Arial', 36)
small_font = pygame.font.SysFont('Arial', 22)


# Получение случайной свободной ячейки:
def get_random_position(occupied_positions):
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


# Базовый класс игровых объектов:
class GameObject:
    def __init__(
        self,
        position=(0, 0),
        body_color=BOARD_BACKGROUND_COLOR
    ):
        self.position = position
        self.body_color = body_color

    def draw(self):
        pass


# Класс яблока:
class Apple(GameObject):
    def __init__(self):
        super().__init__(body_color=APPLE_COLOR)
        self.randomize_position([])

    def randomize_position(self, occupied_positions):
        self.position = get_random_position(
            occupied_positions
        )

    def draw(self):
        if self.position is None:
            return

        rect = pygame.Rect(
            self.position,
            (GRID_SIZE, GRID_SIZE)
        )

        pygame.draw.rect(
            screen, self.body_color, rect
        )
        pygame.draw.rect(
            screen, BORDER_COLOR, rect, 1
        )


# Класс камня:
class Rock(GameObject):
    def __init__(self):
        super().__init__(body_color=ROCK_COLOR)
        self.randomize_position([])

    def randomize_position(self, occupied_positions):
        self.position = get_random_position(
            occupied_positions
        )

    def draw(self):
        if self.position is None:
            return

        rect = pygame.Rect(
            self.position,
            (GRID_SIZE, GRID_SIZE)
        )

        pygame.draw.rect(
            screen, self.body_color, rect
        )
        pygame.draw.rect(
            screen, BORDER_COLOR, rect, 1
        )


# Класс змейки:
class Snake(GameObject):
    def __init__(self):
        super().__init__(body_color=SNAKE_COLOR)
        self.reset()

    def reset(self):
        self.length = 1

        self.positions = [
            (
                SCREEN_WIDTH // 2,
                SCREEN_HEIGHT // 2
            )
        ]

        self.direction = RIGHT
        self.next_direction = None
        self.last = None

    def update_direction(self):
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def move(self):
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
        return self.positions[0]

    def get_body(self):
        return self.positions[1:]

    def check_collision(self):
        return (
            self.get_head_position() in self.get_body()
        )

    def draw(self):
        for position in self.positions:
            rect = pygame.Rect(
                position,
                (GRID_SIZE, GRID_SIZE)
            )

            pygame.draw.rect(
                screen, self.body_color, rect
            )
            pygame.draw.rect(
                screen, BORDER_COLOR, rect, 1
            )


# Обработка клавиатуры:
def handle_keys(snake):
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            pygame.quit()
            raise SystemExit

        elif event.type == pygame.KEYDOWN:

            if event.key == pygame.K_UP:
                if snake.direction != DOWN:
                    snake.next_direction = UP

            elif event.key == pygame.K_DOWN:
                if snake.direction != UP:
                    snake.next_direction = DOWN

            elif event.key == pygame.K_LEFT:
                if snake.direction != RIGHT:
                    snake.next_direction = LEFT

            elif event.key == pygame.K_RIGHT:
                if snake.direction != LEFT:
                    snake.next_direction = RIGHT


# Отображение счёта:
def draw_score(score):
    score_text = small_font.render(
        f'Счёт: {score}',
        True,
        TEXT_COLOR
    )

    screen.blit(score_text, (10, 10))


# Экран окончания игры:
def game_over_screen(score):
    screen.fill(BOARD_BACKGROUND_COLOR)

    title = font.render(
        'ИГРА ОКОНЧЕНА',
        True,
        APPLE_COLOR
    )

    result = small_font.render(
        f'Ваш результат: {score}',
        True,
        TEXT_COLOR
    )

    restart = small_font.render(
        'Нажмите R, чтобы начать заново',
        True,
        TEXT_COLOR
    )

    quit_text = small_font.render(
        'ESC - выход из игры',
        True,
        TEXT_COLOR
    )

    screen.blit(
        title,
        title.get_rect(
            center=(SCREEN_WIDTH // 2, 170)
        )
    )

    screen.blit(
        result,
        result.get_rect(
            center=(SCREEN_WIDTH // 2, 230)
        )
    )

    screen.blit(
        restart,
        restart.get_rect(
            center=(SCREEN_WIDTH // 2, 290)
        )
    )

    screen.blit(
        quit_text,
        quit_text.get_rect(
            center=(SCREEN_WIDTH // 2, 330)
        )
    )

    pygame.display.update()


# Основная функция игры:
def main():

    snake = Snake()
    apple = Apple()
    rock = Rock()

    score = 0
    game_over = False

    apple.randomize_position(
        snake.positions + [rock.position]
    )

    while True:

        clock.tick(SPEED)

        if game_over:

            game_over_screen(score)

            for event in pygame.event.get():

                if event.type == pygame.QUIT:
                    pygame.quit()
                    raise SystemExit

                if event.type == pygame.KEYDOWN:

                    if event.key == pygame.K_r:
                        snake.reset()
                        score = 0
                        game_over = False

                        rock.randomize_position(
                            snake.positions
                        )

                        apple.randomize_position(
                            snake.positions + [rock.position]
                        )

                    elif event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        raise SystemExit

            continue

        # Управление змейкой:
        handle_keys(snake)

        snake.update_direction()
        snake.move()

        # Столкновение с собственным телом:
        if snake.check_collision():
            game_over = True
            continue

        # Столкновение с яблоком:
        if snake.get_head_position() == apple.position:

            snake.length += 1
            score += 1

            apple.randomize_position(
                snake.positions + [rock.position]
            )

        # Столкновение с камнем:
        if snake.get_head_position() == rock.position:

            # Возвращаем змейку в исходное состояние:
            snake.reset()

            # Перемещаем камень:
            rock.randomize_position(
                snake.positions + [apple.position]
            )

        # Отрисовка игрового поля:
        screen.fill(BOARD_BACKGROUND_COLOR)

        apple.draw()
        rock.draw()
        snake.draw()

        draw_score(score)

        pygame.display.update()


if __name__ == '__main__':
    main()
