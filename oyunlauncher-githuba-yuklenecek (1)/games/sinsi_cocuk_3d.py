"""
SİNSİ ÇOCUK 3D  -  ÇOKLU OYUN SÜRÜMÜ
  1) OKUL                : sınıflar, öğretmenler odası, müdür odası
  2) EVDE ŞAKA GECESİ    : 3 bölüm, yıldız sistemi, ses atma ve ışık söndürme
Menüden "OYUN DEĞİŞTİR" ile oyunlar arasında geçiş yapılır.

Gerekli: pip install pygame
Çalıştır: python sinsig.py
"""
import array
import math
import random
import sys
from collections import deque

import pygame

# ====================================================================
#  AYARLAR (SABİT PENCERE)
# ====================================================================
W, H = 960, 600
NRAY = 320
COLW = W // NRAY
FOV = math.radians(66)
SR = 22050
MM = 7  # mini harita kare boyu

SES_VAR = True
try:
    pygame.mixer.init(SR, -16, 1, 512)
except Exception:
    SES_VAR = False
pygame.init()
try:
    ekran = pygame.display.set_mode((W, H), pygame.SCALED)
except Exception:
    ekran = pygame.display.set_mode((W, H))
pygame.display.set_caption("Sinsi Çocuk 3D")
clock = pygame.time.Clock()

F_KUCUK = pygame.font.Font(None, 24)
F_ORTA = pygame.font.Font(None, 36)
F_BUYUK = pygame.font.Font(None, 80)
F_DEV = pygame.font.Font(None, 120)


def yaz(yz, metin, f, renk, x, y, ort=True):
    g = f.render(metin, True, (0, 0, 0))
    t = f.render(metin, True, renk)
    r = t.get_rect(center=(x, y)) if ort else t.get_rect(topleft=(x, y))
    yz.blit(g, r.move(2, 2))
    yz.blit(t, r)
    return r


# ====================================================================
#  HARİTALAR
#  # duvar, D dolap, T sıra/masa, S bank/kanepe, B yatak/koltuk,
#  F buzdolabı, P piyano, K kitaplık
# ====================================================================
OKUL_HARITA = [
    "########################",
    "#..TT...##....TTTT....D#",
    "#..TT...##....TTTT.....#",
    "#..D.........D.........#",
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
    "########################",
]

EV1_HARITA = [
    "########################",
    "#......#.......#.......#",
    "#.SSS..#.TT....#.BBB...#",
    "#......#.TT....#.BBB...#",
    "#......#.......#.......#",
    "#D.....#F......#......D#",
    "#......#.......#.......#",
    "###..######..#####..####",
    "#......................#",
    "#.....D.......TT.......#",
    "###.###................#",
    "#...BB#................#",
    "#...BB#.....SSSS.......#",
    "#.....#...............D#",
    "#T....#.D..............#",
    "########################",
]

EV2_HARITA = [
    "############################",
    "#.........#.......#.KKK....#",
    "#.SSSS....#F......#........#",
    "#.........#..TT...#....TT..#",
    "#........D#..TT...#....TT..#",
    "#.........#.......#........#",
    "#D........#.......#.......D#",
    "####..#######..#######..####",
    "#..........................#",
    "#D........................D#",
    "####..######..####..####..##",
    "#........#.....#......#....#",
    "#.BBB....#.....#...BBB#.TT.#",
    "#.BBB....#.....#...BBB#.TT.#",
    "#........#.....#......#....#",
    "#D.......#T....#.....D#S...#",
    "#........#.....#......#....#",
    "############################",
]

EV3_HARITA = [
    "##############################",
    "#.KKKKK..#..........#........#",
    "#........#.PP.......#.TTTT...#",
    "#..TT....#..........#.TTTT...#",
    "#........#....SSS...#........#",
    "#.K......#....SSS...#.......D#",
    "#........#..........#........#",
    "####..########..########..####",
    "#............................#",
    "#.....D......D..D......D.....#",
    "#............................#",
    "####..########..########..####",
    "#F.......#..........#........#",
    "#..TT....#.BBBB.....#.BB.....#",
    "#..TT....#.BBBB.....#.BB.....#",
    "#........#..........#.......D#",
    "#D.......#.........D#........#",
    "##############################",
]

# ====================================================================
#  KARAKTERLER
# ====================================================================
HEDEFLER_OKUL = {
    "Müdür": {
        "sinif": "Hoca", "hiz": 1.25, "menzil": 6.5, "korku_arti": 40,
        "renkler": ((45, 55, 85), (30, 35, 50), (225, 180, 150), (95, 95, 105), "kisa"),
        "aciklama": "Hoca. Müdür odası ve koridorlarda gezer.",
    },
    "Matematik Hocası": {
        "sinif": "Hoca", "hiz": 1.1, "menzil": 6.0, "korku_arti": 40,
        "renkler": ((140, 80, 110), (50, 50, 65), (235, 190, 165), (75, 45, 30), "topuz"),
        "aciklama": "Hoca. Sınıflar ve öğretmenler odasında gezer.",
    },
    "Disiplin Hocası": {
        "sinif": "Hoca", "hiz": 1.3, "menzil": 6.8, "korku_arti": 35,
        "renkler": ((170, 55, 55), (40, 40, 48), (220, 175, 145), (35, 35, 35), "kisa"),
        "aciklama": "Hoca. Hızlı yürür ve uzaktan görür. Zor hedef!",
    },
    "Çalışkan Öğrenci": {
        "sinif": "Öğrenci", "hiz": 1.05, "menzil": 5.2, "korku_arti": 45,
        "renkler": ((80, 150, 210), (55, 70, 105), (238, 198, 172), (60, 38, 22), "kisa"),
        "aciklama": "Öğrenci. Sınıflarda gezer, korkunca panikler.",
    },
    "Gürültücü Öğrenci": {
        "sinif": "Öğrenci", "hiz": 1.35, "menzil": 5.8, "korku_arti": 50,
        "renkler": ((230, 155, 45), (50, 55, 70), (232, 188, 160), (110, 65, 30), "kisa"),
        "aciklama": "Öğrenci. Hızlıdır, korkunca çığlık atar.",
    },
    "Korkak Öğrenci": {
        "sinif": "Öğrenci", "hiz": 1.15, "menzil": 5.0, "korku_arti": 60,
        "renkler": ((195, 110, 185), (70, 75, 105), (240, 200, 180), (130, 75, 45), "uzun"),
        "aciklama": "Öğrenci. 2 korkutmada kaçar.",
    },
    "Havalı Abi": {
        "sinif": "Öğrenci", "hiz": 1.2, "menzil": 5.5, "korku_arti": 40,
        "renkler": ((55, 175, 125), (35, 45, 60), (228, 182, 152), (25, 25, 30), "kisa"),
        "aciklama": "Öğrenci. Önden korkutma işe yaramaz, arkadan yaklaş!",
    },
}

HEDEFLER_EV = {
    "Anne": {
        "sinif": "Aile", "hiz": 1.1, "menzil": 6.0, "korku_arti": 40,
        "renkler": ((210, 90, 140), None, (235, 190, 160), (90, 50, 30), "uzun"),
        "aciklama": "Dengeli. Evi sürekli dolaşır.",
    },
    "Baba": {
        "sinif": "Aile", "hiz": 1.2, "menzil": 6.5, "korku_arti": 35,
        "renkler": ((70, 110, 200), (60, 60, 75), (225, 175, 145), (40, 30, 25), "kisa"),
        "aciklama": "Daha hızlı ve uzaktan görür.",
    },
    "Nine": {
        "sinif": "Aile", "hiz": 0.9, "menzil": 4.6, "korku_arti": 50,
        "renkler": ((160, 130, 200), (90, 80, 100), (235, 200, 175), (225, 225, 230), "topuz"),
        "aciklama": "Yavaş, gözleri zayıf. Kolay korkar.",
    },
    "Abi": {
        "sinif": "Aile", "hiz": 1.35, "menzil": 5.8, "korku_arti": 40,
        "renkler": ((205, 195, 70), (40, 45, 60), (230, 185, 155), (30, 25, 20), "kisa"),
        "aciklama": "Ergen. Çok hızlı, ayağını sürüyerek gezmez.",
    },
}

RENK_OKUL = {"D": (120, 75, 40), "T": (175, 130, 75), "S": (75, 135, 175), "B": (140, 105, 175)}
RENK_EV = {"D": (120, 75, 40), "S": (70, 140, 85), "T": (170, 125, 70), "B": (120, 95, 180),
           "F": (215, 220, 225), "P": (35, 35, 45), "K": (95, 60, 35)}

# ====================================================================
#  OYUN TANIMLARI (menüden seçilir)
# ====================================================================
OKUL = {
    "ad": "OKUL",
    "alt": "Sınıflar, öğretmenler odası, müdür odası",
    "ozet": [
        "Tek büyük okul haritası: 9-A, 9-B ve idari odalar",
        "50 sn ders, 20 sn teneffüs döngüsü",
        "7 hoca/öğrenciden 3 hedef seç",
        "Saklanma (E) ve ceza sistemi",
        "Havalı Abi'yi arkadan korkut!",
    ],
    "hedefler": HEDEFLER_OKUL,
    "renk": RENK_OKUL,
    "secilebilir": True,
    "ses_firlat": False,
    "isik": False,
    "yildiz": False,
    "zemin": ((44, 39, 56), (90, 64, 44)),
    "ceza": [
        "Koridorda koşturma cezası!",
        "Sınıf huzurunu bozma cezası!",
        "Öğretmenler odası ihlali cezası!",
        "Müdür odası disiplin cezası!",
    ],
    "yardim": [
        "Odalar: 9-A, 9-B, Öğretmenler Odası, Müdür Odası ve Koridor.",
        "W A S D : yürü    FARE / SOL-SAĞ OK : bak    SHIFT : sinsi yürü",
        "E : sıra, dolap veya bank yakınında SAKLAN (saklanırken görünmezsin)",
        "BOŞLUK / SOL TIK : yaklaştığın kişiyi KORKUT! (arkadan korkutma daha etkili)",
        "DERS DÖNGÜSÜ: 50 sn ders, 20 sn teneffüs. Durum sol üstte görünür.",
        "CEZA SİSTEMİ: Görünürsen şüphe dolar; dolunca CEZA alırsın. 3 ceza = yenilgi.",
        "Hocalar: Müdür, Matematik, Disiplin    Öğrenciler: Çalışkan, Gürültücü, Korkak, Havalı Abi",
        "Sağ üstteki haritada herkesin nereye baktığını görebilirsin.",
        "ESC : duraklat",
    ],
    "bolumler": [{
        "ad": "Okul",
        "harita": OKUL_HARITA,
        "baslangic": (2.5, 13.5, -math.pi / 2),
        "menu_kamera": (11.5, 9.5),
        "bas_kareler": [(5, 2), (11, 2), (15, 10)],
        "isimler": None,
        "zorluk": 1.0,
        "par": 0,
        "duraklar": [
            (2, 1), (5, 2), (11, 2), (16, 3), (21, 2),
            (2, 6), (5, 7), (11, 6), (17, 7), (21, 6),
            (15, 10), (17, 11), (21, 10),
            (3, 5), (9, 5), (14, 5), (20, 5),
            (3, 9), (9, 9), (15, 9), (21, 9),
            (2, 13), (8, 13), (13, 14), (20, 13),
        ],
        "bolgeler": [
            (1, 1, 7, 3, "9-A Sınıfı", (110, 155, 205)),
            (10, 1, 22, 3, "Öğretmenler Odası", (180, 110, 100)),
            (1, 6, 7, 7, "9-B Sınıfı", (105, 170, 135)),
            (14, 10, 22, 11, "Müdür Odası", (155, 95, 135)),
        ],
        "varsayilan": ("Okul Koridoru", (150, 148, 132)),
    }],
}

