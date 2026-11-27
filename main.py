import pygame
import math
import random
import copy
import sys

# ─── Constants ───────────────────────────────────────────────────────────────
ROWS = 6
COLS = 7
EMPTY = 0
HUMAN = 1
AI = 2
WINDOW_LENGTH = 4
DEPTH = 4

CELL = 100          # cell size in pixels
RADIUS = CELL // 2 - 8
WIDTH = COLS * CELL
HEIGHT = (ROWS + 1) * CELL  # +1 row for top bar

# Colors
BG_COLOR       = (15,  20,  40)   # deep navy
BOARD_COLOR    = (20,  60, 130)   # rich blue
GRID_COLOR     = (10,  40, 100)
EMPTY_COLOR    = (10,  20,  45)
HUMAN_COLOR    = (230,  60,  60)  # red
AI_COLOR       = (255, 210,  40)  # yellow
TEXT_COLOR     = (220, 230, 255)
SHADOW_COLOR   = (0,   0,   0, 80)
HOVER_COLOR    = (255, 255, 255, 40)

def get_valid_locations(board):
    return [col for col in range(COLS) if board[0][col] == EMPTY]

def get_next_open_row(board, col):
    for row in range(ROWS - 1, -1, -1):
        if board[row][col] == EMPTY:
            return row

def drop_piece(board, row, col, piece):
    board[row][col] = piece

def winning_move(board, piece):
    # Horizontal
    for r in range(ROWS):
        for c in range(COLS - 3):
            if all(board[r][c+i] == piece for i in range(4)):
                return True
    # Vertical
    for c in range(COLS):
        for r in range(ROWS - 3):
            if all(board[r+i][c] == piece for i in range(4)):
                return True
    # Positive diagonal
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            if all(board[r+i][c+i] == piece for i in range(4)):
                return True
    # Negative diagonal
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            if all(board[r-i][c+i] == piece for i in range(4)):
                return True
    return False

def is_draw(board):
    return len(get_valid_locations(board)) == 0

def evaluate_window(window, piece):
    score = 0
    opp = HUMAN if piece == AI else AI
    if window.count(piece) == 4:
        score += 100
    elif window.count(piece) == 3 and window.count(EMPTY) == 1:
        score += 10
    elif window.count(piece) == 2 and window.count(EMPTY) == 2:
        score += 5
    if window.count(opp) == 3 and window.count(EMPTY) == 1:
        score -= 8
    return score

