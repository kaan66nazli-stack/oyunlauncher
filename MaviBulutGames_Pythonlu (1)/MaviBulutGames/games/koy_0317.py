# KÖY: 03.17 — Tek oyunculu psikolojik korku prototipi
# Gereksinim: pip install pygame
# Çalıştırma: python Koy_0317.py
#
# SİNSİ ÇOCUK 3D motorundan uyarlanan temel:
# - Pygame ana döngüsü ve 960x600 pencere
# - 66 derece görüş açılı raycasting / DDA duvar taraması
# - Derinlik tamponu ile billboard düşman çizimi
# Bu sürüm bağımsız prototiptir; eski oyunun dosyasını değiştirmez.

import math
import random
import json
import os
import sys
from collections import deque

import pygame

W, H = 960, 600
NRAY = 320
COLW = W // NRAY
FOV = math.radians(66)
SAVE_FILE = "koy_0317_save.json"

pygame.init()
try:
    pygame.mixer.init(22050, -16, 1, 512)
    SOUND_OK = True
except pygame.error:
    SOUND_OK = False

screen = pygame.display.set_mode((W, H), pygame.SCALED)
pygame.display.set_caption("KÖY: 03.17")
clock = pygame.time.Clock()
FONT = pygame.font.Font(None, 25)
BIG = pygame.font.Font(None, 76)
MID = pygame.font.Font(None, 38)
TINY = pygame.font.Font(None, 20)

# # = duvar, . = yol, H = ev, S = okul, W = çeşme, C = mezarlık,
# F = orman, M = cami çevresi, B = sığınak girişi
MAP = [
"############################",
"#....H.....#.......S.......#",
"#..........#...............#",
"#..####....#....#####......#",
"#..#..#.........#...#.......#",
"#..#..####..#####...#...C...#",
"#..#...............##.......#",
"#..######....###.............#",
"#.............#..............#",
"#..W..........#....M.........#",
"#.............#..............#",
"#####..########....#####......#",
"#..............B..............#",
"#....F.........................#",
"#..............####............#",
"#..............#..#.............#",
"#..............#..#.............#",
"#..............####.............#",
"##############################",
]
# Pad rows to equal width; map bounds are treated as walls.
MW = max(map(len, MAP))
MAP = [row.ljust(MW, "#") for row in MAP]
MH = len(MAP)

WALL_COLORS = {
    "#": (53, 54, 58), "H": (65, 52, 45), "S": (48, 54, 60),
    "W": (52, 67, 70), "C": (54, 58, 54), "F": (31, 49, 37),
    "M": (48, 49, 58), "B": (55, 48, 48)
}
LANDMARKS = {
    "H": ("Eski Köy Evi", "Evdeki masanın üzerinde eski bir defter olmalı."),
    "S": ("Terk Edilmiş Okul", "Tahtada silinmiş bir tarih var: 17 Ekim."),
    "W": ("Eski Çeşme", "Suyun altında metal bir anahtar parlıyor."),
    "C": ("Mezarlık", "Taşlardan birinde kendi doğum tarihin yazıyor."),
    "F": ("Orman Yolu", "Ağaçların arasında uzun bir gölge kıpırdıyor."),
    "M": ("Cami Meydanı", "Hoparlörden kendi sesin duyuluyor."),
    "B": ("Yeraltı Sığınağı", "Kapıda beş haneli bir kilit var.")
}
START = (2.5, 2.5, 0.0)
PLAYER_RADIUS = 0.19
zbuf = [999.0] * NRAY

def draw_text(surf, text, font, color, pos, center=True):
    img = font.render(str(text), True, color)
    rect = img.get_rect(center=pos) if center else img.get_rect(topleft=pos)
    surf.blit(img, rect)

def cell(x, y):
    ix, iy = int(x), int(y)
    if ix < 0 or iy < 0 or ix >= MW or iy >= MH:
        return "#"
    return MAP[iy][ix]

def walkable(x, y, radius=PLAYER_RADIUS):
    return all(cell(xx, yy) == "." for xx in (x-radius, x+radius)
               for yy in (y-radius, y+radius))

def line_clear(x1, y1, x2, y2):
    dist = math.hypot(x2-x1, y2-y1)
    steps = max(1, int(dist / 0.12))
    for i in range(1, steps):
        t = i / steps
        if cell(x1+(x2-x1)*t, y1+(y2-y1)*t) != ".":
            return False
    return True