EV = {
    "ad": "EVDE ŞAKA GECESİ",
    "alt": "3 bölüm, yıldızlar, ses atma ve ışık söndürme",
    "ozet": [
        "3 bölüm: Ev, Aile Evi, Malikâne",
        "Her bölümde daha çok ve daha hızlı hedef",
        "Q : ses at, hedefleri başka yere çek",
        "F : ışıkları söndür, daha az görürler",
        "Hızlı ve cezasız bitir: 3 yıldız!",
    ],
    "hedefler": HEDEFLER_EV,
    "renk": RENK_EV,
    "secilebilir": False,
    "ses_firlat": True,
    "isik": True,
    "yildiz": True,
    "zemin": ((50, 38, 62), (105, 62, 50)),
    "ceza": [
        "Gece dolaşma cezası!",
        "Uyku vakti ihlali cezası!",
        "Ev kuralı cezası: bir hafta tablet yok!",
        "Sessiz olma kuralı cezası!",
    ],
    "yardim": [
        "Amaç: evdeki herkesi gizlice korkutup evden kaçır. Üç bölüm var!",
        "W A S D : yürü    FARE / SOL-SAĞ OK : bak    SHIFT : sinsi yürü",
        "BOŞLUK / SOL TIK : KORKUT! (yaklaş, sana bakmıyorken; arkadan daha etkili)",
        "Q : SES AT. Baktığın yere bir şey fırlatırsın, yakındakiler bakmaya gider.",
        "F : IŞIKLARI SÖNDÜR. 8 saniye boyunca seni daha az uzaktan görürler.",
        "E : sıra, dolap, kanepe yakınında SAKLAN. Saklanırken görünmezsin.",
        "Görünürsen şüphe dolar; dolunca ceza alırsın. 3 ceza = bölüm yenilgisi.",
        "Yıldız: 3 = cezasız ve hızlı, 2 = en fazla 1 ceza, 1 = bitirdin.",
        "Bir bölümü bitirince sonraki bölüm açılır. ESC : duraklat",
    ],
    "yildizlar": {},
    "acik": 1,
    "bolumler": [
        {
            "ad": "Bölüm 1: Alt Kat",
            "harita": EV1_HARITA,
            "baslangic": (2.5, 13.5, -math.pi / 2),
            "menu_kamera": (11.5, 8.5),
            "bas_kareler": [(3, 4), (12, 5)],
            "isimler": ["Anne", "Baba"],
            "zorluk": 1.0,
            "par": 90,
            "duraklar": None,
            "bolgeler": [
                (1, 1, 6, 6, "Salon", (160, 115, 100)),
                (8, 1, 14, 6, "Mutfak", (105, 150, 140)),
                (16, 1, 22, 6, "Yatak Odası", (140, 110, 160)),
                (1, 11, 5, 14, "Çocuk Odası", (110, 150, 190)),
            ],
            "varsayilan": ("Koridor", (150, 145, 120)),
        },
        {
            "ad": "Bölüm 2: Aile Evi",
            "harita": EV2_HARITA,
            "baslangic": (25.5, 15.5, -math.pi / 2),
            "menu_kamera": (13.5, 8.5),
            "bas_kareler": [(4, 3), (12, 5), (21, 5)],
            "isimler": ["Anne", "Baba", "Nine"],
            "zorluk": 1.1,
            "par": 150,
            "duraklar": None,
            "bolgeler": [
                (1, 1, 9, 6, "Salon", (160, 115, 100)),
                (11, 1, 17, 6, "Mutfak", (105, 150, 140)),
                (19, 1, 26, 6, "Çalışma Odası", (120, 125, 170)),
                (1, 11, 8, 16, "Yatak Odası 1", (150, 110, 130)),
                (10, 11, 14, 16, "Banyo", (120, 170, 175)),
                (16, 11, 21, 16, "Yatak Odası 2", (140, 110, 160)),
                (23, 11, 26, 16, "Oyun Odası", (110, 150, 190)),
            ],
            "varsayilan": ("Koridor", (150, 145, 120)),
        },
        {
            "ad": "Bölüm 3: Malikâne",
            "harita": EV3_HARITA,
            "baslangic": (26.5, 15.5, -math.pi / 2),
            "menu_kamera": (14.5, 8.5),
            "bas_kareler": [(5, 3), (12, 5), (24, 5), (14, 15)],
            "isimler": ["Anne", "Baba", "Nine", "Abi"],
            "zorluk": 1.2,
            "par": 210,
            "duraklar": None,
            "bolgeler": [
                (1, 1, 8, 6, "Kütüphane", (120, 90, 60)),
                (10, 1, 19, 6, "Büyük Salon", (170, 110, 110)),
                (21, 1, 28, 6, "Yemek Odası", (150, 120, 80)),
                (1, 12, 8, 16, "Mutfak", (110, 150, 140)),
                (10, 12, 19, 16, "Yatak Odası", (140, 110, 160)),
                (21, 12, 28, 16, "Misafir Odası", (110, 150, 190)),
                (1, 8, 28, 10, "Büyük Hol", (140, 135, 125)),
            ],
            "varsayilan": ("Malikâne", (150, 145, 120)),
        },
    ],
}

OYUNLAR = [OKUL, EV]

# --- Şu an yüklü olan oyun/bölüm verileri (bolum_yukle ile değişir) ---
OYUN = OKUL
OYUN_I = 0
BOLUM = OKUL["bolumler"][0]
BOLUM_I = 0
GRID = []
MW = MH = 0
RENK = RENK_OKUL
HEDEFLER = HEDEFLER_OKUL
RENKGRID = []
BASLANGIC = (1.5, 1.5, 0.0)
ERISIM = set()
DURAKLAR = []
ZEMIN = None
HARITA_YZ = None


def yol_bul(bas, hedef):
    """BFS ile iki kare arasında yol bulur (kare merkezlerinin listesi)."""
    if bas == hedef:
        return []
    q = deque([bas])
    onc = {bas: None}
    while q:
        c = q.popleft()
        if c == hedef:
            break
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c[0] + dx, c[1] + dy)
            if 0 <= n[0] < MW and 0 <= n[1] < MH:
                if n not in onc and GRID[n[1]][n[0]] == ".":
                    onc[n] = c
                    q.append(n)
    if hedef not in onc:
        return []
    yol, c = [], hedef
    while c != bas:
        yol.append((c[0] + 0.5, c[1] + 0.5))
        c = onc[c]
    yol.reverse()
    return yol


def erisilebilir(bas):
    """Başlangıçtan yürünebilen tüm boş kareler."""
    gor = {bas}
    q = deque([bas])
    while q:
        c = q.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (c[0] + dx, c[1] + dy)
            if 0 <= n[0] < MW and 0 <= n[1] < MH and n not in gor and GRID[n[1]][n[0]] == ".":
                gor.add(n)
                q.append(n)
    return gor


def bolge_adi(x, y):
    ix, iy = int(x), int(y)
    for x0, y0, x1, y1, ad, _ in BOLUM["bolgeler"]:
        if x0 <= ix <= x1 and y0 <= iy <= y1:
            return ad
    return BOLUM["varsayilan"][0]


def duvar_rengi(x, y):
    for x0, y0, x1, y1, _, renk in BOLUM["bolgeler"]:
        if x0 - 1 <= x <= x1 + 1 and y0 - 1 <= y <= y1 + 1:
            return renk
    return BOLUM["varsayilan"][1]


def zemin_yap(tavan, zemin):
    s = pygame.Surface((W, H))
    yarim = H // 2
    for y in range(yarim):
        k = (1 - y / yarim) ** 1.5
        s.fill((int(10 + (tavan[0] - 10) * k), int(9 + (tavan[1] - 9) * k),
                int(16 + (tavan[2] - 16) * k)), (0, y, W, 1))
    for y in range(yarim, H):
        k = ((y - yarim) / (H - yarim)) ** 1.2
        s.fill((int(10 + (zemin[0] - 10) * k), int(8 + (zemin[1] - 8) * k),
                int(8 + (zemin[2] - 8) * k)), (0, y, W, 1))
    return s