def heuristic_score(board, piece):
    score = 0
    center = [board[r][COLS // 2] for r in range(ROWS)]
    score += center.count(piece) * 3
    for r in range(ROWS):
        for c in range(COLS - 3):
            score += evaluate_window(board[r][c:c+4], piece)
    for c in range(COLS):
        col_arr = [board[r][c] for r in range(ROWS)]
        for r in range(ROWS - 3):
            score += evaluate_window(col_arr[r:r+4], piece)
    for r in range(ROWS - 3):
        for c in range(COLS - 3):
            score += evaluate_window([board[r+i][c+i] for i in range(4)], piece)
    for r in range(3, ROWS):
        for c in range(COLS - 3):
            score += evaluate_window([board[r-i][c+i] for i in range(4)], piece)
    return score

def is_terminal(board):
    return winning_move(board, AI) or winning_move(board, HUMAN) or is_draw(board)

def minimax(board, depth, alpha, beta, maximizing):
    valid = get_valid_locations(board)
    terminal = is_terminal(board)
    if depth == 0 or terminal:
        if terminal:
            if winning_move(board, AI):   return (None, 1_000_000)
            if winning_move(board, HUMAN): return (None, -1_000_000)
            return (None, 0)
        return (None, heuristic_score(board, AI))

    if maximizing:
        value, best_col = -math.inf, random.choice(valid)
        for col in valid:
            b = copy.deepcopy(board)
            drop_piece(b, get_next_open_row(b, col), col, AI)
            score = minimax(b, depth-1, alpha, beta, False)[1]
            if score > value:
                value, best_col = score, col
            alpha = max(alpha, value)
            if alpha >= beta: break
        return best_col, value
    else:
        value, best_col = math.inf, random.choice(valid)
        for col in valid:
            b = copy.deepcopy(board)
            drop_piece(b, get_next_open_row(b, col), col, HUMAN)
            score = minimax(b, depth-1, alpha, beta, True)[1]
            if score < value:
                value, best_col = score, col
            beta = min(beta, value)
            if alpha >= beta: break
        return best_col, value

def ai_turn(board):
    col, _ = minimax(board, DEPTH, -math.inf, math.inf, True)
    return col

def create_board():
    return [[EMPTY] * COLS for _ in range(ROWS)]

def draw_board(screen, board, font, hover_col, drop_anim):
    screen.fill(BG_COLOR)

    # Board background
    board_rect = pygame.Rect(0, CELL, WIDTH, ROWS * CELL)
    pygame.draw.rect(screen, BOARD_COLOR, board_rect, border_radius=12)

    # Grid cells
    for r in range(ROWS):
        for c in range(COLS):
            cx = c * CELL + CELL // 2
            cy = (r + 1) * CELL + CELL // 2

            # Shadow
            pygame.draw.circle(screen, (10, 30, 90), (cx+3, cy+3), RADIUS)
            # Hole
            pygame.draw.circle(screen, EMPTY_COLOR, (cx, cy), RADIUS)

            piece = board[r][c]
            if piece == HUMAN:
                pygame.draw.circle(screen, HUMAN_COLOR, (cx, cy), RADIUS)
            elif piece == AI:
                pygame.draw.circle(screen, AI_COLOR, (cx, cy), RADIUS)

    # Drop animation piece
    if drop_anim:
        col, y_pos, piece = drop_anim
        cx = col * CELL + CELL // 2
        color = HUMAN_COLOR if piece == HUMAN else AI_COLOR
        pygame.draw.circle(screen, color, (cx, int(y_pos)), RADIUS)

    # Hover indicator (top bar)
    if hover_col is not None and not drop_anim:
        cx = hover_col * CELL + CELL // 2
        pygame.draw.circle(screen, HUMAN_COLOR, (cx, CELL // 2), RADIUS)

    # Column hover highlight
    if hover_col is not None:
        surf = pygame.Surface((CELL, ROWS * CELL), pygame.SRCALPHA)
        surf.fill((255, 255, 255, 15))
        screen.blit(surf, (hover_col * CELL, CELL))

    pygame.display.update()

def draw_message(screen, font, big_font, msg, sub=""):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((10, 15, 35, 200))
    screen.blit(overlay, (0, 0))

    text = big_font.render(msg, True, TEXT_COLOR)
    screen.blit(text, text.get_rect(center=(WIDTH//2, HEIGHT//2 - 30)))

    if sub:
        sub_text = font.render(sub, True, (150, 170, 220))
        screen.blit(sub_text, sub_text.get_rect(center=(WIDTH//2, HEIGHT//2 + 30)))

    pygame.display.update()

def draw_turn_bar(screen, font, turn):
    label = "YOUR TURN" if turn == HUMAN else "AI THINKING..."
    color = HUMAN_COLOR if turn == HUMAN else AI_COLOR
    text = font.render(label, True, color)
    screen.blit(text, (10, 8))

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Connect 4 — Human vs AI")

    font     = pygame.font.SysFont("segoeui", 28, bold=True)
    big_font = pygame.font.SysFont("segoeui", 52, bold=True)

    board = create_board()
    game_over = False
    end_msg = None
    turn = HUMAN          # human goes first
    hover_col = None
    drop_anim = None      # (col, y_pos, piece)
    anim_target_y = None
    clock = pygame.time.Clock()

    draw_board(screen, board, font, hover_col, drop_anim)

    while True:
        clock.tick(60)

        # ── Drop animation update ──
        if drop_anim:
            col, y_pos, piece = drop_anim
            y_pos += 18
            if y_pos >= anim_target_y:
                y_pos = anim_target_y
                drop_anim = None
                # Place piece for real now
                row = get_next_open_row(board, col)
                drop_piece(board, row, col, piece)
                draw_board(screen, board, font, hover_col, None)

                if winning_move(board, piece):
                    winner = "You Win!" if piece == HUMAN else "AI Wins!"
                    game_over = True
                    end_msg = (winner, "Press R to restart or Q to quit")
                elif is_draw(board):
                    game_over = True
                    end_msg = ("It's a Draw!", "Press R to restart or Q to quit")
                else:
                    turn = HUMAN if piece == AI else AI
            else:
                drop_anim = (col, y_pos, piece)
            draw_board(screen, board, font, hover_col, drop_anim)

        # ── AI move (no animation waiting) ──
        if not game_over and turn == AI and drop_anim is None:
            draw_turn_bar(screen, font, AI)
            pygame.display.update()
            pygame.time.wait(300)

            col = ai_turn(board)
            if col is not None:
                row = get_next_open_row(board, col)
                anim_target_y = (row + 1) * CELL + CELL // 2
                drop_anim = (col, CELL // 2, AI)

        # ── Events ──
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    main(); return
                if event.key == pygame.K_q:
                    pygame.quit(); sys.exit()

            if game_over or drop_anim or turn == AI:
                continue

            if event.type == pygame.MOUSEMOTION:
                hover_col = event.pos[0] // CELL
                draw_board(screen, board, font, hover_col, None)
                draw_turn_bar(screen, font, HUMAN)
                pygame.display.update()

            if event.type == pygame.MOUSEBUTTONDOWN and turn == HUMAN:
                col = event.pos[0] // CELL
                if col in get_valid_locations(board):
                    row = get_next_open_row(board, col)
                    anim_target_y = (row + 1) * CELL + CELL // 2
                    drop_anim = (col, CELL // 2, HUMAN)
                    hover_col = None

        if game_over:
            draw_board(screen, board, font, None, None)
            if end_msg:
                draw_message(screen, font, big_font, end_msg[0], end_msg[1])
        elif not drop_anim:
            draw_board(screen, board, font, hover_col, drop_anim)
            if turn == HUMAN:
                draw_turn_bar(screen, font, HUMAN)
            pygame.display.update()

if __name__ == "__main__":
    main()
