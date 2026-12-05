# -*- coding: utf-8 -*-
"""
KIYAMET MESAİSİ 3D
Sinsi Çocuk 3D'nin Pygame raycasting motoru temel alınarak hazırlanmış
oynanabilir aksiyon-komedi-korku prototipi.

Kurulum:  py -m pip install pygame
Çalıştır:  py kiy amet_mesai.py   (dosya adını kiy amet_mesai.py yapmayın)
Doğru komut: py kiyamet_mesaisi.py

Kontroller:
  Oyuncu 1: WASD hareket, fare/sol-sağ ok bakış, sol tık veya SPACE ateş,
            E etkileşim, SHIFT koş, ESC duraklat.
  Yerel 2P: Oyuncu 2 IJKL tuşlarıyla hareket eder; aynı ekranda birlikte oynar.
  Online: Menüde H ile ev sahibi ol, J ile bağlan; IP adresini yazıp ENTER.
          Online oyun aynı yerel ağ (LAN) üzerinde UDP ile çalışır.
  F1: kontroller, M: bölge değiştir (test/serbest dolaşım).
"""
import math, random, socket, threading, time, sys
import pygame

# -------------------- Ekran / motor ayarları --------------------
W, H = 960, 600
NRAY = 320
COLW = W // NRAY
FOV = math.radians(66)
FPS = 60
pygame.init()
try:
    pygame.mixer.init()
    SOUND = True
except pygame.error:
    SOUND = False
screen = pygame.display.set_mode((W, H), pygame.SCALED)
pygame.display.set_caption("KIYAMET MESAİSİ 3D")
clock = pygame.time.Clock()
font_s = pygame.font.Font(None, 24)
font_m = pygame.font.Font(None, 36)
font_l = pygame.font.Font(None, 76)
font_xl = pygame.font.Font(None, 100)

def txt(s, x, y, font=font_m, color=(245,245,245), center=True):
    surf = font.render(str(s), True, (0,0,0))
    r = surf.get_rect(center=(x+2,y+2) if center else (x+2,y+2))
    screen.blit(surf, r)
    surf2 = font.render(str(s), True, color)
    r2 = surf2.get_rect(center=(x,y) if center else (x,y))
    screen.blit(surf2, r2)

# Four connected-in-story worlds; each region has its own maze/map.
MAPS = [
("KÖY", [
"########################",
"#....#.................#",
"#....#..####....###....#",
"#.......#..#...........#",
"###.#####..####.#####..#",
"#......................#",
"#..####....##....####..#",
"#......#........#......#",
"#.####.#.######.#.####.#",
"#......#........#......#",
"#..####....##....####..#",
"#......................#",
"#....####......####....#",
"#......................#",
"#......................#",
"########################"], (2.5,13.5, -math.pi/2), (115,95,65)),
("ŞEHİR", [
"########################",
"#......................#",
"#.####..####..####.....#",
"#.#..............#.....#",
"#.#..####..####..#..##..#",
"#......................#",
"###.####......####.#####",
"#......................#",
"#..####..####..####....#",
"#......................#",
"#.####...........####..#",
"#......................#",
"#....####....####......#",
"#......................#",
"#......................#",
"########################"], (2.5,1.5,0.0), (85,100,125)),
("AVM", [
"############################",
"#..........................#",
"#..TT....#......#....TT....#",
"#..TT....#......#....TT....#",
"#........#......#..........#",
"####..####......####..####.#",
"#..........................#",
"#..SS....#......#....SS....#",
"#..SS....#......#....SS....#",
"#........#......#..........#",
"####..####......####..####.#",
"#..........................#",
"#....D................D....#",
"#..........................#",
"#..........................#",
"############################"], (2.5,1.5,0.0), (115,95,75)),
("OKUL", [
"########################",
"#..TT...##....TTTT.....#",
"#..TT...##....TTTT.....#",
"#..D........D..........#",
"####..############..####",
"#......................#",
"#..TT...##....SSS.....D#",
"#..D..........SSS......#",
"####..############..####",
"#......................#",
"#..D..####..##....BBB..#",
"#.....#..#..##....BBB..#",
"####..#..#..######..####",
"#......................#",
"#..D..........TT......D#",
"########################"], (2.5,13.5, -math.pi/2), (90,80,105))
]
# '#' wall; T/S/B/D are solid furniture, rendered with themed colors.
SOLID = set("#TSBD")
WALL_COLORS = {"#":(115,110,120), "T":(170,125,70), "S":(70,135,165),
               "B":(135,100,160), "D":(120,75,40)}
