import pygame
import random
import sys

# ── 常量配置 ──────────────────────────────────────────
COLS, ROWS = 10, 20
CELL = 32
SIDEBAR = 200
WIDTH  = COLS * CELL + SIDEBAR
HEIGHT = ROWS * CELL

FPS = 60

BLACK   = (  0,   0,   0)
WHITE   = (255, 255, 255)
GRAY    = ( 40,  40,  40)
DGRAY   = ( 25,  25,  25)
BORDER  = ( 80,  80,  80)

COLORS = [
    (  0, 240, 240),   # I  青
    (240, 240,   0),   # O  黄
    (160,   0, 240),   # T  紫
    (  0, 240,   0),   # S  绿
    (240,   0,   0),   # Z  红
    (  0,   0, 240),   # J  蓝
    (240, 160,   0),   # L  橙
]

# 每种方块的所有旋转状态（行, 列偏移列表）
SHAPES = [
    # I
    [[(0,0),(0,1),(0,2),(0,3)],
     [(0,2),(1,2),(2,2),(3,2)],
     [(3,0),(3,1),(3,2),(3,3)],
     [(0,1),(1,1),(2,1),(3,1)]],
    # O
    [[(0,0),(0,1),(1,0),(1,1)]],
    # T
    [[(0,0),(0,1),(0,2),(1,1)],
     [(0,1),(1,1),(2,1),(1,2)],
     [(1,1),(2,0),(2,1),(2,2)],
     [(0,1),(1,0),(1,1),(2,1)]],
    # S
    [[(0,1),(0,2),(1,0),(1,1)],
     [(0,1),(1,1),(1,2),(2,2)]],
    # Z
    [[(0,0),(0,1),(1,1),(1,2)],
     [(0,2),(1,1),(1,2),(2,1)]],
    # J
    [[(0,0),(1,0),(1,1),(1,2)],
     [(0,1),(0,2),(1,1),(2,1)],
     [(1,0),(1,1),(1,2),(2,2)],
     [(0,1),(1,1),(2,0),(2,1)]],
    # L
    [[(0,2),(1,0),(1,1),(1,2)],
     [(0,1),(1,1),(2,1),(2,2)],
     [(1,0),(1,1),(1,2),(2,0)],
     [(0,0),(0,1),(1,1),(2,1)]],
]

# ── 辅助函数 ─────────────────────────────────────────

