# C1111 이호정, C1110 오화승, C1117 이동욱, C11108 엄대연
# 바다에서 살아남기 게임

import pygame
import random
import os

pygame.init()
pygame.mixer.init()

SCREEN_WIDTH = 1400
SCREEN_HEIGHT = 800
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("바다에서 살아남기")
clock = pygame.time.Clock()

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
YELLOW = (255, 255, 0)

snd_bgm = pygame.mixer.Sound('sounds/배경음악.mp3')
snd_shoot = pygame.mixer.Sound('sounds/글자없앨때마다들리는소리.mp3')
snd_hit = pygame.mixer.Sound('sounds/몫숨깎이는소리.mp3')
snd_over = pygame.mixer.Sound('sounds/게임오버소리.mp3')

def load_image(name, size=None):
    path = os.path.join('images', name)
    img = pygame.image.load(path)
    if size:
        img = pygame.transform.scale(img, size)
    return img

img_start_bg = load_image('게임_메인화면.png', (SCREEN_WIDTH, SCREEN_HEIGHT))
img_game_bg = load_image('메인화면.png', (SCREEN_WIDTH, SCREEN_HEIGHT))
img_start_btn = load_image('시작 버튼.png', (1000, 400))
img_restart_btn = load_image('재시작.png', (800, 320))
img_heart = load_image('하트1.png', (60, 60))

font_path = "fonts/CookieRun_Bold.ttf" 
font_word = pygame.font.Font(font_path, 45)
font_title = pygame.font.Font(font_path, 120)
font_input = pygame.font.Font(font_path, 60)

def load_words():
    try:
        with open('word.txt', 'r', encoding='utf-8') as f:
            lines = f.readlines()
        final_words = []
        for line in lines:
            if '[' in line and ']' in line:
                line = line.split(']')[-1]
            parts = line.replace(',', ' ').split()
            for p in parts:
                word = p.strip()
                if len(word) > 1:
                    final_words.append(word)
        return final_words if final_words else ["바다", "물고기", "사람", "친구", "학교"]
    except:
        return ["바다", "물고기", "사람", "친구", "학교"]

ALL_WORDS = load_words()

class Word:
    def __init__(self, current_score):
        self.word = random.choice(ALL_WORDS)
        self.x = random.randint(150, SCREEN_WIDTH - 300)
        self.y = -100
        if current_score < 100:
            self.speed = random.uniform(0.6, 1.0)
        elif current_score < 300:
            self.speed = random.uniform(1.0, 1.5)
        elif current_score < 500:
            self.speed = random.uniform(1.5, 2.0)
        elif current_score < 1000:
            self.speed = random.uniform(2.0, 4.0)
        else:
            speed_bonus = (current_score - 1000) / 200
            self.speed = random.uniform(4.0 + speed_bonus, 6.0 + speed_bonus)

    def move(self):
        self.y += self.speed

    def draw(self):
        txt = font_word.render(self.word, True, WHITE)
        screen.blit(txt, (self.x, self.y))

def main():
    game_state = "START" 
    lives = 3
    score = 0
    falling_words = []
    user_input = ""
    spawn_timer = 0
    bgm_playing = False

    running = True
    while running:
        if game_state == "START":
            screen.blit(img_start_bg, (0, 0))
        else:
            screen.blit(img_game_bg, (0, 0))
        
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                running = False
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                mx, my = pygame.mouse.get_pos()
                if game_state == "START":
                    if 200 < mx < 1200 and 300 < my < 700:
                        game_state = "PLAYING"
                        lives = 3
                        score = 0
                        falling_words = []
                        user_input = ""
                        pygame.key.start_text_input()
                        if not bgm_playing:
                            snd_bgm.play(-1)
                            bgm_playing = True
                elif game_state == "GAMEOVER":
                    if 300 < mx < 1100 and 400 < my < 720:
                        game_state = "PLAYING"
                        lives = 3
                        score = 0
                        falling_words = []
                        user_input = ""
                        pygame.key.start_text_input()
                        snd_over.stop()
                        snd_bgm.play(-1)

            if game_state == "PLAYING":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        for w in falling_words:
                            if w.word == user_input:
                                falling_words.remove(w)
                                score += 10
                                snd_shoot.play()
                                break
                        user_input = ""
                    elif event.key == pygame.K_BACKSPACE:
                        user_input = user_input[:-1]
                elif event.type == pygame.TEXTINPUT:
                    user_input += event.text

        if game_state == "START":
            title_txt = font_title.render("바다에서 살아남기", True, YELLOW)
            title_rect = title_txt.get_rect(center=(SCREEN_WIDTH//2, 150))
            screen.blit(title_txt, title_rect)
            screen.blit(img_start_btn, (200, 300))

        elif game_state == "PLAYING":
            if score < 100: spawn_delay = 100
            elif score < 300: spawn_delay = 80
            elif score < 500: spawn_delay = 60
            else: spawn_delay = max(25, 50 - (score // 100))

            spawn_timer += 1
            if spawn_timer > spawn_delay: 
                falling_words.append(Word(score))
                spawn_timer = 0

            for w in falling_words[:]:
                w.move()
                w.draw()
                if w.y > SCREEN_HEIGHT - 120: 
                    falling_words.remove(w)
                    lives -= 1
                    snd_hit.play()
                    if lives <= 0:
                        game_state = "GAMEOVER"
                        pygame.key.stop_text_input()
                        snd_bgm.stop()
                        snd_over.play()

            for i in range(lives):
                screen.blit(img_heart, (10 + i*65, 10))
            
            score_txt = font_word.render(f"Score: {score}", True, WHITE)
            screen.blit(score_txt, (SCREEN_WIDTH - 250, 40))
            
            pygame.draw.rect(screen, BLACK, (SCREEN_WIDTH//2 - 175, SCREEN_HEIGHT - 80, 350, 60))
            pygame.draw.rect(screen, WHITE, (SCREEN_WIDTH//2 - 175, SCREEN_HEIGHT - 80, 350, 60), 3)
            input_txt = font_input.render(user_input, True, YELLOW)
            input_rect = input_txt.get_rect(center=(SCREEN_WIDTH//2, SCREEN_HEIGHT - 50))
            screen.blit(input_txt, input_rect)

        elif game_state == "GAMEOVER":
            over_txt = font_title.render("GAME OVER", True, (255, 50, 50))
            over_rect = over_txt.get_rect(center=(SCREEN_WIDTH//2, 200))
            screen.blit(over_txt, over_rect)
            final_score = font_word.render(f"최종 점수: {score}", True, WHITE)
            score_rect = final_score.get_rect(center=(SCREEN_WIDTH//2, 330))
            screen.blit(final_score, score_rect)
            screen.blit(img_restart_btn, (300, 400))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()

if __name__ == "__main__":
    main()