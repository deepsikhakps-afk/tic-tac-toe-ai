import tkinter as tk
import math

# Colors
BG = "#1e1e2f"
BTN_BG = "#2c2c3e"
HOVER = "#3e3e5e"
X_COLOR = "#ff4c4c"
O_COLOR = "#4da6ff"
WIN_COLOR = "#00cc66"

board = [" "] * 9
buttons = []
mode = None
current_player = "X"

x_score = 0
o_score = 0
draw_score = 0

wins = [(0,1,2),(3,4,5),(6,7,8),
        (0,3,6),(1,4,7),(2,5,8),
        (0,4,8),(2,4,6)]

# -------- WIN CHECK --------
def check_winner(b):
    for a,b1,c in wins:
        if b[a] == b[b1] == b[c] and b[a] != " ":
            return b[a], (a,b1,c)
    if " " not in b:
        return "Draw", None
    return None, None


# -------- AI --------
def minimax(b, is_max, alpha, beta):

    result,_ = check_winner(b)

    if result == "O": return 10
    if result == "X": return -10
    if result == "Draw": return 0

    if is_max:
        best = -math.inf
        for i in range(9):
            if b[i] == " ":
                b[i] = "O"
                best = max(best, minimax(b, False, alpha, beta))
                b[i] = " "
                alpha = max(alpha, best)
                if beta <= alpha:
                    break
        return best
    else:
        best = math.inf
        for i in range(9):
            if b[i] == " ":
                b[i] = "X"
                best = min(best, minimax(b, True, alpha, beta))
                b[i] = " "
                beta = min(beta, best)
                if beta <= alpha:
                    break
        return best


def ai_move():
    best_val = -math.inf
    move = -1

    for i in range(9):
        if board[i] == " ":
            board[i] = "O"
            val = minimax(board, False, -math.inf, math.inf)
            board[i] = " "
            if val > best_val:
                best_val = val
                move = i

    if move != -1:
        board[move] = "O"
        buttons[move].config(text="O", fg=O_COLOR)


# -------- GAME FLOW --------
def player_move(i):
    global current_player

    if board[i] != " ":
        return

    board[i] = current_player
    color = X_COLOR if current_player == "X" else O_COLOR
    buttons[i].config(text=current_player, fg=color)

    result, combo = check_winner(board)

    if result:
        end_game(result, combo)
        return

    if mode == "AI":
        ai_move()
        result, combo = check_winner(board)
        if result:
            end_game(result, combo)

    else:
        current_player = "O" if current_player == "X" else "X"
        status.config(text=f"{current_player}'s Turn")


def end_game(result, combo):
    global x_score, o_score, draw_score

    if combo:
        for i in combo:
            buttons[i].config(bg=WIN_COLOR)

    if result == "X":
        x_score += 1
    elif result == "O":
        o_score += 1
    else:
        draw_score += 1

    update_score()
    disable_buttons()


def disable_buttons():
    for b in buttons:
        b.config(state="disabled")


def reset_game():
    global board, current_player

    board = [" "] * 9
    current_player = "X"

    for b in buttons:
        b.config(text=" ", bg=BTN_BG, state="normal")


# -------- SCOREBOARD --------
def update_score():
    score_label.config(
        text=f"X Wins: {x_score}\nO Wins: {o_score}\nDraw: {draw_score}"
    )


# -------- MODE --------
def start_ai():
    global mode
    mode = "AI"
    mode_label.config(text="Mode: AI 🤖")
    reset_game()


def start_pvp():
    global mode
    mode = "PVP"
    mode_label.config(text="Mode: Two Players 👥")
    reset_game()


# -------- UI --------
root = tk.Tk()
root.title("Tic Tac Toe")
root.configure(bg=BG)

# Top bar
top_bar = tk.Frame(root, bg=BG)
top_bar.pack(fill="x")

title = tk.Label(top_bar,text="Tic Tac Toe",
                 fg="white",bg=BG,font=("Arial",16,"bold"))
title.pack(side="left",padx=10)

mode_label = tk.Label(top_bar,text="Mode: -",
                      fg="white",bg=BG,font=("Arial",12))
mode_label.pack(side="left",padx=20)

# Main layout
main_frame = tk.Frame(root,bg=BG)
main_frame.pack()

# -------- GAME BOARD --------
board_frame = tk.Frame(main_frame,bg=BG)
board_frame.pack(side="left",padx=20)

for i in range(9):

    btn = tk.Button(board_frame,text=" ",
                    font=("Arial",28,"bold"),
                    width=4,height=2,
                    bg=BTN_BG,fg="white",
                    command=lambda i=i: player_move(i))

    btn.grid(row=i//3,column=i%3,padx=5,pady=5)
    buttons.append(btn)


# -------- RIGHT PANEL --------
control_panel = tk.Frame(main_frame,bg=BG)
control_panel.pack(side="right",padx=20)

tk.Label(control_panel,text="Controls",
         fg="white",bg=BG,font=("Arial",14,"bold")).pack(pady=10)

tk.Button(control_panel,text="Play vs AI",
          width=15,command=start_ai).pack(pady=5)

tk.Button(control_panel,text="Two Players",
          width=15,command=start_pvp).pack(pady=5)

tk.Button(control_panel,text="Restart",
          width=15,command=reset_game).pack(pady=5)

# Scoreboard
score_label = tk.Label(control_panel,
                       text="X Wins: 0\nO Wins: 0\nDraw: 0",
                       fg="white",bg=BG,
                       font=("Arial",12))
score_label.pack(pady=20)

status = tk.Label(root,text="Select Mode",
                  fg="white",bg=BG,font=("Arial",12))
status.pack(pady=10)

root.mainloop()