import pygame
import sys
import random

pygame.init()

WIDTH, HEIGHT = 800, 850
BOARD_SIZE = 16
WIN_CONDITION = 5
CELL_SIZE = WIDTH // BOARD_SIZE

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
THEMES = {
    "Легкий": {
        "bg": (240, 240, 240),
        "grid": (220, 220, 220),
        "x": (255, 100, 100),
        "o": (150, 150, 255),
        "status": (230, 230, 230)
    },
    "Нуб": {
        "bg": (255, 255, 255),
        "grid": (200, 200, 200),
        "x": (255, 0, 0),
        "o": (0, 0, 255),
        "status": (240, 240, 240)
    },
    "Сложный": {
        "bg": (230, 245, 230),
        "grid": (200, 220, 200),
        "x": (255, 50, 50),
        "o": (50, 50, 255),
        "status": (210, 230, 210)
    },
    "Эксперт": {
        "bg": (245, 230, 230),
        "grid": (220, 200, 200),
        "x": (200, 0, 0),  # Темно-красный
        "o": (0, 0, 200),  # Темно-синий
        "status": (230, 210, 210)
    },
    "MASTER": {
        "bg": (30, 30, 30),  # Темный фон
        "grid": (80, 80, 80),
        "x": (255, 50, 50),  # Ярко-красный
        "o": (50, 255, 50),  # Зеленый
        "status": (50, 50, 50)
    },
    "MASTER+": {
        "bg": (30, 30, 40),  # Темно-синий фон
        "grid": (100, 100, 120),
        "x": (255, 215, 0),  # Золотой
        "o": (0, 255, 255),  # Голубой
        "status": (40, 40, 60)
    }
}