region = 0
grid = []
MW = MH = 0
floor_color = (70,55,45)
px, py, pa = 2.5, 13.5, -math.pi/2
p2x, p2y = 3.5, 13.5
health, ammo, score = 100, 36, 0
max_health, level, xp, gold, potions = 100, 1, 0, 0, 3
weapon_level, kills, quest_kills = 1, 0, 0
boss_spawned = False
weapon_cooldown = 0.0
invuln = 0.0
message, message_t = "Köy meydanına hoş geldin! Muhtar yine kayıp.", 5.0
game_state = "menu"
mode = "solo" # solo/local/host/client
running = True
mouse_locked = False
remote = None
network = None
net_role = None
net_addr = None
net_thread = None
net_lock = threading.Lock()
net_data = {"x":3.5,"y":13.5,"a":0.0,"hp":100,"fire":0}
typed_ip = ""
last_send = 0.0
enemies = []
items = []
bullets_fx = []
clock_t = 0.0

def set_message(s, t=3.0):
    global message, message_t
    message, message_t = s, t

def load_region(i):
    global region, grid, MW, MH, floor_color, px, py, pa, p2x, p2y
    region = i % len(MAPS)
    name, rows, start, floor_color = MAPS[region]
    grid = [list(r) for r in rows]
    MH, MW = len(grid), len(grid[0])
    px, py, pa = start
    p2x, p2y = px+0.7, py
    spawn_world()

def solid(x,y):
    ix,iy=int(x),int(y)
    return not (0 <= ix < MW and 0 <= iy < MH) or grid[iy][ix] in SOLID

def can_move(x,y,r=.19):
    return not (solid(x-r,y-r) or solid(x+r,y-r) or solid(x-r,y+r) or solid(x+r,y+r))

def move_player(x,y,dx,dy):
    nx=x+dx
    if can_move(nx,y): x=nx
    ny=y+dy
    if can_move(x,ny): y=ny
    return x,y

def line_clear(x1,y1,x2,y2):
    d=math.hypot(x2-x1,y2-y1)
    for k in range(1,max(2,int(d*12))):
        t=k/max(2,int(d*12))
        if solid(x1+(x2-x1)*t,y1+(y2-y1)*t): return False
    return True

def spawn_world():
    global enemies, items, boss_spawned
    enemies=[]
    boss_spawned=False
    # Mix of absurd monsters and hostile robots; each has health and a joke.
    candidates=[]
    for y,row in enumerate(grid):
        for x,c in enumerate(row):
            if c=="." and math.hypot(x+.5-px,y+.5-py)>4:
                candidates.append((x+.5,y+.5))
    random.shuffle(candidates)
    for i,(x,y) in enumerate(candidates[:9]):
        enemies.append({"x":x,"y":y,"hp": 55 + (level-1)*5 if i%2 else 75 + (level-1)*5,
                        "maxhp":55 + (level-1)*5 if i%2 else 75 + (level-1)*5,
                        "speed":random.uniform(.68,1.12),
                        "kind":i%3,"hit":0.0,"wander":random.random()*3,"boss":False})
    items=[]
    for pos,kind in zip(candidates[10:18],["ammo","med","ammo","armor","med","ammo","gold","potion"]):
        items.append({"x":pos[0],"y":pos[1],"kind":kind})

