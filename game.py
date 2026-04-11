import tkinter as tk
from tkinter import messagebox
import math

# ─────────────── THEMES ───────────────
THEMES = {
    "dark": {
        "BG": "#1e1e2f",
        "BTN_BG": "#2c2c3e",
        "HOVER": "#3e3e5e",
        "TEXT": "white",
        "LABEL": "#cccccc",
        "X_COLOR": "#ff4c4c",
        "O_COLOR": "#4da6ff",
        "WIN_COLOR": "#00cc66",
        "TIMER_OK": "#00cc66",
        "TIMER_WARN": "#ffaa00",
        "TIMER_DANGER": "#ff4c4c",
        "PANEL_BG": "#2c2c3e",
    },
    "light": {
        "BG": "#f0f0f5",
        "BTN_BG": "#ffffff",
        "HOVER": "#dce3f5",
        "TEXT": "#1a1a2e",
        "LABEL": "#444444",
        "X_COLOR": "#cc0000",
        "O_COLOR": "#0055cc",
        "WIN_COLOR": "#009944",
        "TIMER_OK": "#009944",
        "TIMER_WARN": "#cc7700",
        "TIMER_DANGER": "#cc0000",
        "PANEL_BG": "#e0e0eb",
    }
}

current_theme = "dark"

def C(key):
    return THEMES[current_theme][key]

# ─────────────── GAME STATE ───────────────
board         = [" "] * 9
buttons       = []
mode          = None
current_player= "X"
game_active   = False

player_names  = {"X": "Player X", "O": "Player O"}
player_symbol = "X"          # human symbol in AI mode
ai_symbol     = "O"

x_score = 0
o_score = 0
draw_score = 0

timer_id      = None
time_left     = 10
TIMER_LIMIT   = 10

wins = [(0,1,2),(3,4,5),(6,7,8),
        (0,3,6),(1,4,7),(2,5,8),
        (0,4,8),(2,4,6)]

# ─────────────── WIN CHECK ───────────────
def check_winner(b):
    for a, b1, c in wins:
        if b[a] == b[b1] == b[c] and b[a] != " ":
            return b[a], (a, b1, c)
    if " " not in b:
        return "Draw", None
    return None, None

# ─────────────── MINIMAX AI ───────────────
def minimax(b, is_max, alpha, beta):
    result, _ = check_winner(b)
    if result == ai_symbol:     return 10
    if result == player_symbol: return -10
    if result == "Draw":        return 0

    if is_max:
        best = -math.inf
        for i in range(9):
            if b[i] == " ":
                b[i] = ai_symbol
                best = max(best, minimax(b, False, alpha, beta))
                b[i] = " "
                alpha = max(alpha, best)
                if beta <= alpha: break
        return best
    else:
        best = math.inf
        for i in range(9):
            if b[i] == " ":
                b[i] = player_symbol
                best = min(best, minimax(b, True, alpha, beta))
                b[i] = " "
                beta = min(beta, best)
                if beta <= alpha: break
        return best

def ai_move():
    best_val = -math.inf
    move = -1
    for i in range(9):
        if board[i] == " ":
            board[i] = ai_symbol
            val = minimax(board, False, -math.inf, math.inf)
            board[i] = " "
            if val > best_val:
                best_val = val
                move = i
    if move != -1:
        board[move] = ai_symbol
        animate_move(move, ai_symbol)

# ─────────────── ANIMATION ───────────────
def animate_move(idx, symbol, step=0):
    """Fade-in effect: grow font size from small to large."""
    sizes = [10, 14, 18, 22, 26, 30, 34, 38]
    color = C("X_COLOR") if symbol == "X" else C("O_COLOR")
    if step < len(sizes):
        buttons[idx].config(text=symbol, fg=color,
                            font=("Arial", sizes[step], "bold"))
        root.after(30, lambda: animate_move(idx, symbol, step + 1))
    else:
        buttons[idx].config(text=symbol, fg=color,
                            font=("Arial", 28, "bold"))
        # After AI animation, check result
        if symbol == ai_symbol:
            result, combo = check_winner(board)
            if result:
                end_game(result, combo)
            else:
                start_timer()

# ─────────────── TIMER ───────────────
def start_timer():
    global timer_id, time_left
    stop_timer()
    time_left = TIMER_LIMIT
    update_timer_label()
    tick()

