import pygame
import sys
import random

pygame.init()

WIDTH, HEIGHT = 600, 650
BOARD_SIZE = 3
WIN_CONDITION = 3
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
        "x": (200, 0, 0),
        "o": (0, 0, 200),
        "status": (230, 210, 210)
    }
}

# Матрицы весов для разных уровней сложности (3x3)
WEIGHT_MATRICES = {
    "Нуб": [
        [1, 1, 1],
        [1, 1, 1],
        [1, 1, 1]
    ],
    "Легкий": [
        [3, 2, 3],
        [2, 4, 2],
        [3, 2, 3]
    ],
    "Сложный": [
        [5, 3, 5],
        [3, 10, 3],
        [5, 3, 5]
    ],
    "Эксперт": [
        [10, 5, 10],
        [5, 20, 5],
        [10, 5, 10]
    ]
}

# Инициализация игры
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Крестики-нолики 3×3 с уровнями сложности")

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
    screen.fill(WHITE)
    title = font.render("Выберите уровень сложности:", True, BLACK)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 100))

    buttons = []
    y_pos = 200
    for i, diff in enumerate(["Нуб", "Легкий", "Сложный", "Эксперт"]):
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
        pygame.draw.line(screen, theme["grid"], (0, i * CELL_SIZE), (WIDTH, i * CELL_SIZE), 3)
        pygame.draw.line(screen, theme["grid"], (i * CELL_SIZE, 0), (i * CELL_SIZE, HEIGHT - 50), 3)

    # Фигуры
    for i in range(BOARD_SIZE):
        for j in range(BOARD_SIZE):
            if board[i][j] == 'X':
                pygame.draw.line(screen, theme["x"],
                                 (j * CELL_SIZE + 20, i * CELL_SIZE + 20),
                                 ((j + 1) * CELL_SIZE - 20, (i + 1) * CELL_SIZE - 20), 5)
                pygame.draw.line(screen, theme["x"],
                                 ((j + 1) * CELL_SIZE - 20, i * CELL_SIZE + 20),
                                 (j * CELL_SIZE + 20, (i + 1) * CELL_SIZE - 20), 5)
            elif board[i][j] == 'O':
                pygame.draw.circle(screen, theme["o"],
                                   (j * CELL_SIZE + CELL_SIZE // 2, i * CELL_SIZE + CELL_SIZE // 2),
                                   CELL_SIZE // 2 - 20, 5)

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
    """Оценка позиции для доски 3x3"""
    score = 0
    opponent = player_symbol if symbol == ai_symbol else ai_symbol
    weights = WEIGHT_MATRICES[difficulty]

    # Проверка выигрышных линий
    lines = [
        # Горизонтальные
        [(0, 0), (0, 1), (0, 2)],
        [(1, 0), (1, 1), (1, 2)],
        [(2, 0), (2, 1), (2, 2)],
        # Вертикальные
        [(0, 0), (1, 0), (2, 0)],
        [(0, 1), (1, 1), (2, 1)],
        [(0, 2), (1, 2), (2, 2)],
        # Диагонали
        [(0, 0), (1, 1), (2, 2)],
        [(0, 2), (1, 1), (2, 0)]
    ]

    for line in lines:
        count = sum(1 for i, j in line if board[i][j] == symbol)
        empty = sum(1 for i, j in line if board[i][j] == '')

        if count == 3:  # Победа
            return 1000
        elif count == 2 and empty == 1:  # Почти победа
            score += 100
        elif count == 1 and empty == 2:  # Потенциальная линия
            score += 10

    # Центр более важен
    if board[1][1] == symbol:
        score += weights[1][1]

    # Углы
    corners = [(0, 0), (0, 2), (2, 0), (2, 2)]
    for i, j in corners:
        if board[i][j] == symbol:
            score += weights[i][j]

    return score


def find_best_move():
    """Поиск лучшего хода для доски 3x3"""
    # 1. Проверка на победу
    for i in range(BOARD_SIZE):
        for j in range(BOARD_SIZE):
            if board[i][j] == '':
                board[i][j] = ai_symbol
                if check_winner(ai_symbol):
                    board[i][j] = ''
                    return (i, j)
                board[i][j] = ''

    # 2. Блокировка игрока
    for i in range(BOARD_SIZE):
        for j in range(BOARD_SIZE):
            if board[i][j] == '':
                board[i][j] = player_symbol
                if check_winner(player_symbol):
                    board[i][j] = ''
                    return (i, j)
                board[i][j] = ''

    # 3. Разная логика для разных уровней сложности
    if difficulty == "Нуб":
        # Случайные ходы с ошибками
        empty_cells = [(i, j) for i in range(BOARD_SIZE) for j in range(BOARD_SIZE) if board[i][j] == '']
        if random.random() < 0.3:  # 30% шанс сделать плохой ход
            bad_moves = []
            for i, j in empty_cells:
                if (i, j) != (1, 1) and not ((i + j) % 2 == 0):  # Избегаем центр и углы
                    bad_moves.append((i, j))
            if bad_moves:
                return random.choice(bad_moves)
        return random.choice(empty_cells) if empty_cells else None

    elif difficulty == "Легкий":
        # Предпочитает центр и углы, но иногда ошибается
        good_moves = []
        center_and_corners = [(1, 1), (0, 0), (0, 2), (2, 0), (2, 2)]
        for i, j in center_and_corners:
            if board[i][j] == '':
                good_moves.append((i, j))

        if good_moves and random.random() < 0.8:  # 80% шанс сделать хороший ход
            return random.choice(good_moves)

        # Иначе случайный ход
        empty_cells = [(i, j) for i in range(BOARD_SIZE) for j in range(BOARD_SIZE) if board[i][j] == '']
        return random.choice(empty_cells) if empty_cells else None

    else:  # Сложный и Эксперт
        # Минимакс алгоритм с разной глубиной
        best_score = -float('inf')
        best_move = None
        empty_cells = [(i, j) for i in range(BOARD_SIZE) for j in range(BOARD_SIZE) if board[i][j] == '']

        for i, j in empty_cells:
            board[i][j] = ai_symbol
            if difficulty == "Сложный":
                score = minimax(False, 2)  # Ограниченная глубина
            else:  # Эксперт
                score = minimax(False, 4)  # Более глубокая оценка

            board[i][j] = ''

            if score > best_score:
                best_score = score
                best_move = (i, j)
            elif score == best_score and random.random() < 0.5:  # Немного случайности
                best_move = (i, j)

        return best_move


def minimax(is_maximizing, depth):
    """Упрощенный минимакс алгоритм для доски 3x3"""
    if check_winner(ai_symbol):
        return 100
    if check_winner(player_symbol):
        return -100
    if is_board_full() or depth == 0:
        return evaluate_position(ai_symbol) - evaluate_position(player_symbol)

    if is_maximizing:
        best_score = -float('inf')
        for i in range(BOARD_SIZE):
            for j in range(BOARD_SIZE):
                if board[i][j] == '':
                    board[i][j] = ai_symbol
                    score = minimax(False, depth - 1)
                    board[i][j] = ''
                    best_score = max(score, best_score)
        return best_score
    else:
        best_score = float('inf')
        for i in range(BOARD_SIZE):
            for j in range(BOARD_SIZE):
                if board[i][j] == '':
                    board[i][j] = player_symbol
                    score = minimax(True, depth - 1)
                    board[i][j] = ''
                    best_score = min(score, best_score)
        return best_score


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
                        board[row][col] = player_symbol

                        if check_winner(player_symbol):
                            game_over = True
                            winner = player_symbol
                        elif is_board_full():
                            game_over = True
                        else:
                            current_player = ai_symbol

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
                    board[move[0]][move[1]] = ai_symbol

                    if check_winner(ai_symbol):
                        game_over = True
                        winner = ai_symbol
                    elif is_board_full():
                        game_over = True
                    else:
                        current_player = player_symbol

                ai_thinking = False


if __name__ == "__main__":
    main()