def raycast_draw():
    screen.fill((12,12,20))
    # sky/floor gradient
    for y in range(H//2):
        k=y/(H//2)
        pygame.draw.line(screen,(int(18+20*k),int(20+12*k),int(36+10*k)),(0,y),(W,y))
    pygame.draw.rect(screen,(floor_color[0]//3,floor_color[1]//3,floor_color[2]//3),(0,H//2,W,H//2))
    dx,dy=math.cos(pa),math.sin(pa)
    plx,ply=-dy*math.tan(FOV/2),dx*math.tan(FOV/2)
    zbuf=[999.0]*NRAY
    for i in range(NRAY):
        cam=2*i/NRAY-1
        rx,ry=dx+plx*cam,dy+ply*cam
        mx,my=int(px),int(py)
        ddx=abs(1/rx) if rx else 1e30
        ddy=abs(1/ry) if ry else 1e30
        sx=-1 if rx<0 else 1
        sy=-1 if ry<0 else 1
        sdx=(px-mx)*ddx if rx<0 else (mx+1-px)*ddx
        sdy=(py-my)*ddy if ry<0 else (my+1-py)*ddy
        side=0
        while True:
            if sdx<sdy:
                sdx+=ddx; mx+=sx; side=0
            else:
                sdy+=ddy; my+=sy; side=1
            if mx<0 or my<0 or mx>=MW or my>=MH:
                cell="#"; mx=max(0,min(MW-1,mx)); my=max(0,min(MH-1,my)); break
            cell=grid[my][mx]
            if cell in SOLID: break
        dist=max(.05,(sdx-ddx) if side==0 else (sdy-ddy))
        zbuf[i]=dist
        wall_h=min(H*2,int(H/dist))
        top=H//2-wall_h//2
        hit=(py+dist*ry) if side==0 else (px+dist*rx)
        frac=hit-math.floor(hit)
        shade=1/(1+dist*dist*.055)
        if side: shade*=.72
        base=WALL_COLORS.get(cell,(110,110,120))
        shade*=.9+.1*(int(frac*8)%2)
        col=tuple(max(0,min(255,int(c*shade))) for c in base)
        pygame.draw.rect(screen,col,(i*COLW,top,COLW+1,wall_h))
        pygame.draw.line(screen,tuple(c//2 for c in col),(i*COLW,top+wall_h-2),(i*COLW,top+wall_h-2))
    # Billboard sprites, sorted far to near.
    sprites=[]
    for e in enemies:
        sprites.append((math.hypot(e["x"]-px,e["y"]-py),"enemy",e))
    for it in items:
        sprites.append((math.hypot(it["x"]-px,it["y"]-py),"item",it))
    if mode=="local":
        sprites.append((math.hypot(p2x-px,p2y-py),"p2",{"x":p2x,"y":p2y}))
    if remote:
        sprites.append((math.hypot(remote[0]-px,remote[1]-py),"remote",{"x":remote[0],"y":remote[1]}))
    for dist,kind,obj in sorted(sprites,reverse=True,key=lambda a:a[0]):
        dx0,dy0=obj["x"]-px,obj["y"]-py
        inv=1/(plx*dy-dx*ply)
        tx=inv*(dy*dx0-dx*dy0)
        ty=inv*(-ply*dx0+plx*dy0)
        if ty<=.15: continue
        sx=int((NRAY/2)*(1+tx/ty)*COLW)
        size=max(4,min(500,int(H/ty*.55)))
        top=H//2-size//2
        left=sx-size//2
        colidx=max(0,min(NRAY-1,sx//COLW))
        if ty>=zbuf[colidx]: continue
        if kind=="enemy":
            c=[(100,190,70),(180,65,75),(80,170,190)][obj["kind"]]
            if obj.get("boss"): c=(185,55,210); size=min(560,int(size*1.45)); top=H//2-size//2; left=sx-size//2
            pygame.draw.ellipse(screen,(25,20,25),(left+size*.22,top+size*.08,size*.56,size*.82))
            pygame.draw.ellipse(screen,c,(left+size*.27,top+size*.10,size*.46,size*.72))
            pygame.draw.circle(screen,(255,245,160),(left+int(size*.38),top+int(size*.32)),max(2,size//14))
            pygame.draw.circle(screen,(255,245,160),(left+int(size*.62),top+int(size*.32)),max(2,size//14))
            pygame.draw.rect(screen,(20,15,15),(left+size//4,top+size*.82,size//2,5))
        elif kind=="item":
            c={"ammo":(240,190,50),"med":(60,220,100),"armor":(70,160,240),"gold":(255,205,35),"potion":(210,55,150)}[obj["kind"]]
            pygame.draw.rect(screen,c,(sx-size//4,top+size//4,size//2,size//2),border_radius=5)
            if obj["kind"]=="med":
                pygame.draw.rect(screen,(255,255,255),(sx-2,top+size//3,4,size//3))
                pygame.draw.rect(screen,(255,255,255),(sx-size//6,top+size//2-2,size//3,4))
        else:
            c=(70,170,255) if kind=="p2" else (255,180,70)
            pygame.draw.circle(screen,c,(sx,top+size//2),max(4,size//3))
            pygame.draw.circle(screen,(245,230,210),(sx,top+size//2),max(2,size//5))
    # weapon silhouette
    pygame.draw.rect(screen,(30,30,38),(W//2+70,H-130,100,130),border_radius=12)
    pygame.draw.rect(screen,(90,95,105),(W//2+92,H-160,58,75),border_radius=8)
    pygame.draw.rect(screen,(30,30,30),(W//2+111,H-185,20,45))
    # crosshair
    pygame.draw.line(screen,(255,255,255),(W//2-10,H//2),(W//2+10,H//2),2)
    pygame.draw.line(screen,(255,255,255),(W//2,H//2-10),(W//2,H//2+10),2)

def draw_hud():
    pygame.draw.rect(screen,(0,0,0),(12,12,300,92),border_radius=8)
    txt(f"SEV {level}  CAN {health}/{max_health}  MERMİ {ammo}  ALTIN {gold}",22,22,font_s,(255,255,255),False)
    txt(f"BÖLGE: {MAPS[region][0]}  |  XP: {xp}/{level*100}  |  İKSİR: {potions}",22,49,font_s,(235,205,120),False)
    txt("WASD: hareket | SPACE: ateş | E: ganimet | Q: iksir",22,76,font_s,(210,210,210),False)
    # minimap
    scale=5
    ox=W-MW*scale-18; oy=18
    pygame.draw.rect(screen,(0,0,0),(ox-3,oy-3,MW*scale+6,MH*scale+6))
    for y,row in enumerate(grid):
        for x,c in enumerate(row):
            if c in SOLID: pygame.draw.rect(screen,(105,105,120),(ox+x*scale,oy+y*scale,scale,scale))
    pygame.draw.circle(screen,(70,220,255),(int(ox+px*scale),int(oy+py*scale)),3)
    for e in enemies: pygame.draw.circle(screen,(235,70,70),(int(ox+e["x"]*scale),int(oy+e["y"]*scale)),2)
    if message_t>0:
        pygame.draw.rect(screen,(0,0,0),(W//2-280,H-55,560,38),border_radius=8)
        txt(message,W//2,H-36,font_s,(255,230,155))

def shoot():
    global ammo, score, weapon_cooldown, xp, gold, kills, quest_kills, level, max_health, weapon_level, game_state
    if ammo<=0:
        set_message("Şarjör boş! Mermi yerine çekirdek atmayı deneme.",2)
        return
    if weapon_cooldown>0:return
    ammo-=1; weapon_cooldown=.24
    # hitscan: nearest enemy in aim cone and visible
    best=None; bestd=999
    for e in enemies:
        dx,dy=e["x"]-px,e["y"]-py
        d=math.hypot(dx,dy)
        ang=math.atan2(dy,dx)
        diff=(ang-pa+math.pi)%(2*math.pi)-math.pi
        if d<bestd and abs(diff)<math.radians(7) and line_clear(px,py,e["x"],e["y"]):
            best,bestd=e,d
    if best:
        best["hp"]-=30 + (weapon_level-1)*12
        best["hit"]=.15
        if best["hp"]<=0:
            enemies.remove(best); score+=150 if best.get("boss") else 100
            kills+=1; quest_kills+=1; xp+=45 if best.get("boss") else 25; gold+=35 if best.get("boss") else random.randint(5,14)
            while xp >= level*100:
                xp-=level*100; level+=1; max_health+=15; health=max_health; set_message(f"SEVİYE ATLADIN! Seviye {level}. Canın yenilendi!",3)
            if best.get("boss"):
                set_message("BÖLGE BOSSU YIKILDI! Efsane ganimet!",3)
                items.append({"x":px+math.cos(pa)*.8,"y":py+math.sin(pa)*.8,"kind":"gold"})
            else: set_message(random.choice(["Canavar gitti! Üstünden altın düştü.","Mis gibi ganimet! Muhtar bunu vergilendirmesin.","PATATES PÜRESİ!"]),2.5)
            if best.get("boss") and not enemies: game_state="won"
        else:set_message("İsabet! Biraz daha sık.",1)
    else:
        set_message("Mermi duvara gitti. Duvar senden daha masumdu.",1.3)

def interact():
    global health,ammo,score,gold,potions,weapon_level
    for it in items[:]:
        if math.hypot(it["x"]-px,it["y"]-py)<1.0:
            if it["kind"]=="ammo": ammo+=18; set_message("+18 mermi. Cebinden çıktı, sorgulama.")
            elif it["kind"]=="med": health=min(100,health+30); set_message("+30 can. Köy sağlık ocağı hizmetinizde.")
            elif it["kind"]=="armor": health=min(max_health+30,health+35); set_message("+35 zırh/can.")
            elif it["kind"]=="gold": gold+=25; set_message("+25 altın!");
            elif it["kind"]=="potion": potions+=1; set_message("+1 iksir!")
            items.remove(it); score+=10; return
    set_message("Burada alınacak bir şey yok. Biraz ilerle bakalım.",1.5)

def update_world(dt):
    global health, invuln, weapon_cooldown, message_t, running, game_state, boss_spawned
    weapon_cooldown=max(0,weapon_cooldown-dt)
    invuln=max(0,invuln-dt)
    message_t=max(0,message_t-dt)
    for e in enemies:
        e["hit"]=max(0,e["hit"]-dt)
        d=math.hypot(px-e["x"],py-e["y"])
        if d<7 and line_clear(e["x"],e["y"],px,py):
            if d>.62:
                vx=(px-e["x"])/max(d,.01); vy=(py-e["y"])/max(d,.01)
                nx,ny=move_player(e["x"],e["y"],vx*e["speed"]*dt,vy*e["speed"]*dt)
                e["x"],e["y"]=nx,ny
            elif invuln<=0:
                health-=12; invuln=1.0
                set_message(random.choice(["Isırıldın! Bu yaratık aşı kartı taşımıyor.","Hasar aldın! Koş reis koş!","Canavar tokadı: ücretsiz ama acılı."]),1.5)
    if not enemies and not boss_spawned:
        boss_spawned=True
        candidates=[(x+.5,y+.5) for y,row in enumerate(grid) for x,c in enumerate(row) if c=="." and math.hypot(x+.5-px,y+.5-py)>5]
        if candidates:
            bx,by=random.choice(candidates)
            bhp=260 + (level-1)*35
            enemies.append({"x":bx,"y":by,"hp":bhp,"maxhp":bhp,"speed":.72,"kind":2,"hit":0.0,"wander":0.0,"boss":True})
            set_message("BOSS GELİYOR! Koca göbekli bela yaklaşıyor!",4)
    if health<=0: game_state="dead"

def network_start_host():
    global network,net_role,net_thread,net_addr
    try:
        network=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        network.bind(("",47777)); network.settimeout(.2)
        net_role="host"; net_addr=None
        set_message("Oda açıldı! Arkadaşın aynı Wi-Fi'den IP adresine bağlansın.",5)
        net_thread=threading.Thread(target=network_loop,daemon=True); net_thread.start()
    except OSError as ex:
        set_message("Ağ açılamadı: "+str(ex),4)

def network_start_client(ip):
    global network,net_role,net_addr,net_thread
    try:
        network=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        network.settimeout(.2); net_addr=(ip,47777); net_role="client"
        network.sendto(b"HELLO",(ip,47777))
        set_message("Bağlanma isteği gönderildi: "+ip,3)
        net_thread=threading.Thread(target=network_loop,daemon=True); net_thread.start()
    except OSError as ex:set_message("Bağlantı hatası: "+str(ex),4)

def network_loop():
    global remote,net_data,net_addr
    while network is not None:
        try:
            packet,addr=network.recvfrom(2048)
            if net_role=="host":
                net_addr=addr
                if packet==b"HELLO": packet=b""
            if packet:
                vals=packet.decode("ascii").split(",")
                if len(vals)>=3:
                    with net_lock: remote=(float(vals[0]),float(vals[1]),float(vals[2]))
            if net_role=="host" and net_addr:
                with net_lock:
                    payload=f"{px:.3f},{py:.3f},{pa:.3f}".encode("ascii")
                network.sendto(payload,net_addr)
        except socket.timeout:
            pass
        except (OSError,ValueError):
            break

def network_send():
    global last_send
    if network is None or net_role is None:return
    now=time.time()
    if now-last_send<.05:return
    last_send=now
    try:
        if net_role=="client":
            network.sendto(f"{px:.3f},{py:.3f},{pa:.3f}".encode("ascii"),net_addr)
        elif net_role=="host" and net_addr:
            network.sendto(f"{px:.3f},{py:.3f},{pa:.3f}".encode("ascii"),net_addr)
    except OSError:pass

def close_network():
    global network,remote,net_role
    if network:
        try:network.close()
        except OSError:pass
    network=None;remote=None;net_role=None

def menu():
    screen.fill((10,9,18))
    # animated title bars
    t=pygame.time.get_ticks()/1000
    for i in range(8):
        x=(i*151+int(t*35))%W
        pygame.draw.line(screen,(30,25,40),(x,0),(x,H),1)
    txt("KIYAMET MESAİSİ",W//2,105,font_xl,(240,75,65))
    txt("3D  |  AKSİYON + KOMEDİ + KORKU",W//2,165,font_m,(235,210,150))
    options=["1  TEK OYUNCULU","2  AYNI BİLGİSAYARDA 2 OYUNCU",
             "H  ONLINE ODA AÇ (EV SAHİBİ)","J  ONLINE ODAYA KATIL",
             "F1  KONTROLLER","ESC  ÇIKIŞ"]
    for i,s in enumerate(options):
        txt(s,W//2,250+i*48,font_m,(245,245,245) if i<4 else (160,180,200))
    txt("Köy • Şehir • AVM • Okul  |  Dört bölge, tek bela.",W//2,555,font_s,(190,190,200))

def ip_screen():
    screen.fill((12,10,18))
    txt("ONLINE ODAYA KATIL",W//2,170,font_l,(240,90,80))
    txt("Ev sahibinin yerel IP adresini yaz:",W//2,260,font_m)
    pygame.draw.rect(screen,(45,45,60),(W//2-190,300,380,55),border_radius=8)
    txt(typed_ip or "192.168.1.10",W//2,327,font_m,(255,230,150))
    txt("ENTER: bağlan   |   ESC: geri",W//2,410,font_s)

def draw_end():
    screen.fill((12,8,16))
    title="YAKALANDIN!" if game_state=="dead" else "BÖLGE TEMİZLENDİ!"
    txt(title,W//2,190,font_l,(240,75,65) if game_state=="dead" else (100,230,130))
    txt(f"Skor: {score}   |   Bölge: {MAPS[region][0]}",W//2,285,font_m)
    txt("R: yeniden başlat   M: menü",W//2,380,font_m,(220,220,220))
    if game_state=="won": txt("N: sonraki bölgeye geç",W//2,430,font_m,(255,220,100))

def draw_help():
    screen.fill((12,10,18))
    txt("KONTROLLER",W//2,100,font_l,(240,190,100))
    lines=["P1: W A S D hareket | Fare / ← → bakış",
           "ATEŞ: SPACE veya SOL TIK | E: ganimet al | R: +12 mermi",
           "SHIFT: koş | Q: can iksiri | U: 100 altına silah geliştir",
           "Canavar kes: XP + altın kazan, seviye atla ve bossu yen",
           "Bossu yenince N ile sonraki bölgeye geç",
           "Yerel 2P: P2 I J K L tuşlarıyla hareket eder",
           "Online: H ile oda aç, J ile IP girerek bağlan",
           "Online bağlantı aynı yerel ağda UDP/47777 kullanır",
           "M: sonraki bölge (test modu) | F1: bu ekran"]
    for i,s in enumerate(lines):txt(s,W//2,220+i*42,font_s)
    txt("ESC: geri",W//2,550,font_m,(240,190,100))

def start_game(new_mode):
    global mode,game_state,health,ammo,score,remote,max_health,level,xp,gold,potions,weapon_level,kills,quest_kills
    pygame.event.set_grab(True); pygame.mouse.set_visible(False); pygame.mouse.get_rel()
    mode=new_mode; health=100; ammo=36; score=0
    max_health=100; level=1; xp=0; gold=0; potions=3; weapon_level=1; kills=0; quest_kills=0
    game_state="play"; load_region(0)
    if mode not in ("host","client"): close_network()

def handle_event(e):
    global game_state,typed_ip,pa,px,py,p2x,p2y,health,ammo,score,region,remote,mouse_locked,potions,gold,weapon_level,max_health
    if e.type==pygame.QUIT:
        pygame.quit(); sys.exit()
    if game_state=="menu":
        if e.type==pygame.KEYDOWN:
            if e.key==pygame.K_1:start_game("solo")
            elif e.key==pygame.K_2:start_game("local")
            elif e.key==pygame.K_h:
                start_game("host"); network_start_host()
            elif e.key==pygame.K_j:
                typed_ip=""; game_state="ip"
            elif e.key==pygame.K_F1:game_state="help"
            elif e.key==pygame.K_ESCAPE:pygame.quit();sys.exit()
    elif game_state=="ip":
        if e.type==pygame.KEYDOWN:
            if e.key==pygame.K_ESCAPE:game_state="menu"
            elif e.key==pygame.K_RETURN:
                if typed_ip: start_game("client"); network_start_client(typed_ip)
            elif e.key==pygame.K_BACKSPACE:typed_ip=typed_ip[:-1]
            elif e.unicode and (e.unicode.isdigit() or e.unicode=="."):typed_ip+=e.unicode
    elif game_state=="help":
        if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE:game_state="menu"
    elif game_state in ("dead","won"):
        if e.type==pygame.KEYDOWN:
            if e.key==pygame.K_r:start_game(mode)
            elif e.key==pygame.K_n and game_state=="won":
                load_region((region+1)%len(MAPS)); health=max_health; ammo+=18; set_message("Yeni bölge! Av başlıyor.",3); game_state="play"
            elif e.key in (pygame.K_m,pygame.K_ESCAPE):close_network();game_state="menu"
    elif game_state=="play":
        if e.type==pygame.KEYDOWN:
            if e.key==pygame.K_ESCAPE:
                close_network();game_state="menu";pygame.event.set_grab(False);pygame.mouse.set_visible(True)
            elif e.key==pygame.K_SPACE:shoot()
            elif e.key==pygame.K_e:interact()
            elif e.key==pygame.K_r:
                ammo+=12; set_message("Hızlı şarjör doldurdun: +12 mermi.",1.5)
            elif e.key==pygame.K_q:
                if potions>0 and health<max_health:
                    potions-=1; health=min(max_health,health+45); set_message("İksir içtin: +45 can. Oh be!",2)
                else: set_message("İksir yok ya da canın zaten dolu.",1.5)
            elif e.key==pygame.K_u:
                if gold>=100:
                    gold-=100; weapon_level+=1; set_message(f"Silah geliştirildi! Seviye {weapon_level}. Hasar arttı!",3)
                else: set_message("Silah ustası 100 altın istiyor. Biraz ganimet topla.",2)
            elif e.key==pygame.K_F1:game_state="help"
            elif e.key==pygame.K_m:
                load_region((region+1)%len(MAPS));set_message("Yeni bölge: "+MAPS[region][0],3)
        if e.type==pygame.MOUSEBUTTONDOWN and e.button==1:shoot()

def main():
    global px,py,pa,p2x,p2y,clock_t,health,game_state,remote
    load_region(0)
    pygame.mouse.set_visible(False)
    pygame.event.set_grab(True)
    while True:
        dt=min(.05,clock.tick(FPS)/1000)
        clock_t+=dt
        for e in pygame.event.get():handle_event(e)
        if game_state=="menu":menu()
        elif game_state=="ip":ip_screen()
        elif game_state=="help":draw_help()
        elif game_state in ("dead","won"):draw_end()
        elif game_state=="play":
            keys=pygame.key.get_pressed()
            # P1 movement
            turn=(keys[pygame.K_RIGHT]-keys[pygame.K_LEFT])*2.2*dt
            pa+=turn
            if pygame.mouse.get_focused():
                mx,my=pygame.mouse.get_rel()
                pa+=mx*.0025
            speed=(3.0 if keys[pygame.K_LSHIFT] else 2.0)*dt
            fx,fy=math.cos(pa),math.sin(pa)
            sx,sy=math.cos(pa+math.pi/2),math.sin(pa+math.pi/2)
            dx=dy=0
            if keys[pygame.K_w]:dx+=fx*speed;dy+=fy*speed
            if keys[pygame.K_s]:dx-=fx*speed;dy-=fy*speed
            if keys[pygame.K_a]:dx-=sx*speed;dy-=sy*speed
            if keys[pygame.K_d]:dx+=sx*speed;dy+=sy*speed
            px,py=move_player(px,py,dx,dy)
            if keys[pygame.K_SPACE]:shoot()
            # Local second player, same shared view; arrows move P2.
            if mode=="local":
                p2speed=1.8*dt
                p2dx=p2dy=0
                if keys[pygame.K_i]:p2dy-=p2speed
                if keys[pygame.K_k]:p2dy+=p2speed
                if keys[pygame.K_j]:p2dx-=p2speed
                if keys[pygame.K_l]:p2dx+=p2speed
                p2x,p2y=move_player(p2x,p2y,p2dx,p2dy)
            update_world(dt)
            if mode in ("host","client"):
                network_send()
                with net_lock:
                    if remote: remote=(remote[0],remote[1],remote[2])
            raycast_draw();draw_hud()
            if mode=="local":
                txt("OYUNCU 2: I J K L",W-170,H-24,font_s,(100,190,255))
            elif mode in ("host","client"):
                txt("ONLINE: "+("HOST" if mode=="host" else "CLIENT"),W-140,H-24,font_s,(100,220,150))
        pygame.display.flip()

if __name__=="__main__":
    try: main()
    except KeyboardInterrupt:
        close_network();pygame.quit()