def new_piece():
    idx = random.randint(0, len(SHAPES) - 1)
    return {"shape": idx, "rot": 0, "row": 0, "col": COLS // 2 - 2, "color": COLORS[idx]}


def get_cells(piece):
    """返回当前方块占据的 (row, col) 列表"""
    shape = SHAPES[piece["shape"]][piece["rot"]]
    return [(piece["row"] + dr, piece["col"] + dc) for dr, dc in shape]


def fits(board, piece, dr=0, dc=0, rot=None):
    """检测平移/旋转后是否合法"""
    test = dict(piece)
    test["row"] += dr
    test["col"] += dc
    if rot is not None:
        test["rot"] = rot % len(SHAPES[piece["shape"]])
    for r, c in get_cells(test):
        if c < 0 or c >= COLS or r >= ROWS:
            return False
        if r >= 0 and board[r][c] is not None:
            return False
    return True


def lock_piece(board, piece):
    for r, c in get_cells(piece):
        if r >= 0:
            board[r][c] = piece["color"]


def clear_lines(board):
    cleared = 0
    new_board = [row for row in board if any(cell is None for cell in row)]
    cleared = ROWS - len(new_board)
    new_board = [[None] * COLS for _ in range(cleared)] + new_board
    return new_board, cleared


def score_delta(lines):
    return [0, 100, 300, 500, 800][lines]


# ── 绘制函数 ─────────────────────────────────────────

def draw_cell(surface, r, c, color, alpha=255):
    x = c * CELL
    y = r * CELL
    if alpha < 255:
        s = pygame.Surface((CELL, CELL), pygame.SRCALPHA)
        s.fill((*color, alpha))
        surface.blit(s, (x, y))
    else:
        pygame.draw.rect(surface, color, (x, y, CELL, CELL))
        pygame.draw.rect(surface, WHITE, (x, y, CELL, CELL), 1)


def draw_board(surface, board):
    for r in range(ROWS):
        for c in range(COLS):
            pygame.draw.rect(surface, GRAY, (c * CELL, r * CELL, CELL, CELL))
            pygame.draw.rect(surface, DGRAY, (c * CELL, r * CELL, CELL, CELL), 1)
            if board[r][c]:
                draw_cell(surface, r, c, board[r][c])


def draw_piece(surface, piece, ghost=False):
    for r, c in get_cells(piece):
        if r >= 0:
            draw_cell(surface, r, c, piece["color"], alpha=60 if ghost else 255)


def draw_ghost(surface, board, piece):
    ghost = dict(piece)
    while fits(board, ghost, dr=1):
        ghost["row"] += 1
    for r, c in get_cells(ghost):
        if r >= 0:
            draw_cell(surface, r, c, piece["color"], alpha=50)


def draw_sidebar(surface, font, big_font, score, level, lines, next_piece):
    sx = COLS * CELL + 10
    sw = SIDEBAR - 20

    def label(text, y):
        surface.blit(font.render(text, True, WHITE), (sx, y))

    def value(text, y):
        surf = big_font.render(text, True, COLORS[next_piece["color"] == COLORS[COLORS.index(next_piece["color"])]])
        surface.blit(big_font.render(text, True, WHITE), (sx, y))

    label("得 分", 20)
    surface.blit(big_font.render(str(score), True, (255, 220, 0)), (sx, 45))
    label("等 级", 110)
    surface.blit(big_font.render(str(level), True, (100, 220, 255)), (sx, 135))
    label("消行数", 200)
    surface.blit(big_font.render(str(lines), True, (100, 255, 100)), (sx, 225))

    label("下一个", 300)
    mini = pygame.Surface((sw, 100), pygame.SRCALPHA)
    for dr, dc in SHAPES[next_piece["shape"]][0]:
        mx = dc * 24 + 10
        my = dr * 24 + 10
        pygame.draw.rect(mini, next_piece["color"], (mx, my, 22, 22))
        pygame.draw.rect(mini, WHITE, (mx, my, 22, 22), 1)
    surface.blit(mini, (sx, 325))

    label("操作说明", 450)
    tips = ["←→  移动", "↑   旋转", "↓   加速", "空格  直落", "P   暂停", "R   重玩"]
    for i, t in enumerate(tips):
        surface.blit(font.render(t, True, GRAY), (sx, 475 + i * 22))


def draw_overlay(surface, text, sub, big_font, font):
    overlay = pygame.Surface((COLS * CELL, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 170))
    surface.blit(overlay, (0, 0))
    t = big_font.render(text, True, WHITE)
    surface.blit(t, (COLS * CELL // 2 - t.get_width() // 2, HEIGHT // 2 - 50))
    s = font.render(sub, True, GRAY)
    surface.blit(s, (COLS * CELL // 2 - s.get_width() // 2, HEIGHT // 2 + 10))


# ── 主循环 ────────────────────────────────────────────

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("俄罗斯方块")

    font     = pygame.font.SysFont("pingfang sc,microsoftyahei,arial", 18)
    big_font = pygame.font.SysFont("pingfang sc,microsoftyahei,arial", 32, bold=True)

    clock = pygame.time.Clock()

    def reset():
        board   = [[None] * COLS for _ in range(ROWS)]
        current = new_piece()
        nxt     = new_piece()
        return board, current, nxt, 0, 0, 0, False, False

    board, current, nxt, score, level, total_lines, paused, game_over = reset()

    drop_interval = 500   # ms
    drop_timer    = 0
    fast_drop     = False

    while True:
        dt = clock.tick(FPS)

        # ── 事件处理 ──
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    board, current, nxt, score, level, total_lines, paused, game_over = reset()
                    drop_interval = 500
                    fast_drop = False

                if game_over:
                    continue

                if event.key == pygame.K_p:
                    paused = not paused

                if paused:
                    continue

                if event.key == pygame.K_LEFT and fits(board, current, dc=-1):
                    current["col"] -= 1
                if event.key == pygame.K_RIGHT and fits(board, current, dc=1):
                    current["col"] += 1
                if event.key == pygame.K_UP:
                    new_rot = (current["rot"] + 1) % len(SHAPES[current["shape"]])
                    if fits(board, current, rot=new_rot):
                        current["rot"] = new_rot
                    elif fits(board, current, dc=1, rot=new_rot):
                        current["col"] += 1; current["rot"] = new_rot
                    elif fits(board, current, dc=-1, rot=new_rot):
                        current["col"] -= 1; current["rot"] = new_rot
                if event.key == pygame.K_DOWN:
                    fast_drop = True
                if event.key == pygame.K_SPACE:
                    while fits(board, current, dr=1):
                        current["row"] += 1
                    lock_piece(board, current)
                    board, cleared = clear_lines(board)
                    score += score_delta(cleared)
                    total_lines += cleared
                    level = total_lines // 10 + 1
                    drop_interval = max(100, 500 - (level - 1) * 40)
                    current = nxt
                    nxt = new_piece()
                    fast_drop = False
                    if not fits(board, current):
                        game_over = True

            if event.type == pygame.KEYUP:
                if event.key == pygame.K_DOWN:
                    fast_drop = False

        if not paused and not game_over:
            interval = 80 if fast_drop else drop_interval
            drop_timer += dt
            if drop_timer >= interval:
                drop_timer = 0
                if fits(board, current, dr=1):
                    current["row"] += 1
                else:
                    lock_piece(board, current)
                    board, cleared = clear_lines(board)
                    score += score_delta(cleared)
                    total_lines += cleared
                    level = total_lines // 10 + 1
                    drop_interval = max(100, 500 - (level - 1) * 40)
                    current = nxt
                    nxt = new_piece()
                    fast_drop = False
                    if not fits(board, current):
                        game_over = True

        # ── 绘制 ──
        screen.fill(DGRAY)

        # 游戏区域背景
        pygame.draw.rect(screen, BLACK, (0, 0, COLS * CELL, HEIGHT))

        draw_board(screen, board)
        if not game_over:
            draw_ghost(screen, board, current)
            draw_piece(screen, current)

        # 侧边栏分隔线
        pygame.draw.line(screen, BORDER, (COLS * CELL, 0), (COLS * CELL, HEIGHT), 2)

        draw_sidebar(screen, font, big_font, score, level, total_lines, nxt)

        if paused and not game_over:
            draw_overlay(screen, "暂  停", "按 P 继续 / 按 R 重玩", big_font, font)

        if game_over:
            draw_overlay(screen, "游戏结束", f"得分: {score}    按 R 重玩", big_font, font)

        pygame.display.flip()


if __name__ == "__main__":
    main()
