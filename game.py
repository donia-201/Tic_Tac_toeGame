import pygame
import sys

# ============== Window and Color Settings ==============

WIDTH, HEIGHT = 600, 600  # Window dimensions in pixels
LINE_WIDTH = 15  # Grid line thickness
BOARD_ROWS, BOARD_COLS = 3, 3  # 3x3 board
SQUARE_SIZE = WIDTH // BOARD_COLS  # Size of each square (600 ÷ 3 = 200 pixels)
CIRCLE_RADIUS = SQUARE_SIZE // 3  # Radius for O symbol
CIRCLE_WIDTH = 15  # Thickness of O circle line
CROSS_WIDTH = 25  # Thickness of X lines
SPACE = SQUARE_SIZE // 4  # Margin from square edges when drawing X

# Color definitions in RGB format
BG_COLOR_TOP = (250, 248, 245)  # Light off-white (gradient top)
BG_COLOR_BOTTOM = (235, 220, 200)  # Warm beige (gradient bottom)
LINE_COLOR = (180, 150, 120)  # Light brown for grid lines
CIRCLE_COLOR = (230, 126, 34)  # Orange for O symbol
CROSS_COLOR = (52, 73, 94)  # Dark blue for X symbol
TEXT_COLOR = (44, 62, 80)  # Dark gray for text

# ============== Initialize Pygame ==============

pygame.init()  # Start Pygame engine
screen = pygame.display.set_mode((WIDTH, HEIGHT))  # Create game window
pygame.display.set_caption('Tic Tac Toe - AI vs Player')  # Set window title

# Draw gradient background function
def draw_gradient_background():
    """Creates a smooth gradient from top to bottom"""
    for y in range(HEIGHT):  # Loop through each horizontal line
        # Calculate color based on vertical position
        ratio = y / HEIGHT  # 0 at top, 1 at bottom
        r = int(BG_COLOR_TOP[0] * (1 - ratio) + BG_COLOR_BOTTOM[0] * ratio)
        g = int(BG_COLOR_TOP[1] * (1 - ratio) + BG_COLOR_BOTTOM[1] * ratio)
        b = int(BG_COLOR_TOP[2] * (1 - ratio) + BG_COLOR_BOTTOM[2] * ratio)
        pygame.draw.line(screen, (r, g, b), (0, y), (WIDTH, y))  # Draw line with calculated color

draw_gradient_background()  # Draw initial background

# Initialize fonts for text rendering
font = pygame.font.Font(None, 40)  # Regular font size 40
large_font = pygame.font.Font(None, 60)  # Large font for important messages

# ============== Game Variables ==============

# Game board - 3x3 grid initialized with None (empty)
board = [[None, None, None],  # Row 1
        [None, None, None],   # Row 2
        [None, None, None]]   # Row 3

player_symbol = None  # Player's symbol (X or O) - chosen at start
ai_symbol = None  # AI's symbol (opposite of player's choice)
current_player = None  # Whose turn it is now
game_over = False  # Is the game finished?
winner = None  # Who won? (None, 'X', 'O', or 'Draw')
choosing_symbol = True  # Are we still in symbol selection screen?

# ============== Drawing Functions ==============

def draw_lines():
    """Draw the 3x3 grid lines"""
    # Draw two horizontal lines
    pygame.draw.line(screen, LINE_COLOR, (0, SQUARE_SIZE), (WIDTH, SQUARE_SIZE), LINE_WIDTH)  # First horizontal
    pygame.draw.line(screen, LINE_COLOR, (0, 2 * SQUARE_SIZE), (WIDTH, 2 * SQUARE_SIZE), LINE_WIDTH)  # Second horizontal
    
    # Draw two vertical lines
    pygame.draw.line(screen, LINE_COLOR, (SQUARE_SIZE, 0), (SQUARE_SIZE, HEIGHT), LINE_WIDTH)  # First vertical
    pygame.draw.line(screen, LINE_COLOR, (2 * SQUARE_SIZE, 0), (2 * SQUARE_SIZE, HEIGHT), LINE_WIDTH)  # Second vertical

