import pygame
import sys
import requests
import json
import time
import random

pygame.init()

WIDTH, HEIGHT = 800, 850
LINE_WIDTH = 2
BOARD_SIZE = 16
CELL_SIZE = WIDTH // BOARD_SIZE
WHITE = (245, 245, 245)
BLACK = (40, 40, 40)
RED = (231, 76, 60)
BLUE = (52, 152, 219)
GRAY = (220, 220, 220)
BG_COLOR = (250, 250, 250)
GRID_COLOR = (230, 230, 230)
STATUS_BG = (240, 240, 240)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Умные крестики-нолики 16×16")

font = pygame.font.SysFont('Segoe UI', 32, bold=True)
small_font = pygame.font.SysFont('Segoe UI', 18)
status_font = pygame.font.SysFont('Segoe UI', 26, bold=True)

board = [['' for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
player_symbol = 'X'
ai_symbol = 'O'
current_player = player_symbol
game_over = False
winner = None
ai_thinking = False
WIN_CONDITION = 5

POSITION_WEIGHTS = [
    [1,0,1,2,0,1,2],
    [1,0,1,2,0,1,2],
    [1,0,1,2,0,1,2],
    [1,0,1,2,0,1,2],
    [1,0,1,2,0,1,2],
    [1,0,1,2,0,1,2],
    [1,0,1,2,0,1,2],
    [1,0,1,2,0,1,2],
    [1,0,1,2,0,1,2],
    [1,0,1,2,0,1,2],
    [1,0,1,2,0,1,2],
    [1,0,1,2,0,1,2],
    [1,0,1,2,0,1,2],
    [1,0,1,2,0,1,2],
    [1,0,1,2,0,1,2],
    [1,0,1,2,0,1,2]
]
# MASTER+
# POSITION_WEIGHTS = [
#     [1,  1,  1,  1,  1,  1,  2,  3,  3,  2,  1,  1,  1,  1,  1,  1],
#     [1,  2,  2,  2,  3,  4,  5,  6,  6,  5,  4,  3,  2,  2,  2,  1],
#     [1,  2,  4,  5,  6,  7,  8,  9,  9,  8,  7,  6,  5,  4,  2,  1],
#     [1,  2,  5,  7,  8,  9, 10, 11, 11, 10,  9,  8,  7,  5,  2,  1],
#     [1,  3,  6,  8, 10, 11, 12, 13, 13, 12, 11, 10,  8,  6,  3,  1],
#     [1,  4,  7,  9, 11, 13, 14, 15, 15, 14, 13, 11,  9,  7,  4,  1],
#     [2,  5,  8, 10, 12, 14, 16, 17, 17, 16, 14, 12, 10,  8,  5,  2],
#     [3,  6,  9, 11, 13, 15, 17, 20, 20, 17, 15, 13, 11,  9,  6,  3],
#     [3,  6,  9, 11, 13, 15, 17, 20, 20, 17, 15, 13, 11,  9,  6,  3],
#     [2,  5,  8, 10, 12, 14, 16, 17, 17, 16, 14, 12, 10,  8,  5,  2],
#     [1,  4,  7,  9, 11, 13, 14, 15, 15, 14, 13, 11,  9,  7,  4,  1],
#     [1,  3,  6,  8, 10, 11, 12, 13, 13, 12, 11, 10,  8,  6,  3,  1],
#     [1,  2,  5,  7,  8,  9, 10, 11, 11, 10,  9,  8,  7,  5,  2,  1],
#     [1,  2,  4,  5,  6,  7,  8,  9,  9,  8,  7,  6,  5,  4,  2,  1],
#     [1,  2,  2,  2,  3,  4,  5,  6,  6,  5,  4,  3,  2,  2,  2,  1],
#     [1,  1,  1,  1,  1,  1,  2,  3,  3,  2,  1,  1,  1,  1,  1,  1]
# ]

def board_to_string():
    return "\n".join([" ".join([cell if cell else '.' for cell in row]) for row in board])

def get_ai_move():
    global ai_thinking
    ai_thinking = True
    board_state = board_to_string()

    url = "http://localhost:1234/v1/chat/completions"
    headers = {"Content-Type": "application/json"}

    data = {
        "model": "gemma-3-1b-it-qat",
        "messages": [
            {"role": "system", "content": "Ты играешь в крестики-нолики на поле 16×16 за 'O' против 'X'. Правила:\n"
                                          "- Нужно собрать 5 своих символов в ряд по горизонтали, вертикали или диагонали\n"
                                          "Твоя стратегия:\n"
                                          "1. Агрессивная игра - создавай максимально длинные линии\n"
                                          "2. Приоритет блокировки - перекрывай все потенциальные линии противника\n"
                                          "3. Создавай 'вилки' - ситуации с несколькими потенциальными линиями\n"
                                          "4. Контролируй центр и ключевые точки\n"
                                          "5. Анализируй всю доску, а не только локальные участки\n"
                                          "Формат ответа ТОЛЬКО 'строка:столбец' (1-16), например '8:8' для центра\n"
                                          "Текущее поле (X - противник, O - ты, . - пусто):"},
            {"role": "user", "content": f"{board_state}\nТвой ход (O)?"}
        ],
        "temperature": 0.1,
        "max_tokens": -1,
        "stream": False
    }

    try:
        start_time = time.time()
        response = requests.post(url, headers=headers, data=json.dumps(data), timeout=5)
        response_json = response.json()

        if 'choices' in response_json and len(response_json['choices']) > 0:
            answer = response_json['choices'][0]['message']['content'].strip()
            print(f"AI : {answer} (in {time.time() - start_time:.2f}s)")

            if ':' in answer:
                row, col = map(str.strip, answer.split(':'))
                try:
                    row = int(row) - 1
                    col = int(col) - 1
                    if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE and board[row][col] == '':
                        ai_thinking = False
                        return (row, col)
                except ValueError:
                    pass
    except Exception as e:
        print(f"AI error: {e}")

    ai_thinking = False
    return find_best_move()

def evaluate_position(symbol):
    score = 0
    directions = [(1, 0), (0, 1), (1, 1), (1, -1)]

    for i in range(BOARD_SIZE):
        for j in range(BOARD_SIZE):
            if board[i][j] == symbol:
                score += POSITION_WEIGHTS[i][j] * 2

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
                        score += 1000
                    elif length == WIN_CONDITION - 1 and empty_ends >= 1:
                        score += 500
                    elif length == WIN_CONDITION - 2 and empty_ends >= 2:
                        score += 200
                    elif length >= 3:
                        score += length * 10

    return score

def find_best_move():
    best_score = -float('inf')
    best_moves = []

    for i in range(BOARD_SIZE):
        for j in range(BOARD_SIZE):
            if board[i][j] == '':
                board[i][j] = ai_symbol
                if check_winner(ai_symbol):
                    board[i][j] = ''
                    return (i, j)
                board[i][j] = ''

    for i in range(BOARD_SIZE):
        for j in range(BOARD_SIZE):
            if board[i][j] == '':
                board[i][j] = player_symbol
                if check_winner(player_symbol):
                    board[i][j] = ''
                    return (i, j)
                board[i][j] = ''

    for i in range(BOARD_SIZE):
        for j in range(BOARD_SIZE):
            if board[i][j] == '':
                board[i][j] = ai_symbol
                ai_score = evaluate_position(ai_symbol)
                player_score = evaluate_position(player_symbol)
                total_score = ai_score - player_score * 1.2
                total_score += POSITION_WEIGHTS[i][j] * 3
                board[i][j] = ''

                if total_score > best_score:
                    best_score = total_score
                    best_moves = [(i, j)]
                elif total_score == best_score:
                    best_moves.append((i, j))

    if best_moves:
        return random.choice(best_moves)

    empty_cells = [(i, j) for i in range(BOARD_SIZE) for j in range(BOARD_SIZE) if board[i][j] == '']
    return random.choice(empty_cells) if empty_cells else None

def draw_board():
    screen.fill(BG_COLOR)
    pygame.draw.rect(screen, STATUS_BG, (0, HEIGHT-60, WIDTH, 60))

    for i in range(1, BOARD_SIZE):
        pygame.draw.line(screen, GRID_COLOR, (0, i * CELL_SIZE), (WIDTH, i * CELL_SIZE), LINE_WIDTH)
        pygame.draw.line(screen, GRID_COLOR, (i * CELL_SIZE, 0), (i * CELL_SIZE, HEIGHT - 60), LINE_WIDTH)

    for i in range(BOARD_SIZE):
        for j in range(BOARD_SIZE):
            if board[i][j] == 'X':
                pygame.draw.line(screen, RED, (j * CELL_SIZE + 5, i * CELL_SIZE + 5),
                                 ((j + 1) * CELL_SIZE - 5, (i + 1) * CELL_SIZE - 5), 3)
                pygame.draw.line(screen, RED, ((j + 1) * CELL_SIZE - 5, i * CELL_SIZE + 5),
                                 (j * CELL_SIZE + 5, (i + 1) * CELL_SIZE - 5), 3)
            elif board[i][j] == 'O':
                pygame.draw.circle(screen, BLUE, (j * CELL_SIZE + CELL_SIZE // 2, i * CELL_SIZE + CELL_SIZE // 2),
                                   CELL_SIZE // 2 - 5, 3)

    status = ""
    if ai_thinking:
        status = "Нейросеть думает..."
    elif game_over:
        if winner == player_symbol:
            status = "Вы победили!"
        elif winner == ai_symbol:
            status = "Нейросеть победила!"
        else:
            status = "Ничья!"
    else:
        status = f"Сейчас ход: {'Игрок (X)' if current_player == player_symbol else 'Нейросеть (O)'}"

    status_text = status_font.render(status, True, BLACK)
    screen.blit(status_text, (WIDTH // 2 - status_text.get_width() // 2, HEIGHT - 50))

    instr = small_font.render("Кликните по клетке для хода. R - перезапуск. Нужно 5 в ряд для победы", True, BLACK)
    screen.blit(instr, (WIDTH // 2 - instr.get_width() // 2, HEIGHT - 20))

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

            if current_player == ai_symbol and not game_over:
                ai_row, ai_col = get_ai_move()
                if ai_row is not None and ai_col is not None:
                    make_move(ai_row, ai_col)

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
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN and current_player == player_symbol and not game_over:
                x, y = pygame.mouse.get_pos()
                if y < HEIGHT - 60:
                    row, col = y // CELL_SIZE, x // CELL_SIZE
                    if 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE:
                        make_move(row, col)

            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                reset_game()

        draw_board()
        pygame.display.flip()

if __name__ == "__main__":
    main()