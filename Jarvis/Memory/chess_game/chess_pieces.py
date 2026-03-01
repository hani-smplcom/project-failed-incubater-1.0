class ChessPiece:
    def __init__(self, color, position):
        self.color = color
        self.position = position
        self.symbol = ''

    def is_valid_move(self, board, new_position):
        if not (0 <= new_position[0] <= 7 and 0 <= new_position[1] <= 7):
            return False
        target_piece = board[new_position[0]][new_position[1]]
        if target_piece and target_piece.color == self.color:
            return False
        return True

class Pawn(ChessPiece):
    def __init__(self, color, position):
        super().__init__(color, position)
        self.symbol = '♟' if color == 'black' else '♙'
        self.has_moved = False

    def is_valid_move(self, board, new_position):
        if not super().is_valid_move(board, new_position):
            return False

        current_row, current_col = self.position
        new_row, new_col = new_position
        direction = 1 if self.color == 'black' else -1
        
        # Regular move
        if current_col == new_col:
            if new_row == current_row + direction and not board[new_row][new_col]:
                return True
            # First move can be two squares
            if not self.has_moved and new_row == current_row + 2*direction and not board[new_row][new_col]:
                return True
        
        # Capture move
        if abs(new_col - current_col) == 1 and new_row == current_row + direction:
            if board[new_row][new_col] and board[new_row][new_col].color != self.color:
                return True
        
        return False

class Rook(ChessPiece):
    def __init__(self, color, position):
        super().__init__(color, position)
        self.symbol = '♜' if color == 'black' else '♖'

    def is_valid_move(self, board, new_position):
        if not super().is_valid_move(board, new_position):
            return False

        current_row, current_col = self.position
        new_row, new_col = new_position

        if current_row != new_row and current_col != new_col:
            return False

        # Check path is clear
        if current_row == new_row:
            step = 1 if new_col > current_col else -1
            for col in range(current_col + step, new_col, step):
                if board[current_row][col]:
                    return False
        else:
            step = 1 if new_row > current_row else -1
            for row in range(current_row + step, new_row, step):
                if board[row][current_col]:
                    return False

        return True

class Knight(ChessPiece):
    def __init__(self, color, position):
        super().__init__(color, position)
        self.symbol = '♞' if color == 'black' else '♘'

    def is_valid_move(self, board, new_position):
        if not super().is_valid_move(board, new_position):
            return False

        current_row, current_col = self.position
        new_row, new_col = new_position

        row_diff = abs(new_row - current_row)
        col_diff = abs(new_col - current_col)

        return (row_diff == 2 and col_diff == 1) or (row_diff == 1 and col_diff == 2)

class Bishop(ChessPiece):
    def __init__(self, color, position):
        super().__init__(color, position)
        self.symbol = '♝' if color == 'black' else '♗'

    def is_valid_move(self, board, new_position):
        if not super().is_valid_move(board, new_position):
            return False

        current_row, current_col = self.position
        new_row, new_col = new_position

        if abs(new_row - current_row) != abs(new_col - current_col):
            return False

        row_step = 1 if new_row > current_row else -1
        col_step = 1 if new_col > current_col else -1

        row, col = current_row + row_step, current_col + col_step
        while row != new_row and col != new_col:
            if board[row][col]:
                return False
            row += row_step
            col += col_step

        return True

class Queen(ChessPiece):
    def __init__(self, color, position):
        super().__init__(color, position)
        self.symbol = '♛' if color == 'black' else '♕'

    def is_valid_move(self, board, new_position):
        if not super().is_valid_move(board, new_position):
            return False

        current_row, current_col = self.position
        new_row, new_col = new_position

        # Queen can move like a rook or bishop
        is_straight = current_row == new_row or current_col == new_col
        is_diagonal = abs(new_row - current_row) == abs(new_col - current_col)

        if not (is_straight or is_diagonal):
            return False

        # Check path is clear
        if is_straight:
            if current_row == new_row:
                step = 1 if new_col > current_col else -1
                for col in range(current_col + step, new_col, step):
                    if board[current_row][col]:
                        return False
            else:
                step = 1 if new_row > current_row else -1
                for row in range(current_row + step, new_row, step):
                    if board[row][current_col]:
                        return False
        else:  # diagonal
            row_step = 1 if new_row > current_row else -1
            col_step = 1 if new_col > current_col else -1
            row, col = current_row + row_step, current_col + col_step
            while row != new_row and col != new_col:
                if board[row][col]:
                    return False
                row += row_step
                col += col_step

        return True

class King(ChessPiece):
    def __init__(self, color, position):
        super().__init__(color, position)
        self.symbol = '♚' if color == 'black' else '♔'

    def is_valid_move(self, board, new_position):
        if not super().is_valid_move(board, new_position):
            return False

        current_row, current_col = self.position
        new_row, new_col = new_position

        row_diff = abs(new_row - current_row)
        col_diff = abs(new_col - current_col)

        return row_diff <= 1 and col_diff <= 1