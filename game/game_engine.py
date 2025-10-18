import pygame
from .paddle import Paddle
from .ball import Ball

# Initialize mixer for sounds
pygame.mixer.init()

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

class GameEngine:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.paddle_width = 10
        self.paddle_height = 100

        # Paddles and ball
        self.player = Paddle(10, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ai = Paddle(width - 20, height // 2 - 50, self.paddle_width, self.paddle_height)
        self.ball = Ball(width // 2, height // 2, 7, 7, width, height)

        # Scores
        self.player_score = 0
        self.ai_score = 0
        self.font = pygame.font.SysFont("Arial", 30)
        self.large_font = pygame.font.SysFont("Arial", 50)

        # Game state
        self.win_score = 5
        self.game_over = False

        # Load sounds (make sure files exist in assets folder)
        # NOTE: The sound files are assumed to exist in 'assets/'
        try:
            self.sound_paddle_hit = pygame.mixer.Sound("assets/paddle_hit.wav")
            self.sound_wall_bounce = pygame.mixer.Sound("assets/wall_bounce.wav")
            self.sound_score = pygame.mixer.Sound("assets/score.wav")

            # Optional: adjust volumes
            self.sound_paddle_hit.set_volume(0.5)
            self.sound_wall_bounce.set_volume(0.3)
            self.sound_score.set_volume(0.7)
        except pygame.error as e:
            print(f"Warning: Could not load sound files. Ensure they are in the 'assets/' folder. Error: {e}")
            # Create dummy sounds to prevent crashes
            self.sound_paddle_hit = self.sound_wall_bounce = self.sound_score = type('DummySound', (object,), {'play': lambda: None})()


    def handle_input(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            self.player.move(-10, self.height)
        if keys[pygame.K_s]:
            self.player.move(10, self.height)

    def update(self):
        if self.game_over:
            return

        prev_vy = self.ball.velocity_y
        prev_vx = self.ball.velocity_x # Track previous velocity for precise collision handling

        # Move ball
        self.ball.move()

        # --- Enhanced Paddle Collision Check ---
        
        # Player (Left) Paddle Collision
        if self.ball.rect().colliderect(self.player.rect()) and prev_vx < 0:
            # Move ball out of the paddle to prevent sticking
            self.ball.x = self.player.x + self.player.width
            self.ball.velocity_x *= -1
            self.sound_paddle_hit.play()

        # AI (Right) Paddle Collision
        elif self.ball.rect().colliderect(self.ai.rect()) and prev_vx > 0:
            # Move ball out of the paddle to prevent sticking
            self.ball.x = self.ai.x - self.ball.width
            self.ball.velocity_x *= -1
            self.sound_paddle_hit.play()

        # --- End Enhanced Paddle Collision Check ---

        # Wall bounce (y-axis only, x-axis is for scoring)
        # Note: self.ball.move() handles the velocity change for y-axis
        if self.ball.velocity_y != prev_vy:
            self.sound_wall_bounce.play()

        # Scoring
        if self.ball.x <= 0:
            self.ai_score += 1
            self.ball.reset()
            self.sound_score.play()
        elif self.ball.x + self.ball.width >= self.width:
            self.player_score += 1
            self.ball.reset()
            self.sound_score.play()

        # Move AI
        self.ai.auto_track(self.ball, self.height)

        # Check for game over
        self.check_game_over()

    def check_game_over(self):
        if self.player_score >= self.win_score or self.ai_score >= self.win_score:
            self.game_over = True

            if self.player_score >= self.win_score:
                message = "Player Wins!"
            else:
                message = "AI Wins!"

            screen = pygame.display.get_surface()
            screen.fill(BLACK)
            text_surface = self.large_font.render(message, True, WHITE)
            screen.blit(
                text_surface,
                (self.width // 2 - text_surface.get_width() // 2,
                 self.height // 3 - text_surface.get_height() // 2)
            )

            # Replay options
            options = [
                "Press 3 for Best of 3 (First to 2)",
                "Press 5 for Best of 5 (First to 3)",
                "Press 7 for Best of 7 (First to 4)",
                "Press ESC to Exit"
            ]
            for i, line in enumerate(options):
                opt_text = self.font.render(line, True, WHITE)
                screen.blit(opt_text, (self.width // 2 - opt_text.get_width() // 2,
                                       self.height // 2 + i * 40))

            pygame.display.flip()
            self.wait_for_replay_choice()

    def wait_for_replay_choice(self):
        waiting = True
        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_3:
                        self.win_score = 2  # Best of 3 -> first to 2
                        waiting = False
                    elif event.key == pygame.K_5:
                        self.win_score = 3  # Best of 5 -> first to 3
                        waiting = False
                    elif event.key == pygame.K_7:
                        self.win_score = 4  # Best of 7 -> first to 4
                        waiting = False
                    elif event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        exit()

        self.reset_game()

    def reset_game(self):
        self.player_score = 0
        self.ai_score = 0
        self.ball.reset()
        self.game_over = False

    def render(self, screen):
        if self.game_over:
            return

        # Draw paddles
        pygame.draw.rect(screen, WHITE, self.player.rect())
        pygame.draw.rect(screen, WHITE, self.ai.rect())

        # Draw ball
        pygame.draw.ellipse(screen, WHITE, self.ball.rect())

        # Center line
        pygame.draw.aaline(screen, WHITE, (self.width // 2, 0), (self.width // 2, self.height))

        # Scores
        player_text = self.font.render(str(self.player_score), True, WHITE)
        ai_text = self.font.render(str(self.ai_score), True, WHITE)
        screen.blit(player_text, (self.width // 4, 20))
        screen.blit(ai_text, (self.width * 3 // 4, 20))