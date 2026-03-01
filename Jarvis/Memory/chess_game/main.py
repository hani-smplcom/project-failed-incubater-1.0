import tkinter as tk
from chess_board import ChessBoard

def main():
    # Create the main window
    root = tk.Tk()
    root.title("Chess Game")
    
    # Set window size and position it in the center of the screen
    window_size = 600
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    x_position = (screen_width - window_size) // 2
    y_position = (screen_height - window_size) // 2
    
    root.geometry(f"{window_size}x{window_size + 30}+{x_position}+{y_position}")
    
    # Create menu bar
    menubar = tk.Menu(root)
    root.config(menu=menubar)
    
    # Create Game menu
    game_menu = tk.Menu(menubar, tearoff=0)
    menubar.add_cascade(label="Game", menu=game_menu)
    game_menu.add_command(label="New Game", command=lambda: new_game(root))
    game_menu.add_separator()
    game_menu.add_command(label="Exit", command=root.quit)
    
    # Initialize the chess board
    chess_board = ChessBoard(root)
    
    # Start the game
    root.mainloop()

def new_game(root):
    # Clear all widgets
    for widget in root.winfo_children():
        widget.destroy()
    
    # Create new chess board
    chess_board = ChessBoard(root)

if __name__ == "__main__":
    main()