def shortest_path(start, goal):
    start, goal = (int(start[0]), int(start[1])), (int(goal[0]), int(goal[1]))
    q = deque([start])
    prev = {start: None}
    while q:
        p = q.popleft()
        if p == goal:
            break
        for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
            n = (p[0]+dx, p[1]+dy)
            if n not in prev and cell(n[0]+0.5, n[1]+0.5) == ".":
                prev[n] = p
                q.append(n)
    if goal not in prev:
        return []
    path, p = [], goal
    while p != start:
        path.append((p[0]+0.5, p[1]+0.5))
        p = prev[p]
    return list(reversed(path))

def make_gradient():
    s = pygame.Surface((W,H))
    for y in range(H):
        if y < H//2:
            k = y/(H//2)
            col = (int(8+7*k), int(9+8*k), int(15+10*k))
        else:
            k = (y-H//2)/(H//2)
            col = (int(12+17*k), int(12+14*k), int(13+10*k))
        pygame.draw.line(s, col, (0,y), (W,y))
    return s
BACKGROUND = make_gradient()
DARK = pygame.Surface((W,H), pygame.SRCALPHA)
VIGNETTE = pygame.Surface((W,H), pygame.SRCALPHA)
for yy in range(0, H, 4):
    for xx in range(0, W, 4):
        d = math.sqrt(((xx-W/2)/(W/2))**2 + ((yy-H/2)/(H/2))**2)
        alpha = int(max(0, min(170, (d-0.45)*120)))
        pygame.draw.rect(VIGNETTE, (0,0,0,alpha), (xx,yy,4,4))

def raycast(px, py, angle, flashlight=True):
    screen.blit(BACKGROUND, (0,0))
    dx, dy = math.cos(angle), math.sin(angle)
    plane_x, plane_y = -dy*math.tan(FOV/2), dx*math.tan(FOV/2)
    horizon = H//2
    for i in range(NRAY):
        camera_x = 2*i/NRAY - 1
        rx, ry = dx + plane_x*camera_x, dy + plane_y*camera_x
        mx, my = int(px), int(py)
        ddx = abs(1/rx) if rx else 1e30
        ddy = abs(1/ry) if ry else 1e30
        if rx < 0: sx, side_x = -1, (px-mx)*ddx
        else: sx, side_x = 1, (mx+1-px)*ddx
        if ry < 0: sy, side_y = -1, (py-my)*ddy
        else: sy, side_y = 1, (my+1-py)*ddy
        side = 0
        for _ in range(100):
            if side_x < side_y:
                side_x += ddx; mx += sx; side = 0
            else:
                side_y += ddy; my += sy; side = 1
            c = cell(mx+0.1, my+0.1)
            if c != ".": break
        dist = max(0.05, (side_x-ddx) if side == 0 else (side_y-ddy))
        zbuf[i] = dist
        wall_h = min(1500, int(H/dist))
        top = horizon-wall_h//2
        hit = (py+dist*ry) if side == 0 else (px+dist*rx)
        tex = hit-math.floor(hit)
        shade = 1/(1+dist*dist*0.12)
        # Fenerin merkezde daha güçlü aydınlatması
        beam = 0.28 + 0.72*(1-abs(camera_x)) if flashlight else 0.18
        shade *= beam
        if side: shade *= 0.72
        base = WALL_COLORS.get(c, (50,50,55))
        stripe = 0.86 if int(tex*9)%2 else 1.0
        col = tuple(max(0,min(255,int(v*shade*stripe))) for v in base)
        pygame.draw.rect(screen, col, (i*COLW, top, COLW+1, wall_h))
        # Duvarın dibinde karanlık bant
        pygame.draw.rect(screen, tuple(int(v*0.45) for v in col),
                         (i*COLW, top+int(wall_h*0.92), COLW+1, max(1,int(wall_h*0.08))))

def shadow_sprite(x, y, px, py, angle, pulse=0):
    dx, dy = x-px, y-py
    ca, sa = math.cos(angle), math.sin(angle)
    plane_x, plane_y = -sa*math.tan(FOV/2), ca*math.tan(FOV/2)
    inv = 1/(plane_x*sa-ca*plane_y)
    tx = inv*(sa*dx-ca*dy)
    ty = inv*(-plane_y*dx+plane_x*dy)
    if ty <= 0.15: return
    sx = int((NRAY/2)*(1+tx/ty)*COLW)
    height = int(min(H/ty*1.15, 1100))
    width = max(8, height//4)
    top = H//2-height//2
    left = sx-width//2
    # İnce, uzun, yüzsüz gölge silueti
    sprite = pygame.Surface((width+20,height+12), pygame.SRCALPHA)
    cx = (width+20)//2
    wobble = math.sin(pulse*3)*2
    pygame.draw.ellipse(sprite,(2,2,5,235),(cx-width*0.28,0,width*0.56,height*0.24))
    pygame.draw.polygon(sprite,(3,3,7,245),[
        (cx-width*0.22,height*0.18),(cx+width*0.22,height*0.18),
        (cx+width*0.45,height*0.82),(cx+width*0.15,height*0.98),
        (cx-width*0.18,height*0.98),(cx-width*0.42,height*0.82)])
    pygame.draw.line(sprite,(2,2,5,245),(cx-width*0.2,height*0.28),
                     (int(cx-width*0.72+wobble),height*0.78),max(2,width//5))
    pygame.draw.line(sprite,(2,2,5,245),(cx+width*0.2,height*0.28),
                     (int(cx+width*0.72-wobble),height*0.78),max(2,width//5))
    # Derinlik tamponu: sprite duvarın arkasındaysa çizme
    ray = max(0,min(NRAY-1,sx//COLW))
    if ty < zbuf[ray]:
        sprite.set_alpha(max(35,min(255,int(255/(1+ty*0.22)))))
        screen.blit(sprite,(left-10,top))

def load_save():
    if not os.path.exists(SAVE_FILE):
        return {"notes": [], "keys": False, "ending": None}
    try:
        with open(SAVE_FILE,"r",encoding="utf-8") as f:
            d=json.load(f)
        return {"notes":d.get("notes",[]),"keys":d.get("keys",False),"ending":d.get("ending")}
    except (OSError, ValueError):
        return {"notes":[],"keys":False,"ending":None}

def save_game(data):
    try:
        with open(SAVE_FILE,"w",encoding="utf-8") as f:
            json.dump(data,f,ensure_ascii=False,indent=2)
    except OSError:
        pass

class Game:
    def __init__(self):
        self.x,self.y,self.angle=START
        self.state="title"
        self.flash_battery=100.0
        self.sanity=100.0
        self.shadow_x,self.shadow_y=23.5,13.5
        self.shadow_path=[]
        self.shadow_timer=0
        self.time=0
        self.message="WASD hareket | Fare bakış | E etkileşim | F fener | SHIFT koş"
        self.message_t=8
        self.story=""
        self.story_t=0
        self.save=load_save()
        self.near=None
        self.ending=None
        self.phone=False
        self.keypad=""
        self.last_whisper=0
        self.footstep=0
        self.mouse_locked=False
        self.milestones=set(self.save["notes"])
        self.intro_lines=[
            "KÖYÜN DIŞINDA SAAT 03.17",
            "Telefonun çekmiyor. Köyün ışıkları sönmüş.",
            "Eve git. Ama arkana bakma."
        ]
        self.intro_index=0

    def say(self, text, duration=3.5):
        self.message=text
        self.message_t=duration

    def story_show(self, text, duration=5):
        self.story=text
        self.story_t=duration

    def move(self, dx, dy):
        nx=self.x+dx
        if walkable(nx,self.y): self.x=nx
        ny=self.y+dy
        if walkable(self.x,ny): self.y=ny

    def nearest_landmark(self):
        best=None
        for yy,row in enumerate(MAP):
            for xx,c in enumerate(row):
                if c in LANDMARKS:
                    d=math.hypot(self.x-(xx+0.5),self.y-(yy+0.5))
                    if d<1.25 and (best is None or d<best[0]):
                        best=(d,c,xx,yy)
        return best

    def interact(self):
        near=self.nearest_landmark()
        if not near:
            if self.x>20 and self.y>11 and not self.save["keys"]:
                self.say("Sığınağın kapısı kilitli. Beş ipucunu bulmalısın.")
            else:
                self.say("Burada etkileşime geçilecek bir şey yok.")
            return
        _,c,xx,yy=near
        if c=="H":
            if "defter" not in self.save["notes"]:
                self.save["notes"].append("defter")
                save_game(self.save)
                self.story_show("DEFTER — “O gece köyde 27 kişi vardı. Sabah olduğunda 26 kişi kaldık.”")
                self.sanity=max(0,self.sanity-5)
            else: self.say("Defterde başka okunacak bir şey kalmamış.")
        elif c=="S":
            if "tarih" not in self.save["notes"]:
                self.save["notes"].append("tarih"); save_game(self.save)
                self.story_show("TAHTA — 17 EKİM 1998. Altında senin el yazınla: “Beni burada bırakmayın.”")
                self.sanity=max(0,self.sanity-7)
            else: self.say("Tahtadaki yazı artık silinmiş.")
        elif c=="W":
            if "çeşme" not in self.save["notes"]:
                self.save["notes"].append("çeşme"); save_game(self.save)
                self.save["keys"]=True; save_game(self.save)
                self.story_show("ÇEŞMENİN İÇİNDEN BİR ANAHTAR ÇIKTI. Suyun içinden biri fısıldadı: “Geç kaldın.”")
                self.sanity=max(0,self.sanity-9)
            else: self.say("Çeşmenin suyu durmuş.")
        elif c=="C":
            if "mezar" not in self.save["notes"]:
                self.save["notes"].append("mezar"); save_game(self.save)
                self.story_show("MEZAR TAŞI — İSİM YOK. Yalnızca senin bugünkü tarihin yazıyor.")
                self.sanity=max(0,self.sanity-12)
            else: self.say("Mezarlıkta rüzgârdan başka ses yok.")
        elif c=="F":
            self.say("Ağaçların arasındaki karaltı senden daha uzun. Bir anlığına yok oldu.")
            self.sanity=max(0,self.sanity-3)
        elif c=="M":
            if "hoparlör" not in self.save["notes"]:
                self.save["notes"].append("hoparlör"); save_game(self.save)
                self.story_show("HOPARLÖR: “Kaan... Eve dön. Sen zaten hiç ayrılmadın.”")
                self.sanity=max(0,self.sanity-10)
            else: self.say("Hoparlörden yalnızca cızırtı geliyor.")
        elif c=="B":
            self.keypad=""
            self.state="keypad"
            self.say("Sığınak kilidi: beş haneli kodu gir. (1-5 tuşları)")

    def update_shadow(self,dt):
        # Gölge her zaman oyuncunun tam önünde belirmez; bazen yolunu keser.
        self.shadow_timer-=dt
        dist=math.hypot(self.x-self.shadow_x,self.y-self.shadow_y)
        if self.shadow_timer<=0:
            self.shadow_timer=random.uniform(4,8)
            # Görüş dışındaki erişilebilir boş bir kare seç
            candidates=[]
            for _ in range(60):
                xx=random.randint(1,MW-2)+0.5
                yy=random.randint(1,MH-2)+0.5
                if cell(xx,yy)=="." and 4.5<math.hypot(self.x-xx,self.y-yy)<9:
                    if not line_clear(self.x,self.y,xx,yy):
                        candidates.append((xx,yy))
            if candidates:
                self.shadow_x,self.shadow_y=random.choice(candidates)
                self.shadow_path=[]
        # Yavaşça oyuncuya yaklaşır; duvarların içinden geçmez.
        if dist<10:
            if not self.shadow_path:
                self.shadow_path=shortest_path((self.shadow_x,self.shadow_y),(self.x,self.y))
            if self.shadow_path:
                tx,ty=self.shadow_path[0]
                vx,vy=tx-self.shadow_x,ty-self.shadow_y
                d=math.hypot(vx,vy)
                step=0.52*dt
                if d<step:
                    self.shadow_x,self.shadow_y=tx,ty
                    self.shadow_path.pop(0)
                elif d:
                    self.shadow_x+=vx/d*step
                    self.shadow_y+=vy/d*step
        # Yakınlık akıl sağlığını düşürür
        dist=math.hypot(self.x-self.shadow_x,self.y-self.shadow_y)
        if dist<7:
            self.sanity=max(0,self.sanity-dt*(7-dist)*0.8)
        if dist<0.9:
            self.end_game("KAYIP SON")

    def get_ending(self):
        n=len(self.save["notes"])
        if self.sanity>65 and n>=5: return "GERÇEK SON"
        if self.save["keys"] and self.sanity>35: return "KAÇIŞ SONU"
        if self.sanity<=20: return "KAYIP SON"
        if n<3: return "YARIM KALAN SON"
        return "DÖNGÜ SONU"

    def end_game(self,title):
        self.ending=title
        self.state="ending"
        self.save["ending"]=title
        save_game(self.save)

    def update(self,dt):
        self.time+=dt
        self.message_t=max(0,self.message_t-dt)
        self.story_t=max(0,self.story_t-dt)
        if self.state!="game": return
        keys=pygame.key.get_pressed()
        fast=keys[pygame.K_LSHIFT] or keys[pygame.K_RSHIFT]
        speed=(3.0 if fast else 1.85)*dt
        forward=(keys[pygame.K_w] or keys[pygame.K_UP])-(keys[pygame.K_s] or keys[pygame.K_DOWN])
        side=keys[pygame.K_d]-keys[pygame.K_a]
        vx=math.cos(self.angle)*forward-math.sin(self.angle)*side
        vy=math.sin(self.angle)*forward+math.cos(self.angle)*side
        length=math.hypot(vx,vy)
        if length:
            self.move(vx/length*speed,vy/length*speed)
            self.footstep-=dt
            if self.footstep<=0:
                self.footstep=0.38 if fast else 0.62
                if SOUND_OK:
                    # kısa, düşük sesli ayak sesi
                    pass
        if keys[pygame.K_f] and self.flash_battery>0:
            self.flash_battery=max(0,self.flash_battery-dt*2.1)
        self.update_shadow(dt)
        self.last_whisper-=dt
        if self.last_whisper<=0:
            self.last_whisper=random.uniform(12,22)
            if random.random()<0.55:
                self.story_show("“" + random.choice(["Buradayım.","Seni gördüm.","Eve dön.","Arkana bakma."]) + "”",2.4)
                self.sanity=max(0,self.sanity-1.5)
        if self.sanity<=0:
            self.end_game("KAYIP SON")

    def draw(self):
        if self.state in ("title","intro","ending","keypad"):
            screen.fill((5,5,9))
            if self.state=="title":
                draw_text(screen,"KÖY: 03.17",BIG,(185,185,195),(W//2,170))
                draw_text(screen,"BİR ANADOLU KÖYÜNDE PSİKOLOJİK KORKU",FONT,(130,130,145),(W//2,235))
                draw_text(screen,"ENTER — YENİ OYUN / DEVAM",MID,(220,220,225),(W//2,365))
                draw_text(screen,"WASD: hareket   Fare: bakış   E: etkileşim   F: fener   SHIFT: koş",TINY,(115,115,125),(W//2,430))
                draw_text(screen,"Tek oyunculu hikâye prototipi • 5 farklı final",TINY,(90,90,100),(W//2,470))
            elif self.state=="intro":
                draw_text(screen,self.intro_lines[self.intro_index],MID,(220,220,225),(W//2,H//2))
                draw_text(screen,"DEVAM — ENTER",FONT,(130,130,140),(W//2,H-90))
            elif self.state=="keypad":
                draw_text(screen,"SIĞINAK KİLİDİ",BIG,(190,190,200),(W//2,170))
                draw_text(screen,"KOD: "+("•"*len(self.keypad)),MID,(220,220,220),(W//2,280))
                draw_text(screen,"1-5 tuşlarıyla kodu gir | ENTER onayla | ESC geri",FONT,(140,140,150),(W//2,365))
            else:
                draw_text(screen,self.ending or "SON",BIG,(190,35,45),(W//2,190))
                draw_text(screen, "Bulduğun not: %d/5" % len(self.save["notes"]),MID,(210,210,215),(W//2,280))
                draw_text(screen,"R — Yeniden başla    ESC — Menü",FONT,(150,150,160),(W//2,380))
            return

        f_on=pygame.key.get_pressed()[pygame.K_f] and self.flash_battery>0
        raycast(self.x,self.y,self.angle,f_on)
        pulse=self.time
        shadow_sprite(self.shadow_x,self.shadow_y,self.x,self.y,self.angle,pulse)
        # Gölgeyi fark ettiğinde ekranın kenarları daha çok kararır.
        screen.blit(VIGNETTE,(0,0))
        if not f_on:
            shade=pygame.Surface((W,H),pygame.SRCALPHA); shade.fill((0,0,0,75)); screen.blit(shade,(0,0))
        near=self.nearest_landmark()
        if near:
            label=LANDMARKS[near[1]][0]
            draw_text(screen,"E — "+label,FONT,(225,220,205),(W//2,H-80))
        draw_text(screen,"FENER %d%%" % int(self.flash_battery),TINY,(190,190,180),(18,18),False)
        draw_text(screen,"AKIL %d%%" % int(self.sanity),TINY,(190,175,180),(18,40),False)
        draw_text(screen,"NOTLAR %d/5" % len(self.save["notes"]),TINY,(190,190,180),(18,62),False)
        draw_text(screen,"03:17",FONT,(200,185,175),(W-65,22))
        pygame.draw.circle(screen,(220,220,210),(W//2,H//2),2)
        if self.message_t>0:
            draw_text(screen,self.message,FONT,(230,225,210),(W//2, H-35))
        if self.story_t>0:
            panel=pygame.Surface((W-100,100),pygame.SRCALPHA); panel.fill((0,0,0,205))
            screen.blit(panel,(50,H-155))
            draw_text(screen,self.story,MID,(230,225,215),(W//2,H-105))
        if self.sanity<35:
            # Görsel gerçeklik bozulması: ince, seyrek yatay parazit çizgileri
            for _ in range(5):
                yy=random.randint(0,H-1)
                pygame.draw.line(screen,(35,28,34),(0,yy),(W,yy),1)

game=Game()

def lock_mouse(on):
    pygame.event.set_grab(on)
    pygame.mouse.set_visible(not on)
    pygame.mouse.get_rel()

def reset_game():
    global game
    game=Game()
    game.state="intro"
    lock_mouse(False)

running=True
while running:
    dt=min(0.05,clock.tick(60)/1000)
    for event in pygame.event.get():
        if event.type==pygame.QUIT:
            running=False
        elif game.state=="title":
            if event.type==pygame.KEYDOWN and event.key==pygame.K_RETURN:
                if game.save["notes"]:
                    game.state="game"
                    lock_mouse(True)
                    game.say("Tekrar hoş geldin. Köy seni bekliyordu.",4)
                else:
                    game.state="intro"
        elif game.state=="intro":
            if event.type==pygame.KEYDOWN and event.key==pygame.K_RETURN:
                game.intro_index+=1
                if game.intro_index>=len(game.intro_lines):
                    game.state="game"; lock_mouse(True)
                    game.say("Saat 03.17. Köye hoş geldin.",4)
        elif game.state=="game":
            if event.type==pygame.KEYDOWN:
                if event.key==pygame.K_ESCAPE:
                    game.state="pause"; lock_mouse(False)
                elif event.key==pygame.K_e:
                    game.interact()
                elif event.key==pygame.K_f and game.flash_battery<=0:
                    game.say("Fenerin pili bitmiş.")
            elif event.type==pygame.MOUSEMOTION:
                game.angle+=event.rel[0]*0.003
        elif game.state=="pause":
            if event.type==pygame.KEYDOWN:
                if event.key==pygame.K_ESCAPE:
                    game.state="game"; lock_mouse(True)
                elif event.key==pygame.K_m:
                    game.state="title"
        elif game.state=="keypad":
            if event.type==pygame.KEYDOWN:
                if event.key==pygame.K_ESCAPE:
                    game.state="game"
                elif pygame.K_0 <= event.key <= pygame.K_9 and len(game.keypad)<5:
                    game.keypad+=str(event.key-pygame.K_0)
                elif event.key==pygame.K_BACKSPACE:
                    game.keypad=game.keypad[:-1]
                elif event.key==pygame.K_RETURN:
                    # Kod, köydeki beş ipucunun sırasından çıkarılıyor.
                    if game.keypad=="03175" and game.save["keys"]:
                        game.end_game(game.get_ending())
                    else:
                        game.say("Yanlış kod. Sığınağın içinden üç kez vuruldu.",3)
                        game.sanity=max(0,game.sanity-8)
                        game.state="game"
        elif game.state=="ending":
            if event.type==pygame.KEYDOWN:
                if event.key==pygame.K_r:
                    try: os.remove(SAVE_FILE)
                    except OSError: pass
                    reset_game()
                elif event.key==pygame.K_ESCAPE:
                    game.state="title"
        elif game.state=="pause":
            pass

    if game.state=="pause":
        game.draw()
        overlay=pygame.Surface((W,H),pygame.SRCALPHA); overlay.fill((0,0,0,175)); screen.blit(overlay,(0,0))
        draw_text(screen,"DURAKLATILDI",BIG,(220,220,225),(W//2,245))
        draw_text(screen,"ESC — Devam    M — Ana Menü",MID,(160,160,170),(W//2,330))
    else:
        game.update(dt)
        game.draw()
    pygame.display.flip()

pygame.quit()
sys.exit()
