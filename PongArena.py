from pygame import *

class GameSprite(sprite.Sprite):
    def __init__(self, player_image, player_x, player_y, player_speed, width, height):
        super().__init__()
        self.image = transform.scale(image.load(player_image), (width, height))
        self.speed = player_speed
        self.rect = self.image.get_rect()
        self.rect.x = player_x
        self.rect.y = player_y

    def reset(self):
        window.blit(self.image, (self.rect.x, self.rect.y))

class Player(GameSprite):
    def update_r(self):
        keys = key.get_pressed()
        if keys[K_UP] and self.rect.y > 5:
            self.rect.y -= self.speed
        if keys[K_DOWN] and self.rect.y < win_height - self.rect.height - 5:
            self.rect.y += self.speed

    def update_l(self):
        keys = key.get_pressed()
        if keys[K_w] and self.rect.y > 5:
            self.rect.y -= self.speed
        if keys[K_s] and self.rect.y < win_height - self.rect.height - 5:
            self.rect.y += self.speed

    def update_npc(self, ball, current_speed):
        npc_speed = max(self.speed, current_speed * 0.72)
        if self.rect.centery < ball.rect.centery - 4 and self.rect.y < win_height - self.rect.height - 5:
            self.rect.y += npc_speed
        elif self.rect.centery > ball.rect.centery + 4 and self.rect.y > 5:
            self.rect.y -= npc_speed

win_width = 1000
win_height = 500
window = display.set_mode((win_width, win_height))

background = transform.scale(image.load('background.jpg'), (win_width, win_height))
window.blit(background, (0, 0))

game = True
finish = False
clock = time.Clock()
FPS = 60

paddle_height = 110
bet1 = Player('paddle.png', 30, 200, 4, 40, paddle_height)
bet2 = Player('paddle.png', win_width - 80, 200, 4.5, 50, paddle_height)
ball = GameSprite('ball.png', win_width // 2, win_height // 2, 4, 50, 50)
obstacle = GameSprite('paddle.png', win_width // 2 - 15, win_height // 2 - 55, 0, 30, 110)

font.init()
game_font = font.Font(None, 35)
score_font = font.Font(None, 42)
lose1 = game_font.render('PLAYER 1 LOSE! Press R to restart', True, (180, 0, 0))
lose2 = game_font.render('PLAYER 2 LOSE! Press R to restart', True, (180, 0, 0))

score1 = 0
score2 = 0

initial_speed_x = 3.5
initial_speed_y = 3.0
ball_x = float(ball.rect.x)
ball_y = float(ball.rect.y)
speed_x = initial_speed_x
speed_y = initial_speed_y
speed_increase = 0.005
max_speed = 13.5

def apply_paddle_angle(paddle, direction):
    global speed_x, speed_y
    relative_hit = (ball.rect.centery - paddle.rect.centery) / (paddle.rect.height / 2)
    relative_hit = max(-1.0, min(1.0, relative_hit))
    pace = min(max_speed, max(abs(speed_x), abs(speed_y)) * 1.04)
    speed_x = direction * max(3.5, pace * (1.0 - 0.25 * abs(relative_hit)))
    speed_y = max(-max_speed, min(max_speed, relative_hit * pace * 1.15))

def reset_round(serve_direction=1):
    global ball_x, ball_y, speed_x, speed_y, finish
    ball.rect.x = win_width // 2 - ball.rect.width // 2
    ball.rect.y = win_height // 2 - ball.rect.height // 2
    bet1.rect.y = win_height // 2 - bet1.rect.height // 2
    bet2.rect.y = win_height // 2 - bet2.rect.height // 2
    ball_x = float(ball.rect.x)
    ball_y = float(ball.rect.y)
    speed_x = initial_speed_x * serve_direction
    speed_y = initial_speed_y
    finish = False

while game:
    for e in event.get():
        if e.type == QUIT:
            game = False
        elif e.type == KEYDOWN and e.key == K_r and finish:
            reset_round(serve_direction=1 if ball.rect.x < 0 else -1)

    if not finish:
        window.blit(background, (0, 0))

        bet1.update_l()
        bet2.update_npc(ball, max(abs(speed_x), abs(speed_y)))

        if speed_x > 0:
            speed_x = min(max_speed, speed_x + speed_increase)
        else:
            speed_x = max(-max_speed, speed_x - speed_increase)

        if speed_y > 0:
            speed_y = min(max_speed, speed_y + speed_increase)
        else:
            speed_y = max(-max_speed, speed_y - speed_increase)

        ball_x += speed_x
        ball_y += speed_y
        ball.rect.x = round(ball_x)
        ball.rect.y = round(ball_y)

        if sprite.collide_rect(bet1, ball) and speed_x < 0:
            ball.rect.left = bet1.rect.right
            ball_x = float(ball.rect.x)
            apply_paddle_angle(bet1, 1)
        elif sprite.collide_rect(bet2, ball) and speed_x > 0:
            ball.rect.right = bet2.rect.left
            ball_x = float(ball.rect.x)
            apply_paddle_angle(bet2, -1)

        if sprite.collide_rect(obstacle, ball):
            if speed_x > 0 and ball.rect.right - speed_x <= obstacle.rect.left + 8:
                ball.rect.right = obstacle.rect.left
                ball_x = float(ball.rect.x)
                speed_x = -abs(speed_x)
            elif speed_x < 0 and ball.rect.left - speed_x >= obstacle.rect.right - 8:
                ball.rect.left = obstacle.rect.right
                ball_x = float(ball.rect.x)
                speed_x = abs(speed_x)
            else:
                speed_y *= -1

        if ball.rect.y < 0:
            ball.rect.y = 0
            ball_y = 0.0
            speed_y = abs(speed_y)
        elif ball.rect.y > win_height - ball.rect.height:
            ball.rect.y = win_height - ball.rect.height
            ball_y = float(ball.rect.y)
            speed_y = -abs(speed_y)

        if ball.rect.x < 0:
            score2 += 1
            finish = True
            window.blit(lose1, (win_width // 2 - 200, win_height // 2))

        if ball.rect.x > win_width:
            score1 += 1
            finish = True
            window.blit(lose2, (win_width // 2 - 200, win_height // 2))

        score_text = score_font.render(f'{score1} : {score2}', True, (255, 255, 255))
        window.blit(score_text, (win_width // 2 - score_text.get_width() // 2, 20))

        obstacle.reset()
        bet1.reset()
        bet2.reset()
        ball.reset()

    display.update()
    clock.tick(FPS)