def draw_figures():
    """Draw X and O symbols on the board"""
    for row in range(BOARD_ROWS):  # Loop through each row
        for col in range(BOARD_COLS):  # Loop through each column
            if board[row][col] == 'O':  # If square contains O
                # Calculate center position of the square
                center_x = int(col * SQUARE_SIZE + SQUARE_SIZE // 2)
                center_y = int(row * SQUARE_SIZE + SQUARE_SIZE // 2)
                # Draw circle at center
                pygame.draw.circle(screen, CIRCLE_COLOR, (center_x, center_y), CIRCLE_RADIUS, CIRCLE_WIDTH)
            
            elif board[row][col] == 'X':  # If square contains X
                # Draw first line of X (top-left to bottom-right)
                pygame.draw.line(screen, CROSS_COLOR,
                               (col * SQUARE_SIZE + SPACE, row * SQUARE_SIZE + SQUARE_SIZE - SPACE),
                               (col * SQUARE_SIZE + SQUARE_SIZE - SPACE, row * SQUARE_SIZE + SPACE),
                                CROSS_WIDTH)
                # Draw second line of X (top-right to bottom-left)
                pygame.draw.line(screen, CROSS_COLOR,
                               (col * SQUARE_SIZE + SPACE, row * SQUARE_SIZE + SPACE),
                               (col * SQUARE_SIZE + SQUARE_SIZE - SPACE, row * SQUARE_SIZE + SQUARE_SIZE - SPACE),
                                CROSS_WIDTH)

def draw_symbol_choice():
    """Draw the symbol selection screen (X or O)"""
    draw_gradient_background()  # Clear screen with gradient
    
    # Draw title text
    title = large_font.render('Choose Your Symbol', True, TEXT_COLOR)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 100))  # Center horizontally
    
    # Draw X selection box
    x_rect = pygame.Rect(150, 300, 100, 100)  # Position and size
    pygame.draw.rect(screen, CROSS_COLOR, x_rect, 5)  # Draw box border
    x_text = large_font.render('X', True, CROSS_COLOR)  # Create X text
    screen.blit(x_text, (x_rect.centerx - x_text.get_width() // 2, x_rect.centery - x_text.get_height() // 2))  # Center text in box
    
    # Draw O selection box
    o_rect = pygame.Rect(350, 300, 100, 100)  # Position and size
    pygame.draw.rect(screen, CIRCLE_COLOR, o_rect, 5)  # Draw box border
    o_text = large_font.render('O', True, CIRCLE_COLOR)  # Create O text
    screen.blit(o_text, (o_rect.centerx - o_text.get_width() // 2, o_rect.centery - o_text.get_height() // 2))  # Center text in box
    
    return x_rect, o_rect  # Return rectangles for click detection

def draw_game_over():
    """Draw game over screen with result"""
    # Create semi-transparent dark overlay
    s = pygame.Surface((WIDTH, HEIGHT))
    s.set_alpha(200)  # Transparency level (0-255)
    s.fill((0, 0, 0))  # Black color
    screen.blit(s, (0, 0))  # Place overlay on screen
    
    # Determine win/loss/draw message
    if winner == 'Draw':
        text = large_font.render('تعادل!', True, (241, 196, 15))  # Golden yellow for draw
    elif winner == player_symbol:
        text = large_font.render('You Win!', True, (0, 255, 0))  # Green for win
    else:
        text = large_font.render('AI Wins!', True, (255, 0, 0))  # Red for loss
    
    # Draw result text in center
    screen.blit(text, (WIDTH // 2 - text.get_width() // 2, HEIGHT // 2 - 50))
    
    # Draw restart instruction
    restart_text = font.render('Press R to Restart', True, TEXT_COLOR)
    screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 50))

# ============== Game Logic Functions ==============

def mark_square(row, col, player):
    """Place player's symbol in specified square"""
    board[row][col] = player  # Update board array

def available_square(row, col):
    """Check if a square is empty"""
    return board[row][col] is None  # True if empty

def is_board_full():
    """Check if board is completely filled (draw condition)"""
    for row in range(BOARD_ROWS):  # Loop through rows
        for col in range(BOARD_COLS):  # Loop through columns
            if board[row][col] is None:  # If we find an empty square
                return False  # Board is not full
    return True  # No empty squares found - board is full

def check_win(player):
    """Check if specified player has won"""
    # Check horizontal rows
    for row in range(BOARD_ROWS):
        if board[row][0] == board[row][1] == board[row][2] == player:  # All three match
            return True
    
    # Check vertical columns
    for col in range(BOARD_COLS):
        if board[0][col] == board[1][col] == board[2][col] == player:  # All three match
            return True
    
    # Check main diagonal (top-left to bottom-right)
    if board[0][0] == board[1][1] == board[2][2] == player:
        return True
    
    # Check anti-diagonal (top-right to bottom-left)
    if board[0][2] == board[1][1] == board[2][0] == player:
        return True
    
    return False  # No winning condition found

# ============== Minimax Algorithm ==============

def minimax(is_maximizing):
    """
    Minimax algorithm - calculates best possible outcome
    is_maximizing: True if AI's turn (wants to maximize score)
                   False if player's turn (wants to minimize score for AI)
    Returns: score value for current board state
    """
    # Check terminal states (game end conditions)
    if check_win(ai_symbol):  # AI won
        return 1  # Positive score for AI
    if check_win(player_symbol):  # Player won
        return -1  # Negative score for AI
    if is_board_full():  # Draw
        return 0  # Neutral score
    
    if is_maximizing:  # AI's turn (maximize score)
        best_score = -float('inf')  # Start with lowest possible value
        for row in range(BOARD_ROWS):  # Try each row
            for col in range(BOARD_COLS):  # Try each column
                if board[row][col] is None:  # If square is empty
                    board[row][col] = ai_symbol  # Try placing AI symbol
                    score = minimax(False)  # Calculate resulting score (player's turn next)
                    board[row][col] = None  # Undo the move (backtrack)
                    best_score = max(score, best_score)  # Keep the best score
        return best_score  # Return best possible score for AI
    
    else:  # Player's turn (minimize score for AI)
        best_score = float('inf')  # Start with highest possible value
        for row in range(BOARD_ROWS):  # Try each row
            for col in range(BOARD_COLS):  # Try each column
                if board[row][col] is None:  # If square is empty
                    board[row][col] = player_symbol  # Try placing player symbol
                    score = minimax(True)  # Calculate resulting score (AI's turn next)
                    board[row][col] = None  # Undo the move (backtrack)
                    best_score = min(score, best_score)  # Keep the worst score for AI (best for player)
        return best_score  # Return worst possible score for AI

def best_move():
    """Find and execute the best move for AI using Minimax"""
    best_score = -float('inf')  # Start with lowest value
    move = (-1, -1)  # Variable to store best move coordinates
    
    for row in range(BOARD_ROWS):  # Try each row
        for col in range(BOARD_COLS):  # Try each column
            if board[row][col] is None:  # If square is empty
                board[row][col] = ai_symbol  # Try placing AI symbol
                score = minimax(False)  # Calculate score for this move
                board[row][col] = None  # Undo the move
                if score > best_score:  # If this move is better
                    best_score = score  # Update best score
                    move = (row, col)  # Update best move
    
    if move != (-1, -1):  # If we found a valid move
        mark_square(move[0], move[1], ai_symbol)  # Execute the move
        return True  # Move was made
    return False  # No move available (board full)

# ============== Game Restart Function ==============

def restart():
    """Reset the game to initial state"""
    global board, game_over, winner, current_player, choosing_symbol, player_symbol, ai_symbol
    
    draw_gradient_background()  # Redraw background
    draw_lines()  # Redraw grid
    
    # Clear the board
    for row in range(BOARD_ROWS):
        for col in range(BOARD_COLS):
            board[row][col] = None  # Set all squares to empty
    
    # Reset game state variables
    game_over = False
    winner = None
    current_player = None
    choosing_symbol = True  # Return to symbol selection
    player_symbol = None
    ai_symbol = None

# ============== Main Game Loop ==============

draw_lines()  # Draw initial grid
clock = pygame.time.Clock()  # Create clock object for frame rate control

# Infinite game loop
while True:
    clock.tick(60)  # Limit to 60 frames per second
    
    # Event handling (mouse clicks, keyboard, etc.)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:  # If user clicks close button
            pygame.quit()  # Quit Pygame
            sys.exit()  # Exit program
        
        # ============== Symbol Selection Screen ==============
        if choosing_symbol and event.type == pygame.MOUSEBUTTONDOWN:
            mouseX, mouseY = event.pos  # Get mouse click position
            x_rect, o_rect = draw_symbol_choice()  # Draw choices and get their rectangles
            
            if x_rect.collidepoint(mouseX, mouseY):  # If clicked on X
                player_symbol = 'X'  # Player chooses X
                ai_symbol = 'O'  # AI gets O
                current_player = 'X'  # X starts first
                choosing_symbol = False  # End selection phase
                draw_gradient_background()  # Clear screen
                draw_lines()  # Draw game grid
            
            elif o_rect.collidepoint(mouseX, mouseY):  # If clicked on O
                player_symbol = 'O'  # Player chooses O
                ai_symbol = 'X'  # AI gets X
                current_player = 'X'  # X starts first (AI starts)
                choosing_symbol = False  # End selection phase
                draw_gradient_background()  # Clear screen
                draw_lines()  # Draw game grid
        
        # ============== Playing the Game ==============
        if not choosing_symbol and event.type == pygame.MOUSEBUTTONDOWN and not game_over:
            if current_player == player_symbol:  # If it's player's turn
                mouseX, mouseY = event.pos  # Get mouse click position
                
                # Calculate which square was clicked
                clicked_row = mouseY // SQUARE_SIZE  # Determine row
                clicked_col = mouseX // SQUARE_SIZE  # Determine column
                
                if available_square(clicked_row, clicked_col):  # If square is empty
                    mark_square(clicked_row, clicked_col, player_symbol)  # Place player's symbol
                    
                    if check_win(player_symbol):  # Check if player won
                        game_over = True  # End game
                        winner = player_symbol  # Set winner
                    elif is_board_full():  # Check for draw
                        game_over = True
                        winner = 'Draw'
                    else:
                        current_player = ai_symbol  # Switch turn to AI
        
        # ============== Restart Game ==============
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:  # If R key is pressed
                restart()  # Restart the game
    
    # ============== AI's Turn ==============
    if not choosing_symbol and not game_over and current_player == ai_symbol:
        pygame.time.wait(500)  # Wait half a second (makes AI seem like it's "thinking")
        best_move()  # Execute best move using Minimax
        
        if check_win(ai_symbol):  # Check if AI won
            game_over = True
            winner = ai_symbol
        elif is_board_full():  # Check for draw
            game_over = True
            winner = 'Draw'
        else:
            current_player = player_symbol  # Switch turn to player
    
    # ============== Update and Render ==============
    if choosing_symbol:
        draw_symbol_choice()  # Draw symbol selection screen
    else:
        draw_figures()  # Draw X and O symbols
        if game_over:
            draw_game_over()  # Draw game over screen
    
    pygame.display.update()  # Update the display