import tkinter as tk
from tkinter import messagebox
from chess_pieces import ChessPiece, Pawn, Rook, Knight, Bishop, Queen, King

class ChessBoard:
    def __init__(self, root):
        self.root = root
        self.selected_piece = None
        self.current_player = 'white'
        self.board = [[None for _ in range(8)] for _ in range(8)]
        self.setup_board()
        self.create_board_gui()

    def setup_board(self):
        # Set up pawns
        for col in range(8):
            self.board[1][col] = Pawn('black', (1, col))
            self.board[6][col] = Pawn('white', (6, col))

        # Set up other pieces
        piece_order = [Rook, Knight, Bishop, Queen, King, Bishop, Knight, Rook]
        for col in range(8):
            self.board[0][col] = piece_order[col]('black', (0, col))
            self.board[7][col] = piece_order[col]('white', (7, col))

    def create_board_gui(self):
        self.buttons = [[None for _ in range(8)] for _ in range(8)]
        for row in range(8):
            for col in range(8):
                color = '#FFFFFF' if (row + col) % 2 == 0 else '#808080'
                button = tk.Button(self.root, bg=color, width=5, height=2,
                                 command=lambda r=row, c=col: self.square_clicked(r, c))
                button.grid(row=row, column=col)
                self.buttons[row][col] = button
        self.update_board_display()

        # Add status label
        self.status_label = tk.Label(self.root, text=f"Current player: {self.current_player}")
        self.status_label.grid(row=8, column=0, columnspan=8)

    def update_board_display(self):
        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]
                text = ''
                if piece:
                    text = piece.symbol
                self.buttons[row][col]['text'] = text
        self.status_label['text'] = f"Current player: {self.current_player}"

    def square_clicked(self, row, col):
        if not self.selected_piece:
            piece = self.board[row][col]
            if piece and piece.color == self.current_player:
                self.selected_piece = (row, col)
                self.buttons[row][col]['bg'] = '#FFFF00'  # Highlight selected piece
                self.show_valid_moves(row, col)
        else:
            old_row, old_col = self.selected_piece
            piece = self.board[old_row][old_col]
            
            if piece.is_valid_move(self.board, (row, col)):
                # Store the captured piece (if any) for potential undo
                captured_piece = self.board[row][col]
                
                # Make the move
                self.board[row][col] = piece
                self.board[old_row][old_col] = None
                piece.position = (row, col)
                
                # Update pawn's move status if it's a pawn
                if isinstance(piece, Pawn):
                    piece.has_moved = True
                
                self.current_player = 'black' if self.current_player == 'white' else 'white'
                
                if self.is_checkmate():
                    winner = 'White' if self.current_player == 'black' else 'Black'
                    messagebox.showinfo("Game Over", f"{winner} wins!")
                    self.root.quit()
            
            # Reset selection
            self.selected_piece = None
            self.reset_colors()
            self.update_board_display()

    def show_valid_moves(self, row, col):
        piece = self.board[row][col]
        if piece:
            for r in range(8):
                for c in range(8):
                    if piece.is_valid_move(self.board, (r, c)):
                        self.buttons[r][c]['bg'] = '#90EE90'  # Light green for valid moves

    def reset_colors(self):
        for row in range(8):
            for col in range(8):
                color = '#FFFFFF' if (row + col) % 2 == 0 else '#808080'
                self.buttons[row][col]['bg'] = color

    def is_checkmate(self):
        # Find the current player's king
        king_pos = None
        for row in range(8):
            for col in range(8):
                piece = self.board[row][col]
                if isinstance(piece, King) and piece.color == self.current_player:
                    king_pos = (row, col)
                    break
            if king_pos:
                break

        if not king_pos:
            return True  # King not found, should not happen in normal play

        # Check if king has any valid moves
        king = self.board[king_pos[0]][king_pos[1]]
        for row in range(8):
            for col in range(8):
                if king.is_valid_move(self.board, (row, col)):
                    return False

        # Check if any piece can block check
        for r in range(8):
            for c in range(8):
                piece = self.board[r][c]
                if piece and piece.color == self.current_player:
                    for new_r in range(8):
                        for new_c in range(8):
                            if piece.is_valid_move(self.board, (new_r, new_c)):
                                # Try move and see if king is still in check
                                old_target = self.board[new_r][new_c]
                                old_pos = piece.position
                                
                                # Make temporary move
                                self.board[new_r][new_c] = piece
                                self.board[r][c] = None
                                piece.position = (new_r, new_c)
                                
                                # Check if king is safe
                                king_safe = True  # Add check verification here
                                
                                # Undo move
                                self.board[r][c] = piece
                                self.board[new_r][new_c] = old_target
                                piece.position = old_pos
                                
                                if king_safe:
                                    return False

        return True  # Checkmate!