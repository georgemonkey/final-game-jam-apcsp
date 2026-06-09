import pygame
import random
import math
import sys

pygame.init()

WIDTH, HEIGHT = 1280, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("assemble the sun")
clock = pygame.time.Clock()


WHITE = (255, 255, 255)
BLACK = (8, 8, 14)          
SPACE_DUST = (50, 55, 70)   
EARTH_BLUE = (0, 160, 255)  
SUN_ORANGE = (255, 90, 0)   
NEON_PURPLE = (180, 50, 255) 
YELLOW = (255, 240, 100)    
RED = (255, 30, 70)         

GRAVITY = 0.6               
camera_shake = 0
particles = []

class Particle:
    def __init__(self, x, y, color, vx=None, vy=None):
        self.x = x
        self.y = y
        self.vx = vx if vx is not None else random.uniform(-3, 3)
        self.vy = vy if vy is not None else random.uniform(-3, 3)
        self.life = random.randint(15, 30)
        self.color = color

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.01
        self.life -= 1

    def draw(self, surf, cx):
        if self.life > 0:
            pygame.draw.circle(
                surf,
                self.color,
                (int(self.x - cx), int(self.y)),
                max(1, self.life // 8)
            )

class Player:
    def __init__(self):
        self.rect = pygame.Rect(150, 500, 28, 38)
        self.vx = 0
        self.vy = 0
        self.grounded = False
        self.jumps = 2
        self.dashes = 1
        self.grapple = None

    def update(self, platforms):
        keys = pygame.key.get_pressed()
        accel = 0.5

        if keys[pygame.K_a]:
            self.vx -= accel * (1.7 if self.grapple else 1.0)
        if keys[pygame.K_d]:
            self.vx += accel * (1.7 if self.grapple else 1.0)

        if self.grapple:
            self.vx *= 0.985  
            self.vy *= 0.985
        else:
            self.vx *= 0.93   

        if self.grapple:
            gx, gy = self.grapple
            dx = gx - self.rect.centerx
            dy = gy - self.rect.centery
            dist = math.hypot(dx, dy)
            
            if dist > 20:
                pull_force = 0.95
                self.vx += (dx / dist) * pull_force
                self.vy += (dy / dist) * pull_force
                
                if random.random() < 0.2:
                    particles.append(Particle(self.rect.centerx, self.rect.centery, EARTH_BLUE, -self.vx*0.2, -self.vy*0.2))

        self.vy += GRAVITY

        # X Collision
        self.rect.x += self.vx
        for p, col, p_type in platforms:
            if self.rect.colliderect(p):
                if self.vx > 0:
                    self.rect.right = p.left
                else:
                    self.rect.left = p.right
                self.vx = 0

        self.grounded = False

        # Y Collision
        self.rect.y += self.vy
        for p, col, p_type in platforms:
            if self.rect.colliderect(p):
                if self.vy > 0:
                    self.rect.bottom = p.top
                    self.vy = 0
                    self.grounded = True
                    self.jumps = 2
                    self.dashes = 1
                else:
                    self.rect.top = p.bottom
                    self.vy = 0

def generate_solar_system():
    plats = []
    hazards = []
    shards = []
    
    # 1. Cosmic Ceiling Barrier
    plats.append((pygame.Rect(-1000, -40, 35000, 40), SPACE_DUST, "normal"))
    
    # 2. Earth Starting Sector
    plats.append((pygame.Rect(0, 620, 700, 100), EARTH_BLUE, "normal"))
    plats.append((pygame.Rect(450, 450, 200, 25), EARTH_BLUE, "normal"))
    
    # 3. Massive Deep Space Gauntlet
    x = 950
    current_y = 500
    
    for i in range(75):
        factor = i / 75.0
        current_y += random.randint(-120, 120)  
        current_y = max(180, min(current_y, 560))
        
        w = random.randint(120, 220) - int(factor * 45)
        w = max(50, w)
        
        r = int(50 + factor * 180)
        g = int(60 - factor * 30)
        b = int(80 - factor * 50)
        col = (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)))
        
        plats.append((pygame.Rect(x, current_y, w, 25), col, "normal"))
        
        # Space Hazards
        if i > 5 and random.random() < 0.45:
            hx = x - random.randint(60, 140)
            hy = current_y + random.randint(-100, 100)
            hy = max(100, min(hy, 600))
            hw = random.randint(35, 65)
            hh = random.randint(35, 65)
            hazards.append(pygame.Rect(hx, hy, hw, hh))
            
        # Star Shards
        if random.random() < 0.35:
            sx = x + (w // 2) + random.randint(-40, 40)
            sy = current_y - random.randint(60, 160)
            shards.append(pygame.Rect(sx, sy, 22, 22)) # Slightly larger render asset
            
        x += random.randint(250, 390) + int(factor * 80)
        
    # 4. The Core Forge
    sun_zone_start = x
    plats.append((pygame.Rect(sun_zone_start, 600, 1200, 120), SUN_ORANGE, "normal"))
    plats.append((pygame.Rect(sun_zone_start + 400, 420, 300, 25), SUN_ORANGE, "normal"))
    
    hazards.append(pygame.Rect(sun_zone_start + 250, 250, 50, 350))
    
    fragment = pygame.Rect(sun_zone_start + 550, 320, 45, 45)
    exitdoor = pygame.Rect(80, 530, 60, 90)
    
    return plats, hazards, shards, fragment, exitdoor

def reset_game():
    global player, platforms, hazards, shards, fragment, exitdoor, phase, sun_x, particles, shards_collected
    player = Player()
    platforms, hazards, shards, fragment, exitdoor = generate_solar_system()
    phase = "explore"
    sun_x = -1500
    particles = []
    shards_collected = 0 # Resets active run metrics, bank remains completely untouched

# Initialize Global Trackers
shards_collected = 0
total_shards_bank = 0 # Persistent Bank across all lifetimes
player = Player()
platforms, hazards, shards, fragment, exitdoor = generate_solar_system()
phase = "explore"
sun_x = -1500
font = pygame.font.SysFont(None, 36)

stars = [(random.randint(0, WIDTH), random.randint(0, HEIGHT), random.uniform(0.5, 2.5)) for _ in range(120)]

running = True
while running:
    dt = clock.tick(60)
    camx = player.rect.centerx - WIDTH // 2

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                if player.jumps > 0:
                    player.vy = -11.0  
                    player.jumps -= 1
                    for _ in range(8):
                        particles.append(Particle(player.rect.centerx, player.rect.bottom, WHITE))

            if event.key == pygame.K_LSHIFT:
                if player.dashes > 0:
                    direction = 1
                    if pygame.key.get_pressed()[pygame.K_a]:
                        direction = -1
                    player.vx = 13 * direction  
                    player.vy = -1.0
                    player.dashes -= 1
                    camera_shake = 8
                    for _ in range(15):
                        particles.append(Particle(player.rect.centerx, player.rect.centery, YELLOW))

            if event.key == pygame.K_r:
                reset_game()

        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1: 
                mx, my = pygame.mouse.get_pos()
                player.grapple = (mx + camx, my)
                camera_shake = 3

        if event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:
                player.grapple = None

    player.update(platforms)


    if player.rect.y > HEIGHT + 40:
        camera_shake = 15
        reset_game()

   
    for h in hazards:
        if player.rect.colliderect(h):
            camera_shake = 20
            reset_game()

   
    for s in shards[:]:
        distance = math.hypot(player.rect.centerx - s.centerx, player.rect.centery - s.centery)
        if distance < 48:
            shards.remove(s)
            shards_collected += 1
            total_shards_bank += 1 
            player.dashes = 1  
            camera_shake = 4
            for _ in range(15):
                particles.append(Particle(s.centerx, s.centery, YELLOW))


    if phase == "explore":
        if player.rect.colliderect(fragment):
            phase = "escape"
            camera_shake = 30
            for _ in range(100):
                particles.append(Particle(fragment.centerx, fragment.centery, YELLOW))
    else:
        sun_x += 3.6
        if player.rect.left < sun_x:
            camera_shake = 25
            reset_game()

        if player.rect.colliderect(exitdoor):
            reset_game()

    for p in particles[:]:
        p.update()
        if p.life <= 0:
            particles.remove(p)


    screen.fill(BLACK)
    
    for star in stars:
        sx = int(star[0] - (camx * (star[2] * 0.05))) % WIDTH
        pygame.draw.circle(screen, (130, 140, 180), (sx, star[1]), int(star[2] // 1.5))

    shake_x = random.randint(-int(camera_shake), int(camera_shake)) if camera_shake > 0 else 0
    shake_y = random.randint(-int(camera_shake), int(camera_shake)) if camera_shake > 0 else 0
    if camera_shake > 0:
        camera_shake *= 0.88

    world = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)


    for p, col, p_type in platforms:
        pygame.draw.rect(world, col, pygame.Rect(p.x - camx, p.y, p.w, p.h), 0, 4)

    for h in hazards:
        pygame.draw.rect(world, RED, pygame.Rect(h.x - camx, h.y, h.w, h.h), 0, 6)
        if random.random() < 0.03:
            particles.append(Particle(random.randint(h.left, h.right), random.randint(h.top, h.bottom), RED, 0, -1))


    for s in shards:
        pygame.draw.rect(world, YELLOW, pygame.Rect(s.x - camx, s.y, s.w, s.h), 0, 4)

    if phase == "explore":
        pygame.draw.rect(world, YELLOW, pygame.Rect(fragment.x - camx, fragment.y, fragment.w, fragment.h), 0, 8)
        if random.random() < 0.3:
            particles.append(Particle(fragment.centerx, fragment.centery, SUN_ORANGE))


    pygame.draw.rect(world, NEON_PURPLE, pygame.Rect(exitdoor.x - camx, exitdoor.y, exitdoor.w, exitdoor.h), 0, 12)

    if phase == "escape":
        pygame.draw.rect(world, (200, 30, 0), pygame.Rect(sun_x - camx - 3000, 0, 3000, HEIGHT))
        pygame.draw.rect(world, SUN_ORANGE, pygame.Rect(sun_x - camx, 0, 40, HEIGHT))


    if player.grapple:
        pygame.draw.line(
            world,
            WHITE,
            (player.rect.centerx - camx, player.rect.centery),
            (player.grapple[0] - camx, player.grapple[1]),
            2
        )
        pygame.draw.circle(world, RED, (player.grapple[0] - camx, player.grapple[1]), 5, 1)


    p_color = WHITE if player.dashes > 0 else EARTH_BLUE
    pygame.draw.rect(world, p_color, pygame.Rect(player.rect.x - camx, player.rect.y, player.rect.w, player.rect.h), 0, 6)

    for p in particles:
        p.draw(world, camx)

    screen.blit(world, (shake_x, shake_y))

    mode_text = "assemble the sun" if phase == "explore" else "escape supernova"
    mode_color = YELLOW if phase == "explore" else RED
    screen.blit(font.render(mode_text, True, mode_color), (20, 20))
    
    target_pos = fragment.x if phase == "explore" else exitdoor.x
    dist_remaining = max(0, int(abs(player.rect.centerx - target_pos) / 10))
    screen.blit(font.render(f"Distance: {dist_remaining} AU", True, WHITE), (20, 55))
    
    # Combined UI Trackers
    screen.blit(font.render(f"run shards: {shards_collected}", True, YELLOW), (20, 90))
    screen.blit(font.render(f"total shards: {total_shards_bank}", True, WHITE), (20, 125))

    pygame.display.flip()

pygame.quit()
sys.exit()