# Матрицы весов для разных уровней сложности
WEIGHT_MATRICES = {
    "Легкий": [
        [1] * 16,
        [1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1],
        [1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 2, 1],
        [1, 2, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 3, 2, 1],
        [1, 2, 3, 4, 5, 5, 5, 5, 5, 5, 5, 5, 4, 3, 2, 1],
        [1, 2, 3, 4, 5, 6, 6, 6, 6, 6, 6, 5, 4, 3, 2, 1],
        [1, 2, 3, 4, 5, 6, 7, 7, 7, 7, 6, 5, 4, 3, 2, 1],
        [1, 2, 3, 4, 5, 6, 7, 8, 8, 7, 6, 5, 4, 3, 2, 1],
        [1, 2, 3, 4, 5, 6, 7, 8, 8, 7, 6, 5, 4, 3, 2, 1],
        [1, 2, 3, 4, 5, 6, 7, 7, 7, 7, 6, 5, 4, 3, 2, 1],
        [1, 2, 3, 4, 5, 6, 6, 6, 6, 6, 6, 5, 4, 3, 2, 1],
        [1, 2, 3, 4, 5, 5, 5, 5, 5, 5, 5, 5, 4, 3, 2, 1],
        [1, 2, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 3, 2, 1],
        [1, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 3, 2, 1],
        [1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1],
        [1] * 16
    ],
    "Нуб": [
        [1] * 100 for _ in range(16)
    ],
    "Сложный": [
        [1, 1, 1, 1, 1, 1, 2, 3, 3, 2, 1, 1, 1, 1, 1, 1],
        [1, 2, 2, 2, 3, 4, 5, 6, 6, 5, 4, 3, 2, 2, 2, 1],
        [1, 2, 4, 5, 6, 7, 8, 9, 9, 8, 7, 6, 5, 4, 2, 1],
        [1, 2, 5, 7, 8, 9, 10, 11, 11, 10, 9, 8, 7, 5, 2, 1],
        [1, 3, 6, 8, 10, 11, 12, 13, 13, 12, 11, 10, 8, 6, 3, 1],
        [1, 4, 7, 9, 11, 13, 14, 15, 15, 14, 13, 11, 9, 7, 4, 1],
        [2, 5, 8, 10, 12, 14, 16, 17, 17, 16, 14, 12, 10, 8, 5, 2],
        [3, 6, 9, 11, 13, 15, 17, 20, 20, 17, 15, 13, 11, 9, 6, 3],
        [3, 6, 9, 11, 13, 15, 17, 20, 20, 17, 15, 13, 11, 9, 6, 3],
        [2, 5, 8, 10, 12, 14, 16, 17, 17, 16, 14, 12, 10, 8, 5, 2],
        [1, 4, 7, 9, 11, 13, 14, 15, 15, 14, 13, 11, 9, 7, 4, 1],
        [1, 3, 6, 8, 10, 11, 12, 13, 13, 12, 11, 10, 8, 6, 3, 1],
        [1, 2, 5, 7, 8, 9, 10, 11, 11, 10, 9, 8, 7, 5, 2, 1],
        [1, 2, 4, 5, 6, 7, 8, 9, 9, 8, 7, 6, 5, 4, 2, 1],
        [1, 2, 2, 2, 3, 4, 5, 6, 6, 5, 4, 3, 2, 2, 2, 1],
        [1, 1, 1, 1, 1, 1, 2, 3, 3, 2, 1, 1, 1, 1, 1, 1]
    ],
    "Эксперт": [
        [2, 2, 2, 2, 2, 3, 4, 5, 5, 4, 3, 2, 2, 2, 2, 2],
        [2, 3, 4, 5, 6, 7, 8, 9, 9, 8, 7, 6, 5, 4, 3, 2],
        [2, 4, 6, 8, 9, 10, 12, 14, 14, 12, 10, 9, 8, 6, 4, 2],
        [2, 5, 8, 10, 12, 14, 16, 18, 18, 16, 14, 12, 10, 8, 5, 2],
        [2, 6, 9, 12, 15, 17, 19, 21, 21, 19, 17, 15, 12, 9, 6, 2],
        [3, 7, 10, 14, 17, 20, 23, 25, 25, 23, 20, 17, 14, 10, 7, 3],
        [4, 8, 12, 16, 19, 23, 27, 30, 30, 27, 23, 19, 16, 12, 8, 4],
        [5, 9, 14, 18, 21, 25, 30, 50, 50, 30, 25, 21, 18, 14, 9, 5],
        [5, 9, 14, 18, 21, 25, 30, 50, 50, 30, 25, 21, 18, 14, 9, 5],
        [4, 8, 12, 16, 19, 23, 27, 30, 30, 27, 23, 19, 16, 12, 8, 4],
        [3, 7, 10, 14, 17, 20, 23, 25, 25, 23, 20, 17, 14, 10, 7, 3],
        [2, 6, 9, 12, 15, 17, 19, 21, 21, 19, 17, 15, 12, 9, 6, 2],
        [2, 5, 8, 10, 12, 14, 16, 18, 18, 16, 14, 12, 10, 8, 5, 2],
        [2, 4, 6, 8, 9, 10, 12, 14, 14, 12, 10, 9, 8, 6, 4, 2],
        [2, 3, 4, 5, 6, 7, 8, 9, 9, 8, 7, 6, 5, 4, 3, 2],
        [2, 2, 2, 2, 2, 3, 4, 5, 5, 4, 3, 2, 2, 2, 2, 2]
    ],
    "MASTER": [
        [5, 5, 5, 5, 5, 5, 10, 15, 15, 10, 5, 5, 5, 5, 5, 5],
        [5, 10, 10, 10, 15, 20, 25, 30, 30, 25, 20, 15, 10, 10, 10, 5],
        [5, 10, 20, 25, 30, 35, 40, 45, 45, 40, 35, 30, 25, 20, 10, 5],
        [5, 10, 25, 35, 40, 45, 50, 55, 55, 50, 45, 40, 35, 25, 10, 5],
        [5, 15, 30, 40, 50, 55, 60, 65, 65, 60, 55, 50, 40, 30, 15, 5],
        [5, 20, 35, 45, 55, 65, 70, 75, 75, 70, 65, 55, 45, 35, 20, 5],
        [10, 25, 40, 50, 60, 70, 80, 85, 85, 80, 70, 60, 50, 40, 25, 10],
        [15, 30, 45, 55, 65, 75, 85, 100, 100, 85, 75, 65, 55, 45, 30, 15],
        [15, 30, 45, 55, 65, 75, 85, 100, 100, 85, 75, 65, 55, 45, 30, 15],
        [10, 25, 40, 50, 60, 70, 80, 85, 85, 80, 70, 60, 50, 40, 25, 10],
        [5, 20, 35, 45, 55, 65, 70, 75, 75, 70, 65, 55, 45, 35, 20, 5],
        [5, 15, 30, 40, 50, 55, 60, 65, 65, 60, 55, 50, 40, 30, 15, 5],
        [5, 10, 25, 35, 40, 45, 50, 55, 55, 50, 45, 40, 35, 25, 10, 5],
        [5, 10, 20, 25, 30, 35, 40, 45, 45, 40, 35, 30, 25, 20, 10, 5],
        [5, 10, 10, 10, 15, 20, 25, 30, 30, 25, 20, 15, 10, 10, 10, 5],
        [5, 5, 5, 5, 5, 5, 10, 15, 15, 10, 5, 5, 5, 5, 5, 5]
    ],
    "MASTER+": [
        [10, 10, 10, 10, 10, 10, 20, 30, 30, 20, 10, 10, 10, 10, 10, 10],
        [10, 20, 20, 30, 40, 50, 60, 70, 70, 60, 50, 40, 30, 20, 20, 10],
        [10, 20, 40, 50, 60, 70, 80, 90, 90, 80, 70, 60, 50, 40, 20, 10],
        [10, 30, 50, 70, 80, 90, 100, 110, 110, 100, 90, 80, 70, 50, 30, 10],
        [10, 40, 60, 80, 100, 110, 120, 130, 130, 120, 110, 100, 80, 60, 40, 10],
        [10, 50, 70, 90, 110, 130, 140, 150, 150, 140, 130, 110, 90, 70, 50, 10],
        [20, 60, 80, 100, 120, 140, 160, 170, 170, 160, 140, 120, 100, 80, 60, 20],
        [30, 70, 90, 110, 130, 150, 170, 200, 200, 170, 150, 130, 110, 90, 70, 30],
        [30, 70, 90, 110, 130, 150, 170, 200, 200, 170, 150, 130, 110, 90, 70, 30],
        [20, 60, 80, 100, 120, 140, 160, 170, 170, 160, 140, 120, 100, 80, 60, 20],
        [10, 50, 70, 90, 110, 130, 140, 150, 150, 140, 130, 110, 90, 70, 50, 10],
        [10, 40, 60, 80, 100, 110, 120, 130, 130, 120, 110, 100, 80, 60, 40, 10],
        [10, 30, 50, 70, 80, 90, 100, 110, 110, 100, 90, 80, 70, 50, 30, 10],
        [10, 20, 40, 50, 60, 70, 80, 90, 90, 80, 70, 60, 50, 40, 20, 10],
        [10, 20, 20, 30, 40, 50, 60, 70, 70, 60, 50, 40, 30, 20, 20, 10],
        [10, 10, 10, 10, 10, 10, 20, 30, 30, 20, 10, 10, 10, 10, 10, 10]
    ]
}