def tick():
    global time_left, timer_id
    if not game_active:
        return
    if time_left <= 0:
        timeout_move()
        return
    update_timer_label()
    timer_id = root.after(1000, tick)
    time_left -= 1

def update_timer_label():
    t = time_left
    if t > 6:
        color = C("TIMER_OK")
    elif t > 3:
        color = C("TIMER_WARN")
    else:
        color = C("TIMER_DANGER")
    timer_label.config(text=f"⏱ {t}s", fg=color)

def stop_timer():
    global timer_id
    if timer_id:
        root.after_cancel(timer_id)
        timer_id = None
    timer_label.config(text="⏱ --")

def timeout_move():
    """Current player ran out of time — auto place a random available cell."""
    global current_player
    available = [i for i in range(9) if board[i] == " "]
    if available:
        import random
        idx = random.choice(available)
        board[idx] = current_player
        animate_move(idx, current_player)
        result, combo = check_winner(board)
        if result:
            end_game(result, combo)
            return
        if mode == "PVP":
            current_player = "O" if current_player == "X" else "X"
            name = player_names[current_player]
            status.config(text=f"{name}'s Turn ({current_player})")
            start_timer()
        else:
            if current_player == player_symbol:
                current_player = ai_symbol
                root.after(400, lambda: [ai_move()])

# ─────────────── PLAYER MOVE ───────────────
def player_move(i):
    global current_player
    if not game_active or board[i] != " ":
        return
    # In AI mode only allow human symbol
    if mode == "AI" and current_player != player_symbol:
        return

    stop_timer()
    board[i] = current_player
    animate_move(i, current_player)

    result, combo = check_winner(board)
    if result:
        end_game(result, combo)
        return

    if mode == "AI":
        current_player = ai_symbol
        status.config(text="🤖 AI is thinking...")
        root.after(300, do_ai_turn)
    else:
        current_player = "O" if current_player == "X" else "X"
        name = player_names[current_player]
        status.config(text=f"{name}'s Turn ({current_player})")
        start_timer()

def do_ai_turn():
    ai_move()
    result, combo = check_winner(board)
    if result:
        end_game(result, combo)
    else:
        current_player_set(player_symbol)
        name = player_names[player_symbol]
        status.config(text=f"{name}'s Turn ({player_symbol})")
        start_timer()

def current_player_set(sym):
    global current_player
    current_player = sym

# ─────────────── END GAME ───────────────
def end_game(result, combo):
    global x_score, o_score, draw_score, game_active
    game_active = False
    stop_timer()

    if combo:
        for i in combo:
            buttons[i].config(bg=C("WIN_COLOR"))

    if result == "X":
        x_score += 1
        msg = f"🎉 {player_names['X']} Wins!"
    elif result == "O":
        o_score += 1
        if mode == "AI":
            msg = "🤖 AI Wins!"
        else:
            msg = f"🎉 {player_names['O']} Wins!"
    else:
        draw_score += 1
        msg = "🤝 It's a Draw!"

    status.config(text=msg)
    update_score()
    disable_buttons()

def disable_buttons():
    for b in buttons:
        b.config(state="disabled")

def reset_game():
    global board, current_player, game_active
    board = [" "] * 9
    current_player = player_symbol if mode == "AI" else "X"
    game_active = True
    stop_timer()

    for b in buttons:
        b.config(text=" ", bg=C("BTN_BG"), state="normal",
                 font=("Arial", 28, "bold"))

    if mode:
        name = player_names[current_player]
        status.config(text=f"{name}'s Turn ({current_player})")
        start_timer()
    else:
        status.config(text="Select Mode")

# ─────────────── SCOREBOARD ───────────────
def update_score():
    xname = player_names["X"]
    oname = player_names["O"] if mode == "PVP" else "AI"
    score_label.config(
        text=f"{xname} (X): {x_score}\n{oname} (O): {o_score}\nDraws: {draw_score}"
    )

