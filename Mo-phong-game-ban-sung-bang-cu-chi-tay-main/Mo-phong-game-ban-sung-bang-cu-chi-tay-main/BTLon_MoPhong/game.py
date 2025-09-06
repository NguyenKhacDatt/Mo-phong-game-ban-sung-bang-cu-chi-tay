import pygame
import random

class Game:
    def __init__(self, screen, assets):
        self.screen = screen
        self.screen_width, self.screen_height = screen.get_size()
        self.forest_bg = assets['forest_bg']
        self.sky_bg = assets['sky_bg']
        self.clouds_bg = assets['clouds_bg']
        self.bird_img = assets['bird_img']
        self.hit_sound = assets['hit_sound']
        self.WHITE = (255, 255, 255)
        self.cloud_x = 0
        self.birds = []
        self.bird_speed = 3
        self.score = 0
        self.misses = 0
        self.max_misses = 5
        self.game_over = False
        self.last_shot = 0
        
    def update(self, crosshair_x, crosshair_y, is_shooting, current_time):
        """
        Cập nhật logic: Tạo chim, di chuyển chim, kiểm tra bắn, theo dõi misses.
        """
        if self.game_over:
            return

        # Tạo chim ngẫu nhiên
        if random.randint(1, 50) == 1:
            side = random.choice(['left', 'right', 'bottom'])
            if side == 'left':
                self.birds.append([0, random.randint(0, self.screen_height // 2), self.bird_speed, 0])
            elif side == 'right':
                self.birds.append([self.screen_width, random.randint(0, self.screen_height // 2), -self.bird_speed, 0])
            else:
                self.birds.append([random.randint(0, self.screen_width), self.screen_height, 0, -self.bird_speed])

        # Cập nhật vị trí chim và kiểm tra hụt
        for bird in self.birds[:]:
            bird[0] += bird[2]
            bird[1] += bird[3]
            if bird[0] < -50 or bird[0] > self.screen_width + 50 or bird[1] < -50:
                self.birds.remove(bird)
                self.misses += 1
                if self.misses >= self.max_misses:
                    self.game_over = True
                    print(f"Game Over! Điểm cuối: {self.score}")

        # Kiểm tra bắn
        if is_shooting and current_time - self.last_shot > 200:
            for bird in self.birds[:]:
                if abs(crosshair_x - bird[0]) < 20 and abs(crosshair_y - bird[1]) < 20:
                    pygame.draw.circle(self.screen, self.WHITE, (int(bird[0]), int(bird[1])), 20, 2)
                    if self.hit_sound:
                        self.hit_sound.play()
                    self.birds.remove(bird)
                    self.score += 1
                    self.last_shot = current_time
                    break

    def draw(self, crosshair_x, crosshair_y):
        """
        Vẽ màn hình: Nền, mây, chim, crosshair, score, game over.
        """
        self.screen.blit(self.sky_bg, (0, 0))
        self.cloud_x -= 1
        if self.cloud_x < -self.screen_width:
            self.cloud_x = 0
        self.screen.blit(self.clouds_bg, (self.cloud_x, 0))
        self.screen.blit(self.clouds_bg, (self.cloud_x + self.screen_width, 0))
        self.screen.blit(self.forest_bg, (0, self.screen_height - self.forest_bg.get_height()))

        for bird in self.birds:
            self.screen.blit(self.bird_img, (bird[0], bird[1]))
        
        pygame.draw.circle(self.screen, self.WHITE, (int(crosshair_x), int(crosshair_y)), 8, 2)

        font = pygame.font.SysFont(None, 36)
        score_text = font.render(f"Score: {self.score}", True, self.WHITE)
        self.screen.blit(score_text, (10, 10))
        
        if self.game_over:
            game_over_text = font.render(f"Game Over! Điểm: {self.score}", True, self.WHITE)
            self.screen.blit(game_over_text, (self.screen_width // 2 - 100, self.screen_height // 2))

        pygame.display.flip()
        
        return self.game_over