import pygame
import random
import os
import json
import sys
import math

# Initialize pygame
pygame.init()
pygame.mixer.init()

# Constants
SAVE_FILE = "saves.json"
WIDTH, HEIGHT = 800, 600
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
RED = (255, 0, 0)
BLACK = (0, 0, 0)
GRAY = (200, 200, 200)
DARK_GREEN = (0, 180, 0)
DARK_BLUE = (0, 0, 180)
DARK_RED = (180, 0, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
YELLOW = (255, 255, 0)

class GameState:
    def __init__(self):
        # Setup screen
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption("Pixel Adventure")

        # Load images
        self.logo_image = pygame.image.load("Gambar_WhatsApp_2025-04-29_pukul_07.09.05_d6930ab6-removebg-preview.png").convert_alpha()
        self.logo_image = pygame.transform.scale(self.logo_image, (200, 200)) 

        self.bg_image = pygame.image.load("cda51d2f-0b17-47fe-b6d4-4b16d020b494.png").convert()
        self.bg_image = pygame.transform.scale(self.bg_image, (WIDTH, HEIGHT))

        self.background_img = pygame.image.load("Pixelated Forest at Night.png").convert()
        self.bg_scroll_y = 0
        self.bg_scroll_speed = 30

        self.laser_sound = pygame.mixer.Sound("listrik audio (online-audio-converter.com).wav")

        self.untouched_sound = pygame.mixer.Sound("untouched (online-audio-converter.com).mp3")

        self.sword_image = pygame.image.load("pedang.png").convert_alpha()
        self.sword_image = pygame.transform.scale(self.sword_image, (60, 80))
        self.sword_origin = (10, 40)
        

        self.gun_image_right = pygame.image.load("busur.png").convert_alpha()
        self.gun_image_left = pygame.image.load("busur.png").convert_alpha()
        
        self.gun_image_right = pygame.transform.scale(self.gun_image_right, (60, 80))
        self.gun_image_left = pygame.transform.scale(self.gun_image_left, (60, 80))

        # Game states
        self.main_menu = True
        self.difficulty_menu = False
        self.playing = False
        self.exit_menu = False
        self.load_menu = False
        self.paused = False
        self.game_over = False
        self.victory = False
        self.ignore_mouse_click = False 
        self.name_error = False
        self.return_time = 0  
        self.score = 0
        self.clock = pygame.time.Clock()
        self.fps = 60
        self.stage_transition = False
        self.stage_text = ""
        self.stage_text_alpha = 255
        self.stage_text_timer = 0
        self.stage_text_duration = 2.0
        self.stage_transition_effect = False
        self.transition_timer = 0
        self.transition_duration = 1.5  # durasi efek transisi (detik)
        self.transition_particles = []
        self.transition_color = (255, 255, 255)  # warna default
        self.laser_active = False
        self.laser_cooldown = 0
        self.laser_max_cooldown = 20  # seconds
        self.laser_duration = 5.7  # seconds
        self.laser_timer = 0
        self.laser_width = 20
        self.laser_damage = 7 
        self.show_end_message = False
        self.end_message_timer = 0
        self.music_paused = False
        self.music_position = 0
        self.player_size = 60
        self.enemy_size = 30
        self.gun_attack = False
        self.gun_timer = 0

        # Dash system
        self.dash_cooldown = 0
        self.dash_duration = 0
        self.dash_speed = 800  # Kecepatan dash
        self.dash_direction = None
        self.dash_trail = []  # Untuk menyimpan posisi trail
        self.max_dash_trail = 10  # Jumlah maksimum trail
        self.dash_trail = []  # Format: [ (x, y, size, alpha, lifetime), ... ]
        self.trail_duration = 0.5  # Durasi total trail (detik)
        self.trail_fade_speed = 2.0  # Kecepatan fade out
        self.dash_cooldown_indicator = False
        self.dash_cooldown_indicator_alpha = 255  # Mulai dari fully visible
        self.dash_cooldown_indicator_max = 1.5  # Sesuaikan dengan cooldown dash
        self.dash_invulnerable = False
        self.dash_invulnerability_timer = 0  # Tambahkan ini
        self.dash_invulnerability_duration = 0.5  # 0.5 detik invulnerability setelah dash
        
        # Player data
        self.player_name = ""
        self.player_size = 60
        self.player_x = WIDTH // 2
        self.player_y = HEIGHT - self.player_size
        self.player_speed = 200
        self.bullet_direction = "UP"
        self.stage = 1
        self.enemies_defeated = 0
        self.enemies_required = 5
        self.selected_weapon = None
        self.difficulty = "easy"
        self.player_image = pygame.image.load("player1-removebg-preview.png").convert_alpha()
        self.player_image = pygame.transform.scale(self.player_image, (self.player_size, self.player_size))
        self.player_facing_left = False
        self.player_shield = 0
        self.player_max_shield = 50 
        
        # Weapons
        self.bullets = []
        self.bullet_speed = 500
        self.bullet_size = (5, 10)
        self.melee_attack = False
        self.melee_timer = 0
        self.melee_range = 50
        self.melee_cooldown = 0
        
        # Special ability
        self.special_ability = False
        self.special_timer = 0
        self.special_cooldown = 0
        self.special_duration = 4
        self.special_cooldown_time = 30

        # Gun power-up
        self.gun_powerup_active = False
        self.gun_powerup_timer = 0
        self.gun_powerup_cooldown = 0
        self.gun_powerup_duration = 5
        self.gun_powerup_cooldown_time = 10
        self.gun_powerup_area_radius = 100  # radius lingkaran area damage
        self.gun_powerup_damage_timer = 0  # timer internal untuk damage terus-menerus

        # Melee ultimate slash
        self.melee_ultimate_ready = True
        self.melee_ultimate_cooldown = 0
        self.melee_ultimate_cooldown_time = 20
        self.slash_charging = False
        self.slash_charge_time = 0
        self.slash_max_charge = 20  # max 20 detik
        self.slash_charged = False
        self.slash_total_damage_taken = 0   # jumlah hit saat charging
        self.slash_damage_reduction = 0.1 + (self.stage * 5)  # hanya terima 10% damage saat charge
        
        # Enemies
        self.enemies = []
        self.boss = None
        self.enemy_spawn_timer = 0
        self.enemy_damage = 1

        # Boss laser 2 tahap
        # Boss attack system
        self.boss_laser_warning_timer = 0
        self.boss_laser_fire_timer = 0
        self.boss_laser_interval = 5  # attack every 5 seconds
        self.boss_laser_firing = False
        self.boss_laser_target = None
        self.enrage_activated = False
        self.enrage_timer = 0
        self.enrage_pulse = 0
        self.roar_sound = pygame.mixer.Sound("roar.wav") 
        self.enrage_particles = []
        self.screen_shake_intensity = 0
        self.screen_shake_timer = 0

        # New boss ball attack system
        self.boss_ball_charging = False
        self.boss_ball_timer = 0
        self.boss_ball_size = 0
        self.boss_ball_pos = (0, 0)
        self.boss_ball_target = (0, 0)
        self.boss_ball_flying = False
        self.boss_ball_speed = 1100
        self.boss_ball_speed_x = 0
        self.boss_ball_speed_y = 0
        self.boss_ball_pulse = 0
        self.boss_ball_max_size = 100
        self.boss_ball_shake_intensity = 0
        
        # Particles
        self.particles = []
        
        # UI
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        self.input_box = pygame.Rect(WIDTH//2 - 100, 200, 200, 40)
        self.active_input = False
        
        # Save system
        self.save_slots = [{"name": "", "score": 0, "weapon": None, "difficulty": "easy", "stage": 1} for _ in range(5)]
        self.load_save_data()

        # Cursor blinking untuk input box
        self.cursor_visible = True
        self.cursor_timer = 0
        self.cursor_blink_speed = 0.5  # dalam detik (0.5 detik sekali kedip)

        def create_attack_effect():
            surf = pygame.Surface((60, 60), pygame.SRCALPHA)
            pygame.draw.circle(surf, (255, 255, 0, 150), (30, 30), 30)
            pygame.draw.circle(surf, (255, 200, 0, 200), (30, 30), 20)
            return surf

        self.melee_attack_image = create_attack_effect()
        self.player_bullet_image = self.create_bullet_image(GREEN)
        self.enemy_bullet_image = self.create_bullet_image(RED)
        self.boss_bullet_image = self.create_bullet_image(PURPLE)
        
    def create_bullet_image(self, color):
        """Membuat bullet image dengan warna tertentu"""
        surf = pygame.Surface((10, 10), pygame.SRCALPHA)
        pygame.draw.circle(surf, color, (5, 5), 5)
        pygame.draw.circle(surf, WHITE, (5, 5), 2)
        return surf


    def reset_game():
        global stage, player, enemies, lasers, boss, score, player_lives, game_state
        stage = 1
        player.reset()  # asumsikan kamu punya fungsi reset() di Player
        enemies.clear()
        lasers.clear()
        boss = None  # atau buat ulang jika perlu
        score = 0
        player_lives = 3
        game_state = "main_menu"

    

    def reset_all_effects(self):
        self.laser_active = False
        self.laser_cooldown = 0
        self.laser_timer = 0

        self.special_ability = False
        self.special_timer = 0
        self.special_cooldown = 0

        self.gun_powerup_active = False
        self.gun_powerup_timer = 0
        self.gun_powerup_cooldown = 0
        self.gun_powerup_damage_timer = 0

        self.melee_attack = False
        self.melee_timer = 0
        self.slash_charging = False
        self.slash_charge_time = 0
        self.slash_hits_taken = 0
        self.melee_ultimate_ready = True
        self.melee_ultimate_cooldown = 0

        self.particles = []

        self.boss_laser_firing = False
        self.boss_laser_fire_timer = 0
        self.boss_laser_warning_timer = 0
        self.boss_laser_target = None

    def reset_boss_attack(self):
        self.boss_ball_charging = False
        self.boss_ball_timer = 0
        self.boss_ball_size = 0
        self.boss_ball_pos = (0, 0)
        self.boss_ball_target = (0, 0)
        self.boss_ball_flying = False
        self.boss_ball_speed_x = 0
        self.boss_ball_speed_y = 0
        self.boss_ball_pulse = 0
        self.boss_ball_shake_intensity = 0
        self.boss_laser_warning_timer = 0
        self.boss_laser_fire_timer = 0
        self.boss_laser_firing = False
        self.boss_laser_target = None

    def reset_to_home(self):
        # Reset semua efek dan cooldown
        self.reset_all_effects()

        # Reset status player
        self.player_x = WIDTH // 2
        self.player_y = HEIGHT - self.player_size
        self.player_health = self.player_max_health
        self.bullets = []
        self.enemies = []
        self.boss = None

        # Reset semua status permainan
        self.victory = False
        self.game_over = False
        self.paused = False
        self.exit_menu = False
        self.playing = False
        self.difficulty_menu = False
        self.load_menu = False
        self.score = 0
        self.stage = 1
        self.enemies_defeated = 0
        self.enemies_required = 5
        self.selected_weapon = None

        # Bersihkan partikel
        self.particles = []

        # Stop semua suara efek (bukan musik latar)
        pygame.mixer.stop()



    def activate_laser(self):
        if self.laser_cooldown <= 0 and not self.dash_direction:  # Tidak bisa laser saat dash
            self.laser_active = True
            self.laser_timer = self.laser_duration
            self.laser_cooldown = self.laser_max_cooldown
            self.laser_sound.play()
            self.add_particles(self.player_x + self.player_size//2, 
                            self.player_y + self.player_size//2, 
                            30)

    def spawn_enemy(self):
        size = self.enemy_size
        if self.stage % 5 == 0:  # Boss stage
            return {
                'x': WIDTH//2 - size*1.5,
                'y': 50,
                'size': size * 3,
                'health': 1500 + (self.stage * 5),
                'max_health': 1500 + (self.stage * 5),
                'bullets': [],
                'shoot_timer': 0,
                'speed_x': 100,
                'speed_y': 0,
                'is_boss': True,
                'damage': self.enemy_damage * 2,
                'enraged': False,  # Tambahkan status enraged
                'original_speed': 100  # Simpan speed normal
            }
        else:
            return {
                'x': random.randint(50, WIDTH - 50),
                'y': random.randint(50, HEIGHT//2),
                'size': size,
                'health': 3 + (self.stage // 2),
                'max_health': 3 + (self.stage // 2),
                'bullets': [],
                'shoot_timer': 0,
                'speed_x': random.choice([-1, 1]) * (1 + self.stage//10),
                'speed_y': random.choice([-1, 1]) * (1 + self.stage//10),
                'is_boss': False,
                'damage': self.enemy_damage 
            }

    def enemy_shoot(self, enemy, dt):
        if enemy['shoot_timer'] <= 0:
            if enemy.get('is_boss', False):
                boss_center_x = enemy['x'] + enemy['size'] // 2
                boss_center_y = enemy['y'] + enemy['size'] // 2

                # Posisi keluarnya peluru (kanan, kiri, bawah)
                spawn_positions = [
                    (enemy['x'] + enemy['size'], boss_center_y),         # kanan
                    (enemy['x'], boss_center_y),                         # kiri
                    (boss_center_x, enemy['y'] + enemy['size']),         # bawah
                ]

                for spawn_x, spawn_y in spawn_positions:
                    dx = (self.player_x + self.player_size//2) - spawn_x
                    dy = (self.player_y + self.player_size//2) - spawn_y
                    length = max((dx**2 + dy**2)**0.5, 0.1)
                    dx /= length
                    dy /= length

                    enemy['bullets'].append([
                        spawn_x, spawn_y, dx, dy  # tracking peluru dari posisi berbeda
                    ])
                
                # Enraged attack
                if enemy['enraged']:
                # Hitung vektor ke player
                    dx = self.player_x + self.player_size//2 - boss_center_x
                    dy = self.player_y + self.player_size//2 - boss_center_y
                    distance = max((dx**2 + dy**2)**0.5, 0.1)
                    
                    # Normalisasi vektor
                    dx /= distance
                    dy /= distance
                    
                    # Tembak 5 bullet dengan spread kecil
                    for angle_offset in [-15, -7.5, 0, 7.5, 15]:  # Spread lebih kecil
                        # Rotasi vektor sesuai angle_offset
                        rad_angle = math.radians(angle_offset)
                        new_dx = dx * math.cos(rad_angle) - dy * math.sin(rad_angle)
                        new_dy = dx * math.sin(rad_angle) + dy * math.cos(rad_angle)
                        
                        enemy['bullets'].append([
                            boss_center_x,
                            boss_center_y,
                            new_dx * 2.5,  # Lebih cepat
                            new_dy * 2.5,
                            "enraged"
                        ])
                    self.add_particles(boss_center_x, boss_center_y, 10, color=(255,50,50))
                    # Efek visual
                    self.screen_shake_intensity = 10
                    self.screen_shake_timer = 0.3
                    
                    # Add enrage particles
                    for _ in range(20):
                        self.enrage_particles.append({  # Changed from game_state to self
                            'x': boss_center_x,
                            'y': boss_center_y,
                            'color': (random.randint(200,255), random.randint(0,50), random.randint(0,50)),
                            'size': random.randint(5,15),
                            'speed_x': random.uniform(-200,200),
                            'speed_y': random.uniform(-200,200),
                            'life': random.uniform(0.5,1.0),
                            'max_life': random.uniform(0.5,1.0)
                        })
                
                enemy['shoot_timer'] = 1.6  # bisa kamu ubah kalau mau lebih cepat/lambat
            else:
                # Difficulty-based shooting behavior
                if self.difficulty in ["hard", "insane"]:  # Changed from game_state to self
                    # Shoot directly at player
                    ex = enemy['x'] + enemy['size'] // 2
                    ey = enemy['y'] + enemy['size'] // 2
                    px = self.player_x + self.player_size // 2  # Changed from game_state to self
                    py = self.player_y + self.player_size // 2   # Changed from game_state to self

                    dx = px - ex
                    dy = py - ey
                    length = max((dx ** 2 + dy ** 2) ** 0.5, 0.1)
                    dx /= length
                    dy /= length

                    enemy['bullets'].append([
                        ex, ey, dx, dy  # bentuk: [x, y, dx, dy]
                    ])
                else:
                    # Normal difficulty - random direction
                    ex = enemy['x'] + enemy['size'] // 2
                    ey = enemy['y'] + enemy['size'] // 2
                    px = self.player_x + self.player_size // 2  # Changed from game_state to self
                    py = self.player_y + self.player_size // 2   # Changed from game_state to self

                    dx = px - ex
                    dy = py - ey
                    length = max((dx ** 2 + dy ** 2) ** 0.5, 0.1)
                    dx /= length
                    dy /= length

                    enemy['bullets'].append([
                        ex, ey, dx, dy  # bentuk: [x, y, dx, dy]
                    ])
                
                enemy['shoot_timer'] = 2.0 - (self.stage * 0.01)  # Changed from game_state to self
        else:
            enemy['shoot_timer'] -= dt

    def load_save_data(self):
        try:
            if os.path.exists(SAVE_FILE):
                with open(SAVE_FILE, 'r') as f:
                    data = json.load(f)
                    for i in range(min(5, len(data))):
                        # Ensure all required fields exist
                        default_save = {"name": "", "score": 0, "weapon": None, "difficulty": "easy", "stage": 1}
                        self.save_slots[i] = {**default_save, **data[i]}
        except Exception as e:
            print(f"Error loading save file: {e}")
            self.save_slots = [{"name": "", "score": 0, "weapon": None, "difficulty": "easy", "stage": 1} for _ in range(5)]

    def save_data(self):
        try:
            with open(SAVE_FILE, 'w') as f:
                json.dump(self.save_slots, f)
        except Exception as e:
            print(f"Error saving game: {e}")

    def reset_game(self):
        self.player_health = self.player_max_health
        self.player_x = WIDTH // 2
        self.player_y = HEIGHT - self.player_size
        self.bullets = []
        self.enemies = []
        self.boss = None
        
        # Reset semua efek skill & visual, tapi hanya jika game_over
        if self.game_over:
            self.reset_all_effects()
        
        self.spawn_enemies_for_stage()
        self.game_over = False
        self.victory = False
        self.score = 0

    def spawn_enemies_for_stage(self):
        # Hanya reset enemies dan enemies_defeated
        self.enemies = []
        self.enemies_defeated = 0
        
        if self.stage % 5 == 0:  # Boss stage
            self.enemies_required = 1
            self.boss = self.spawn_enemy()
            self.enemies.append(self.boss)
            # Inisialisasi timer attack untuk boss stage baru
            self.boss_laser_warning_timer = 0
            self.start_stage_transition(self.stage)
            self.show_stage_text(f"BOSS STAGE {self.stage}!")
        else:
            self.enemies_required = 5 + (self.stage // 2)
            for _ in range(min(3 + self.stage, 10)):
                self.enemies.append(self.spawn_enemy())
            self.start_stage_transition(self.stage)

    def set_difficulty(self, difficulty):
        self.difficulty = difficulty
        if difficulty == "easy":
            self.enemy_size = 30
            self.enemy_damage = 1
            self.player_max_health = 150 + (self.stage * 2)
        elif difficulty == "normal":
            self.enemy_size = 25
            self.enemy_damage = 5
            self.player_max_health = 200 + (self.stage * 3)
        elif difficulty == "hard":
            self.enemy_size = 20
            self.enemy_damage = 10
            self.player_max_health = 250 + (self.stage * 4)
        elif difficulty == "insane":
            self.enemy_size = 15
            self.enemy_damage = 20
            self.player_max_health = 300  + (self.stage * 5)
        self.player_health = self.player_max_health

    def activate_special(self):
        if self.special_cooldown <= 0:
            self.special_ability = True
            self.special_timer = self.special_duration
            self.special_cooldown = self.special_cooldown_time
            
            heal_amount = 50
            # Healing prioritas ke health dulu, kelebihan ke shield
            if self.player_health < self.player_max_health:
                heal_to_health = min(heal_amount, self.player_max_health - self.player_health)
                self.player_health += heal_to_health
                heal_amount -= heal_to_health
            
            if heal_amount > 0:
                self.player_shield = min(self.player_max_shield, self.player_shield + heal_amount)
            
            self.untouched_sound.play()

    def add_particles(self, x, y, count=10, color=None, size_range=(2,5)):
        for _ in range(count):
            self.particles.append({
                'x': x,
                'y': y,
                'color': color if color else (random.randint(200,255), random.randint(100,200), 0),
                'size': random.randint(*size_range),
                'speed_x': random.uniform(-100,100),
                'speed_y': random.uniform(-100,100),
                'life': random.uniform(0.5, 1.0),
                'max_life': random.uniform(0.5, 1.0)
            })

    def show_stage_text(self, text):
        self.stage_transition = True
        self.stage_text = text
        self.stage_text_alpha = 255
        self.stage_text_timer = self.stage_text_duration

    def start_stage_transition(self, stage):
        self.stage_transition_effect = True
        self.transition_timer = self.transition_duration
        self.transition_particles = []
        
        # Tentukan warna berdasarkan jenis stage
        if stage % 5 == 0:  # Boss stage
            self.transition_color = (255, 50, 50)  # merah
            # Efek khusus boss stage
            for _ in range(100):
                self.transition_particles.append({
                    'x': random.randint(0, WIDTH),
                    'y': random.randint(0, HEIGHT),
                    'size': random.randint(10, 30),
                    'alpha': 255,
                    'speed': random.uniform(50, 200)
                })
        else:
            self.transition_color = (random.randint(100, 255), 
                                random.randint(100, 255), 
                                random.randint(100, 255))  # warna random cerah
            # Efek partikel biasa
            for _ in range(50):
                self.transition_particles.append({
                    'x': random.randint(0, WIDTH),
                    'y': random.randint(0, HEIGHT),
                    'size': random.randint(5, 15),
                    'alpha': 255,
                    'speed': random.uniform(20, 100)
                })
        
        self.show_stage_text(f"STAGE {stage}" if stage % 5 != 0 else f"BOSS STAGE {stage}!")

def draw_main_menu(game_state):

    game_state.screen.blit(game_state.bg_image, (0,0))
    logo_rect = game_state.logo_image.get_rect(center=(WIDTH//6, 100))
    game_state.screen.blit(game_state.logo_image, logo_rect)
    title = game_state.font.render("PIXEL GUN AND SLAYER", True, WHITE)
    game_state.screen.blit(title, (WIDTH//2 - title.get_width()//2, 100))

    # Input box
    box_color = RED if game_state.name_error else (WHITE if game_state.active_input else GRAY)
    pygame.draw.rect(game_state.screen, box_color, game_state.input_box, 2)
    name_text = game_state.font.render(game_state.player_name, True, WHITE)
    game_state.screen.blit(name_text, (game_state.input_box.x + 10, game_state.input_box.y + 5))

    if game_state.name_error:
        error_text = game_state.small_font.render("harap isi nama", True, RED)
        game_state.screen.blit(error_text, (game_state.input_box.x, game_state.input_box.y + 45))

    # Cursor kecil
    if game_state.active_input and game_state.cursor_visible:
        cursor_x = game_state.input_box.x + 10 + name_text.get_width() + 2
        cursor_y = game_state.input_box.y + 7
        cursor_height = name_text.get_height()
        pygame.draw.line(game_state.screen, WHITE, (cursor_x, cursor_y), (cursor_x, cursor_y + cursor_height), 2)

    
    prompt_text = game_state.small_font.render("Enter your name:", True, WHITE)
    game_state.screen.blit(prompt_text, (game_state.input_box.x, game_state.input_box.y - 30))
    
    enter_btn = pygame.Rect(game_state.input_box.right + 10, game_state.input_box.y, 100, 40)
    enter_color = GREEN if game_state.player_name else DARK_GREEN
    
    # Buttons
    melee_btn = pygame.Rect(WIDTH//2 - 100, 300, 200, 50)
    gun_btn = pygame.Rect(WIDTH//2 - 100, 370, 200, 50)
    load_btn = pygame.Rect(WIDTH//2 - 100, 440, 200, 50)
    exit_btn = pygame.Rect(WIDTH//2 - 100, 510, 200, 50)
    
    mouse_pos = pygame.mouse.get_pos()
    melee_color = GREEN if melee_btn.collidepoint(mouse_pos) else DARK_GREEN
    gun_color = BLUE if gun_btn.collidepoint(mouse_pos) else DARK_BLUE
    load_color = (100, 100, 255) if load_btn.collidepoint(mouse_pos) else DARK_BLUE
    exit_color = RED if exit_btn.collidepoint(mouse_pos) else DARK_RED
    
    pygame.draw.rect(game_state.screen, melee_color, melee_btn)
    pygame.draw.rect(game_state.screen, gun_color, gun_btn)
    pygame.draw.rect(game_state.screen, load_color, load_btn)
    pygame.draw.rect(game_state.screen, exit_color, exit_btn)
    
    game_state.screen.blit(game_state.font.render("Melee", True, WHITE), (melee_btn.x + 70, melee_btn.y + 10))
    game_state.screen.blit(game_state.font.render("Gun", True, WHITE), (gun_btn.x + 80, gun_btn.y + 10))
    game_state.screen.blit(game_state.font.render("Load", True, WHITE), (load_btn.x + 75, load_btn.y + 10))
    game_state.screen.blit(game_state.font.render("Exit", True, WHITE), (exit_btn.x + 80, exit_btn.y + 10))
    
    return melee_btn, gun_btn, load_btn, exit_btn, enter_btn

def draw_difficulty_menu(game_state):
    game_state.screen.fill(BLACK)
    game_state.screen.blit(game_state.bg_image, (0,0))
    title = game_state.font.render("Select Difficulty", True, WHITE)
    game_state.screen.blit(title, (WIDTH//2 - title.get_width()//2, 50))
    
    back_btn = pygame.Rect(20, 20, 100, 40)
    pygame.draw.rect(game_state.screen, DARK_RED, back_btn)
    game_state.screen.blit(game_state.font.render("Back", True, WHITE), (back_btn.x + 20, back_btn.y + 5))
    
    easy_btn = pygame.Rect(WIDTH//2 - 100, 150, 200, 50)
    normal_btn = pygame.Rect(WIDTH//2 - 100, 220, 200, 50)
    hard_btn = pygame.Rect(WIDTH//2 - 100, 290, 200, 50)
    insane_btn = pygame.Rect(WIDTH//2 - 100, 360, 200, 50)
    
    mouse_pos = pygame.mouse.get_pos()
    easy_color = GREEN if easy_btn.collidepoint(mouse_pos) else DARK_GREEN
    normal_color = BLUE if normal_btn.collidepoint(mouse_pos) else DARK_BLUE
    hard_color = ORANGE if hard_btn.collidepoint(mouse_pos) else (200, 100, 0)
    insane_color = RED if insane_btn.collidepoint(mouse_pos) else DARK_RED
    
    pygame.draw.rect(game_state.screen, easy_color, easy_btn)
    pygame.draw.rect(game_state.screen, normal_color, normal_btn)
    pygame.draw.rect(game_state.screen, hard_color, hard_btn)
    pygame.draw.rect(game_state.screen, insane_color, insane_btn)
    
    game_state.screen.blit(game_state.font.render("Easy", True, WHITE), (easy_btn.x + 80, easy_btn.y + 10))
    game_state.screen.blit(game_state.font.render("Normal", True, WHITE), (normal_btn.x + 70, normal_btn.y + 10))
    game_state.screen.blit(game_state.font.render("Hard", True, WHITE), (hard_btn.x + 80, hard_btn.y + 10))
    game_state.screen.blit(game_state.font.render("Insane", True, WHITE), (insane_btn.x + 70, insane_btn.y + 10))
    
    return back_btn, easy_btn, normal_btn, hard_btn, insane_btn

def draw_load_menu(game_state):
    game_state.screen.fill(BLACK)
    game_state.screen.blit(game_state.bg_image, (0, 0))
    title = game_state.font.render("Load Game", True, WHITE)
    game_state.screen.blit(title, (WIDTH//2 - title.get_width()//2, 50))
    
    back_btn = pygame.Rect(20, 20, 100, 40)
    pygame.draw.rect(game_state.screen, DARK_RED, back_btn)
    game_state.screen.blit(game_state.font.render("Back", True, WHITE), (back_btn.x + 20, back_btn.y + 5))
    
    
    slots = []
    delete_btns = []
    for i in range(5):
        y_pos = 120 + i * 90
        slot_rect = pygame.Rect(WIDTH//2 - 150, y_pos, 300, 80)
        
        mouse_pos = pygame.mouse.get_pos()
        slot_color = (50, 50, 50) if slot_rect.collidepoint(mouse_pos) else (40, 40, 40)
        pygame.draw.rect(game_state.screen, slot_color, slot_rect)
        pygame.draw.rect(game_state.screen, WHITE, slot_rect, 2)
        
        slot_data = game_state.save_slots[i]
        if slot_data["name"]:
            name_text = game_state.font.render(slot_data["name"], True, WHITE)
            stage_text = game_state.small_font.render(f"Stage: {slot_data['stage']}", True, WHITE)
            diff_text = game_state.small_font.render(f"Diff: {slot_data['difficulty']}", True, WHITE)
            weapon_text = game_state.small_font.render(f"Weapon: {slot_data['weapon']}", True, WHITE)

            
            game_state.screen.blit(name_text, (slot_rect.x + 10, slot_rect.y + 10))
            game_state.screen.blit(stage_text, (slot_rect.x + 10, slot_rect.y + 40))
            game_state.screen.blit(diff_text, (slot_rect.x + 150, slot_rect.y + 40))
            game_state.screen.blit(weapon_text, (slot_rect.x + 130, slot_rect.y + 10))
            
            del_rect = pygame.Rect(slot_rect.right - 40, slot_rect.y, 40, 40)
            del_color = RED if del_rect.collidepoint(mouse_pos) else DARK_RED
            pygame.draw.rect(game_state.screen, del_color, del_rect)
            game_state.screen.blit(game_state.font.render("X", True, WHITE), (del_rect.x + 15, del_rect.y + 10))
            delete_btns.append((del_rect, i))
            
        else:
            plus_rect = pygame.Rect(slot_rect.centerx - 20, slot_rect.centery - 20, 40, 40)
            plus_color = GREEN if plus_rect.collidepoint(mouse_pos) else DARK_GREEN
            pygame.draw.rect(game_state.screen, plus_color, plus_rect)
            game_state.screen.blit(game_state.font.render("+", True, WHITE), (plus_rect.x + 15, plus_rect.y + 5))
        
        slots.append(slot_rect)
    
    return back_btn, slots, delete_btns

def draw_game_screen(game_state, dt):
    game_state.screen.blit(game_state.background_img, (0,0))
    game_state.bg_scroll_y = (game_state.bg_scroll_y + game_state.bg_scroll_speed * 0.016) % HEIGHT
    game_state.screen.blit(game_state.background_img, (0, game_state.bg_scroll_y - HEIGHT))
    game_state.screen.blit(game_state.background_img, (0, game_state.bg_scroll_y))

    # Draw stage transition effect
    if game_state.stage_transition_effect:
        # Layer 1: Full screen flash
        flash_alpha = int(200 * (game_state.transition_timer / game_state.transition_duration))
        flash_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        flash_surf.fill((*game_state.transition_color, flash_alpha))
        game_state.screen.blit(flash_surf, (0, 0))
        
        # Layer 2: Particles
        for p in game_state.transition_particles:
            particle_surf = pygame.Surface((p['size'], p['size']), pygame.SRCALPHA)
            pygame.draw.circle(particle_surf, (*game_state.transition_color, p['alpha']), 
                            (p['size']//2, p['size']//2), p['size']//2)
            game_state.screen.blit(particle_surf, (p['x'], p['y']))
        
        # Layer 3: Zoom effect
        zoom_factor = 1 + (1 - game_state.transition_timer / game_state.transition_duration) * 0.5
        zoom_surf = pygame.transform.scale(game_state.screen.copy(), 
                                        (int(WIDTH * zoom_factor), int(HEIGHT * zoom_factor)))
        zoom_rect = zoom_surf.get_rect(center=(WIDTH//2, HEIGHT//2))
        game_state.screen.blit(zoom_surf, zoom_rect)

    # Draw stage transition text
    if game_state.stage_transition and game_state.stage_text_alpha > 0:
        # Create a big font for the stage text
        big_font = pygame.font.Font(None, 72)
        text_surface = big_font.render(game_state.stage_text, True, (255, 255, 255))
        text_surface.set_alpha(game_state.stage_text_alpha)
        
        # Add glow effect
        glow_surf = pygame.Surface((text_surface.get_width()+20, text_surface.get_height()+20), pygame.SRCALPHA)
        glow_surf.fill((0, 0, 0, 100))
        pygame.draw.rect(glow_surf, (255, 255, 255, game_state.stage_text_alpha//2), 
                        (0, 0, glow_surf.get_width(), glow_surf.get_height()), 3)
        
        # Center the text
        text_rect = text_surface.get_rect(center=(WIDTH//2, HEIGHT//3))
        glow_rect = glow_surf.get_rect(center=(WIDTH//2, HEIGHT//3))
        
        game_state.screen.blit(glow_surf, glow_rect)
        game_state.screen.blit(text_surface, text_rect)
    
    # Draw dash cooldown indicator
    if game_state.dash_cooldown_indicator:
        indicator_width = 40  # Lebar sedikit lebih besar
        indicator_height = 6  # Tinggi sedikit lebih besar
        indicator_x = game_state.player_x + (game_state.player_size - indicator_width) // 2
        indicator_y = game_state.player_y - 15  # Posisi lebih tinggi
        
        # Background (abu-abu gelap semi transparan)
        bg_surface = pygame.Surface((indicator_width, indicator_height), pygame.SRCALPHA)
        bg_surface.fill((100, 100, 100, 150))  # RGBA - abu-abu gelap dengan alpha 150
        game_state.screen.blit(bg_surface, (indicator_x, indicator_y))
        
        # Progress bar (putih super terang dengan efek glow)
        progress = 1 - (game_state.dash_cooldown / game_state.dash_cooldown_indicator_max)
        filled_width = int(indicator_width * progress)
        
        if filled_width > 0:
            # Buat surface utama progress bar
            progress_surface = pygame.Surface((filled_width, indicator_height), pygame.SRCALPHA)
            progress_surface.fill((255, 255, 255, 220))  # Putih hampir solid
            
            # Buat surface untuk efek glow
            glow_surface = pygame.Surface((filled_width + 6, indicator_height + 6), pygame.SRCALPHA)
            pygame.draw.rect(glow_surface, (255, 255, 255, 80), 
                            (0, 0, filled_width + 6, indicator_height + 6), 
                            border_radius=3)
            
            # Gambar glow di bawah progress bar
            game_state.screen.blit(glow_surface, (indicator_x - 3, indicator_y - 3))
            
            # Gambar progress bar utama
            game_state.screen.blit(progress_surface, (indicator_x, indicator_y))
            
            # Tambahkan highlight di bagian atas progress bar
            highlight_surface = pygame.Surface((filled_width, 2), pygame.SRCALPHA)
            highlight_surface.fill((255, 255, 255, 180))
            game_state.screen.blit(highlight_surface, (indicator_x, indicator_y))

    # Gambar efek khusus jika ada
    if game_state.special_ability:
        pygame.draw.rect(game_state.screen, YELLOW, 
                         (game_state.player_x - 5, game_state.player_y - 5, 
                          game_state.player_size + 10, game_state.player_size + 10), 2)
            

    # Efek visual saat dash/invulnerable
    if game_state.dash_invulnerable:
        # Buat surface untuk efek invulnerable
        invul_surface = pygame.Surface((game_state.player_size, game_state.player_size), pygame.SRCALPHA)
        pygame.draw.rect(invul_surface, (255, 255, 255, 80), 
                        (0, 0, game_state.player_size, game_state.player_size), 2)
        game_state.screen.blit(invul_surface, (game_state.player_x, game_state.player_y))

                # Gambar trail dash terlebih dahulu (di belakang player)
        for trail in game_state.dash_trail:
            x, y, size, alpha, lifetime = trail
            
            # Convert all values to integers
            x_int = int(x)
            y_int = int(y)
            size_int = int(size)
            
            # Buat surface dengan alpha
            trail_surf = pygame.Surface((size_int, size_int), pygame.SRCALPHA)
            
            # Warna trail (bisa disesuaikan)
            if game_state.laser_active:
                trail_color = (255, 0, 0, alpha)  # merah
            elif game_state.special_ability:
                trail_color = (255, 255, 0, alpha)  # kuning
            elif game_state.gun_powerup_active:
                trail_color = (0, 255, 0, alpha) 
            else:
                trail_color = (200, 200, 255, alpha)  # biru muda default  # Biru muda dengan transparansi
            
            # Gambar trail (bisa bentuk lingkaran atau kotak)
            pygame.draw.rect(trail_surf, trail_color, (0, 0, size_int, size_int), border_radius=size_int//4)
            
            # Posisi tengah
            draw_x = x_int + (game_state.player_size - size_int) // 2
            draw_y = y_int + (game_state.player_size - size_int) // 2
            
            game_state.screen.blit(trail_surf, (draw_x, draw_y))

    

        # Skill E status display
    if game_state.selected_weapon == "gun":
        if game_state.gun_powerup_cooldown > 0:
            text = game_state.small_font.render(f"Power-Up: {int(game_state.gun_powerup_cooldown)}s", True, WHITE)
        else:
            text = game_state.small_font.render("Power-Up: READY (E)", True, GREEN)
    elif game_state.selected_weapon == "melee":
        if game_state.melee_ultimate_ready:
            text = game_state.small_font.render("ULT Slash: READY (E)", True, GREEN)
        else:
            text = game_state.small_font.render(f"ULT Slash: {int(game_state.melee_ultimate_cooldown)}s", True, WHITE)

    game_state.screen.blit(text, (20, 140))  # Posisi bisa kamu geser sesuai UI-mu

    # Draw boss ball attack
    if game_state.boss_ball_charging and any(e.get('is_boss', False) for e in game_state.enemies):
        # Draw the ball
        pygame.draw.circle(game_state.screen, PURPLE, 
                        (int(game_state.boss_ball_pos[0]), int(game_state.boss_ball_pos[1])), 
                        int(game_state.boss_ball_size/2))
        
        # Add glow effect
        surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        pygame.draw.circle(surf, (128, 0, 128, 100), 
                        (int(game_state.boss_ball_pos[0]), int(game_state.boss_ball_pos[1])), 
                        int(game_state.boss_ball_size/2) + 10)
        game_state.screen.blit(surf, (0, 0))
            
        # Efek getaran layar
        if game_state.boss_ball_shake_intensity > 0:
            shake_offset = (
                random.uniform(-game_state.boss_ball_shake_intensity, game_state.boss_ball_shake_intensity),
                random.uniform(-game_state.boss_ball_shake_intensity, game_state.boss_ball_shake_intensity)
            )
        else:
            shake_offset = (0, 0)

        # Gambar bola dengan efek berdenyut
        current_size = int(game_state.boss_ball_size + game_state.boss_ball_pulse)
        pygame.draw.circle(game_state.screen, PURPLE, 
                        (int(game_state.boss_ball_pos[0] + shake_offset[0]), 
                        int(game_state.boss_ball_pos[1] + shake_offset[1])), 
                        int(current_size/2))

        # Glow effect lebih intens
        for i in range(3, 0, -1):
            surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            glow_size = current_size + i * 15
            alpha = 100 - i * 30
            pygame.draw.circle(surf, (128, 0, 128, alpha), 
                            (int(game_state.boss_ball_pos[0]), int(game_state.boss_ball_pos[1])), 
                            int(glow_size/2))
            game_state.screen.blit(surf, (0, 0))

        # Efek petir/energi di sekitar bola
        if game_state.boss_ball_charging and game_state.boss_ball_timer > 1.0:
            for _ in range(3):
                angle = random.uniform(0, 2*math.pi)
                length = current_size/2 + random.uniform(90, 100)
                end_x = game_state.boss_ball_pos[0] + math.cos(angle) * length
                end_y = game_state.boss_ball_pos[1] + math.sin(angle) * length
                pygame.draw.line(game_state.screen, (200, 100, 255),
                                game_state.boss_ball_pos, (end_x, end_y), 2)



    # Draw laser if active
    # Draw laser if active
    if game_state.laser_active:
        # Calculate laser endpoints - from player to edge of screen in mouse direction
        # In the laser section of draw_game_screen, replace this:
        # Calculate laser endpoints - from player to edge of screen in mouse direction
        start_x = game_state.player_x + game_state.player_size//2
        start_y = game_state.player_y + game_state.player_size//2

        # Get mouse direction
        mouse_x, mouse_y = pygame.mouse.get_pos()
        dx = mouse_x - start_x
        dy = mouse_y - start_y
        dist = max((dx**2 + dy**2)**0.5, 0.1)  # Avoid division by zero
        dx /= dist
        dy /= dist

        # Find intersection with screen edge
        # Calculate how far we need to go in this direction to hit screen edge
        if dx > 0:
            t_x = (WIDTH - start_x) / dx
        elif dx < 0:
            t_x = -start_x / dx
        else:  # dx == 0 (vertical line)
            t_x = float('inf')
            
        if dy > 0:
            t_y = (HEIGHT - start_y) / dy
        elif dy < 0:
            t_y = -start_y / dy
        else:  # dy == 0 (horizontal line)
            t_y = float('inf')
            
        t = min(t_x, t_y)
        end_x = start_x + dx * t
        end_y = start_y + dy * t
        
        # Damage enemies along this line
        laser_vector = (end_x - start_x, end_y - start_y)
        laser_length = (laser_vector[0]**2 + laser_vector[1]**2)**0.5
        if laser_length > 0:
            laser_vector = (laser_vector[0]/laser_length, laser_vector[1]/laser_length)
            
            for enemy in game_state.enemies[:]:
                enemy_center = (enemy['x'] + enemy['size']//2, enemy['y'] + enemy['size']//2)
                
                # Vector from laser start to enemy
                to_enemy = (enemy_center[0] - start_x, enemy_center[1] - start_y)
                
                # Projection of to_enemy onto laser_vector
                projection = to_enemy[0]*laser_vector[0] + to_enemy[1]*laser_vector[1]
                
                # Closest point on laser to enemy
                if 0 <= projection <= laser_length:
                    closest_point = (
                        start_x + laser_vector[0] * projection,
                        start_y + laser_vector[1] * projection
                    )
                    
                    # Distance from enemy to closest point on laser
                    distance = ((enemy_center[0] - closest_point[0])**2 + 
                            (enemy_center[1] - closest_point[1])**2)**0.5
                    
                    if distance < game_state.laser_width/2 + enemy['size']/2:
                        enemy['health'] -= game_state.laser_damage * dt * 10
                        
                        if random.random() < 0.3:
                            game_state.add_particles(enemy_center[0], enemy_center[1], 3, color=(255, 100, 100))
                        
                        if enemy['health'] <= 0:
                            game_state.add_particles(enemy_center[0], enemy_center[1], 15)
                            game_state.enemies.remove(enemy)
                            game_state.enemies_defeated += 1
                            
                            if game_state.enemies_defeated >= game_state.enemies_required:
                                game_state.stage += 1
                                game_state.reset_boss_attack() 
                                game_state.spawn_enemies_for_stage()

        # Sekarang aman dipakai:
        pygame.draw.line(game_state.screen, RED, (start_x, start_y), (end_x, end_y), game_state.laser_width)

        
        # Draw main laser beam
        pygame.draw.line(game_state.screen, RED, (start_x, start_y), (end_x, end_y), game_state.laser_width)
        
        # Add glow effect
        surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        pygame.draw.line(surf, (255, 100, 100, 100), (start_x, start_y), (end_x, end_y), game_state.laser_width + 10)
        game_state.screen.blit(surf, (0, 0))
    
    # Draw laser cooldown status
    if game_state.laser_cooldown > 0:
        cooldown_text = game_state.small_font.render(f"Laser: {int(game_state.laser_cooldown)}s", True, WHITE)
    else:
        cooldown_text = game_state.small_font.render("Laser: READY (Q)", True, GREEN)
    game_state.screen.blit(cooldown_text, (20, 110))  # Below special ability text
    
    # Draw particles
    for particle in game_state.particles:
        surf = pygame.Surface((particle['size'], particle['size']), pygame.SRCALPHA)
        alpha = int(255 * (particle['life'] / particle['max_life']))
        
        # Extract just the RGB components if color has alpha
        if len(particle['color']) == 4:
            color = particle['color'][:3]  # Take first 3 values (RGB)
        else:
            color = particle['color']  # Already RGB
        
        pygame.draw.circle(surf, color, (particle['size']//2, particle['size']//2), particle['size']//2)
        surf.set_alpha(alpha)
        game_state.screen.blit(surf, (particle['x'], particle['y']))
        
    for particle in game_state.enrage_particles[:]:
        alpha = int(255 * (particle['life'] / particle['max_life']))
        # Ensure color is RGB (not RGBA)
        if len(particle['color']) == 4:
            color = particle['color'][:3]
        else:
            color = particle['color']
        
        surf = pygame.Surface((particle['size'], particle['size']), pygame.SRCALPHA)
        pygame.draw.circle(surf, color, (particle['size']//2, particle['size']//2), particle['size']//2)
        
        # Apply screen shake offset
        shake_offset = (
            random.uniform(-game_state.screen_shake_intensity, game_state.screen_shake_intensity),
            random.uniform(-game_state.screen_shake_intensity, game_state.screen_shake_intensity)
        )
        
        game_state.screen.blit(surf, (particle['x'] + shake_offset[0], particle['y'] + shake_offset[1]))
        particle['life'] -= dt
        if particle['life'] <= 0:
            game_state.enrage_particles.remove(particle)


        # Draw player with special ability effect
    # Lingkaran area damage saat gun power-up
    if game_state.selected_weapon == "gun" and game_state.gun_powerup_active:
        area_center = (game_state.player_x + game_state.player_size // 2,
                    game_state.player_y + game_state.player_size // 2)
        radius = game_state.gun_powerup_area_radius

        # Glow area transparan
        surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        pygame.draw.circle(surf, (0, 255, 0, 60), area_center, radius)
        pygame.draw.circle(surf, (0, 255, 0, 120), area_center, radius, 2)
        game_state.screen.blit(surf, (0, 0))

    if game_state.special_ability:
        pygame.draw.rect(game_state.screen, YELLOW, 
                         (game_state.player_x - 5, game_state.player_y - 5, 
                          game_state.player_size + 10, game_state.player_size + 10))
        
            # Selalu gambar player (kotak biru) jika tidak sedang special ability
    player_img = pygame.transform.flip(game_state.player_image, 
                                    game_state.player_facing_left, 
                                    False)
    game_state.screen.blit(player_img, (game_state.player_x, game_state.player_y))

            
    # Efek charging slash (Super Saiyan)
    if game_state.slash_charging:
        if game_state.slash_charge_time >= 0:
            # Aura warna pelangi
            color = (
                random.randint(100, 255),
                random.randint(100, 255),
                random.randint(100, 255)
            )
            aura_surf = pygame.Surface((game_state.player_size + 20, game_state.player_size + 20), pygame.SRCALPHA)
            pygame.draw.ellipse(aura_surf, color + (100,), (0, 0, game_state.player_size + 20, game_state.player_size + 20))
            game_state.screen.blit(aura_surf, (game_state.player_x - 10, game_state.player_y - 10))

            # Glow aura
            glow = pygame.Surface((game_state.player_size*3, game_state.player_size*3), pygame.SRCALPHA)
            pygame.draw.circle(glow, color + (50,), (glow.get_width()//2, glow.get_height()//2), game_state.player_size)
            game_state.screen.blit(glow, (game_state.player_x - game_state.player_size, game_state.player_y - game_state.player_size))
                                                
    
    # Health bar
    health_ratio = game_state.player_health / game_state.player_max_health
    health_width = 200 * health_ratio
    health_color = GREEN if health_ratio > 0.5 else ORANGE if health_ratio > 0.2 else RED
    # Shield bar (kuning transparan di atas health bar)
    shield_ratio = game_state.player_shield / game_state.player_max_shield
    shield_width = 200 * shield_ratio
    # Gambar health bar background
    pygame.draw.rect(game_state.screen, DARK_RED, (20, 20, 200, 20))
    # Gambar health bar
    pygame.draw.rect(game_state.screen, health_color, (20, 20, health_width, 20))
    # Gambar shield bar (kuning transparan)
    if game_state.player_shield > 0:
        shield_surface = pygame.Surface((shield_width, 20), pygame.SRCALPHA)
        shield_surface.fill((255, 255, 0, 150))  # Kuning transparan
        game_state.screen.blit(shield_surface, (20, 20))
    # Teks health
    health_text = game_state.font.render(f"HP: {game_state.player_health}/{game_state.player_max_health}", True, WHITE)
    game_state.screen.blit(health_text, (20, 45))
    # Teks shield jika ada
    if game_state.player_shield > 0:
        shield_ratio = game_state.player_shield / game_state.player_max_shield
        shield_width = 200 * shield_ratio
        
        shield_surface = pygame.Surface((shield_width, 20), pygame.SRCALPHA)
        shield_surface.fill((255, 255, 0, 180))  # Kuning transparan
        game_state.screen.blit(shield_surface, (20, 20))
        
        shield_text = game_state.small_font.render(f"Shield: {int(game_state.player_shield)}", True, YELLOW)
        game_state.screen.blit(shield_text, (225, 23))
    
    # Stage info
    stage_text = game_state.font.render(f"Stage: {game_state.stage}", True, WHITE)
    game_state.screen.blit(stage_text, (WIDTH - 200, 20))
    diff_text = game_state.small_font.render(f"Diff: {game_state.difficulty.capitalize()}", True, WHITE)
    game_state.screen.blit(diff_text, (WIDTH - 200, 50))
    enemies_text = game_state.small_font.render(f"Enemies: {game_state.enemies_defeated}/{game_state.enemies_required}", True, WHITE)
    game_state.screen.blit(enemies_text, (WIDTH - 200, 80))
    
    # Special ability cooldown
    if game_state.special_cooldown > 0:
        cooldown_text = game_state.small_font.render(f"untouched: {int(game_state.special_cooldown)}s", True, WHITE)
    else:
        cooldown_text = game_state.small_font.render("untouched: READY (SPACE)", True, GREEN)
    game_state.screen.blit(cooldown_text, (20, 80))


            
    # Draw enemies
    for enemy in game_state.enemies:
        if enemy.get('is_boss', False):
        # Gambar boss dengan efek enrage jika aktif
                if enemy['enraged']:
                    # Efek glow merah
                    surf = pygame.Surface((enemy['size']+20, enemy['size']+20), pygame.SRCALPHA)
                    pygame.draw.rect(surf, (255, 50, 50, 100), 
                                (0, 0, enemy['size']+20, enemy['size']+20))
                    game_state.screen.blit(surf, (enemy['x']-10, enemy['y']-10))
                    
                    # Gambar boss lebih besar saat enrage
                    size_increase = game_state.enrage_pulse
                    pygame.draw.rect(game_state.screen, (200,0,0), 
                                (enemy['x']-size_increase/2, enemy['y']-size_increase/2,
                                    enemy['size']+size_increase, enemy['size']+size_increase))
                else:
                    pygame.draw.rect(game_state.screen, PURPLE, 
                                (enemy['x'], enemy['y'], enemy['size'], enemy['size']))
        else:
            pygame.draw.rect(game_state.screen, RED, 
                        (enemy['x'], enemy['y'], enemy['size'], enemy['size']))
        
        # Health bar
        enemy_health_ratio = enemy['health'] / enemy['max_health']
        pygame.draw.rect(game_state.screen, RED, (enemy['x'], enemy['y'] - 15, enemy['size'], 5))
        pygame.draw.rect(game_state.screen, GREEN, (enemy['x'], enemy['y'] - 15, enemy['size'] * enemy_health_ratio, 5))
        
        # Bullets
        for bullet in enemy['bullets']:
            if enemy.get('is_boss', False):
                # Boss bullet: bulat + glow
                bullet_radius = 6
                pygame.draw.circle(game_state.screen, PURPLE, (int(bullet[0]), int(bullet[1])), bullet_radius)

                # Glowa
                glow_surf = pygame.Surface((bullet_radius*4, bullet_radius*4), pygame.SRCALPHA)
                pygame.draw.circle(glow_surf, (128, 0, 128, 100), (bullet_radius*2, bullet_radius*2), bullet_radius*2)
                game_state.screen.blit(glow_surf, (bullet[0] - bullet_radius*2, bullet[1] - bullet_radius*2))
                
                if len(bullet) > 4 and bullet[4] == "enraged":  # Enraged bullet
                    # Draw with red glow effect
                    bullet_radius = 10
                    glow_size = bullet_radius * 3
                    
                    # Glow effect
                    glow_surf = pygame.Surface((glow_size*2, glow_size*2), pygame.SRCALPHA)
                    pygame.draw.circle(glow_surf, (255, 50, 50, 150), (glow_size, glow_size), glow_size)
                    game_state.screen.blit(glow_surf, (bullet[0]-glow_size, bullet[1]-glow_size))
                    
                    # Bullet core
                    pygame.draw.circle(game_state.screen, (255, 100, 100), (int(bullet[0]), int(bullet[1])), bullet_radius)
                    pygame.draw.circle(game_state.screen, (255, 200, 200), (int(bullet[0]), int(bullet[1])), bullet_radius//2)

            else:
                # Musuh biasa: peluru kotak merah
                pygame.draw.rect(game_state.screen, RED, (bullet[0], bullet[1], 5, 10))

    
    # Player bullets
    for bullet in game_state.bullets:
        size = game_state.bullet_size
        if game_state.gun_powerup_active:
            size = (size[0]*2, size[1]*2)
            # Tambahkan efek trail untuk power-up
            for i in range(3):
                game_state.particles.append({
                    'x': bullet[0] + random.randint(-5, 5),
                    'y': bullet[1] + random.randint(-5, 5),
                    'color': GREEN,
                    'size': random.randint(1, 3),
                    'speed_x': 0,
                    'speed_y': 0,
                    'life': 0.2,
                    'max_life': 0.2
                })
        
        pygame.draw.rect(game_state.screen, GREEN, (bullet[0], bullet[1], *size))
        
        # Tambahkan glow effect untuk peluru
        surf = pygame.Surface((size[0]+10, size[1]+10), pygame.SRCALPHA)
        pygame.draw.rect(surf, (0, 255, 0, 50), (0, 0, size[0]+10, size[1]+10))
        game_state.screen.blit(surf, (bullet[0]-5, bullet[1]-5))
    
    # Untuk melee attack
    # In the melee weapon section of draw_game_screen:
    if game_state.selected_weapon == "melee":
    # Hitung posisi mouse
        mouse_x, mouse_y = pygame.mouse.get_pos()
        player_center_x = game_state.player_x + game_state.player_size // 2
        player_center_y = game_state.player_y + game_state.player_size // 2
        
        # Hitung sudut antara player dan mouse
        dx = mouse_x - player_center_x
        dy = mouse_y - player_center_y
        angle = math.degrees(math.atan2(-dy, dx))  # Konversi ke derajat
        
        # Pilih gambar pedang berdasarkan arah (gunakan gambar yang sama untuk semua arah)
        sword_img = game_state.sword_image
        
        # Hitung swing animation jika sedang menyerang
        swing_offset = 0
        if game_state.melee_attack:
            swing_progress = 1 - (game_state.melee_timer / 0.2)
            swing_offset = 45 * math.sin(swing_progress * math.pi)  # Swing dari 0 ke 45 dan kembali
        
        # Rotasi pedang mengikuti mouse dengan tambahan swing offset
        rotated_sword = pygame.transform.rotate(sword_img, angle + swing_offset)
        
        # Posisi pedang (di samping player)
        sword_pos_x = player_center_x - rotated_sword.get_width() // 2 
        sword_pos_y = player_center_y - rotated_sword.get_height() // 2
        
        # Gambar pedang
        game_state.screen.blit(rotated_sword, (sword_pos_x, sword_pos_y))
        
        # Gambar efek slash jika sedang menyerang
        if game_state.melee_attack and game_state.melee_timer > 0.1:
            # Buat efek slash semi-transparan
            slash_surf = pygame.Surface((100, 100), pygame.SRCALPHA)
            pygame.draw.arc(slash_surf, (255, 255, 0, 150), 
                        (0, 0, 100, 100), 
                        math.radians(angle-45), math.radians(angle+45), 3)
            game_state.screen.blit(slash_surf, 
                                (player_center_x - 50, player_center_y - 50))

    if game_state.selected_weapon == "gun":
        # Hitung posisi mouse
        mouse_x, mouse_y = pygame.mouse.get_pos()
        player_center_x = game_state.player_x + game_state.player_size // 2
        player_center_y = game_state.player_y + game_state.player_size // 2
        
        # Hitung sudut antara player dan mouse
        dx = mouse_x - player_center_x
        dy = mouse_y - player_center_y
        angle = math.degrees(math.atan2(-dy, dx))  # Konversi ke derajat
        
        # Pilih gambar senjata berdasarkan arah
        if -90 <= angle <= 90:  # Hadap kanan
            gun_img = game_state.gun_image_left
        else:  # Hadap kiri
            gun_img = game_state.gun_image_left

        origin = (10, gun_img.get_height() // 2)
        
        # Rotasi senjata mengikuti mouse
        rotated_gun = pygame.transform.rotate(gun_img, angle)
        new_rect = rotated_gun.get_rect(center=(player_center_x, player_center_y))
        
        # Posisi senjata (di samping player)
        gun_pos_x = player_center_x - rotated_gun.get_width() // 2
        gun_pos_y = player_center_y - rotated_gun.get_height() // 2
        
        # Gambar senjata
        game_state.screen.blit(rotated_gun, (gun_pos_x, gun_pos_y))
    
    # Weapon display
    # In the gun section of draw_game_screen
        
        # For bullets, modify the spawn position to come from gun barrel
        if game_state.bullets:
            for bullet in game_state.bullets:
                # Draw bullet coming from gun barrel
                pygame.draw.rect(game_state.screen, GREEN, (bullet[0], bullet[1], *game_state.bullet_size))

    
    # Buttons
    exit_btn = pygame.Rect(20, HEIGHT - 70, 100, 50)
    pygame.draw.rect(game_state.screen, DARK_RED, exit_btn)
    game_state.screen.blit(game_state.font.render("Exit", True, WHITE), (exit_btn.x + 20, exit_btn.y + 10))
    
    return exit_btn

def draw_exit_menu(game_state):
    s = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    s.fill((0, 0, 0, 180))
    game_state.screen.blit(s, (0, 0))
    
    menu_rect = pygame.Rect(WIDTH//2 - 150, HEIGHT//2 - 150, 300, 300)
    pygame.draw.rect(game_state.screen, (50, 50, 50), menu_rect)
    pygame.draw.rect(game_state.screen, WHITE, menu_rect, 2)

    # Tombol X (pojok kanan atas)
    x_btn = pygame.Rect(menu_rect.right - 35, menu_rect.top + 5, 30, 30)
    x_color = (180, 0, 0) if x_btn.collidepoint(pygame.mouse.get_pos()) else DARK_RED
    pygame.draw.rect(game_state.screen, x_color, x_btn)
    game_state.screen.blit(game_state.font.render("X", True, WHITE), (x_btn.x + 7, x_btn.y))

    title = game_state.font.render("Save & Exit", True, WHITE)
    game_state.screen.blit(title, (menu_rect.centerx - title.get_width()//2, menu_rect.y + 20))
    
    slots = []
    mouse_pos = pygame.mouse.get_pos()
    for i in range(5):
        y_pos = menu_rect.y + 70 + i * 40
        slot_rect = pygame.Rect(menu_rect.x + 20, y_pos, 260, 30)
        
        slot_color = (70, 70, 70) if slot_rect.collidepoint(mouse_pos) else (60, 60, 60)
        pygame.draw.rect(game_state.screen, slot_color, slot_rect)
        
        slot_data = game_state.save_slots[i]
        if slot_data["name"]:
            text = game_state.small_font.render(f"{slot_data['name']} (Stage: {slot_data['stage']})", True, WHITE)
        else:
            text = game_state.small_font.render(f"Empty Slot {i+1}", True, WHITE)
        
        pygame.draw.rect(game_state.screen, WHITE, slot_rect, 1)
        game_state.screen.blit(text, (slot_rect.x + 5, slot_rect.y + 5))
        slots.append(slot_rect)
    
    home_btn = pygame.Rect(menu_rect.centerx - 100, menu_rect.bottom - 50, 200, 40)
    home_color = (100, 100, 255) if home_btn.collidepoint(mouse_pos) else DARK_BLUE
    pygame.draw.rect(game_state.screen, home_color, home_btn)
    game_state.screen.blit(game_state.font.render("Home", True, WHITE), (home_btn.x + 70, home_btn.y + 5))

    pygame.mixer.music.load("Envici November - Original Instrument (online-audio-converter.com) - Salin.wav")
    pygame.mixer.music.play(-1)
    
    return slots, home_btn, x_btn  # << tambahkan x_btn ke return

def draw_game_over(game_state):
    game_state.screen.fill(BLACK)
    title = game_state.font.render("GAME OVER", True, RED)
    game_state.screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//3))

    restart_btn = pygame.Rect(WIDTH//2 - 110, HEIGHT//2, 100, 50)
    home_btn = pygame.Rect(WIDTH//2 + 10, HEIGHT//2, 100, 50)

    mouse_pos = pygame.mouse.get_pos()

    pygame.draw.rect(game_state.screen, GREEN if restart_btn.collidepoint(mouse_pos) else DARK_GREEN, restart_btn)
    pygame.draw.rect(game_state.screen, BLUE if home_btn.collidepoint(mouse_pos) else DARK_BLUE, home_btn)

    game_state.screen.blit(game_state.font.render("Restart", True, WHITE), (restart_btn.x + 10, restart_btn.y + 10))
    game_state.screen.blit(game_state.font.render("Home", True, WHITE), (home_btn.x + 20, home_btn.y + 10))
    

    return restart_btn, home_btn


def handle_game_events(game_state, dt):
    keys = pygame.key.get_pressed()
    move_speed = game_state.player_speed * dt
    
    if not game_state.slash_charging:
        if keys[pygame.K_a] and game_state.player_x > 0:
            game_state.player_x -= move_speed
        if keys[pygame.K_d] and game_state.player_x < WIDTH - game_state.player_size:
            game_state.player_x += move_speed
        if keys[pygame.K_w] and game_state.player_y > 0:
            game_state.player_y -= move_speed
        if keys[pygame.K_s] and game_state.player_y < HEIGHT - game_state.player_size:
            game_state.player_y += move_speed

    # Get mouse position for aiming and facing direction
    mouse_x, mouse_y = pygame.mouse.get_pos()
    player_center_x = game_state.player_x + game_state.player_size // 2
    
    # Update player facing direction
    if mouse_x < player_center_x:
        game_state.player_facing_left = True
    else:
        game_state.player_facing_left = False

    # Calculate direction vector to mouse
    player_center_y = game_state.player_y + game_state.player_size // 2
    dx = mouse_x - player_center_x
    dy = mouse_y - player_center_y
    dist = max((dx**2 + dy**2)**0.5, 0.1)  # Avoid division by zero
    dx /= dist
    dy /= dist
    
    # Update bullet direction based on mouse position
    game_state.bullet_direction = (dx, dy)

    if keys[pygame.K_SPACE] and game_state.selected_weapon == "melee" and game_state.special_cooldown <= 0:
        game_state.activate_special()

    if keys[pygame.K_q] and game_state.selected_weapon == "gun" and game_state.laser_cooldown <= 0:
        game_state.activate_laser()

    # Tombol E untuk skill tambahan
    if keys[pygame.K_e]:
        if game_state.selected_weapon == "gun" and game_state.gun_powerup_cooldown <= 0:
            game_state.gun_powerup_active = True
            game_state.gun_powerup_timer = game_state.gun_powerup_duration
            game_state.gun_powerup_cooldown = game_state.gun_powerup_cooldown_time
        # Tombol E untuk charge skill slash melee
    if game_state.selected_weapon == "melee" and game_state.melee_ultimate_ready:
        if keys[pygame.K_e] and not game_state.slash_charging:
            game_state.slash_charging = True
            game_state.slash_hits_taken = 0
        elif not keys[pygame.K_e] and game_state.slash_charging:
            # Hitung damage
            base_damage = 10
            damage_bonus = game_state.slash_total_damage_taken * 0.5  # 50% dari damage diterima
            total_damage = base_damage + damage_bonus

            # Terapkan damage ke semua musuh
            for enemy in game_state.enemies[:]:
                enemy['health'] -= total_damage
                game_state.add_particles(enemy['x'] + enemy['size']//2, enemy['y'] + enemy['size']//2, 10)
                if enemy['health'] <= 0:
                    game_state.enemies.remove(enemy)
                    game_state.enemies_defeated += 1
                    
            if game_state.enemies_defeated >= game_state.enemies_required:
                game_state.stage += 1
                game_state.spawn_enemies_for_stage()

            # Reset status ULT Slash
            game_state.slash_charging = False
            game_state.slash_total_damage_taken = 0
            game_state.melee_ultimate_ready = False
            game_state.melee_ultimate_cooldown = game_state.melee_ultimate_cooldown_time

        # Dash dengan klik kanan mouse (gantikan laser)
    if pygame.mouse.get_pressed()[2] and game_state.dash_cooldown <= 0 and not game_state.dash_direction:
    # Tentukan arah dash berdasarkan input WASD
        dash_dir = None
        if keys[pygame.K_a]:
            dash_dir = "LEFT"
        elif keys[pygame.K_d]:
            dash_dir = "RIGHT"
        elif keys[pygame.K_w]:
            dash_dir = "UP"
        elif keys[pygame.K_s]:
            dash_dir = "DOWN"
        
        if dash_dir:  # Hanya dash jika ada input WASD
            game_state.dash_direction = dash_dir
            game_state.dash_duration = 0.2
            game_state.dash_cooldown = 1.5
            game_state.dash_trail = []
            game_state.dash_cooldown_indicator = True
            game_state.dash_cooldown_indicator_alpha = 255
            game_state.dash_invulnerable = True
            game_state.dash_invulnerability_timer = game_state.dash_invulnerability_duration

        # Efek partikel awal dash
        for _ in range(15):
            angle = random.uniform(0, 2*math.pi)
            speed = random.uniform(50, 150)
            game_state.particles.append({
                'x': game_state.player_x + game_state.player_size//2,
                'y': game_state.player_y + game_state.player_size//2,
                'color': (200, 200, 255),
                'size': random.randint(3, 6),
                'speed_x': math.cos(angle) * speed,
                'speed_y': math.sin(angle) * speed,
                'life': random.uniform(0.3, 0.6),
                'max_life': random.uniform(0.3, 0.6)
            })
    
    # Special ability activation
    if keys[pygame.K_SPACE] and game_state.special_cooldown <= 0:
        game_state.activate_special()
    
    if keys[pygame.K_q] and game_state.laser_cooldown <= 0:
        game_state.activate_laser()

def check_collision_laser_enemies(enemies, laser_beams):
    for laser in laser_beams[:]:  # salin list agar aman saat di-remove
        for enemy in enemies:
            if laser.rect.colliderect(enemy.rect):
                enemy.health -= laser.damage
                laser_beams.remove(laser)
                break

    enemies_to_remove = [e for e in game_state.enemies if e['health'] <= 0]
    for enemy in enemies_to_remove:
        if enemy in game_state.enemies:  # Double-check it's still there
            game_state.enemies.remove(enemy)
            game_state.enemies_defeated += 1
            game_state.add_particles(enemy['x'] + enemy['size']//2, 
                                enemy['y'] + enemy['size']//2, 
                                15)

def update_game_state(self, dt):
    if self.paused or self.game_over:
        return
    
    self.bullet_speed = 400
    
    # Tambah score saat musuh mati
    for enemy in self.enemies[:]:
        if enemy['health'] <= 0:
            self.score += 100 * self.stage  # Bonus score per stage
    
    # Cek kekalahan
    if self.player_health <= 0:
        self.game_over = True
    

def update_game_state(game_state, dt):
    if game_state.paused or game_state.game_over:
        return
    
    # In update_game_state, add screen shake update:
    if game_state.screen_shake_timer > 0:
        game_state.screen_shake_timer -= dt
    else:
        game_state.screen_shake_intensity = 0

    # Update stage transition effect
    if game_state.stage_transition_effect:
        game_state.transition_timer -= dt
        
        # Update particles
        for p in game_state.transition_particles:
            p['alpha'] = int(255 * (game_state.transition_timer / game_state.transition_duration))
            p['size'] = max(1, p['size'] * 0.95)
        
        if game_state.transition_timer <= 0:
            game_state.stage_transition_effect = False
            game_state.transition_particles = []

    # Update stage transition text
    if game_state.stage_transition:
        game_state.stage_text_timer -= dt
        if game_state.stage_text_timer <= 0:
            game_state.stage_transition = False
        else:
            # Fade out gradually in the last second
            if game_state.stage_text_timer < 1.0:
                game_state.stage_text_alpha = int(255 * (game_state.stage_text_timer / 1.0))
    
    # Calculate bullet speed for this frame
    bullet_speed = game_state.bullet_speed * dt
    bullet_damage = 10 * (1 + 0.1 * game_state.stage)
    
    # Update bullets
    for bullet in game_state.bullets[:]:
    # Perbarui posisi berdasarkan velocity
        bullet[0] += bullet[2] * dt
        bullet[1] += bullet[3] * dt
        
        # Hapus peluru jika keluar layar
        if (bullet[0] < 0 or bullet[0] > WIDTH or 
            bullet[1] < 0 or bullet[1] > HEIGHT):
            game_state.bullets.remove(bullet)
            continue

        # Check bullet-enemy collision
        for enemy in game_state.enemies[:]:
            if (enemy['x'] < bullet[0] < enemy['x'] + enemy['size'] and 
                enemy['y'] < bullet[1] < enemy['y'] + enemy['size']):
                enemy['health'] -= bullet_damage  # Gunakan variabel damage
                if bullet in game_state.bullets:
                    game_state.bullets.remove(bullet)
                if enemy['health'] <= 0:
                    game_state.add_particles(enemy['x'] + enemy['size']//2, enemy['y'] + enemy['size']//2, 15)
                    game_state.enemies.remove(enemy)
                    game_state.enemies_defeated += 1
                    
                    if game_state.enemies_defeated >= game_state.enemies_required:
                        game_state.stage += 1
                        game_state.spawn_enemies_for_stage()
                    elif len(game_state.enemies) < 3:
                        game_state.enemies.append(game_state.spawn_enemy())
                break
        
    if game_state.paused or game_state.game_over:  # Tambahkan pengecekan game_over
        
        return
    
    if game_state.paused:
        return
    
        # Cek kekalahan
    if game_state.player_health <= 0:
        game_state.player_health = 0
        game_state.game_over = True
    # Reset semua laser boss
        game_state.boss_laser_firing = False
        game_state.boss_laser_target = None
        game_state.boss_laser_warning_timer = 0
        game_state.boss_laser_fire_timer = 0
        game_state.add_particles(
            game_state.player_x + game_state.player_size//2,
            game_state.player_y + game_state.player_size//2,
            50
        )
        return 
    #dash
    if game_state.dash_duration > 0:
        game_state.dash_duration -= dt
        
        # Tambahkan posisi player ke trail
        trail_data = (
            game_state.player_x, 
            game_state.player_y,
            int(game_state.player_size),  # Ensure size is integer
            255,  # Alpha awal (fully visible)
            game_state.trail_duration  # Lifetime awal
        )
        game_state.dash_trail.append(trail_data)
        
        # Update semua trail yang ada
        for i in range(len(game_state.dash_trail)-1, -1, -1):
            x, y, size, alpha, lifetime = game_state.dash_trail[i]
            
            # Kurangi lifetime
            lifetime -= dt * game_state.trail_fade_speed
            if lifetime <= 0:
                game_state.dash_trail.pop(i)
                continue
            
            # Update properti trail
            size = max(5, game_state.player_size * (lifetime/game_state.trail_duration))
            alpha = int(255 * (lifetime/game_state.trail_duration))
            
            game_state.dash_trail[i] = (x, y, size, alpha, lifetime)
        
        # Gerakan dash
        dash_speed = game_state.dash_speed * dt
        if game_state.dash_direction == "UP":
            trail_color = (200, 200, 255, alpha)
            game_state.player_y = max(0, game_state.player_y - dash_speed)
        elif game_state.dash_direction == "DOWN":
            game_state.player_y = min(HEIGHT - game_state.player_size, game_state.player_y + dash_speed)
        elif game_state.dash_direction == "LEFT":
            game_state.player_x = max(0, game_state.player_x - dash_speed)
        elif game_state.dash_direction == "RIGHT":
            game_state.player_x = min(WIDTH - game_state.player_size, game_state.player_x + dash_speed)
    else:
        game_state.dash_direction = None

    
    
    # Update dash cooldown
    if game_state.dash_cooldown > 0:
        game_state.dash_cooldown -= dt
        if game_state.dash_cooldown <= 0:
            game_state.dash_cooldown = 0
            game_state.dash_cooldown_indicator = False

    # Update dash cooldown indicator
    if game_state.dash_cooldown_indicator:
        if game_state.dash_cooldown > 0:
            # Gunakan easing function untuk pergerakan lebih smooth
            progress = 1 - (game_state.dash_cooldown / game_state.dash_cooldown_indicator_max)
            # Ease-out cubic untuk efek melambat di akhir
            eased_progress = 1 - (1 - progress) ** 3
            game_state.dash_cooldown_indicator_alpha = int(255 * eased_progress)
        else:
            game_state.dash_cooldown_indicator = False

    if game_state.dash_invulnerability_timer > 0:
        game_state.dash_invulnerability_timer -= dt
        if game_state.dash_invulnerability_timer <= 0:
            game_state.dash_invulnerable = False

    # Di update_game_state saat cooldown habis
    if game_state.dash_cooldown <= 0 and game_state.dash_cooldown_indicator:
        game_state.dash_cooldown_indicator = False
        # Tambahkan efek partikel saat cooldown selesai
        for _ in range(10):
            game_state.particles.append({
                'x': game_state.player_x + game_state.player_size//2,
                'y': game_state.player_y - 20,
                'color': (255, 255, 255),
                'size': random.randint(2, 4),
                'speed_x': random.uniform(-20, 20),
                'speed_y': random.uniform(-30, -10),
                'life': random.uniform(0.3, 0.6),
                'max_life': random.uniform(0.3, 0.6)
            })
    
    # Update special ability
    if game_state.special_ability:
        game_state.special_timer -= dt
        if game_state.special_timer <= 0:
            game_state.special_ability = False
    
    if game_state.special_cooldown > 0:
        game_state.special_cooldown -= dt
    
    # Update particles
    for particle in game_state.particles[:]:
        particle['x'] += particle['speed_x'] * dt
        particle['y'] += particle['speed_y'] * dt
        particle['life'] -= dt
        if particle['life'] <= 0:
            game_state.particles.remove(particle)
    
    # Update enemies
    for enemy in game_state.enemies[:]:
        # Enemy movement (only if not boss)
        if not enemy.get('is_boss', False):
            
            enemy['x'] += enemy['speed_x'] * dt * 50
            enemy['y'] += enemy['speed_y'] * dt * 50
            
            # Bounce off edges
            if enemy['x'] <= 0 or enemy['x'] >= WIDTH - enemy['size']:
                enemy['speed_x'] *= -1
            if enemy['y'] <= 0 or enemy['y'] >= HEIGHT - enemy['size']:
                enemy['speed_y'] *= -1

        elif enemy.get('is_boss', False):
                    # Cek jika HP <= 50% dan belum enrage
            if not enemy['enraged'] and enemy['health'] <= enemy['max_health'] * 0.2:
                enemy['enraged'] = True
                game_state.enrage_activated = True
                enemy['speed_x'] *= 3
                enemy['damage'] *= 3  # More damage during enrage
                game_state.roar_sound.play()
                
                # Big explosion effect
                for _ in range(100):
                    angle = random.uniform(0, math.pi*2)
                    speed = random.uniform(50, 300)
                    game_state.enrage_particles.append({
                        'x': enemy['x'] + enemy['size']//2,
                        'y': enemy['y'] + enemy['size']//2,
                        'color': (random.randint(200,255), random.randint(0,100), random.randint(0,100)),
                        'size': random.randint(5,20),
                        'speed_x': math.cos(angle) * speed,
                        'speed_y': math.sin(angle) * speed,
                        'life': random.uniform(0.5, 1.5),
                        'max_life': random.uniform(0.5, 1.5)
                    })
                
                # Strong screen shake
                game_state.screen_shake_intensity = 15
                game_state.screen_shake_timer = 1.0
                
                # Change music tempo/pitch for enrage phase
                pygame.mixer.music.set_volume(0.7)

            
            # Update efek visual enrage
            if enemy['enraged']:
                game_state.enrage_timer += dt
                game_state.enrage_pulse = math.sin(game_state.enrage_timer * 5) * 10
                
                # Spawn minions every 10 seconds
                if int(game_state.enrage_timer) % 10 == 0 and game_state.enrage_timer % 10 < dt:
                    for _ in range(random.randint(2,4)):
                        minion = game_state.spawn_enemy()
                        minion.update({
                            'size': minion['size'] * 0.6,
                            'health': 20,
                            'x': enemy['x'] + random.randint(-100,100),
                            'y': enemy['y'] + enemy['size']
                        })
                        game_state.enemies.append(minion)


            # === BOSS BALL ATTACK ===
            game_state.boss_laser_warning_timer += dt

            bx = enemy['x'] + enemy['size'] // 2
            by = enemy['y'] + enemy['size'] // 2

            if not game_state.boss_ball_charging and game_state.boss_laser_warning_timer >= game_state.boss_laser_interval:
                game_state.boss_ball_charging = True
                game_state.boss_ball_timer = 0
                game_state.boss_ball_size = 10
                game_state.boss_ball_pos = (bx, by)
                game_state.boss_ball_target = (game_state.player_x + game_state.player_size//2, 
                                            game_state.player_y + game_state.player_size//2)

            # Timer jalan terus selama bola aktif
            if game_state.boss_ball_charging:
                game_state.boss_ball_timer += dt

                if game_state.boss_ball_timer < 3.0:
                    # Fase charging - bola membesar dan mengikuti player
                    game_state.boss_ball_size += 30 * dt
                    game_state.boss_ball_target = (game_state.player_x + game_state.player_size//2, 
                                                game_state.player_y + game_state.player_size//2)
                    
                    # Update posisi bola untuk mengikuti boss
                    game_state.boss_ball_pos = (bx, by)
                    
                    # Add charging particles
                    if random.random() < 0.3:
                        game_state.add_particles(bx, by, 3, color=(128, 0, 128), size_range=(2,4))
                    
                elif game_state.boss_ball_timer >= 3.0 and not game_state.boss_ball_flying:
                    # Fase meluncur ke player
                    game_state.boss_ball_flying = True
                    dx = game_state.boss_ball_target[0] - bx
                    dy = game_state.boss_ball_target[1] - by
                    dist = max((dx**2 + dy**2)**0.5, 0.1)
                    game_state.boss_ball_speed_x = dx/dist * game_state.boss_ball_speed
                    game_state.boss_ball_speed_y = dy/dist * game_state.boss_ball_speed
                    game_state.boss_ball_size = min(10 + (game_state.boss_ball_timer * 50), game_state.boss_ball_max_size)
                    game_state.boss_ball_pulse = math.sin(game_state.boss_ball_timer * 10) * 5  # Efek berdenyut
                    game_state.boss_ball_shake_intensity = game_state.boss_ball_timer * 2  # Getaran meningkat seiring waktu
                
                if game_state.boss_ball_flying:
                    # Update posisi bola yang sedang meluncur
                    game_state.boss_ball_pos = (
                        game_state.boss_ball_pos[0] + game_state.boss_ball_speed_x * dt,
                        game_state.boss_ball_pos[1] + game_state.boss_ball_speed_y * dt
                    )
                    
                    # Check collision with player
                    ball_center = game_state.boss_ball_pos
                    player_center = (game_state.player_x + game_state.player_size//2,
                                    game_state.player_y + game_state.player_size//2)
                    distance = ((ball_center[0] - player_center[0])**2 + 
                            (ball_center[1] - player_center[1])**2)**0.5
                    
                    if distance < game_state.boss_ball_size/2 + game_state.player_size/2 and not game_state.special_ability:
                        game_state.player_health -= 50 
                        game_state.boss_ball_charging = False
                        game_state.boss_ball_flying = False
                        game_state.boss_laser_warning_timer = 0

                        if game_state.difficulty == "easy":
                            game_state.player_health += 20
                        
                        # Explosion effect
                        game_state.add_particles(ball_center[0], ball_center[1], 30, color=(128, 0, 128), size_range=(3,6))
                        
                        if game_state.player_health <= 0:
                            game_state.player_health = 0
                            game_state.game_over = True
                    
                    # Check if ball out of screen
                    if (game_state.boss_ball_pos[0] < -100 or game_state.boss_ball_pos[0] > WIDTH+100 or
                        game_state.boss_ball_pos[1] < -100 or game_state.boss_ball_pos[1] > HEIGHT+100):
                        game_state.boss_ball_charging = False
                        game_state.boss_ball_flying = False
                        game_state.boss_laser_warning_timer = 0
                        
                if game_state.boss_ball_timer >= 6.0:
                    # Reset
                    game_state.boss_ball_charging = False
                    game_state.boss_ball_flying = False
                    game_state.boss_laser_warning_timer = 0

                if random.random() < 0.5:
                    game_state.add_particles(bx, by, 
                                        count=int(5 * game_state.boss_ball_timer), 
                                        color=(random.randint(100,150), 0, random.randint(150,200)),
                                        size_range=(3,8))

                           

                elif game_state.boss_laser_fire_timer >= 6.0:
                    # Reset
                    game_state.boss_laser_firing = False
                    game_state.boss_laser_warning_timer = 0
                    game_state.boss_laser_target = None

                 # Cegah health minus, dan set game over
                    if game_state.player_health <= 0:
                        game_state.player_health = 0
                        game_state.game_over = True
            # boss: gerak kanan kiri
            enemy['x'] += enemy['speed_x'] * dt
            if enemy['x'] <= 0 or enemy['x'] + enemy['size'] >= WIDTH:
                enemy['speed_x'] *= -1
        
        
        # Enemy shooting
        game_state.enemy_shoot(enemy, dt)
        
        # Update enemy bullets
        for e_bullet in enemy['bullets'][:]:
            if len(e_bullet) == 4 or (len(e_bullet) == 5 and e_bullet[4] == "enraged"):
                # Boss tracking bullet (dx, dy)
                e_bullet[0] += e_bullet[2] * 200 * dt
                e_bullet[1] += e_bullet[3] * 200 * dt

                if (e_bullet[0] < -50 or e_bullet[0] > WIDTH+50 or 
                    e_bullet[1] < -50 or e_bullet[1] > HEIGHT+50):
                    enemy['bullets'].remove(e_bullet)
            else:
                # Bullet arah biasa (non-boss)
                if e_bullet[2] == "DOWN":
                    e_bullet[1] += 150 * dt
                elif e_bullet[2] == "DOWN_LEFT":
                    e_bullet[0] -= 100 * dt
                    e_bullet[1] += 100 * dt
                elif e_bullet[2] == "DOWN_RIGHT":
                    e_bullet[0] += 100 * dt
                    e_bullet[1] += 100 * dt
                elif e_bullet[2] == "LEFT":
                    e_bullet[0] -= 150 * dt
                elif e_bullet[2] == "RIGHT":
                    e_bullet[0] += 150 * dt
            
            # Check player hit
            if (game_state.player_x < e_bullet[0] < game_state.player_x + game_state.player_size and 
            game_state.player_y < e_bullet[1] < game_state.player_y + game_state.player_size):
            
                if not game_state.dash_invulnerable and not game_state.special_ability:
                    damage = enemy['damage']
                    game_state.player_health -= damage

                    # Jika sedang charging, catat damage
                    if game_state.slash_charging:
                        game_state.slash_total_damage_taken += damage
                    
                    # Prioritas shield
                    if game_state.player_shield > 0:
                        damage_to_shield = min(damage, game_state.player_shield)
                        game_state.player_shield -= damage_to_shield
                        damage -= damage_to_shield
                    
                    # Damage ke health jika masih ada
                    if damage > 0:
                        game_state.player_health -= damage
                    
                    # Hapus bullet JIKA MASIH ADA di list
                    if e_bullet in enemy['bullets']:
                        enemy['bullets'].remove(e_bullet)
                        
                    
                    # Efek visual
                    game_state.add_particles(
                        game_state.player_x + game_state.player_size//2,
                        game_state.player_y + game_state.player_size//2,
                        10, 
                        color=(255,0,0)
                        
                    )
                    
                    if game_state.player_health <= 0:
                        game_state.player_health = 0
                        game_state.game_over = True
                        break  # Keluar dari loop bullet jika game over
                
                else:
                    # Hapus bullet meskipun tidak kena damage (karena invulnerable)
                    if e_bullet in enemy['bullets']:
                        enemy['bullets'].remove(e_bullet)
            
            # Cek jika bullet keluar layar
            elif (e_bullet[0] < -50 or e_bullet[0] > WIDTH+50 or 
                e_bullet[1] < -50 or e_bullet[1] > HEIGHT+50):
                if e_bullet in enemy['bullets']:
                    enemy['bullets'].remove(e_bullet)
                
                # Check player death
                if game_state.player_health <= 0:
                    game_state.player_health = 0
                    game_state.game_over = True

    
    # Update melee attack
    if game_state.melee_attack:
        game_state.melee_timer -= dt
        if game_state.melee_timer <= 0:
            game_state.melee_attack = False
    
    # Spawn new enemies occasionally
    if game_state.stage % 5 != 0 and game_state.enemies_defeated < game_state.enemies_required:
        game_state.enemy_spawn_timer += dt
        if game_state.enemy_spawn_timer >= 5.0 and len(game_state.enemies) < min(3 + game_state.stage, 10):
            game_state.enemies.append(game_state.spawn_enemy())
            game_state.enemy_spawn_timer = 0

     # Update laser cooldown
    if game_state.laser_cooldown > 0:
        game_state.laser_cooldown -= dt
    
    # Handle laser activation and damage
    if game_state.laser_active:
        game_state.laser_timer -= dt
        if game_state.laser_timer <= 0:
            game_state.laser_active = False
        
        # Calculate laser endpoints based on direction
        start_x = game_state.player_x + game_state.player_size//2
        start_y = game_state.player_y + game_state.player_size//2
        
        # Initialize laser_rect with a default value
        laser_rect = pygame.Rect(0, 0, 0, 0)
        
        if game_state.bullet_direction == "UP":
            end_x = start_x
            end_y = 0
            laser_rect = pygame.Rect(start_x - game_state.laser_width//2, 0, game_state.laser_width, start_y)
        elif game_state.bullet_direction == "DOWN":
            end_x = start_x
            end_y = HEIGHT
            laser_rect = pygame.Rect(start_x - game_state.laser_width//2, start_y, game_state.laser_width, HEIGHT - start_y)
        elif game_state.bullet_direction == "LEFT":
            end_x = 0
            end_y = start_y
            laser_rect = pygame.Rect(0, start_y - game_state.laser_width//2, start_x, game_state.laser_width)
        elif game_state.bullet_direction == "RIGHT":
            end_x = WIDTH
            end_y = start_y
            laser_rect = pygame.Rect(start_x, start_y - game_state.laser_width//2, WIDTH - start_x, game_state.laser_width)
        
        # Only check for collisions if we have a valid laser_rect
        if laser_rect.width > 0 and laser_rect.height > 0:
            # Damage enemies in laser path
            for enemy in game_state.enemies[:]:
                enemy_rect = pygame.Rect(enemy['x'], enemy['y'], enemy['size'], enemy['size'])
                if laser_rect.colliderect(enemy_rect):
                    enemy['health'] -= game_state.laser_damage * dt * 10  # Deal damage over time
                    
                    # Add hit effect
                    if random.random() < 0.3:  # 30% chance to spawn particles per frame
                        game_state.add_particles(
                            enemy['x'] + enemy['size']//2,
                            enemy['y'] + enemy['size']//2,
                            3,
                            color=(255, 100, 100))
                    
                    # Check if enemy died
                    if enemy['health'] <= 0:
                        game_state.add_particles(enemy['x'] + enemy['size']//2, 
                                            enemy['y'] + enemy['size']//2, 
                                            15)
                        game_state.enemies.remove(enemy)
                        game_state.enemies_defeated += 1
                        
                        if game_state.enemies_defeated >= game_state.enemies_required:
                            game_state.stage += 1
                            game_state.spawn_enemies_for_stage()

        # Gun power-up logic
    if game_state.gun_powerup_active:
        game_state.gun_powerup_timer -= dt
        if game_state.gun_powerup_timer <= 0:
            game_state.gun_powerup_active = False
            game_state.gun_powerup_damage_timer = 0  # reset area damage timer

            # Gun Power-Up: Area Damage yang mengikuti player
    if game_state.gun_powerup_active:
        game_state.gun_powerup_damage_timer += dt
        if game_state.gun_powerup_damage_timer >= 0.2:
            game_state.gun_powerup_damage_timer = 0

            player_center = (
                game_state.player_x + game_state.player_size // 2,
                game_state.player_y + game_state.player_size // 2
            )

            for enemy in game_state.enemies[:]:
                enemy_center = (
                    enemy['x'] + enemy['size'] // 2,
                    enemy['y'] + enemy['size'] // 2
                )

                distance = ((player_center[0] - enemy_center[0]) ** 2 +
                            (player_center[1] - enemy_center[1]) ** 2) ** 0.5

                if distance <= game_state.gun_powerup_area_radius:
                    enemy['health'] -= 1
                    game_state.add_particles(enemy_center[0], enemy_center[1], 5)

                    if enemy['health'] <= 0:
                        game_state.add_particles(enemy_center[0], enemy_center[1], 15)
                        game_state.enemies.remove(enemy)
                        game_state.enemies_defeated += 1

                        if game_state.enemies_defeated >= game_state.enemies_required:
                            game_state.stage += 1
                            game_state.spawn_enemies_for_stage()
                        elif len(game_state.enemies) < 3:
                            game_state.enemies.append(game_state.spawn_enemy())

    if game_state.gun_powerup_cooldown > 0:
        game_state.gun_powerup_cooldown -= dt

        # Melee ultimate cooldown
    if not game_state.melee_ultimate_ready:
        game_state.melee_ultimate_cooldown -= dt
        if game_state.melee_ultimate_cooldown <= 0:
            game_state.melee_ultimate_ready = True

def main():
    game_state = GameState()
    running = True

    pygame.mixer.music.load("Envici November - Original Instrument (online-audio-converter.com) - Salin.wav")
    pygame.mixer.music.play(-1)
    
    while running:
        dt = game_state.clock.tick(game_state.fps) / 1000.0
        skip_mouse_click = False
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                sys.exit()
            
            # Handle keyboard events
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if game_state.playing:
                        game_state.playing = False
                        game_state.exit_menu = True
                        game_state.paused = True
                    elif game_state.difficulty_menu or game_state.load_menu:
                        game_state.main_menu = True
                        game_state.difficulty_menu = False
                        game_state.load_menu = False
                    elif game_state.exit_menu:
                        game_state.exit_menu = False
                        game_state.playing = True
                        game_state.paused = False
                        pygame.mixer.music.load("Strategy Dramatic Music Vanoss Gaming Background Music HD (online-audio-converter.com).wav")
                        pygame.mixer.music.play(-1)                        
                
                # Handle text input for player name
                if game_state.active_input:
                    if event.key == pygame.K_RETURN:
                        game_state.active_input = False
                    elif event.key == pygame.K_BACKSPACE:
                        game_state.player_name = game_state.player_name[:-1]
                    elif len(game_state.player_name) < 15:
                        game_state.player_name += event.unicode
                        game_state.name_error = False
            
            # Handle mouse clicks
            if event.type == pygame.MOUSEBUTTONDOWN:
                if game_state.ignore_mouse_click:
                    game_state.ignore_mouse_click = False
                    continue
                
                mouse_pos = pygame.mouse.get_pos()
                
                # Block clicks for a short time after returning to main menu
                if game_state.main_menu:
                    now = pygame.time.get_ticks()
                    if now - game_state.return_time < 300:
                        continue
                
                if game_state.game_over:
                    restart_btn, home_btn = draw_game_over(game_state)
                    if restart_btn.collidepoint(mouse_pos):
                        game_state.reset_game()
                        game_state.reset_boss_attack()
                        game_state.game_over = False
                        game_state.playing = True
                        game_state.end_message_timer = pygame.time.get_ticks()
                        game_state.reset_all_effects
                        pygame.mixer.music.load("Strategy Dramatic Music Vanoss Gaming Background Music HD (online-audio-converter.com).wav")
                        pygame.mixer.music.play(-1)
                    elif home_btn.collidepoint(mouse_pos):
                        game_state.reset_to_home()  # ⬅️ Panggil reset_to_home()
                        game_state.reset_boss_attack()
                        game_state.main_menu = True
                        game_state.exit_menu = False
                        game_state.playing = False
                        game_state.paused = False
                        game_state.show_end_message = True
                        game_state.end_message_timer = pygame.time.get_ticks()

                        # Ganti musik balik ke menu
                        pygame.mixer.music.load("Envici November - Original Instrument (online-audio-converter.com) - Salin.wav")
                        pygame.mixer.music.play(-1)
                
                elif game_state.main_menu:
                    melee_btn, gun_btn, load_btn, exit_btn, enter_btn = draw_main_menu(game_state)
                    
                    if enter_btn.collidepoint(mouse_pos) and game_state.player_name:
                        game_state.active_input = False
                    elif melee_btn.collidepoint(mouse_pos):
                        if game_state.player_name.strip():
                            game_state.selected_weapon = "melee"
                            game_state.main_menu = False
                            game_state.difficulty_menu = True
                            game_state.active_input = False
                            game_state.name_error = False
                            game_state.stage = 1
                        else:
                            game_state.name_error = True
                    elif gun_btn.collidepoint(mouse_pos):
                        if game_state.player_name.strip():
                            game_state.selected_weapon = "gun"
                            game_state.main_menu = False
                            game_state.difficulty_menu = True
                            game_state.active_input = False
                            game_state.name_error = False
                            game_state.stage = 1
                        else:
                            game_state.name_error = True
                    elif load_btn.collidepoint(mouse_pos):
                            game_state.main_menu = False
                            game_state.load_menu = True
                            game_state.active_input = False
                    elif exit_btn.collidepoint(mouse_pos):
                        running = False
                    elif game_state.input_box.collidepoint(mouse_pos):
                        game_state.active_input = True
                    else:
                        game_state.active_input = False
                
                elif game_state.difficulty_menu:
                    back_btn, easy_btn, normal_btn, hard_btn, insane_btn = draw_difficulty_menu(game_state)
                    
                    if back_btn.collidepoint(mouse_pos):
                        game_state.difficulty_menu = False
                        game_state.main_menu = True
                    elif easy_btn.collidepoint(mouse_pos):
                        pygame.mixer.music.load("Strategy Dramatic Music Vanoss Gaming Background Music HD (online-audio-converter.com).wav")
                        pygame.mixer.music.play(-1)
                        game_state.set_difficulty("easy")
                        game_state.difficulty_menu = False
                        game_state.playing = True
                        game_state.reset_game()
                        game_state.show_stage_text("STAGE 1")
                    elif normal_btn.collidepoint(mouse_pos):
                        pygame.mixer.music.load("Strategy Dramatic Music Vanoss Gaming Background Music HD (online-audio-converter.com).wav")
                        pygame.mixer.music.play(-1)
                        game_state.set_difficulty("normal")
                        game_state.difficulty_menu = False
                        game_state.playing = True
                        game_state.reset_game()
                        game_state.show_stage_text("STAGE 1")
                    elif hard_btn.collidepoint(mouse_pos):
                        pygame.mixer.music.load("Strategy Dramatic Music Vanoss Gaming Background Music HD (online-audio-converter.com).wav")
                        pygame.mixer.music.play(-1)
                        game_state.set_difficulty("hard")
                        game_state.difficulty_menu = False
                        game_state.playing = True
                        game_state.reset_game()
                        game_state.show_stage_text("STAGE 1")
                    elif insane_btn.collidepoint(mouse_pos):
                        pygame.mixer.music.load("Strategy Dramatic Music Vanoss Gaming Background Music HD (online-audio-converter.com).wav")
                        pygame.mixer.music.play(-1)
                        game_state.set_difficulty("insane")
                        game_state.difficulty_menu = False
                        game_state.playing = True
                        game_state.reset_game()
                        game_state.show_stage_text("STAGE 1")
                
                elif game_state.load_menu:
                    back_btn, slots, delete_btns = draw_load_menu(game_state)
                    
                    if back_btn.collidepoint(mouse_pos):
                        game_state.load_menu = False
                        game_state.main_menu = True
                    
                    for btn, slot_idx in delete_btns:
                        if btn.collidepoint(mouse_pos):
                            game_state.save_slots[slot_idx] = {"name": "", "score": 0, "weapon": None, "difficulty": "easy", "stage": 1}
                            game_state.save_data()
                    
                    for i, slot_rect in enumerate(slots):
                        if slot_rect.collidepoint(mouse_pos):
                            slot_data = game_state.save_slots[i]
                            if slot_data["name"]:
                                game_state.player_name = slot_data["name"]
                                game_state.stage = slot_data["stage"]
                                game_state.selected_weapon = slot_data["weapon"]
                                game_state.difficulty = slot_data["difficulty"]
                                game_state.set_difficulty(game_state.difficulty)
                                game_state.load_menu = False
                                game_state.playing = True
                                game_state.reset_game()
                                game_state.stage = slot_data["stage"]
                                pygame.mixer.music.load("Strategy Dramatic Music Vanoss Gaming Background Music HD (online-audio-converter.com).wav")
                                pygame.mixer.music.play(-1)
                
                elif game_state.playing:
                    exit_btn = draw_game_screen(game_state, dt)
                    
                    if exit_btn.collidepoint(mouse_pos):
                        game_state.playing = False
                        game_state.exit_menu = True
                    elif event.button == 1:  # Hanya merespons klik kiri (button 1)
                        if game_state.selected_weapon == "melee" and not game_state.melee_attack:
                            game_state.melee_attack = True
                            game_state.melee_timer = 0.2
                            
                            # Calculate angle to mouse for melee swing direction
                            mouse_x, mouse_y = pygame.mouse.get_pos()
                            player_center_x = game_state.player_x + game_state.player_size//2
                            player_center_y = game_state.player_y + game_state.player_size//2
                            
                            # Melee attack hit detection in direction of mouse
                            for enemy in game_state.enemies[:]:
                                enemy_center_x = enemy['x'] + enemy['size']//2
                                enemy_center_y = enemy['y'] + enemy['size']//2
                                
                                # Vector from player to enemy
                                px = enemy_center_x - player_center_x
                                py = enemy_center_y - player_center_y
                                
                                # Vector from player to mouse (attack direction)
                                mx = mouse_x - player_center_x
                                my = mouse_y - player_center_y
                                
                                # Normalize
                                plen = (px**2 + py**2)**0.5
                                mlen = (mx**2 + my**2)**0.5
                                if plen > 0 and mlen > 0:
                                    px /= plen
                                    py /= plen
                                    mx /= mlen
                                    my /= mlen
                                    
                                    # Dot product to check if enemy is in front of player (in mouse direction)
                                    dot = px*mx + py*my
                                    if dot > 0.7 and plen < game_state.melee_range + enemy['size']//2:  # ~45 degree cone
                                        enemy['health'] -= 15 * (1 + 0.1 * game_state.stage)
                                        if enemy['health'] <= 0:
                                            game_state.add_particles(enemy_center_x, enemy_center_y, 15)
                                            game_state.enemies.remove(enemy)
                                            game_state.enemies_defeated += 1
                                            
                                            if game_state.enemies_defeated >= game_state.enemies_required:
                                                game_state.stage += 1
                                                game_state.spawn_enemies_for_stage()
                                            elif len(game_state.enemies) < 3:
                                                game_state.enemies.append(game_state.spawn_enemy())
                        
                        elif game_state.selected_weapon == "gun":
                            # Calculate direction to mouse
                            mouse_x, mouse_y = pygame.mouse.get_pos()
                            player_center_x = game_state.player_x + game_state.player_size//2
                            player_center_y = game_state.player_y + game_state.player_size//2
                            
                            
                            dx = mouse_x - player_center_x
                            dy = mouse_y - player_center_y
                            dist = max((dx**2 + dy**2)**0.5, 0.1)
                            dx /= dist
                            dy /= dist
                            
                            # Hitung posisi awal peluru (dari ujung senjata)
                            gun_length = 40  # Panjang senjata dari pusat player
                            bullet_x = player_center_x + dx * gun_length - game_state.bullet_size[0]//2
                            bullet_y = player_center_y + dy * gun_length - game_state.bullet_size[1]//2
                            
                            # Tambahkan peluru dengan kecepatan yang tepat
                            bullet_speed = 500  # Kecepatan peluru
                            game_state.bullets.append([
                                bullet_x, 
                                bullet_y, 
                                dx * bullet_speed,  # velocity x
                                dy * bullet_speed   # velocity y
                            ])
                
                elif game_state.exit_menu:
                    slots, home_btn, x_btn = draw_exit_menu(game_state)

                    if x_btn.collidepoint(mouse_pos):
                        pygame.mixer.music.load("Strategy Dramatic Music Vanoss Gaming Background Music HD (online-audio-converter.com).wav")
                        pygame.mixer.music.play(-1)
                        game_state.exit_menu = False
                        game_state.playing = True
                        game_state.paused = False
                    elif home_btn.collidepoint(mouse_pos):
                        game_state.reset_to_home()  # ⬅️ Panggil reset_to_home()
                        game_state.reset_boss_attack()
                        game_state.main_menu = True
                        game_state.exit_menu = False
                        game_state.playing = False
                        game_state.paused = False
                        game_state.show_end_message = True
                        game_state.end_message_timer = pygame.time.get_ticks()

                        # Ganti musik balik ke menu
                        pygame.mixer.music.load("Envici November - Original Instrument (online-audio-converter.com) - Salin.wav")
                        pygame.mixer.music.play(-1)
                    
                    for i, slot_rect in enumerate(slots):
                        if slot_rect.collidepoint(mouse_pos):
                            game_state.save_slots[i] = {
                                "name": game_state.player_name,
                                "score": 0,
                                "weapon": game_state.selected_weapon,
                                "difficulty": game_state.difficulty,
                                "stage": game_state.stage
                            }
                            game_state.save_data()
                            game_state.exit_menu = False
                            game_state.main_menu = True
                            game_state.paused = False

        # Game logic
        if game_state.playing and not game_state.paused and not game_state.game_over:
            handle_game_events(game_state, dt)
            update_game_state(game_state, dt)

        # Update slash charge time
        if game_state.slash_charging:
            game_state.slash_charge_time += dt
            if game_state.slash_charge_time >= game_state.slash_max_charge:
                game_state.slash_charge_time = game_state.slash_max_charge
                
        # Drawing
        if game_state.main_menu:
            draw_main_menu(game_state)
        elif game_state.difficulty_menu:
            draw_difficulty_menu(game_state)
        elif game_state.load_menu:
            draw_load_menu(game_state)
        elif game_state.game_over:
            draw_game_screen(game_state, dt)
            draw_game_over(game_state)
        elif game_state.playing:
            draw_game_screen(game_state, dt)
        elif game_state.exit_menu:
            draw_game_screen(game_state, dt)
            draw_exit_menu(game_state)

        # Cursor blinking update
        if game_state.active_input:
            game_state.cursor_timer += dt
            if game_state.cursor_timer >= game_state.cursor_blink_speed:
                game_state.cursor_visible = not game_state.cursor_visible
                game_state.cursor_timer = 0

        pygame.display.flip()
    
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()