# ─────────────── SETUP DIALOG ───────────────
def open_setup_dialog(chosen_mode):
    """Dialog: enter player names + (if AI mode) choose symbol."""
    global mode, player_symbol, ai_symbol
    mode = chosen_mode

    dlg = tk.Toplevel(root)
    dlg.title("Game Setup")
    dlg.configure(bg=C("BG"))
    dlg.resizable(False, False)
    dlg.grab_set()

    # Center dialog
    dlg.geometry("340x320")
    dlg.update_idletasks()
    x = root.winfo_x() + (root.winfo_width() // 2) - 170
    y = root.winfo_y() + (root.winfo_height() // 2) - 160
    dlg.geometry(f"+{x}+{y}")

    tk.Label(dlg, text="Game Setup", font=("Arial", 16, "bold"),
             bg=C("BG"), fg=C("TEXT")).pack(pady=(16, 8))

    # Player 1 Name
    tk.Label(dlg, text="Player 1 Name (X):", bg=C("BG"),
             fg=C("LABEL"), font=("Arial", 11)).pack(anchor="w", padx=24)
    p1_var = tk.StringVar(value="Player 1")
    tk.Entry(dlg, textvariable=p1_var, font=("Arial", 11),
             bg=C("BTN_BG"), fg=C("TEXT"), insertbackground=C("TEXT"),
             relief="flat", bd=6).pack(fill="x", padx=24, pady=(2, 10))

    if chosen_mode == "PVP":
        tk.Label(dlg, text="Player 2 Name (O):", bg=C("BG"),
                 fg=C("LABEL"), font=("Arial", 11)).pack(anchor="w", padx=24)
        p2_var = tk.StringVar(value="Player 2")
        tk.Entry(dlg, textvariable=p2_var, font=("Arial", 11),
                 bg=C("BTN_BG"), fg=C("TEXT"), insertbackground=C("TEXT"),
                 relief="flat", bd=6).pack(fill="x", padx=24, pady=(2, 10))
    else:
        p2_var = None
        # Symbol choice
        tk.Label(dlg, text="You play as:", bg=C("BG"),
                 fg=C("LABEL"), font=("Arial", 11)).pack(anchor="w", padx=24)
        sym_var = tk.StringVar(value="X")
        sym_frame = tk.Frame(dlg, bg=C("BG"))
        sym_frame.pack(anchor="w", padx=24, pady=(2, 10))
        tk.Radiobutton(sym_frame, text="X  (goes first)", variable=sym_var, value="X",
                       bg=C("BG"), fg=C("X_COLOR"), selectcolor=C("BTN_BG"),
                       activebackground=C("BG"), font=("Arial", 11)).pack(side="left", padx=(0,16))
        tk.Radiobutton(sym_frame, text="O  (goes second)", variable=sym_var, value="O",
                       bg=C("BG"), fg=C("O_COLOR"), selectcolor=C("BTN_BG"),
                       activebackground=C("BG"), font=("Arial", 11)).pack(side="left")

    def confirm():
        global player_symbol, ai_symbol, x_score, o_score, draw_score
        name1 = p1_var.get().strip() or "Player 1"
        if chosen_mode == "PVP":
            name2 = p2_var.get().strip() or "Player 2"
            player_names["X"] = name1
            player_names["O"] = name2
        else:
            player_symbol = sym_var.get()
            ai_symbol = "O" if player_symbol == "X" else "X"
            player_names[player_symbol] = name1
            player_names[ai_symbol] = "AI"

        # Reset scores on new game setup
        x_score = o_score = draw_score = 0
        update_score()

        mode_label.config(
            text=f"Mode: {'AI 🤖' if chosen_mode == 'AI' else 'Two Players 👥'}"
        )
        dlg.destroy()
        reset_game()

    tk.Button(dlg, text="Start Game", command=confirm,
              bg="#00cc66", fg="white", font=("Arial", 12, "bold"),
              relief="flat", bd=0, padx=10, pady=6,
              cursor="hand2").pack(pady=12)

# ─────────────── THEME TOGGLE ───────────────
def toggle_theme():
    global current_theme
    current_theme = "light" if current_theme == "dark" else "dark"
    apply_theme()

def apply_theme():
    root.configure(bg=C("BG"))
    top_bar.configure(bg=C("BG"))
    title_lbl.configure(bg=C("BG"), fg=C("TEXT"))
    mode_label.configure(bg=C("BG"), fg=C("TEXT"))
    theme_btn.configure(bg=C("PANEL_BG"), fg=C("TEXT"),
                        text="☀️ Light" if current_theme == "dark" else "🌙 Dark")
    board_frame.configure(bg=C("BG"))
    control_panel.configure(bg=C("PANEL_BG"))
    score_label.configure(bg=C("PANEL_BG"), fg=C("TEXT"))
    status.configure(bg=C("BG"), fg=C("TEXT"))
    timer_label.configure(bg=C("BG"))

    for lbl in ctrl_labels:
        lbl.configure(bg=C("PANEL_BG"), fg=C("TEXT"))
    for btn in ctrl_buttons:
        btn.configure(bg=C("BTN_BG"), fg=C("TEXT"),
                      activebackground=C("HOVER"))

    for b in buttons:
        txt = b.cget("text")
        if txt == "X":
            b.configure(bg=C("BTN_BG"), fg=C("X_COLOR"))
        elif txt == "O":
            b.configure(bg=C("BTN_BG"), fg=C("O_COLOR"))
        else:
            b.configure(bg=C("BTN_BG"), fg=C("TEXT"))

    main_frame.configure(bg=C("BG"))

# ─────────────── BUILD UI ───────────────
root = tk.Tk()
root.title("Tic Tac Toe")
root.configure(bg=C("BG"))
root.resizable(False, False)

# Top bar
top_bar = tk.Frame(root, bg=C("BG"))
top_bar.pack(fill="x", padx=10, pady=(10, 0))

title_lbl = tk.Label(top_bar, text="Tic Tac Toe",
                     fg=C("TEXT"), bg=C("BG"), font=("Arial", 17, "bold"))
title_lbl.pack(side="left", padx=10)

mode_label = tk.Label(top_bar, text="Mode: —",
                      fg=C("TEXT"), bg=C("BG"), font=("Arial", 12))
mode_label.pack(side="left", padx=16)

theme_btn = tk.Button(top_bar, text="☀️ Light", command=toggle_theme,
                      bg=C("PANEL_BG"), fg=C("TEXT"), font=("Arial", 10),
                      relief="flat", bd=0, padx=8, pady=3, cursor="hand2")
theme_btn.pack(side="right", padx=10)

# Timer label (top center)
timer_label = tk.Label(root, text="⏱ --", font=("Arial", 14, "bold"),
                       fg=C("TIMER_OK"), bg=C("BG"))
timer_label.pack()

# Main layout
main_frame = tk.Frame(root, bg=C("BG"))
main_frame.pack(padx=10, pady=6)

# Board
board_frame = tk.Frame(main_frame, bg=C("BG"))
board_frame.pack(side="left", padx=16)

for i in range(9):
    btn = tk.Button(board_frame, text=" ",
                    font=("Arial", 28, "bold"),
                    width=4, height=2,
                    bg=C("BTN_BG"), fg=C("TEXT"),
                    relief="flat", bd=0,
                    cursor="hand2",
                    command=lambda i=i: player_move(i))
    btn.grid(row=i // 3, column=i % 3, padx=4, pady=4)
    buttons.append(btn)

# Control panel
control_panel = tk.Frame(main_frame, bg=C("PANEL_BG"),
                         padx=14, pady=14)
control_panel.pack(side="right", padx=10, fill="y")

ctrl_labels = []
ctrl_buttons = []

lbl = tk.Label(control_panel, text="Controls",
               fg=C("TEXT"), bg=C("PANEL_BG"), font=("Arial", 14, "bold"))
lbl.pack(pady=(0, 10))
ctrl_labels.append(lbl)

for txt, cmd in [("Play vs AI", lambda: open_setup_dialog("AI")),
                 ("Two Players", lambda: open_setup_dialog("PVP")),
                 ("Restart", reset_game)]:
    b = tk.Button(control_panel, text=txt, width=15, command=cmd,
                  bg=C("BTN_BG"), fg=C("TEXT"), font=("Arial", 11),
                  relief="flat", bd=0, pady=5, cursor="hand2",
                  activebackground=C("HOVER"))
    b.pack(pady=4)
    ctrl_buttons.append(b)

# Scoreboard
score_label = tk.Label(control_panel,
                       text="Player 1 (X): 0\nAI (O): 0\nDraws: 0",
                       fg=C("TEXT"), bg=C("PANEL_BG"),
                       font=("Arial", 11), justify="left")
score_label.pack(pady=16)
ctrl_labels.append(score_label)

# Status bar
status = tk.Label(root, text="Select Mode to Start",
                  fg=C("TEXT"), bg=C("BG"), font=("Arial", 12))
status.pack(pady=8)

root.mainloop()