# Инициализация игры
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Крестики-нолики 16×16 с уровнями сложности")

font = pygame.font.SysFont('Arial', 30)
small_font = pygame.font.SysFont('Arial', 16)
button_font = pygame.font.SysFont('Arial', 24, bold=True)

# Игровое поле
board = [['' for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
player_symbol = 'X'
ai_symbol = 'O'
current_player = player_symbol
game_over = False
winner = None
ai_thinking = False
difficulty = "Легкий"  # По умолчанию


def draw_menu():
    """Отрисовка меню выбора сложности"""
    screen.fill(WHITE)  # Теперь WHITE доступна
    title = font.render("Выберите уровень сложности:", True, BLACK)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 100))

    buttons = []
    y_pos = 200
    for i, diff in enumerate(["Нуб", "Легкий", "Сложный", "Эксперт", "MASTER", "MASTER+"]):
        button_rect = pygame.Rect(WIDTH // 2 - 150, y_pos, 300, 50)
        color = THEMES[diff]["x"] if i % 2 == 0 else THEMES[diff]["o"]
        pygame.draw.rect(screen, color, button_rect, border_radius=10)
        pygame.draw.rect(screen, BLACK, button_rect, 2, border_radius=10)

        text = button_font.render(diff, True, BLACK)
        screen.blit(text, (button_rect.centerx - text.get_width() // 2,
                           button_rect.centery - text.get_height() // 2))
        buttons.append((diff, button_rect))
        y_pos += 70

    pygame.display.flip()
    return buttons


def draw_board():
    """Отрисовка игрового поля"""
    theme = THEMES[difficulty]
    screen.fill(theme["bg"])

    # Сетка
    for i in range(1, BOARD_SIZE):
        pygame.draw.line(screen, theme["grid"], (0, i * CELL_SIZE), (WIDTH, i * CELL_SIZE), 1)
        pygame.draw.line(screen, theme["grid"], (i * CELL_SIZE, 0), (i * CELL_SIZE, HEIGHT - 50), 1)

    # Фигуры
    for i in range(BOARD_SIZE):
        for j in range(BOARD_SIZE):
            if board[i][j] == 'X':
                pygame.draw.line(screen, theme["x"],
                                 (j * CELL_SIZE + 5, i * CELL_SIZE + 5),
                                 ((j + 1) * CELL_SIZE - 5, (i + 1) * CELL_SIZE - 5), 3)
                pygame.draw.line(screen, theme["x"],
                                 ((j + 1) * CELL_SIZE - 5, i * CELL_SIZE + 5),
                                 (j * CELL_SIZE + 5, (i + 1) * CELL_SIZE - 5), 3)
            elif board[i][j] == 'O':
                pygame.draw.circle(screen, theme["o"],
                                   (j * CELL_SIZE + CELL_SIZE // 2, i * CELL_SIZE + CELL_SIZE // 2),
                                   CELL_SIZE // 2 - 5, 3)

    # Статусная панель
    pygame.draw.rect(screen, theme["status"], (0, HEIGHT - 50, WIDTH, 50))

    status = ""
    if ai_thinking:
        status = f"Нейросеть ({difficulty}) думает..."
    elif game_over:
        if winner == player_symbol:
            status = "Вы победили!"
        elif winner == ai_symbol:
            status = f"{difficulty} победил!"
        else:
            status = "Ничья!"
    else:
        status = f"Ход: {'Вы (X)' if current_player == player_symbol else f'{difficulty} (O)'}"

    status_text = font.render(status, True, BLACK)
    screen.blit(status_text, (WIDTH // 2 - status_text.get_width() // 2, HEIGHT - 40))

    # Кнопка смены сложности
    change_btn = pygame.Rect(10, HEIGHT - 45, 200, 30)
    pygame.draw.rect(screen, (200, 200, 200), change_btn, border_radius=5)
    pygame.draw.rect(screen, BLACK, change_btn, 1, border_radius=5)
    change_text = small_font.render("Сменить сложность", True, BLACK)
    screen.blit(change_text, (change_btn.centerx - change_text.get_width() // 2,
                              change_btn.centery - change_text.get_height() // 2))

    pygame.display.flip()
    return change_btn


def evaluate_position(symbol):
    """Оценка позиции с учетом выбранной сложности"""
    score = 0
    directions = [(1, 0), (0, 1), (1, 1), (1, -1)]
    weights = WEIGHT_MATRICES[difficulty]

    for i in range(BOARD_SIZE):
        for j in range(BOARD_SIZE):
            if board[i][j] == symbol:
                score += weights[i][j] * (3 if difficulty in ["MASTER", "MASTER+"] else 2)

                for di, dj in directions:
                    length = 1
                    empty_ends = 0
                    ni, nj = i + di, j + dj

                    while 0 <= ni < BOARD_SIZE and 0 <= nj < BOARD_SIZE:
                        if board[ni][nj] == symbol:
                            length += 1
                        elif board[ni][nj] == '':
                            empty_ends += 1
                            break
                        else:
                            break
                        ni += di
                        nj += dj

                    ni, nj = i - di, j - dj
                    while 0 <= ni < BOARD_SIZE and 0 <= nj < BOARD_SIZE:
                        if board[ni][nj] == symbol:
                            length += 1
                        elif board[ni][nj] == '':
                            empty_ends += 1
                            break
                        else:
                            break
                        ni -= di
                        nj -= dj

                    if length >= WIN_CONDITION:
                        score += 10000
                    elif length == WIN_CONDITION - 1 and empty_ends >= 1:
                        score += 1000 if difficulty in ["MASTER", "MASTER+"] else 500
                    elif length == WIN_CONDITION - 2 and empty_ends >= 2:
                        score += 500 if difficulty in ["MASTER", "MASTER+"] else 200
                    elif length >= 3:
                        score += length * (20 if difficulty in ["MASTER", "MASTER+"] else 10)

    return score


def find_best_move():
    """Поиск лучшего хода в зависимости от сложности"""
    if difficulty == "Нуб":
        # 50% chance сделать случайный ход
        if random.random() < 0.5:
            empty_cells = [(i, j) for i in range(BOARD_SIZE) for j in range(BOARD_SIZE) if board[i][j] == '']
            return random.choice(empty_cells) if empty_cells else None
        else:
            # 50% chance сделать неоптимальный ход (рядом с существующими)
            for i in range(BOARD_SIZE):
                for j in range(BOARD_SIZE):
                    if board[i][j] != '':
                        # Пробуем соседние клетки
                        for di, dj in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
                            ni, nj = i + di, j + dj
                            if 0 <= ni < BOARD_SIZE and 0 <= nj < BOARD_SIZE and board[ni][nj] == '':
                                # Но с 30% chance пропустим хороший ход
                                if random.random() < 0.3:
                                    continue
                                return (ni, nj)
            # Если ничего не нашли, случайный ход
            empty_cells = [(i, j) for i in range(BOARD_SIZE) for j in range(BOARD_SIZE) if board[i][j] == '']
            return random.choice(empty_cells) if empty_cells else None

    # Остальная логика для других уровней сложности...
    # 2. Блокировка игрока
    for i in range(BOARD_SIZE):
        for j in range(BOARD_SIZE):
            if board[i][j] == '':
                board[i][j] = player_symbol
                if check_winner(player_symbol):
                    board[i][j] = ''
                    return (i, j)
                board[i][j] = ''

    # 3. Оценка всех возможных ходов
    best_score = -float('inf')
    best_moves = []
    weights = WEIGHT_MATRICES[difficulty]

    for i in range(BOARD_SIZE):
        for j in range(BOARD_SIZE):
            if board[i][j] == '':
                board[i][j] = ai_symbol
                ai_score = evaluate_position(ai_symbol)
                player_score = evaluate_position(player_symbol)

                # Разная логика для разных уровней
                if difficulty == "Легкий":
                    total_score = ai_score - player_score * 0.8
                elif difficulty == "Сложный":
                    total_score = ai_score - player_score * 1.0
                elif difficulty == "Эксперт":
                    total_score = ai_score - player_score * 1.2
                else:  # MASTER и MASTER+
                    total_score = ai_score - player_score * 1.5

                total_score += weights[i][j] * (5 if difficulty in ["MASTER", "MASTER+"] else 3)
                board[i][j] = ''

                if total_score > best_score:
                    best_score = total_score
                    best_moves = [(i, j)]
                elif total_score == best_score:
                    best_moves.append((i, j))

    if best_moves:
        return random.choice(best_moves)

    # Если все клетки заняты (никогда не должно случиться)
    empty_cells = [(i, j) for i in range(BOARD_SIZE) for j in range(BOARD_SIZE) if board[i][j] == '']
    return random.choice(empty_cells) if empty_cells else None


def check_line(symbol, start_i, start_j, di, dj):
    for step in range(WIN_CONDITION):
        ni, nj = start_i + di * step, start_j + dj * step
        if ni >= BOARD_SIZE or nj >= BOARD_SIZE or nj < 0 or board[ni][nj] != symbol:
            return False
    return True


def check_winner(symbol):
    directions = [(1, 0), (0, 1), (1, 1), (1, -1)]
    for i in range(BOARD_SIZE):
        for j in range(BOARD_SIZE):
            if board[i][j] == symbol:
                for di, dj in directions:
                    if check_line(symbol, i, j, di, dj):
                        return True
    return False


def is_board_full():
    return all(cell != '' for row in board for cell in row)


def reset_game():
    global board, current_player, game_over, winner
    board = [['' for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
    current_player = player_symbol
    game_over = False
    winner = None


def main():
    global difficulty, current_player, ai_thinking, game_over, winner

    # Меню выбора сложности
    buttons = draw_menu()
    in_menu = True

    while in_menu:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                for diff, rect in buttons:
                    if rect.collidepoint(pos):
                        difficulty = diff
                        in_menu = False
                        break

    # Основной игровой цикл
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                change_btn = draw_board()

                if change_btn.collidepoint(pos):
                    reset_game()
                    buttons = draw_menu()
                    in_menu = True
                    while in_menu:
                        for e in pygame.event.get():
                            if e.type == pygame.QUIT:
                                pygame.quit()
                                sys.exit()

                            if e.type == pygame.MOUSEBUTTONDOWN:
                                pos = pygame.mouse.get_pos()
                                for diff, rect in buttons:
                                    if rect.collidepoint(pos):
                                        difficulty = diff
                                        in_menu = False
                                        reset_game()
                                        break

                elif pos[1] < HEIGHT - 50 and current_player == player_symbol and not game_over:
                    row, col = pos[1] // CELL_SIZE, pos[0] // CELL_SIZE
                    if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE and board[row][col] == '':
                        make_move(row, col)

            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                reset_game()

        if not in_menu:
            change_btn = draw_board()

            if current_player == ai_symbol and not game_over:
                ai_thinking = True
                draw_board()
                pygame.time.delay(500)  # Имитация "думания"

                move = find_best_move()
                if move:
                    make_move(move[0], move[1])

                ai_thinking = False


def make_move(row, col):
    global current_player, game_over, winner

    if board[row][col] == '' and not game_over:
        board[row][col] = current_player

        if check_winner(current_player):
            game_over = True
            winner = current_player
        elif is_board_full():
            game_over = True
        else:
            current_player = ai_symbol if current_player == player_symbol else player_symbol


if __name__ == "__main__":
    main()