def harita_yuzey():
    s = pygame.Surface((MW * MM, MH * MM))
    s.fill((18, 18, 24))
    for y in range(MH):
        for x in range(MW):
            c = GRID[y][x]
            if c == "#":
                pygame.draw.rect(s, (85, 85, 100), (x * MM, y * MM, MM, MM))
            elif c != ".":
                r, g, b = RENK.get(c, (120, 120, 130))
                pygame.draw.rect(s, (r * 2 // 3, g * 2 // 3, b * 2 // 3), (x * MM, y * MM, MM, MM))
    return s


def bolum_yukle(oyun, bi):
    """Bir oyunun bir bölümünü yükler: harita, renkler, gezinme noktaları..."""
    global OYUN, OYUN_I, BOLUM, BOLUM_I, GRID, MW, MH, RENK, HEDEFLER, RENKGRID
    global BASLANGIC, ERISIM, DURAKLAR, ZEMIN, HARITA_YZ
    OYUN, OYUN_I = oyun, OYUNLAR.index(oyun)
    BOLUM_I = bi
    BOLUM = oyun["bolumler"][bi]
    RENK, HEDEFLER = oyun["renk"], oyun["hedefler"]
    GRID = [list(s) for s in BOLUM["harita"]]
    MH, MW = len(GRID), len(GRID[0])
    assert all(len(r) == MW for r in GRID), "Harita satırları eşit uzunlukta olmalı: " + BOLUM["ad"]
    RENKGRID = [[duvar_rengi(x, y) for x in range(MW)] for y in range(MH)]
    globals()["RENKGRID"] = RENKGRID
    BASLANGIC = BOLUM["baslangic"]
    ERISIM = erisilebilir((int(BASLANGIC[0]), int(BASLANGIC[1])))
    dur = BOLUM.get("duraklar")
    if dur:
        DURAKLAR = [p for p in dur if p in ERISIM]
    else:
        DURAKLAR = [p for p in sorted(ERISIM) if p[0] % 3 == 1 and p[1] % 2 == 0]
    assert len(DURAKLAR) >= 10, "Yeterli gezinme noktası yok: " + BOLUM["ad"]
    assert all(p in ERISIM for p in BOLUM["bas_kareler"]), "Başlangıç kareleri boş olmalı: " + BOLUM["ad"]
    kx, ky = BOLUM["menu_kamera"]
    assert (int(kx), int(ky)) in ERISIM, "Menü kamerası boş bir karede olmalı: " + BOLUM["ad"]
    HARITA_YZ = harita_yuzey()
    ZEMIN = zemin_yap(*oyun["zemin"])


def oyun_yukle(i):
    bolum_yukle(OYUNLAR[i], 0)


def aci_fark(a, b):
    return (b - a + math.pi) % (2 * math.pi) - math.pi


def egim(a, b, k):
    return a + aci_fark(a, b) * min(1.0, k)


def bos(x, y, r):
    return all(0 <= int(xx) < MW and 0 <= int(yy) < MH and GRID[int(yy)][int(xx)] == "."
               for xx in (x - r, x + r) for yy in (y - r, y + r))


def gorus_acik(x1, y1, x2, y2):
    d = math.hypot(x2 - x1, y2 - y1)
    n = max(1, int(d / 0.15))
    for i in range(1, n):
        t = i / n
        gx, gy = int(x1 + (x2 - x1) * t), int(y1 + (y2 - y1) * t)
        if 0 <= gx < MW and 0 <= gy < MH and GRID[gy][gx] != ".":
            return False
    return True


def yakinda_esya(x, y):
    """Yakında saklanılabilecek bir eşya var mı?"""
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            gx, gy = int(x + dx * 0.6), int(y + dy * 0.6)
            if 0 <= gx < MW and 0 <= gy < MH and GRID[gy][gx] in RENK:
                return True
    return False


# ====================================================================
#  SESLER (kodla üretiliyor)
# ====================================================================
def sentez(sure, f):
    n = int(SR * sure)
    a = array.array("h")
    for i in range(n):
        v = f(i / SR, i / n)
        a.append(int(max(-1.0, min(1.0, v)) * 30000))
    return a


def ses_olustur(a):
    if not SES_VAR:
        return None
    if pygame.mixer.get_init()[2] == 2:   # stereo ise çiftle
        b = array.array("h")
        for s in a:
            b.extend((s, s))
        a = b
    return pygame.mixer.Sound(buffer=a.tobytes())


def sesleri_uret():
    S = {}
    tp = 2 * math.pi

    S["tikla"] = sentez(0.07, lambda t, p: math.sin(tp * 880 * t) * (1 - p) ** 2 * 0.5)
    S["sec"] = sentez(0.05, lambda t, p: math.sin(tp * 520 * t) * (1 - p) ** 2 * 0.35)
    S["saklandi"] = sentez(0.15, lambda t, p: math.sin(tp * 300 * t) * (1 - p) * 0.4)
    S["isik"] = sentez(0.12, lambda t, p: (1.0 if (t < 0.015 or 0.07 < t < 0.085) else 0.0)
                       * random.uniform(-1, 1) * 0.7)

    d = [0.0]

    def adim(t, p):
        d[0] = d[0] * 0.8 + random.uniform(-1, 1) * 0.2
        return d[0] * 3.0 * (1 - p) ** 3
    S["adim"] = sentez(0.12, adim)

    dn = [0.0]

    def carp(t, p):
        dn[0] = dn[0] * 0.6 + random.uniform(-1, 1) * 0.4
        return (dn[0] * 1.3 + math.sin(tp * 110 * t) * 0.5) * (1 - p) ** 2 * 0.9
    S["carp"] = sentez(0.45, carp)

    ph = [0.0]

    def buu(t, p):
        ph[0] += tp * (200 - 140 * p) / SR
        sq = 1.0 if math.sin(ph[0]) > 0 else -1.0
        v = 0.4 * sq + 0.4 * math.sin(ph[0] * 0.5) + 0.25 * random.uniform(-1, 1)
        return v * min(1, t * 40) * (1 - p) ** 0.7 * 0.8
    S["buu"] = sentez(0.55, buu)

    ph2 = [0.0]

    def cigl(t, p):
        fr = 1000 + 500 * math.sin(p * math.pi) + 60 * math.sin(t * 40)
        ph2[0] += tp * fr / SR
        v = math.sin(ph2[0]) * 0.6 + math.sin(ph2[0] * 2) * 0.25 + math.sin(ph2[0] * 3) * 0.1
        return v * min(1, t * 30) * (1 - p) ** 1.2 * 0.7
    S["cigl"] = sentez(0.7, cigl)

    ph3 = [0.0]

    def fark(t, p):
        fr = 350 + 200 * p + 15 * math.sin(t * 50)
        ph3[0] += tp * fr / SR
        return math.sin(ph3[0]) * math.sin(p * math.pi) * 0.5
    S["fark"] = sentez(0.3, fark)

    def yakalandi(t, p):
        notlar = [392, 330, 262, 196]
        k = min(3, int(t / 0.22))
        tt = t - k * 0.22
        return (math.sin(tp * notlar[k] * t) + 0.4 * math.sin(tp * notlar[k] * 2 * t)) * math.exp(-tt * 5) * 0.5
    S["yakalandi"] = sentez(0.9, yakalandi)

    def kazandi(t, p):
        notlar = [523, 659, 784, 1047, 784, 1047]
        k = min(5, int(t / 0.14))
        tt = t - k * 0.14
        return math.sin(tp * notlar[k] * t) * math.exp(-tt * 6) * 0.5
    S["kazandi"] = sentez(0.9, kazandi)

    def thump(tt):
        return math.sin(tp * 55 * tt) * math.exp(-tt * 28) if tt >= 0 else 0.0
    S["kalp"] = sentez(0.5, lambda t, p: (thump(t) + 0.7 * thump(t - 0.18)) * 1.5)
    return {k: ses_olustur(v) for k, v in S.items()}


def muzik_uret():
    """8 saniyelik tekinsiz bir döngü: tok uğultu + yavaş arpej."""
    n = int(SR * 8)
    tp = 2 * math.pi
    buf = [0.0] * n
    for i in range(n):
        t = i / SR
        buf[i] = (0.16 * math.sin(tp * 55 * t) * (0.7 + 0.3 * math.sin(tp * 0.25 * t))
                  + 0.06 * math.sin(tp * 82.5 * t))
    notlar = [220.0, 261.63, 329.63, 261.63, 233.08, 261.63, 329.63, 349.23,
              220.0, 261.63, 329.63, 392.0, 349.23, 329.63, 261.63, 233.08]
    for k, fr in enumerate(notlar):
        bas = int(k * 0.5 * SR)
        for j in range(SR):
            t = j / SR
            e = math.exp(-t * 4.5)
            buf[(bas + j) % n] += (math.sin(tp * fr * t) + 0.35 * math.sin(tp * fr * 2 * t)) * e * 0.10
    a = array.array("h", (int(max(-1, min(1, v)) * 30000) for v in buf))
    return ses_olustur(a)


SES = {}
MUZIK = None
ses_ac = SES_VAR


def cal(ad, vol=1.0):
    if SES_VAR and ses_ac and SES.get(ad) is not None:
        SES[ad].set_volume(vol)
        SES[ad].play()


def muzik_ayarla():
    if MUZIK:
        menu_gibi = durum in ("menu", "hedef_sec", "yardim", "oyun_sec")
        MUZIK.set_volume(0.0 if not ses_ac else (0.55 if menu_gibi else 0.32))


# ====================================================================
#  GÖRSEL HAZIRLIK
# ====================================================================
def vinyet(renk, guc):
    kucuk = pygame.Surface((96, 60), pygame.SRCALPHA)
    for y in range(60):
        for x in range(96):
            nx, ny = x / 95 * 2 - 1, y / 59 * 2 - 1
            d = min(1.0, math.sqrt(nx * nx + ny * ny) / 1.25)
            a = int(255 * max(0.0, d - 0.4) / 0.6 * guc)
            kucuk.set_at((x, y), (*renk, min(255, a)))
    return pygame.transform.smoothscale(kucuk, (W, H))


def karakter_sprite(govde, pantolon, ten, sac, stil, mod):
    s = pygame.Surface((80, 160), pygame.SRCALPHA)
    koyu = (25, 20, 22)
    pantolon_c = pantolon if pantolon else (45, 50, 65)
    if stil == "uzun":
        pygame.draw.rect(s, sac, (19, 20, 42, 56), border_radius=14)
        pygame.draw.polygon(s, govde, [(22, 96), (58, 96), (66, 138), (14, 138)])
        pygame.draw.rect(s, ten, (28, 136, 9, 20))
        pygame.draw.rect(s, ten, (43, 136, 9, 20))
    else:
        pygame.draw.rect(s, pantolon_c, (24, 100, 15, 54), border_radius=4)
        pygame.draw.rect(s, pantolon_c, (41, 100, 15, 54), border_radius=4)
    pygame.draw.rect(s, koyu, (22, 150, 19, 8), border_radius=3)
    pygame.draw.rect(s, koyu, (39, 150, 19, 8), border_radius=3)
    pygame.draw.rect(s, govde, (21, 48, 38, 56), border_radius=10)
    if mod == "korku":
        pygame.draw.line(s, govde, (23, 56), (9, 24), 9)
        pygame.draw.line(s, govde, (57, 56), (71, 24), 9)
        pygame.draw.circle(s, ten, (9, 22), 6)
        pygame.draw.circle(s, ten, (71, 22), 6)
    else:
        pygame.draw.rect(s, govde, (10, 52, 11, 44), border_radius=5)
        pygame.draw.rect(s, govde, (59, 52, 11, 44), border_radius=5)
        pygame.draw.circle(s, ten, (15, 99), 6)
        pygame.draw.circle(s, ten, (65, 99), 6)
    pygame.draw.circle(s, ten, (40, 32), 19)
    if mod == "arka":
        pygame.draw.circle(s, sac, (40, 32), 19)
        if stil == "topuz":
            pygame.draw.circle(s, sac, (40, 11), 9)
    else:
        pygame.draw.ellipse(s, sac, (21, 11, 38, 20))
        if stil == "topuz":
            pygame.draw.circle(s, sac, (40, 10), 9)
        if mod == "korku":
            for ex in (32, 48):
                pygame.draw.circle(s, (255, 255, 255), (ex, 33), 6)
                pygame.draw.circle(s, (0, 0, 0), (ex, 33), 2)
            pygame.draw.ellipse(s, (60, 10, 10), (33, 41, 14, 13))
            pygame.draw.line(s, sac, (26, 24), (37, 26), 2)
            pygame.draw.line(s, sac, (54, 24), (43, 26), 2)
        else:
            for ex in (32, 48):
                pygame.draw.circle(s, (20, 20, 20), (ex, 33), 2)
            pygame.draw.line(s, (120, 50, 50), (34, 43), (46, 43), 2)
    return s


# ====================================================================
#  3B MOTOR (raycasting)
# ====================================================================
ZBUF = [0.0] * NRAY


def sahne_ciz(px, py, aci, bob=0.0, parlak=1.0):
    ekran.blit(ZEMIN, (0, 0))
    dx, dy = math.cos(aci), math.sin(aci)
    k = math.tan(FOV / 2)
    plx, ply = -dy * k, dx * k
    ufuk = H // 2 + int(bob)
    fill = ekran.fill
    for i in range(NRAY):
        cam = 2 * i / NRAY - 1
        rx, ry = dx + plx * cam, dy + ply * cam
        mx, my = int(px), int(py)
        ddx = abs(1 / rx) if rx else 1e30
        ddy = abs(1 / ry) if ry else 1e30
        if rx < 0:
            sx, sdx = -1, (px - mx) * ddx
        else:
            sx, sdx = 1, (mx + 1 - px) * ddx
        if ry < 0:
            sy, sdy = -1, (py - my) * ddy
        else:
            sy, sdy = 1, (my + 1 - py) * ddy
        yan = 0
        while True:
            if sdx < sdy:
                sdx += ddx
                mx += sx
                yan = 0
            else:
                sdy += ddy
                my += sy
                yan = 1
            if 0 <= mx < MW and 0 <= my < MH:
                c = GRID[my][mx]
                if c != ".":
                    break
            else:
                c = "#"
                mx = min(MW - 1, max(0, mx))
                my = min(MH - 1, max(0, my))
                break
        mesafe = (sdx - ddx) if yan == 0 else (sdy - ddy)
        if mesafe < 0.05:
            mesafe = 0.05
        ZBUF[i] = mesafe
        h = int(H / mesafe)
        ust = ufuk - h // 2
        wx = (py + mesafe * ry) if yan == 0 else (px + mesafe * rx)
        wx -= math.floor(wx)
        g = max(0.05, 1.0 / (1.0 + mesafe * mesafe * 0.045)) * parlak
        if yan:
            g *= 0.72
        x0 = i * COLW
        if c == "#":
            taban = RENKGRID[my][mx]
            if int(wx * 6) & 1:
                g *= 0.93
            fill((int(taban[0] * g), int(taban[1] * g), int(taban[2] * g)), (x0, ust, COLW, h))
            fill((int(taban[0] * g * 0.5), int(taban[1] * g * 0.5), int(taban[2] * g * 0.5)),
                 (x0, ust + int(h * 0.92), COLW, h - int(h * 0.92)))
        else:
            taban = RENK.get(c, (120, 120, 130))
            if wx < 0.05 or wx > 0.95:
                g *= 0.6
            fill((int(taban[0] * g), int(taban[1] * g), int(taban[2] * g)), (x0, ust, COLW, h))
            ek = (int(taban[0] * g * 0.55), int(taban[1] * g * 0.55), int(taban[2] * g * 0.55))
            if c == "D" and abs(wx - 0.5) < 0.02:
                fill(ek, (x0, ust, COLW, h))
            elif c in "BS":
                fill(ek, (x0, ust, COLW, int(h * 0.28)))
            elif c == "T":
                fill(ek, (x0, ust, COLW, max(1, h // 14)))
            elif c == "F":
                fill(ek, (x0, ust + int(h * 0.35), COLW, max(1, h // 50)))
            elif c == "P":
                if int(wx * 14) & 1:
                    fill((int(230 * g), int(230 * g), int(230 * g)),
                         (x0, ust + int(h * 0.55), COLW, max(1, int(h * 0.12))))
            elif c == "K":
                for f in (0.25, 0.5, 0.75):
                    fill(ek, (x0, ust + int(h * f), COLW, max(1, h // 40)))


def sprite_ciz(x, y, yuzey, px, py, aci, bob, ek_parlak=1.0):
    """Billboard sprite çizer; (ekran_x, üst_y, derinlik) döndürür."""
    ddx, ddy = x - px, y - py
    cd, sd = math.cos(aci), math.sin(aci)
    k = math.tan(FOV / 2)
    plx, ply = -sd * k, cd * k
    inv = 1.0 / (plx * sd - cd * ply)
    tx = inv * (sd * ddx - cd * ddy)
    ty = inv * (-ply * ddx + plx * ddy)
    if ty < 0.15:
        return None
    ekx = (NRAY / 2) * (1 + tx / ty) * COLW
    duvar_h = H / ty
    sh = int(min(duvar_h * 0.85, 1400))
    sw = sh // 2
    if sh < 4 or sw < 2:
        return None
    alt = H // 2 + int(bob) + int(duvar_h / 2)
    ust = alt - sh
    sol = int(ekx - sw / 2)
    c0, c1 = max(0, sol // COLW), min(NRAY - 1, (sol + sw) // COLW)
    if c1 < c0:
        return None
    olcekli = pygame.transform.scale(yuzey, (sw, sh))
    v = int(255 * min(1.0, max(0.15, 1 / (1 + ty * ty * 0.045)) * 1.3 * ek_parlak))
    olcekli.fill((v, v, v, 255), special_flags=pygame.BLEND_RGBA_MULT)
    for c in range(c0, c1 + 1):
        if ty < ZBUF[c]:
            sx = c * COLW - sol
            if sx < 0 or sx >= sw:
                continue
            ekran.blit(olcekli, (c * COLW, ust), (sx, 0, min(COLW, sw - sx), sh))
    return ekx, ust, ty


# ====================================================================
#  OYUN NESNELERİ
# ====================================================================
class Oyuncu:
    def __init__(self):
        self.x, self.y, self.aci = BASLANGIC
        self.sinsi = False
        self.yuruyor = False
        self.sakli = False


class HedefKisi:
    def __init__(self, isim, kare, zorluk=1.0):
        self.isim = isim
        self.info = HEDEFLER[isim]
        self.hiz = self.info["hiz"] * zorluk
        self.menzil = self.info["menzil"] * (1 + (zorluk - 1) * 0.5)
        self.x, self.y = kare[0] + 0.5, kare[1] + 0.5
        self.aci = random.uniform(-math.pi, math.pi)
        self.yol = []
        self.bekle = random.uniform(0, 1.5)
        self.korku = 0.0
        self.panik = 0.0
        self.cikis = 0.0
        self.merak = False      # ses duydu, bakmaya gidiyor
        self.gitti = False
        self.goruyor = False
        self.eski = False
        self.sprites = {m: karakter_sprite(*self.info["renkler"], m) for m in ("on", "arka", "korku")}

    def yeni_hedef(self):
        hedef = random.choice(DURAKLAR)
        if hedef == (int(self.x), int(self.y)):
            return
        self.yol = yol_bul((int(self.x), int(self.y)), hedef)

    def merak_et(self, kare):
        """Bir ses duydu: oraya bakmaya gider ve etrafa bakınır."""
        self.merak = True
        self.bekle = 0
        self.yol = yol_bul((int(self.x), int(self.y)), kare)
        if not self.yol:
            self.bekle = 3.0

    def kac(self, oy):
        """Çocuktan uzak bir noktaya doğru yola çıkar."""
        self.merak = False
        adaylar = []
        for (tx, ty) in DURAKLAR:
            cx, cy = tx + 0.5, ty + 0.5
            if (cx - self.x) * (self.x - oy.x) + (cy - self.y) * (self.y - oy.y) > 0:
                adaylar.append((math.hypot(cx - oy.x, cy - oy.y), (tx, ty)))
        if not adaylar:
            adaylar = [(math.hypot(tx + 0.5 - oy.x, ty + 0.5 - oy.y), (tx, ty)) for tx, ty in DURAKLAR]
        adaylar.sort(reverse=True)
        hedef = random.choice(adaylar[:3])[1]
        self.yol = yol_bul((int(self.x), int(self.y)), hedef)

    def yuru(self, dt, hiz):
        if not self.yol:
            if self.panik > 0 or self.cikis > 0:
                return
            if self.bekle > 0:
                self.bekle -= dt
                if self.merak:
                    self.aci += 1.4 * dt      # etrafa bakınıyor
                return
            self.merak = False
            self.yeni_hedef()
            return
        tx, ty = self.yol[0]
        dx, dy = tx - self.x, ty - self.y
        d = math.hypot(dx, dy)
        adim = hiz * dt
        if d <= adim:
            self.x, self.y = tx, ty
            self.yol.pop(0)
            if not self.yol:
                self.bekle = 3.0 if self.merak else random.uniform(0.8, 2.5)
        else:
            self.x += dx / d * adim
            self.y += dy / d * adim
            self.aci = egim(self.aci, math.atan2(dy, dx), 8 * dt)

    def guncelle(self, dt, oy):
        self.korku = max(0.0, self.korku - 2.5 * dt)
        if self.cikis > 0:
            self.cikis -= dt
            self.yuru(dt, 3.7)
            if self.cikis <= 0 or not self.yol:
                self.gitti = True
            return
        if self.panik > 0:
            self.panik -= dt
            self.yuru(dt, 2.9)
            if not self.yol:
                self.panik = 0
            return
        if self.goruyor:     # çocuğu fark etti: durur ve ona bakar
            self.aci = egim(self.aci, math.atan2(oy.y - self.y, oy.x - self.x), 6 * dt)
            return
        self.yuru(dt, self.hiz)


def goruyor_mu(a):
    if a.panik > 0 or a.cikis > 0 or a.gitti or dokunulmaz > 0 or oy.sakli:
        return False
    if a.isim == "Havalı Abi":   # Havalı Abi umursamaz, seni ihbar etmez
        return False
    dx, dy = oy.x - a.x, oy.y - a.y
    d = math.hypot(dx, dy)
    menzil = a.menzil * (0.55 if oy.sinsi else 1.0) * (0.5 if isik_t > 0 else 1.0)
    if d > menzil:
        return False
    if abs(aci_fark(a.aci, math.atan2(dy, dx))) > math.radians(55):
        return False
    return gorus_acik(a.x, a.y, oy.x, oy.y)


# ====================================================================
#  OYUN DURUMU
# ====================================================================
durum = "menu"
secim = 0
oyun_odak = 0
secili_hedefler = ["Müdür", "Matematik Hocası", "Gürültücü Öğrenci"]
hedef_secim_idx = 0

oy = Oyuncu()
hedefler_oyun = []
can = 3
ceza_puan = 0
son_ceza = ""
yildiz_say = 0
sus = 0.0
bekleme = 0.0
buu_t = 0.0
yak_t = 0.0
dokunulmaz = 0.0
sure = 0.0

# Okul modunda oyun içi ders/teneffüs döngüsü (saniye).
DERS_SURESI = 50
TENEFFUS_SURESI = 20


def okul_durumu():
    """Okul modunda sıradaki ders/teneffüs durumunu ve kalan saniyeyi verir."""
    dongu = DERS_SURESI + TENEFFUS_SURESI
    gecen = sure % dongu
    if gecen < DERS_SURESI:
        return "DERS", DERS_SURESI - gecen
    return "TENEFFÜS", dongu - gecen


def okul_durumu_renk():
    return (255, 210, 110) if okul_durumu()[0] == "DERS" else (100, 235, 150)


adim_t = 0.0
kalp_t = 0.0
bob_t = 0.0
baslik_t = 0.0
ses_bek = 0.0     # Q yeteneği bekleme süresi
isik_t = 0.0      # F yeteneği: ışıklar kapalı kalan süre
isik_bek = 0.0    # F yeteneği bekleme süresi
kor_hedef = None
mesajlar = []
ertele = []
menu_t = 0.0

SES_BEKLEME = 7.0
ISIK_SURE = 8.0
ISIK_BEKLEME = 22.0


def mesaj(metin, ttl=2.5):
    mesajlar.append([metin, ttl])
    del mesajlar[:-3]


def mesaj_tik(dt):
    for m in mesajlar:
        m[1] -= dt
    mesajlar[:] = [m for m in mesajlar if m[1] > 0]


def fare_yakala(a):
    pygame.event.set_grab(a)
    pygame.mouse.set_visible(not a)
    pygame.mouse.get_rel()


def durum_ayarla(yeni):
    global durum
    durum = yeni
    fare_yakala(yeni == "oyun")
    muzik_ayarla()


def yeni_oyun(bi=None):
    """Yüklü oyunun (istenirse belirtilen) bölümünü baştan başlatır."""
    global oy, hedefler_oyun, can, ceza_puan, son_ceza
    global sus, bekleme, buu_t, yak_t, dokunulmaz, sure, mesajlar, kor_hedef
    global baslik_t, ses_bek, isik_t, isik_bek
    if bi is not None and bi != BOLUM_I:
        bolum_yukle(OYUN, bi)
    oy = Oyuncu()
    isimler = secili_hedefler if OYUN["secilebilir"] else BOLUM["isimler"]
    hedefler_oyun = [HedefKisi(isim, BOLUM["bas_kareler"][i], BOLUM["zorluk"])
                     for i, isim in enumerate(isimler)]
    can = 3
    ceza_puan = 0
    son_ceza = ""
    sus = bekleme = buu_t = yak_t = sure = 0.0
    ses_bek = isik_t = isik_bek = 0.0
    dokunulmaz = 2.0
    baslik_t = 3.0
    mesajlar = []
    kor_hedef = None
    durum_ayarla("oyun")
    if OYUN["ses_firlat"]:
        mesaj("Q : ses at    F : ışıkları söndür    E : saklan", 5)
    else:
        mesaj("Okul başladı! Hedefleri gizlice korkut.", 4)


def hareket(dx, dy):
    if oy.sakli:
        return
    r = 0.22
    for ax, ay in ((dx, 0), (0, dy)):
        nx, ny = oy.x + ax, oy.y + ay
        if not bos(nx, ny, r):
            continue
        if any(not a.gitti and math.hypot(nx - a.x, ny - a.y) < 0.45 for a in hedefler_oyun):
            continue
        oy.x, oy.y = nx, ny


def saklanma_kontrol():
    if oy.sakli or yakinda_esya(oy.x, oy.y):
        oy.sakli = not oy.sakli
        cal("saklandi")
        mesaj("Saklandın! Seni göremezler." if oy.sakli else "Saklandığın yerden çıktın.", 2)
    else:
        mesaj("Yakında saklanacak eşya yok.", 2)


def ses_at():
    """Q: baktığın yöne bir şey fırlat. Yakındakiler sesin geldiği yere bakmaya gider."""
    global ses_bek
    if not OYUN["ses_firlat"] or oy.sakli:
        return
    if ses_bek > 0:
        mesaj("Q hazır değil (%.0f sn)" % ses_bek, 1.2)
        return
    dx, dy = math.cos(oy.aci), math.sin(oy.aci)
    son = (int(oy.x), int(oy.y))
    for i in range(1, 60):
        gx, gy = int(oy.x + dx * i * 0.1), int(oy.y + dy * i * 0.1)
        if not (0 <= gx < MW and 0 <= gy < MH) or GRID[gy][gx] != ".":
            break
        son = (gx, gy)
    ses_bek = SES_BEKLEME
    cal("carp")
    etkilenen = 0
    for a in hedefler_oyun:
        if a.gitti or a.panik > 0 or a.cikis > 0 or a.goruyor:
            continue
        if math.hypot(a.x - son[0], a.y - son[1]) < 12:
            a.merak_et(son)
            etkilenen += 1
    mesaj("Bir şey düşürdün! %d kişi bakmaya gidiyor." % etkilenen if etkilenen else "Bir şey düşürdün ama kimse duymadı.", 2.5)


def isik_ac():
    """F: ışıkları söndür."""
    global isik_t, isik_bek
    if not OYUN["isik"]:
        return
    if isik_bek > 0 or isik_t > 0:
        mesaj("F hazır değil (%.0f sn)" % isik_bek, 1.2)
        return
    isik_t = ISIK_SURE
    isik_bek = ISIK_BEKLEME
    cal("isik")
    mesaj("Işıklar söndü! Seni daha az uzaktan görürler.", 2.5)


def korkut():
    global bekleme, buu_t
    if bekleme > 0 or kor_hedef is None or oy.sakli:
        return
    a = kor_hedef
    artis = a.info["korku_arti"]
    on = math.cos(a.aci) * (oy.x - a.x) + math.sin(a.aci) * (oy.y - a.y) > 0
    if a.isim == "Havalı Abi" and on:
        artis = 0
        mesaj("Havalı Abi: 'Komik mi la?' dedi!", 2.5)
    elif not on:
        artis = int(artis * 1.35)

    a.korku += artis
    bekleme = 2.5
    buu_t = 0.7
    cal("buu")
    ertele.append([0.12, "cigl", 0.9])

    if a.korku >= 100:
        a.cikis = 2.2
        a.kac(oy)
        mesaj("%s korkudan kaçıyor!" % a.isim, 3)
    elif artis > 0:
        a.panik = 3.2
        a.kac(oy)


def ceza_ver(yakalayan_isim):
    global can, ceza_puan, son_ceza, sus, yak_t, dokunulmaz
    can -= 1
    ceza_puan += 1
    son_ceza = "%s: %s" % (yakalayan_isim, random.choice(OYUN["ceza"]))
    sus = 0.0
    yak_t = 1.2
    cal("yakalandi")
    oy.x, oy.y, oy.aci = BASLANGIC
    oy.sakli = False
    dokunulmaz = 2.0
    for a in hedefler_oyun:
        a.goruyor = a.eski = False
    if can <= 0:
        durum_ayarla("kaybettin")
    else:
        mesaj("CEZA (%d/3): %s" % (ceza_puan, son_ceza), 3.5)


def bolum_tamam():
    """Tüm hedefler kaçtı: yıldız hesapla, sonraki bölümü aç."""
    global yildiz_say
    cal("kazandi")
    if OYUN["yildiz"]:
        if ceza_puan == 0 and sure <= BOLUM["par"]:
            yildiz_say = 3
        elif ceza_puan <= 1:
            yildiz_say = 2
        else:
            yildiz_say = 1
        eski = OYUN["yildizlar"].get(BOLUM_I, 0)
        OYUN["yildizlar"][BOLUM_I] = max(eski, yildiz_say)
        OYUN["acik"] = max(OYUN["acik"], min(len(OYUN["bolumler"]), BOLUM_I + 2))
    if BOLUM_I < len(OYUN["bolumler"]) - 1:
        durum_ayarla("bolum_bitti")
    else:
        durum_ayarla("kazandin")


def guncelle_oyun(dt):
    global sus, bekleme, buu_t, yak_t, dokunulmaz, sure, adim_t, kalp_t, bob_t, kor_hedef
    global baslik_t, ses_bek, isik_t, isik_bek
    sure += dt
    bekleme = max(0.0, bekleme - dt)
    buu_t = max(0.0, buu_t - dt)
    yak_t = max(0.0, yak_t - dt)
    dokunulmaz = max(0.0, dokunulmaz - dt)
    baslik_t = max(0.0, baslik_t - dt)
    ses_bek = max(0.0, ses_bek - dt)
    isik_t = max(0.0, isik_t - dt)
    isik_bek = max(0.0, isik_bek - dt)

    t = pygame.key.get_pressed()
    oy.sinsi = bool(t[pygame.K_LSHIFT] or t[pygame.K_RSHIFT])
    oy.aci += ((t[pygame.K_RIGHT] or 0) - (t[pygame.K_LEFT] or 0)) * 2.2 * dt
    ileri = (t[pygame.K_w] or t[pygame.K_UP]) - (t[pygame.K_s] or t[pygame.K_DOWN])
    yan = t[pygame.K_d] - t[pygame.K_a]
    hiz = 1.5 if oy.sinsi else 3.0
    mx = math.cos(oy.aci) * ileri - math.sin(oy.aci) * yan
    my = math.sin(oy.aci) * ileri + math.cos(oy.aci) * yan
    uz = math.hypot(mx, my)
    oy.yuruyor = uz > 0 and not oy.sakli
    if oy.yuruyor:
        hareket(mx / uz * hiz * dt, my / uz * hiz * dt)
        bob_t += dt * (6 if oy.sinsi else 10)
        adim_t -= dt
        if adim_t <= 0:
            cal("adim", 0.1 if oy.sinsi else 0.7)
            adim_t = 0.9 if oy.sinsi else 0.5

    for a in hedefler_oyun:
        if a.gitti:
            continue
        a.goruyor = goruyor_mu(a)
        if a.goruyor and not a.eski:
            cal("fark", 0.8)
        a.eski = a.goruyor
        a.guncelle(dt, oy)

    gorulen_kisi = next((a for a in hedefler_oyun if not a.gitti and a.goruyor), None)
    if gorulen_kisi is not None:
        sus = min(1.0, sus + dt / 1.2)
    else:
        sus = max(0.0, sus - dt * 0.8)

    if sus > 0.25:
        kalp_t -= dt
        if kalp_t <= 0:
            cal("kalp", 0.6 + 0.4 * sus)
            kalp_t = 1.0 - 0.6 * sus

    if sus >= 1.0:
        ceza_ver(gorulen_kisi.isim if gorulen_kisi else "Disiplin Hocası")

    kor_hedef = None
    en = 99
    for a in hedefler_oyun:
        if a.gitti or a.panik > 0 or a.cikis > 0 or a.goruyor:
            continue
        d = math.hypot(a.x - oy.x, a.y - oy.y)
        if d < 1.6 and d < en and abs(aci_fark(oy.aci, math.atan2(a.y - oy.y, a.x - oy.x))) < math.radians(40):
            kor_hedef, en = a, d

    if durum == "oyun" and all(a.gitti for a in hedefler_oyun):
        bolum_tamam()

    mesaj_tik(dt)


# ====================================================================
#  ÇİZİM
# ====================================================================
VIN_KOYU = VIN_KIRMIZI = None
FLASH = pygame.Surface((W, H))
KARART = pygame.Surface((W, H), pygame.SRCALPHA)


def karart(alpha):
    KARART.fill((0, 0, 0, alpha))
    ekran.blit(KARART, (0, 0))


def kalp_ciz(x, y, s, renk):
    r = s // 4
    pygame.draw.circle(ekran, renk, (x + r + 1, y + r + 1), r + 1)
    pygame.draw.circle(ekran, renk, (x + s - r - 1, y + r + 1), r + 1)
    pygame.draw.polygon(ekran, renk, [(x, y + r + 2), (x + s, y + r + 2), (x + s // 2, y + s)])


def yildiz_ciz(cx, cy, r, dolu):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr))
    pygame.draw.polygon(ekran, (255, 215, 70) if dolu else (70, 70, 85), pts)
    pygame.draw.polygon(ekran, (0, 0, 0), pts, 2)


def mini_harita():
    hx, hy = W - MW * MM - 12, 12
    HARITA_YZ.set_alpha(215)
    ekran.blit(HARITA_YZ, (hx, hy))
    kaplama = pygame.Surface((MW * MM, MH * MM), pygame.SRCALPHA)
    for a in hedefler_oyun:
        if a.gitti:
            continue
        ax, ay = a.x * MM, a.y * MM
        pts = [(ax, ay)]
        for da in range(-55, 56, 11):
            r = a.aci + math.radians(da)
            pts.append((ax + math.cos(r) * 6 * MM, ay + math.sin(r) * 6 * MM))
        renk = (255, 80, 80, 70) if a.goruyor else (255, 255, 120, 55)
        pygame.draw.polygon(kaplama, renk, pts)
    ekran.blit(kaplama, (hx, hy))
    for a in hedefler_oyun:
        if not a.gitti:
            pygame.draw.circle(ekran, a.info["renkler"][0], (int(hx + a.x * MM), int(hy + a.y * MM)), 4)
    px, py = hx + oy.x * MM, hy + oy.y * MM
    pygame.draw.line(ekran, (255, 240, 120), (px, py), (px + math.cos(oy.aci) * 9, py + math.sin(oy.aci) * 9), 2)
    pygame.draw.circle(ekran, (255, 230, 60), (int(px), int(py)), 3)
    pygame.draw.rect(ekran, (200, 200, 210), (hx, hy, MW * MM, MH * MM), 1)
    yaz(ekran, bolge_adi(oy.x, oy.y), F_KUCUK, (255, 235, 140), hx + (MW * MM) // 2, hy + MH * MM + 12)


def ciz_mesajlar(y0=30):
    for i, m in enumerate(mesajlar):
        yaz(ekran, m[0], F_KUCUK, (255, 255, 200), W // 2, y0 + i * 24)


def yetenek_kutusu(x, y, tus, ad, kalan, toplam, aktif=False):
    r = pygame.Rect(x, y, 150, 34)
    pygame.draw.rect(ekran, (25, 25, 35), r, border_radius=6)
    hazir = kalan <= 0
    if not hazir:
        oran = 1 - min(1.0, kalan / toplam)
        pygame.draw.rect(ekran, (70, 70, 95), (x, y, int(150 * oran), 34), border_radius=6)
    pygame.draw.rect(ekran, (255, 220, 90) if (hazir or aktif) else (110, 110, 130), r, 2, border_radius=6)
    yaz(ekran, "%s : %s" % (tus, ad), F_KUCUK, (255, 255, 255) if hazir else (170, 170, 180), x + 75, y + 17)


def ciz_oyun():
    bob = math.sin(bob_t) * 4 if oy.yuruyor else 0
    karanlik = isik_t > 0
    sahne_ciz(oy.x, oy.y, oy.aci, bob, 0.4 if karanlik else 1.0)

    sirali = sorted((a for a in hedefler_oyun if not a.gitti),
                    key=lambda a: -((a.x - oy.x) ** 2 + (a.y - oy.y) ** 2))
    for a in sirali:
        if a.panik > 0 or a.cikis > 0:
            mod = "korku"
        else:
            on = math.cos(a.aci) * (oy.x - a.x) + math.sin(a.aci) * (oy.y - a.y) > 0
            mod = "on" if on else "arka"
        sonuc = sprite_ciz(a.x, a.y, a.sprites[mod], oy.x, oy.y, oy.aci, bob, 0.55 if karanlik else 1.0)
        # etiket/ünlem sadece kişi duvarın arkasında kalmadıysa çizilir
        if sonuc and 0 <= int(sonuc[0]) // COLW < NRAY and sonuc[2] < ZBUF[int(sonuc[0]) // COLW]:
            ex, ey = int(sonuc[0]), max(20, sonuc[1] - 24)
            if a.goruyor:
                yaz(ekran, "!", F_BUYUK, (255, 60, 60), ex, ey)
            elif a.merak:
                yaz(ekran, "?", F_BUYUK, (255, 220, 80), ex, ey)
            else:
                yaz(ekran, a.isim, F_KUCUK, (240, 240, 240), ex, max(20, sonuc[1] - 18))

    ekran.blit(VIN_KOYU, (0, 0))
    if karanlik or oy.sakli:
        karart(110 if karanlik else 90)
    if sus > 0.01:
        VIN_KIRMIZI.set_alpha(int(255 * min(1.0, sus * 1.1)))
        ekran.blit(VIN_KIRMIZI, (0, 0))
    if buu_t > 0:
        FLASH.fill((255, 255, 255))
        FLASH.set_alpha(int(150 * buu_t / 0.7))
        ekran.blit(FLASH, (0, 0))
        sarsinti = random.randint(-6, 6)
        yaz(ekran, "BUU!", F_DEV, (220, 20, 20), W // 2 + sarsinti, H // 2 - 40 + sarsinti)
    if yak_t > 0:
        FLASH.fill((200, 0, 0))
        FLASH.set_alpha(int(170 * min(1.0, yak_t)))
        ekran.blit(FLASH, (0, 0))

    # --- HUD ---
    for i in range(can):
        kalp_ciz(14 + i * 30, 12, 24, (230, 50, 80))
    kalan = sum(1 for a in hedefler_oyun if not a.gitti)
    yaz(ekran, "Kalan Hedefler: %d" % kalan, F_KUCUK, (255, 255, 255), 14, 52, False)
    yaz(ekran, "Ceza: %d/3" % ceza_puan, F_KUCUK, (255, 130, 130), 14, 74, False)
    yaz(ekran, "Süre: %d:%02d" % (int(sure) // 60, int(sure) % 60), F_KUCUK, (255, 255, 255), 14, 96, False)
    if OYUN is OKUL:
        okul, kalan_saniye = okul_durumu()
        yaz(ekran, "%s: %02d sn" % (okul, int(math.ceil(kalan_saniye))),
            F_KUCUK, okul_durumu_renk(), 14, 118, False)
    elif len(OYUN["bolumler"]) > 1:
        yaz(ekran, "Bölüm %d/%d" % (BOLUM_I + 1, len(OYUN["bolumler"])), F_KUCUK, (160, 220, 255), 14, 118, False)
    pygame.draw.circle(ekran, (255, 255, 255), (W // 2, H // 2), 3, 1)

    if OYUN["ses_firlat"]:
        yetenek_kutusu(14, H - 78, "Q", "SES AT", ses_bek, SES_BEKLEME)
        yetenek_kutusu(14, H - 38, "F", "IŞIK SÖNDÜR", isik_bek, ISIK_BEKLEME, karanlik)

    if oy.sakli:
        yaz(ekran, "[ SAKLANDIN - GÖRÜNMEZSİN ]  E : çık", F_ORTA, (100, 255, 120), W // 2, H - 150)
    else:
        if oy.sinsi:
            yaz(ekran, "SİNSİ MOD", F_KUCUK, (150, 220, 255), W // 2 + 230, H - 30)
        if yakinda_esya(oy.x, oy.y):
            yaz(ekran, "E : Saklan", F_KUCUK, (255, 255, 150), W // 2, H - 180)

    if sus > 0.01:
        pygame.draw.rect(ekran, (30, 30, 30), (W // 2 - 110, H - 44, 220, 12))
        pygame.draw.rect(ekran, (255, 140, 0), (W // 2 - 110, H - 44, int(220 * sus), 12))
        yaz(ekran, "ŞÜPHE", F_KUCUK, (255, 200, 120), W // 2, H - 58)

    if kor_hedef is not None and bekleme <= 0 and not oy.sakli:
        pals = 0.7 + 0.3 * math.sin(pygame.time.get_ticks() / 120)
        yaz(ekran, "BOŞLUK / SOL TIK : BUU!  (" + kor_hedef.isim + ")", F_ORTA,
            (255, int(220 * pals), 80), W // 2, H - 110)
    elif bekleme > 0:
        pygame.draw.rect(ekran, (30, 30, 30), (W // 2 - 60, H - 100, 120, 8))
        pygame.draw.rect(ekran, (200, 80, 80), (W // 2 - 60, H - 100, int(120 * (1 - bekleme / 2.5)), 8))

    if baslik_t > 0:
        yaz(ekran, BOLUM["ad"], F_BUYUK, (255, 230, 120), W // 2, 170)
    ciz_mesajlar(30 if baslik_t <= 0 else 230)
    mini_harita()


# ---------------------------- MENÜLER -------------------------------
def menu_metinleri():
    if OYUN["secilebilir"]:
        b2 = "HEDEF SEÇ (%d/3)" % len(secili_hedefler)
    else:
        b2 = "BÖLÜM: %d/%d   (tıkla: değiştir)" % (BOLUM_I + 1, len(OYUN["bolumler"]))
    return [
        "OYNA: " + OYUN["ad"],
        "OYUN DEĞİŞTİR",
        b2,
        "NASIL OYNANIR",
        "SES: " + ("AÇIK" if ses_ac else ("KAPALI" if SES_VAR else "YOK")),
        "ÇIKIŞ",
    ]


N_MENU = 6


def butonlar():
    return [pygame.Rect(W // 2 - 230, 205 + i * 56, 460, 46) for i in range(N_MENU)]


def ciz_menu(t):
    parlak = 1.0 if random.random() > 0.03 else 0.5
    kx, ky = BOLUM["menu_kamera"]
    sahne_ciz(kx, ky, t * 0.25, 0, parlak)
    karart(130)
    ekran.blit(VIN_KOYU, (0, 0))
    yo = math.sin(t * 2) * 4
    yaz(ekran, "SİNSİ ÇOCUK 3D", F_DEV, (200, 30, 30), W // 2, 80 + yo)
    yaz(ekran, OYUN["ad"] + ": " + OYUN["alt"], F_KUCUK, (230, 230, 230), W // 2, 148)
    for i, (r, m) in enumerate(zip(butonlar(), menu_metinleri())):
        sec = i == secim
        pygame.draw.rect(ekran, (150, 30, 30) if sec else (35, 30, 45), r, border_radius=10)
        pygame.draw.rect(ekran, (255, 210, 90) if sec else (110, 100, 130), r, 2, border_radius=10)
        yaz(ekran, m, F_ORTA, (255, 255, 255) if sec else (190, 190, 200), r.centerx, r.centery)
    ciz_mesajlar(H - 40)


_KUCUK_HARITA = {}


def kucuk_harita(oyun_i, olcek):
    anahtar = (oyun_i, olcek)
    if anahtar not in _KUCUK_HARITA:
        oyun = OYUNLAR[oyun_i]
        h = oyun["bolumler"][0]["harita"]
        s = pygame.Surface((len(h[0]) * olcek, len(h) * olcek))
        s.fill((18, 18, 24))
        for y, satir in enumerate(h):
            for x, c in enumerate(satir):
                if c == "#":
                    col = (90, 90, 108)
                elif c == ".":
                    continue
                else:
                    r, g, b = oyun["renk"].get(c, (120, 120, 130))
                    col = (r * 3 // 4, g * 3 // 4, b * 3 // 4)
                pygame.draw.rect(s, col, (x * olcek, y * olcek, olcek, olcek))
        _KUCUK_HARITA[anahtar] = s
    return _KUCUK_HARITA[anahtar]


def kart_kutusu(i, n):
    w = (W - 80 - 30 * (n - 1)) // n
    return pygame.Rect(40 + i * (w + 30), 100, w, 430)


def ciz_oyun_sec():
    ekran.fill((16, 14, 24))
    yaz(ekran, "OYUN DEĞİŞTİR", F_BUYUK, (255, 220, 90), W // 2, 50)
    n = len(OYUNLAR)
    for i, o in enumerate(OYUNLAR):
        r = kart_kutusu(i, n)
        odak = i == oyun_odak
        secili = i == OYUN_I
        pygame.draw.rect(ekran, (36, 32, 52) if not odak else (52, 40, 70), r, border_radius=14)
        pygame.draw.rect(ekran, (255, 220, 90) if odak else (100, 95, 125), r, 4 if odak else 2, border_radius=14)
        yaz(ekran, o["ad"], F_ORTA, (255, 255, 255), r.centerx, r.y + 30)
        yaz(ekran, o["alt"], F_KUCUK, (190, 190, 210), r.centerx, r.y + 58)
        mw = len(o["bolumler"][0]["harita"][0])
        olcek = max(3, min(8, (r.w - 60) // mw))
        th = kucuk_harita(i, olcek)
        ekran.blit(th, th.get_rect(midtop=(r.centerx, r.y + 80)))
        pygame.draw.rect(ekran, (160, 160, 180), th.get_rect(midtop=(r.centerx, r.y + 80)), 1)
        y0 = r.y + 80 + th.get_height() + 22
        for j, satir in enumerate(o["ozet"]):
            yaz(ekran, "- " + satir, F_KUCUK, (235, 235, 240), r.x + 24, y0 + j * 24, False)
        bolum_s = len(o["bolumler"])
        yaz(ekran, "%d bölüm" % bolum_s, F_KUCUK, (160, 220, 255), r.x + 24, r.bottom - 74, False)
        if secili:
            rozet = pygame.Rect(r.x + 24, r.bottom - 48, r.w - 48, 34)
            pygame.draw.rect(ekran, (50, 130, 70), rozet, border_radius=8)
            yaz(ekran, "ŞU AN SEÇİLİ", F_KUCUK, (255, 255, 255), rozet.centerx, rozet.centery)
        else:
            rozet = pygame.Rect(r.x + 24, r.bottom - 48, r.w - 48, 34)
            pygame.draw.rect(ekran, (150, 30, 30) if odak else (60, 50, 80), rozet, border_radius=8)
            yaz(ekran, "BU OYUNU SEÇ", F_KUCUK, (255, 255, 255), rozet.centerx, rozet.centery)
    yaz(ekran, "SOL / SAĞ OK : gezin     ENTER veya tıkla : seç     ESC : geri", F_KUCUK, (170, 170, 180), W // 2, H - 24)


def hedef_kutusu(i):
    return pygame.Rect(45, 105 + i * 62, 255, 50)


def ciz_hedef_sec():
    ekran.fill((20, 20, 30))
    yaz(ekran, "HEDEF SEÇİMİ (1-3 kişi)", F_BUYUK, (255, 220, 90), W // 2, 45)
    for i, isim in enumerate(HEDEFLER):
        r = hedef_kutusu(i)
        sec = isim in secili_hedefler
        odak = i == hedef_secim_idx
        sinif = HEDEFLER[isim]["sinif"]
        dolgu = (55, 145, 80) if sec else ((45, 55, 85) if sinif == "Hoca" else (45, 75, 65))
        pygame.draw.rect(ekran, dolgu, r, border_radius=8)
        pygame.draw.rect(ekran, (255, 220, 90) if odak else (100, 100, 120), r, 3 if odak else 1, border_radius=8)
        yaz(ekran, isim, F_KUCUK, (255, 255, 255), r.centerx, r.centery)
        yaz(ekran, ("[SEÇİLİ] " if sec else "") + HEDEFLER[isim]["aciklama"], F_KUCUK,
            (120, 255, 150) if sec else (210, 210, 220), 315, 130 + i * 62, False)
    yaz(ekran, "Seçili: %d/3" % len(secili_hedefler), F_ORTA, (255, 255, 255), W - 110, 60)
    yaz(ekran, "Tıkla veya BOŞLUK : seç/kaldır     ENTER veya ESC : geri", F_KUCUK, (170, 170, 180), W // 2, H - 25)
    ciz_mesajlar(H - 60)


def ciz_yardim(t):
    kx, ky = BOLUM["menu_kamera"]
    sahne_ciz(kx, ky, t * 0.25, 0, 0.8)
    karart(190)
    yaz(ekran, "NASIL OYNANIR: " + OYUN["ad"], F_BUYUK, (255, 220, 90), W // 2, 50)
    for i, s in enumerate(OYUN["yardim"]):
        yaz(ekran, s, F_KUCUK, (240, 240, 240), W // 2, 125 + i * 36)
    yaz(ekran, "Geri dönmek için herhangi bir tuşa bas", F_KUCUK, (170, 170, 180), W // 2, H - 25)


def sure_yaz():
    return "%d:%02d" % (int(sure) // 60, int(sure) % 60)


def ciz_son():
    ciz_oyun()
    karart(170)
    kazandi = durum == "kazandin"
    if kazandi and OYUN["yildiz"]:
        yaz(ekran, "OYUNU BİTİRDİN!", F_DEV, (255, 220, 90), W // 2, 150)
        yaz(ekran, "Malikâneyi de korkuttun! Son bölüm süresi: " + sure_yaz(), F_ORTA, (240, 240, 240), W // 2, 250)
        toplam = sum(OYUN["yildizlar"].values())
        for i in range(3):
            yildiz_ciz(W // 2 - 70 + i * 70, 320, 28, i < yildiz_say)
        yaz(ekran, "Toplam yıldız: %d/%d" % (toplam, 3 * len(OYUN["bolumler"])), F_ORTA, (255, 230, 140), W // 2, 385)
        yaz(ekran, "R : baştan oyna        M : ana menü", F_ORTA, (200, 200, 210), W // 2, 450)
        return
    yaz(ekran, "KAZANDIN!" if kazandi else "CEZA ALDIN!", F_DEV,
        (255, 220, 90) if kazandi else (220, 40, 40), W // 2, 185)
    alt = ("Hedefleri kaçırdın! Süre: " + sure_yaz() if kazandi
           else "3 ceza sınırına ulaştın. (%s)" % (son_ceza or "Disiplin cezası"))
    yaz(ekran, alt, F_ORTA, (240, 240, 240), W // 2, 305)
    yaz(ekran, "R : Tekrar Oyna        M : Ana Menü", F_ORTA, (200, 200, 210), W // 2, 400)


def ciz_bolum_bitti():
    ciz_oyun()
    karart(170)
    yaz(ekran, "BÖLÜM TAMAM!", F_DEV, (255, 220, 90), W // 2, 140)
    yaz(ekran, "%s   Süre: %s   Ceza: %d   (hedef süre: %d sn)" % (BOLUM["ad"], sure_yaz(), ceza_puan, BOLUM["par"]),
        F_KUCUK, (240, 240, 240), W // 2, 230)
    for i in range(3):
        yildiz_ciz(W // 2 - 80 + i * 80, 310, 32, i < yildiz_say)
    yaz(ekran, "ENTER : sonraki bölüm        M : ana menü", F_ORTA, (200, 200, 210), W // 2, 410)


def ciz_pause():
    karart(150)
    yaz(ekran, "DURAKLATILDI", F_BUYUK, (255, 255, 255), W // 2, 230)
    yaz(ekran, "ESC : Devam Et        M : Ana Menü", F_ORTA, (210, 210, 220), W // 2, 320)


# ====================================================================
#  OLAYLAR VE ANA DÖNGÜ
# ====================================================================
def cikis():
    pygame.quit()
    sys.exit()


def hedef_degistir(isim):
    if isim in secili_hedefler:
        secili_hedefler.remove(isim)
    elif len(secili_hedefler) < 3:
        secili_hedefler.append(isim)
    else:
        mesaj("En fazla 3 kişi seçebilirsin. Önce birini kaldır.", 2)
    cal("tikla")


def oyun_sec_onayla(i):
    global oyun_odak, secim
    cal("tikla")
    if i != OYUN_I:
        oyun_yukle(i)
        mesaj("Oyun değişti: " + OYUN["ad"], 2.5)
    oyun_odak = i
    secim = 0
    durum_ayarla("menu")


def menu_sec(i):
    global ses_ac, oyun_odak
    cal("tikla")
    if i == 0:
        if OYUN["secilebilir"] and not secili_hedefler:
            mesaj("En az 1 hedef seçmelisin!", 2.5)
            durum_ayarla("hedef_sec")
        else:
            yeni_oyun()
    elif i == 1:
        oyun_odak = OYUN_I
        durum_ayarla("oyun_sec")
    elif i == 2:
        if OYUN["secilebilir"]:
            durum_ayarla("hedef_sec")
        else:
            n = min(OYUN["acik"], len(OYUN["bolumler"]))
            bolum_yukle(OYUN, (BOLUM_I + 1) % n)
            if n == 1:
                mesaj("Diğer bölümler için önce bölümü bitir.", 2.5)
    elif i == 3:
        durum_ayarla("yardim")
    elif i == 4 and SES_VAR:
        ses_ac = not ses_ac
        muzik_ayarla()
    elif i == 5:
        cikis()


def olay(e):
    global secim, hedef_secim_idx, oyun_odak
    if e.type == pygame.QUIT:
        cikis()

    if durum == "menu":
        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_UP, pygame.K_w):
                secim = (secim - 1) % N_MENU
                cal("sec")
            elif e.key in (pygame.K_DOWN, pygame.K_s):
                secim = (secim + 1) % N_MENU
                cal("sec")
            elif e.key in (pygame.K_RETURN, pygame.K_SPACE):
                menu_sec(secim)
        elif e.type == pygame.MOUSEMOTION:
            for i, r in enumerate(butonlar()):
                if r.collidepoint(e.pos) and secim != i:
                    secim = i
                    cal("sec")
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for i, r in enumerate(butonlar()):
                if r.collidepoint(e.pos):
                    menu_sec(i)
                    break

    elif durum == "oyun_sec":
        n = len(OYUNLAR)
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                durum_ayarla("menu")
            elif e.key in (pygame.K_LEFT, pygame.K_a):
                oyun_odak = (oyun_odak - 1) % n
                cal("sec")
            elif e.key in (pygame.K_RIGHT, pygame.K_d):
                oyun_odak = (oyun_odak + 1) % n
                cal("sec")
            elif e.key in (pygame.K_RETURN, pygame.K_SPACE):
                oyun_sec_onayla(oyun_odak)
        elif e.type == pygame.MOUSEMOTION:
            for i in range(n):
                if kart_kutusu(i, n).collidepoint(e.pos) and oyun_odak != i:
                    oyun_odak = i
                    cal("sec")
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for i in range(n):
                if kart_kutusu(i, n).collidepoint(e.pos):
                    oyun_sec_onayla(i)
                    break

    elif durum == "hedef_sec":
        tum = list(HEDEFLER.keys())
        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_ESCAPE, pygame.K_RETURN):
                durum_ayarla("menu")
            elif e.key in (pygame.K_UP, pygame.K_w):
                hedef_secim_idx = (hedef_secim_idx - 1) % len(tum)
                cal("sec")
            elif e.key in (pygame.K_DOWN, pygame.K_s):
                hedef_secim_idx = (hedef_secim_idx + 1) % len(tum)
                cal("sec")
            elif e.key == pygame.K_SPACE:
                hedef_degistir(tum[hedef_secim_idx])
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for i, isim in enumerate(tum):
                if hedef_kutusu(i).collidepoint(e.pos):
                    hedef_secim_idx = i
                    hedef_degistir(isim)

    elif durum == "yardim":
        if e.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
            cal("tikla")
            durum_ayarla("menu")

    elif durum == "oyun":
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                durum_ayarla("pause")
            elif e.key == pygame.K_SPACE:
                korkut()
            elif e.key == pygame.K_e:
                saklanma_kontrol()
            elif e.key == pygame.K_q:
                ses_at()
            elif e.key == pygame.K_f:
                isik_ac()
        elif e.type == pygame.MOUSEMOTION:
            oy.aci += e.rel[0] * 0.003
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            korkut()

    elif durum == "pause":
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_ESCAPE:
                durum_ayarla("oyun")
            elif e.key == pygame.K_m:
                durum_ayarla("menu")

    elif durum == "bolum_bitti":
        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_RETURN, pygame.K_SPACE):
                yeni_oyun(BOLUM_I + 1)
            elif e.key in (pygame.K_m, pygame.K_ESCAPE):
                bolum_yukle(OYUN, min(BOLUM_I + 1, len(OYUN["bolumler"]) - 1))
                durum_ayarla("menu")

    elif durum in ("kazandin", "kaybettin"):
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_r:
                yeni_oyun(0 if (durum == "kazandin" and OYUN["yildiz"]) else BOLUM_I)
            elif e.key in (pygame.K_m, pygame.K_ESCAPE):
                durum_ayarla("menu")


def guncelle_ertelenecek(dt):
    kalan = []
    for item in ertele:
        item[0] -= dt
        if item[0] <= 0:
            cal(item[1], item[2])
        else:
            kalan.append(item)
    ertele[:] = kalan


def yukleniyor(metin):
    ekran.fill((10, 8, 14))
    yaz(ekran, metin, F_ORTA, (220, 220, 220), W // 2, H // 2)
    pygame.display.flip()
    pygame.event.pump()


def hazirla():
    global SES, MUZIK, VIN_KOYU, VIN_KIRMIZI
    yukleniyor("Hazırlanıyor...")
    VIN_KOYU = vinyet((0, 0, 0), 0.75)
    VIN_KIRMIZI = vinyet((180, 15, 15), 0.85)
    oyun_yukle(0)
    if SES_VAR:
        yukleniyor("Sesler hazırlanıyor...")
        SES = sesleri_uret()
        MUZIK = muzik_uret()
        MUZIK.play(-1)
        muzik_ayarla()


def main():
    global menu_t
    hazirla()
    while True:
        dt = min(0.05, clock.tick(60) / 1000.0)
        for e in pygame.event.get():
            olay(e)
        guncelle_ertelenecek(dt)

        if durum == "menu":
            menu_t += dt
            mesaj_tik(dt)
            ciz_menu(menu_t)
        elif durum == "oyun_sec":
            ciz_oyun_sec()
        elif durum == "hedef_sec":
            mesaj_tik(dt)
            ciz_hedef_sec()
        elif durum == "yardim":
            menu_t += dt
            ciz_yardim(menu_t)
        elif durum == "oyun":
            guncelle_oyun(dt)
            ciz_oyun()
        elif durum == "pause":
            ciz_oyun()
            ciz_pause()
        elif durum == "bolum_bitti":
            ciz_bolum_bitti()
        else:
            ciz_son()
        pygame.display.flip()


if __name__ == "__main__":
    main()