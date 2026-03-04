
import random
import time
import os
import sys
from dataclasses import dataclass, field
from typing import List, Optional, Dict

class C:
    RED    = "\033[91m"
    GREEN  = "\033[92m"
    YELLOW = "\033[93m"
    BLUE   = "\033[94m"
    PURPLE = "\033[95m"
    CYAN   = "\033[96m"
    WHITE  = "\033[97m"
    GOLD   = "\033[38;5;220m"
    ORANGE = "\033[38;5;208m"
    RESET  = "\033[0m"
    BOLD   = "\033[1m"

def clr():
    os.system('cls' if os.name == 'nt' else 'clear')

def slow(text, delay=0.03):
    for ch in text:
        print(ch, end='', flush=True)
        time.sleep(delay)
    print()

def bar(current, maximum, length=20, color=C.GREEN):
    filled = int(length * current / maximum) if maximum > 0 else 0
    bar_str = "█" * filled + "░" * (length - filled)
    return f"{color}{bar_str}{C.RESET}"

def sep(char="═", length=60, color=C.CYAN):
    print(f"{color}{char * length}{C.RESET}")

def header(title, color=C.GOLD):
    sep()
    print(f"{color}{C.BOLD}{'':^5}{title:^50}{C.RESET}")
    sep()

ITEM_RARITIES = {
    "Common":    (C.WHITE,  1.0),
    "Uncommon":  (C.GREEN,  0.45),
    "Rare":      (C.BLUE,   0.25),
    "Epic":      (C.PURPLE, 0.10),
    "Legendary": (C.GOLD,   0.04),
}

WEAPONS = [
    ("Kırık Kılıç",      (3,7),   "Common"),
    ("Demir Kılıç",      (6,12),  "Common"),
    ("Uzun Kılıç",       (9,16),  "Uncommon"),
    ("Rünlü Kılıç",      (14,22), "Rare"),
    ("Ejder Kılıcı",     (20,30), "Epic"),
    ("Kaderin Kılıcı",   (30,45), "Legendary"),
    ("Odun Sopa",        (2,5),   "Common"),
    ("Demir Balta",      (7,13),  "Common"),
    ("Savaş Baltası",    (12,20), "Uncommon"),
    ("Kor Baltası",      (18,28), "Rare"),
    ("Şimşek Asası",     (16,26), "Rare"),
    ("Ölüm Asası",       (25,38), "Epic"),
    ("Tanrı Yayı",       (28,42), "Legendary"),
]

ARMORS = [
    ("Deri Zırh",        5,  "Common"),
    ("Zincir Zırh",      12, "Common"),
    ("Plaka Zırh",       20, "Uncommon"),
    ("Rünlü Zırh",       30, "Rare"),
    ("Ejder Zırhı",      45, "Epic"),
    ("Ölümsüz Zırh",     65, "Legendary"),
]

POTIONS = [
    ("Küçük Can İksiri",  (20,40),  "Common",    "hp"),
    ("Orta Can İksiri",   (50,80),  "Uncommon",  "hp"),
    ("Büyük Can İksiri",  (100,150),"Rare",      "hp"),
    ("Güç İksiri",        (5,15),   "Uncommon",  "str"),
    ("Hız İksiri",        (3,8),    "Rare",      "spd"),
]

@dataclass
class Item:
    name: str
    itype: str         
    rarity: str
    value: int
    dmg_min: int = 0
    dmg_max: int = 0
    defense: int = 0
    heal_min: int = 0
    heal_max: int = 0
    stat_type: str = ""
    stat_bonus: int = 0

    def color(self):
        return ITEM_RARITIES[self.rarity][0]

    def display(self):
        c = self.color()
        if self.itype == "weapon":
            return f"{c}[{self.rarity}] {self.name}{C.RESET} (Hasar: {self.dmg_min}-{self.dmg_max}) | Değer: {C.GOLD}{self.value}g{C.RESET}"
        elif self.itype == "armor":
            return f"{c}[{self.rarity}] {self.name}{C.RESET} (Savunma: +{self.defense}) | Değer: {C.GOLD}{self.value}g{C.RESET}"
        else:
            return f"{c}[{self.rarity}] {self.name}{C.RESET} (İyileşme: {self.heal_min}-{self.heal_max}) | Değer: {C.GOLD}{self.value}g{C.RESET}"

def gen_weapon(forced_rarity=None):
    if forced_rarity:
        pool = [w for w in WEAPONS if w[2] == forced_rarity]
        if not pool: pool = WEAPONS
    else:
        # Ağırlıklı seçim
        pool = []
        for w in WEAPONS:
            weight = int(ITEM_RARITIES[w[2]][1] * 100)
            pool.extend([w] * weight)
    w = random.choice(pool)
    dmg_min, dmg_max = w[1]
    rarity = w[2]
    value = int((dmg_min + dmg_max) / 2 * ITEM_RARITIES[rarity][1] * 20 + random.randint(5,20))
    return Item(w[0], "weapon", rarity, value, dmg_min=dmg_min, dmg_max=dmg_max)

def gen_armor(forced_rarity=None):
    if forced_rarity:
        pool = [a for a in ARMORS if a[2] == forced_rarity]
        if not pool: pool = ARMORS
    else:
        pool = []
        for a in ARMORS:
            weight = int(ITEM_RARITIES[a[2]][1] * 100)
            pool.extend([a] * weight)
    a = random.choice(pool)
    rarity = a[2]
    value = int(a[1] * ITEM_RARITIES[rarity][1] * 15 + random.randint(5,15))
    return Item(a[0], "armor", rarity, value, defense=a[1])

def gen_potion():
    p = random.choice(POTIONS)
    h_min, h_max = p[1]
    return Item(p[0], "potion", p[2], random.randint(8,25), heal_min=h_min, heal_max=h_max, stat_type=p[3])


CLASSES = {
    "Savaşçı": {
        "desc": "Güçlü ve dayanıklı. Yüksek HP ve savunma.",
        "hp": 120, "str": 15, "agi": 8, "int": 5, "def": 10,
        "hp_per_lvl": 25, "str_per_lvl": 3, "agi_per_lvl": 1,
        "skill": "Berserker Saldırı",
        "skill_desc": "3 tur boyunca %50 daha fazla hasar ver",
        "color": C.RED
    },
    "Büyücü": {
        "desc": "Güçlü büyüler. Düşük HP ama yüksek hasar.",
        "hp": 80, "str": 8, "agi": 10, "int": 20, "def": 4,
        "hp_per_lvl": 15, "str_per_lvl": 1, "agi_per_lvl": 2,
        "skill": "Ateş Topu",
        "skill_desc": "Düşmana 40-80 büyü hasarı ver",
        "color": C.BLUE
    },
    "Hırsız": {
        "desc": "Hızlı ve hileci. Kritik vuruş şansı yüksek.",
        "hp": 90, "str": 12, "agi": 18, "int": 8, "def": 6,
        "hp_per_lvl": 18, "str_per_lvl": 2, "agi_per_lvl": 3,
        "skill": "Gölge Darbesi",
        "skill_desc": "%40 kritik şansıyla 2x hasar ver",
        "color": C.PURPLE
    },
    "Paladin": {
        "desc": "Denge ustası. İyileşme ve savaş kombine.",
        "hp": 100, "str": 13, "agi": 9, "int": 12, "def": 8,
        "hp_per_lvl": 22, "str_per_lvl": 2, "agi_per_lvl": 2,
        "skill": "Kutsal Işın",
        "skill_desc": "30-60 hasar ver ve 20-40 HP iyileş",
        "color": C.GOLD
    },
}

@dataclass
class Character:
    name: str
    cls: str
    level: int = 1
    exp: int = 0
    gold: int = 50
    kills: int = 0
    boss_kills: int = 0


    max_hp: int = 0
    hp: int = 0
    strength: int = 0
    agility: int = 0
    intelligence: int = 0
    defense: int = 0

    
    weapon: Optional[Item] = None
    armor: Optional[Item] = None
    inventory: List[Item] = field(default_factory=list)


    skill_cooldown: int = 0
    berserker_turns: int = 0

    def __post_init__(self):
        d = CLASSES[self.cls]
        self.max_hp    = d["hp"]
        self.hp        = d["hp"]
        self.strength  = d["str"]
        self.agility   = d["agi"]
        self.intelligence = d["int"]
        self.defense   = d["def"]
        # Başlangıç ekipmanı
        self.weapon = gen_weapon("Common")
        self.armor  = gen_armor("Common")

    def exp_needed(self):
        return int(100 * (1.4 ** (self.level - 1)))

    def add_exp(self, amount):
        self.exp += amount
        leveled = []
        while self.exp >= self.exp_needed():
            self.exp -= self.exp_needed()
            self.level_up()
            leveled.append(self.level)
        return leveled

    def level_up(self):
        d = CLASSES[self.cls]
        self.level += 1
        old_max = self.max_hp
        self.max_hp    += d["hp_per_lvl"]
        self.hp        = min(self.hp + d["hp_per_lvl"], self.max_hp)
        self.strength  += d["str_per_lvl"]
        self.agility   += d["agi_per_lvl"]
        self.intelligence += 1

    def total_defense(self):
        base = self.defense
        if self.armor:
            base += self.armor.defense
        return base

    def attack_damage(self):
        base = self.strength
        if self.weapon:
            base += random.randint(self.weapon.dmg_min, self.weapon.dmg_max)
        else:
            base += random.randint(1, 5)


        if self.berserker_turns > 0:
            base = int(base * 1.5)


        crit = False
        crit_chance = 0.1 + (self.agility * 0.01)
        if self.cls == "Hırsız":
            crit_chance += 0.15
        if random.random() < crit_chance:
            base = int(base * 2.0)
            crit = True
        return base, crit

    def use_skill(self, enemy):
        if self.skill_cooldown > 0:
            return None, f"{C.RED}Skill bekleme süresinde! ({self.skill_cooldown} tur kaldı){C.RESET}"

        self.skill_cooldown = 4
        d = CLASSES[self.cls]
        msg = []

        if self.cls == "Savaşçı":
            self.berserker_turns = 3
            msg.append(f"{C.RED}⚔️  BERSERKER MODU! 3 tur boyunca +%50 hasar!{C.RESET}")
            dmg, crit = self.attack_damage()
            enemy.hp -= dmg
            msg.append(f"   Berserker saldırı: {C.RED}{dmg}{C.RESET} hasar!")

        elif self.cls == "Büyücü":
            dmg = random.randint(40, 80) + self.intelligence * 2
            enemy.hp -= dmg
            msg.append(f"{C.BLUE}🔥 ATEŞ TOPU! {C.RED}{dmg}{C.RESET} büyü hasarı!")

        elif self.cls == "Hırsız":
            if random.random() < 0.40:
                dmg, _ = self.attack_damage()
                dmg = int(dmg * 2)
                enemy.hp -= dmg
                msg.append(f"{C.PURPLE}🗡️  GÖLGE DARBESİ KRİTİK! {C.RED}{dmg}{C.RESET} hasar!")
            else:
                dmg, _ = self.attack_damage()
                enemy.hp -= dmg
                msg.append(f"{C.PURPLE}🗡️  Gölge Darbesi: {C.RED}{dmg}{C.RESET} hasar.")

        elif self.cls == "Paladin":
            dmg = random.randint(30, 60) + self.strength
            heal = random.randint(20, 40)
            enemy.hp -= dmg
            self.hp = min(self.hp + heal, self.max_hp)
            msg.append(f"{C.GOLD}✨ KUTSAL IŞIN! {C.RED}{dmg}{C.RESET} hasar + {C.GREEN}+{heal} HP iyileşme!{C.RESET}")

        return enemy, "\n".join(msg)

    def color(self):
        return CLASSES[self.cls]["color"]

    def status(self):
        c = self.color()
        exp_bar = bar(self.exp, self.exp_needed(), 15, C.CYAN)
        hp_bar  = bar(self.hp, self.max_hp, 15, C.GREEN if self.hp > self.max_hp//2 else C.RED)
        w_name = self.weapon.name if self.weapon else "Yok"
        a_name = self.armor.name  if self.armor  else "Yok"
        w_c = self.weapon.color() if self.weapon else C.WHITE
        a_c = self.armor.color()  if self.armor  else C.WHITE
        print(f"""
{c}╔══════════════════════════════════════════════════╗
║  {C.BOLD}{self.name:<20}{c}  Seviye: {C.YELLOW}{self.level:<5}{c}  Sınıf: {C.BOLD}{self.cls:<10}{c}║
╚══════════════════════════════════════════════════╝{C.RESET}
  HP  : {hp_bar} {C.GREEN}{self.hp}/{self.max_hp}{C.RESET}
  EXP : {exp_bar} {C.CYAN}{self.exp}/{self.exp_needed()}{C.RESET}
  ─────────────────────────────────
  ⚔  Güç    : {C.RED}{self.strength:<5}{C.RESET}  🛡  Savunma: {C.BLUE}{self.total_defense()}
{C.RESET}  ⚡ Çeviklik: {C.GREEN}{self.agility:<5}{C.RESET}  🔮 Zeka   : {C.PURPLE}{self.intelligence}
{C.RESET}  ─────────────────────────────────
  🗡  Silah  : {w_c}{w_name}{C.RESET}
  🛡  Zırh   : {a_c}{a_name}{C.RESET}
  💰 Altın  : {C.GOLD}{self.gold}g{C.RESET}   ☠ Öldürme: {C.RED}{self.kills}{C.RESET}   👑 Boss: {C.GOLD}{self.boss_kills}{C.RESET}
  📦 Envanter: {len(self.inventory)} eşya
""")


NORMAL_ENEMIES = [
    {"name": "Goblin",       "hp": (20,35),  "str": (4,8),   "def": (1,3),  "exp": (15,25),  "gold": (3,10),  "art": "👺"},
    {"name": "Kobold",       "hp": (25,40),  "str": (5,10),  "def": (2,4),  "exp": (18,30),  "gold": (4,12),  "art": "🦎"},
    {"name": "İskelet",      "hp": (30,45),  "str": (6,12),  "def": (3,6),  "exp": (22,35),  "gold": (5,15),  "art": "💀"},
    {"name": "Ork",          "hp": (45,70),  "str": (10,18), "def": (4,8),  "exp": (35,55),  "gold": (8,20),  "art": "👹"},
    {"name": "Troll",        "hp": (60,90),  "str": (14,22), "def": (5,10), "exp": (45,70),  "gold": (12,28), "art": "🧌"},
    {"name": "Harpya",       "hp": (40,60),  "str": (12,20), "def": (3,7),  "exp": (38,60),  "gold": (10,25), "art": "🦅"},
    {"name": "Vampir",       "hp": (55,85),  "str": (16,25), "def": (6,12), "exp": (50,80),  "gold": (15,35), "art": "🧛"},
    {"name": "Canavar",      "hp": (70,100), "str": (18,28), "def": (7,14), "exp": (60,90),  "gold": (18,40), "art": "👾"},
]

BOSSES = [
    {
        "name": "Goblin Kral",
        "title": "Mağaranın Efendisi",
        "hp": 200, "str": 18, "def": 8, "exp": 200, "gold": (80,150),
        "min_level": 2,
        "art": """
    {G}    👑
    {G}   👺👺👺
    {G}  👺 👺 👺
{R}⚔️  Goblin Kral  ⚔️{RST}""",
        "skills": ["Çığlık", "Sürü Saldırısı"],
        "drop_rarity": "Uncommon",
        "lore": "Goblinlerin en güçlü lideri. Yüzlerce goblin onun emrinde.",
    },
    {
        "name": "Kemik Kral",
        "title": "Ölümsüzlerin Efendisi",
        "hp": 350, "str": 28, "def": 15, "exp": 400, "gold": (150,250),
        "min_level": 5,
        "art": """
    {G}    👑💀
    {G}   💀💀💀
    {G}  ⚔️  💀  ⚔️
{R}☠  Kemik Kral  ☠{RST}""",
        "skills": ["Kemik Kalkan", "Ruh Çığlığı", "Ölü Kaldırma"],
        "drop_rarity": "Rare",
        "lore": "Antik bir büyücünün gazabıyla ölümsüzleşmiş korkunç iskelet savaşçı.",
    },
    {
        "name": "Ejder Zarith",
        "title": "Kor Ejderi",
        "hp": 600, "str": 45, "def": 25, "exp": 800, "gold": (300,500),
        "min_level": 8,
        "art": """
    {G}     🐉
    {G}  🔥🐉🔥
    {G} 🔥  🐉  🔥
{R}🔥  Ejder Zarith  🔥{RST}""",
        "skills": ["Ateş Nefesi", "Kuyruk Darbesi", "Ejder Öfkesi"],
        "drop_rarity": "Epic",
        "lore": "Bin yıl uyuyan antik ejder. Uyanışı depremlere yol açar.",
    },
    {
        "name": "Karanlık Tanrı Malachar",
        "title": "Yıkımın Efendisi",
        "hp": 1000, "str": 70, "def": 40, "exp": 2000, "gold": (600,1000),
        "min_level": 12,
        "art": """
    {G}  💀👑💀
    {G} 🌑 😈 🌑
    {G}⚡💀😈💀⚡
{R}🌑 Karanlık Tanrı Malachar 🌑{RST}""",
        "skills": ["Kıyamet Dalgası", "Ruh Emme", "Karanlık Portal", "Ölüm Kalkan"],
        "drop_rarity": "Legendary",
        "lore": "Dünyanın sonunu getirecek kadim kötülük. Ona meydan okumak ölüm demektir.",
    },
]

@dataclass
class Enemy:
    name: str
    title: str = ""
    hp: int = 50
    max_hp: int = 50
    strength: int = 10
    defense: int = 5
    exp_reward: int = 30
    gold_reward: int = 15
    is_boss: bool = False
    art: str = "👾"
    skills: List[str] = field(default_factory=list)
    drop_rarity: str = "Common"
    skill_used: bool = False
    rage_mode: bool = False

    def attack(self, player):
        dmg = random.randint(int(self.strength * 0.8), int(self.strength * 1.3))
        # Boss özel saldırılar
        if self.is_boss and self.skills and random.random() < 0.3:
            skill = random.choice(self.skills)
            if "Nefes" in skill or "Dalga" in skill or "Saldırı" in skill:
                dmg = int(dmg * 1.5)
                return dmg, f"🔥 {C.RED}{self.name} '{skill}' kullandı! {dmg} hasar!{C.RESET}"
            elif "Kalkan" in skill or "Emme" in skill:
                heal = random.randint(20, 50)
                self.hp = min(self.hp + heal, self.max_hp)
                return dmg, f"💜 {C.PURPLE}{self.name} '{skill}' kullandı! +{heal} HP iyileşti! {dmg} hasar!{C.RESET}"
            elif "Portal" in skill:
                dmg = int(dmg * 2)
                return dmg, f"🌑 {C.BLUE}{self.name} '{skill}' kullandı! {dmg} PORTAL HASARI!{C.RESET}"
        # Rage modu
        if self.is_boss and self.hp < self.max_hp * 0.3 and not self.rage_mode:
            self.rage_mode = True
        if self.rage_mode:
            dmg = int(dmg * 1.4)
        return dmg, f"{self.name} saldırdı! {C.RED}{dmg}{C.RESET} hasar."

    def hp_bar(self, length=25):
        c = C.RED if self.is_boss else C.ORANGE
        return bar(self.hp, self.max_hp, length, c)


def generate_loot(enemy: Enemy, player_level: int) -> List[Item]:
    loot = []


    weapon_chance = 0.35 if not enemy.is_boss else 0.85
    if random.random() < weapon_chance:
        if enemy.is_boss:
            w = gen_weapon(enemy.drop_rarity)
        else:
            w = gen_weapon()
        loot.append(w)


    armor_chance = 0.25 if not enemy.is_boss else 0.70
    if random.random() < armor_chance:
        if enemy.is_boss:
            a = gen_armor(enemy.drop_rarity)
        else:
            a = gen_armor()
        loot.append(a)


    potion_chance = 0.50 if not enemy.is_boss else 0.95
    if random.random() < potion_chance:
        count = random.randint(1, 3) if enemy.is_boss else 1
        for _ in range(count):
            loot.append(gen_potion())


    if enemy.is_boss:
        loot.append(gen_weapon(enemy.drop_rarity))
        loot.append(gen_armor(enemy.drop_rarity))

    return loot

def show_loot(loot: List[Item], gold: int):
    print(f"\n{C.GOLD}{'':=<50}")
    print(f"  💰 LOOT DÜŞTÜ!")
    print(f"{'':=<50}{C.RESET}")
    print(f"  {C.GOLD}Altın: +{gold}g{C.RESET}")
    for item in loot:
        print(f"  {item.display()}")
    print(f"{C.GOLD}{'':=<50}{C.RESET}\n")


def combat(player: Character, enemy: Enemy) -> bool:
    """True: oyuncu kazandı, False: oyuncu öldü"""
    clr()
    is_boss = enemy.is_boss
    turn = 1

    if is_boss:
        print(f"\n{C.RED}{C.BOLD}")
        print("╔══════════════════════════════════════════════╗")
        print(f"║           ⚠️  BOSS SAVAŞI BAŞLIYOR  ⚠️       ║")
        print(f"║         {enemy.name:<40}║")
        print("╚══════════════════════════════════════════════╝")
        print(C.RESET)
        art = enemy.art.replace("{G}", C.GOLD).replace("{R}", C.RED).replace("{RST}", C.RESET)
        print(art)
        print(f"\n{C.PURPLE}\" {enemy.lore if hasattr(enemy, 'lore') else ''} \"{C.RESET}\n")
        input(f"{C.YELLOW}  [ENTER ile savaşa başla]{C.RESET}")
    else:
        print(f"\n{C.ORANGE}⚔️  {enemy.art} {enemy.name} saldırdı!{C.RESET}\n")

    while player.hp > 0 and enemy.hp > 0:
        clr()

        # Başlık
        if is_boss:
            print(f"\n{C.RED}{C.BOLD}  ⚔️  BOSS SAVAŞI - TUR {turn}  ⚔️{C.RESET}")
            if enemy.rage_mode:
                print(f"{C.RED}  🔥 ÖFKE MODU AKTİF! 🔥{C.RESET}")
        else:
            print(f"\n{C.ORANGE}  ⚔️  Savaş - Tur {turn}{C.RESET}")

        sep("─")

        # Düşman HP
        e_title = f" [{enemy.title}]" if enemy.title else ""
        print(f"  {C.RED}{enemy.art} {enemy.name}{e_title}{C.RESET}")
        print(f"  HP: {enemy.hp_bar()} {C.RED}{enemy.hp}/{enemy.max_hp}{C.RESET}")
        sep("─")

        # Oyuncu HP
        hp_c = C.GREEN if player.hp > player.max_hp * 0.5 else (C.YELLOW if player.hp > player.max_hp * 0.25 else C.RED)
        print(f"  {player.color()}{player.name} [{player.cls}]{C.RESET}")
        print(f"  HP: {bar(player.hp, player.max_hp, 20, hp_c)} {hp_c}{player.hp}/{player.max_hp}{C.RESET}")
        if player.berserker_turns > 0:
            print(f"  {C.RED}🔥 Berserker: {player.berserker_turns} tur kaldı{C.RESET}")
        if player.skill_cooldown > 0:
            print(f"  {C.YELLOW}⏳ Skill CD: {player.skill_cooldown}{C.RESET}")

        sep("─")

        # Menü
        d = CLASSES[player.cls]
        skill_str = f"({C.GREEN}HAZIR{C.RESET})" if player.skill_cooldown == 0 else f"({C.RED}CD:{player.skill_cooldown}{C.RESET})"
        print(f"  {C.CYAN}1{C.RESET}. ⚔️  Normal Saldır")
        print(f"  {C.CYAN}2{C.RESET}. ✨ Skill: {d['skill']} {skill_str}")
        # İksir sayısı
        potions = [i for i in player.inventory if i.itype == "potion"]
        print(f"  {C.CYAN}3{C.RESET}. 🧪 İksir Kullan ({len(potions)} adet)")
        print(f"  {C.CYAN}4{C.RESET}. 🏃 Kaç")
        sep("─")

        choice = input(f"  Seçim: ").strip()

        result_msg = ""

        if choice == "1":
            dmg, crit = player.attack_damage()
            enemy.hp -= dmg
            crit_str = f" {C.YELLOW}KRİTİK!{C.RESET}" if crit else ""
            result_msg = f"  {C.GREEN}Saldırdın: {C.RED}{dmg}{C.RESET} hasar!{crit_str}"
            if player.berserker_turns > 0:
                player.berserker_turns -= 1

        elif choice == "2":
            new_enemy, skill_msg = player.use_skill(enemy)
            if new_enemy:
                enemy = new_enemy
            result_msg = f"  {skill_msg}"

        elif choice == "3":
            if not potions:
                result_msg = f"  {C.RED}İksir yok!{C.RESET}"
            else:
                print(f"\n  {C.CYAN}İksirler:{C.RESET}")
                for i, pot in enumerate(potions, 1):
                    print(f"    {i}. {pot.display()}")
                pid = input("  Kullan (numara): ").strip()
                try:
                    pidx = int(pid) - 1
                    pot = potions[pidx]
                    if pot.stat_type == "hp":
                        heal = random.randint(pot.heal_min, pot.heal_max)
                        player.hp = min(player.hp + heal, player.max_hp)
                        result_msg = f"  {C.GREEN}🧪 {pot.name} içildi: +{heal} HP!{C.RESET}"
                    else:
                        result_msg = f"  {C.GREEN}🧪 {pot.name} içildi!{C.RESET}"
                    player.inventory.remove(pot)
                except:
                    result_msg = f"  {C.RED}Geçersiz seçim.{C.RESET}"
                
        elif choice == "4":
            flee_chance = 0.4 + player.agility * 0.02
            if is_boss:
                flee_chance *= 0.3
            if random.random() < flee_chance:
                print(f"\n  {C.YELLOW}Kaçmayı başardın!{C.RESET}")
                time.sleep(1.5)
                return True  # kaçış = hayatta
            else:
                result_msg = f"  {C.RED}Kaçamadın!{C.RESET}"
        else:
            result_msg = f"  {C.RED}Geçersiz seçim.{C.RESET}"

        print(f"\n{result_msg}")

        
        if enemy.hp <= 0:
            break

      
        time.sleep(0.5)
        e_dmg, e_msg = enemy.attack(player)
        # Savunma hesabı
        actual_dmg = max(1, e_dmg - player.total_defense())
        player.hp -= actual_dmg
        print(f"\n  {e_msg}")
        if actual_dmg < e_dmg:
            print(f"  {C.BLUE}(Zırh {e_dmg - actual_dmg} hasarı engelledi → {actual_dmg} net hasar){C.RESET}")

        if player.skill_cooldown > 0:
            player.skill_cooldown -= 1

        turn += 1
        time.sleep(1.2)

 
    clr()
    if enemy.hp <= 0:
        if is_boss:
            print(f"\n{C.GOLD}{C.BOLD}")
            print("╔══════════════════════════════════════════════╗")
            print(f"║         👑 BOSS YENİLDİ! TEBRİKLER! 👑      ║")
            print(f"║   {enemy.name:<43}║")
            print("╚══════════════════════════════════════════════╝")
            print(C.RESET)
        else:
            print(f"\n  {C.GREEN}⚔️  {enemy.name} yenildi!{C.RESET}")


        gold = random.randint(*enemy.gold_reward) if isinstance(enemy.gold_reward, tuple) else enemy.gold_reward
        player.gold += gold
        player.kills += 1
        if is_boss:
            player.boss_kills += 1


        levels = player.add_exp(enemy.exp_reward)
        print(f"\n  {C.CYAN}+{enemy.exp_reward} EXP{C.RESET}  {C.GOLD}+{gold} Altın{C.RESET}")
        for lvl in levels:
            print(f"\n{C.GOLD}{C.BOLD}  ★ SEVİYE ATLADINIZ! → Seviye {lvl} ★{C.RESET}")
            time.sleep(0.5)


        loot = generate_loot(enemy, player.level)
        if loot:
            show_loot(loot, 0)
           
            for item in loot:
                if item.itype == "weapon":
                    cur = player.weapon
                    cur_dps = (cur.dmg_min + cur.dmg_max)/2 if cur else 0
                    new_dps = (item.dmg_min + item.dmg_max)/2
                    better = "⬆️  DAHA İYİ!" if new_dps > cur_dps else "⬇️  Daha zayıf"
                    print(f"\n  {item.color()}[{item.rarity}] {item.name}{C.RESET} ({better})")
                    if cur:
                        print(f"  Mevcut: {cur.color()}{cur.name}{C.RESET} ({cur.dmg_min}-{cur.dmg_max} hasar)")
                    q = input(f"  Kuşan? (e/h): ").strip().lower()
                    if q == 'e':
                        if cur:
                            player.inventory.append(cur)
                        player.weapon = item
                        print(f"  {C.GREEN}Kuşandın!{C.RESET}")
                    else:
                        player.inventory.append(item)

                elif item.itype == "armor":
                    cur = player.armor
                    cur_def = cur.defense if cur else 0
                    better = "⬆️  DAHA İYİ!" if item.defense > cur_def else "⬇️  Daha zayıf"
                    print(f"\n  {item.color()}[{item.rarity}] {item.name}{C.RESET} ({better})")
                    if cur:
                        print(f"  Mevcut: {cur.color()}{cur.name}{C.RESET} (+{cur.defense} savunma)")
                    q = input(f"  Giy? (e/h): ").strip().lower()
                    if q == 'e':
                        if cur:
                            player.inventory.append(cur)
                        player.armor = item
                        print(f"  {C.GREEN}Giydin!{C.RESET}")
                    else:
                        player.inventory.append(item)
                else:
                    player.inventory.append(item)
                    print(f"  {C.CYAN}Envantere eklendi: {item.name}{C.RESET}")

        input(f"\n  {C.YELLOW}[ENTER ile devam]{C.RESET}")
        return True

    else:
        print(f"\n{C.RED}{C.BOLD}")
        print("  ╔════════════════════════╗")
        print("  ║     💀 ÖLDÜNÜZ... 💀   ║")
        print("  ╚════════════════════════╝")
        print(C.RESET)
        print(f"  {C.RED}{enemy.name} tarafından öldürüldünüz.{C.RESET}")
        print(f"  {C.YELLOW}Öldürme sayısı: {player.kills}  |  Boss: {player.boss_kills}  |  Seviye: {player.level}{C.RESET}\n")
        time.sleep(2)
        return False

def spawn_enemy(player_level: int) -> Enemy:
    """Seviyeye uygun normal düşman oluştur"""
    pool = NORMAL_ENEMIES[:min(len(NORMAL_ENEMIES), 3 + player_level // 2)]
    e_data = random.choice(pool)
    hp  = random.randint(*e_data["hp"])  + player_level * 5
    str_ = random.randint(*e_data["str"]) + player_level * 2
    def_ = random.randint(*e_data["def"]) + player_level
    exp = random.randint(*e_data["exp"]) + player_level * 8
    gold = random.randint(*e_data["gold"]) + player_level * 3
    return Enemy(
        name=e_data["name"],
        hp=hp, max_hp=hp,
        strength=str_, defense=def_,
        exp_reward=exp,
        gold_reward=(gold, gold+10),
        art=e_data["art"]
    )

def get_available_bosses(player_level: int) -> List[dict]:
    return [b for b in BOSSES if b["min_level"] <= player_level]

def spawn_boss(boss_data: dict) -> Enemy:
    e = Enemy(
        name=boss_data["name"],
        title=boss_data["title"],
        hp=boss_data["hp"], max_hp=boss_data["hp"],
        strength=boss_data["str"],
        defense=boss_data["def"],
        exp_reward=boss_data["exp"],
        gold_reward=boss_data["gold"],
        is_boss=True,
        art=boss_data["art"],
        skills=boss_data["skills"],
        drop_rarity=boss_data["drop_rarity"],
    )
    e.lore = boss_data["lore"]
    return e

def shop(player: Character):
    clr()
    header("🏪 ALTIN KALKAN MAĞAZASI", C.YELLOW)
    stock_w = [gen_weapon(), gen_weapon(), gen_weapon("Rare")]
    stock_a = [gen_armor(), gen_armor(), gen_armor("Rare")]
    stock_p = [gen_potion() for _ in range(4)]
    all_items = stock_w + stock_a + stock_p

    while True:
        clr()
        header("🏪 ALTIN KALKAN MAĞAZASI", C.YELLOW)
        print(f"  {C.GOLD}Altınınız: {player.gold}g{C.RESET}\n")
        print(f"  {C.CYAN}⚔️  SİLAHLAR:{C.RESET}")
        for i, w in enumerate(stock_w, 1):
            print(f"    {i}. {w.display()}")
        print(f"\n  {C.CYAN}🛡  ZIRHLAR:{C.RESET}")
        for i, a in enumerate(stock_a, len(stock_w)+1):
            print(f"    {i}. {a.display()}")
        print(f"\n  {C.CYAN}🧪 İKSİRLER:{C.RESET}")
        for i, p in enumerate(stock_p, len(stock_w)+len(stock_a)+1):
            print(f"    {i}. {p.display()}")
        print(f"\n  {C.CYAN}s{C.RESET}. Sat (envanter)")
        print(f"  {C.CYAN}0{C.RESET}. Çıkış\n")

        choice = input("  Seçim: ").strip()
        if choice == "0":
            break
        elif choice == "s":
            sell_menu(player)
        else:
            try:
                idx = int(choice) - 1
                item = all_items[idx]
                if player.gold >= item.value:
                    player.gold -= item.value
                    if item.itype == "weapon":
                        if player.weapon:
                            player.inventory.append(player.weapon)
                        player.weapon = item
                        print(f"  {C.GREEN}Satın alındı ve kuşandı!{C.RESET}")
                    elif item.itype == "armor":
                        if player.armor:
                            player.inventory.append(player.armor)
                        player.armor = item
                        print(f"  {C.GREEN}Satın alındı ve giyildi!{C.RESET}")
                    else:
                        player.inventory.append(item)
                        print(f"  {C.GREEN}Satın alındı!{C.RESET}")
                    all_items.pop(idx)
                    if idx < len(stock_w): stock_w.pop(idx)
                    elif idx < len(stock_w)+len(stock_a): stock_a.pop(idx-len(stock_w))
                    else: stock_p.pop(idx-len(stock_w)-len(stock_a))
                else:
                    print(f"  {C.RED}Yeterli altın yok!{C.RESET}")
                time.sleep(1)
            except:
                print(f"  {C.RED}Geçersiz seçim.{C.RESET}")
                time.sleep(0.8)

def sell_menu(player: Character):
    clr()
    header("💰 SATIŞLAR", C.YELLOW)
    inv = player.inventory[:]
    if not inv:
        print(f"  {C.RED}Envanteriniz boş.{C.RESET}")
        time.sleep(1.5)
        return
    for i, item in enumerate(inv, 1):
        sell_price = item.value // 2
        print(f"  {i}. {item.display()} → Satış: {C.GOLD}{sell_price}g{C.RESET}")
    print(f"  {C.CYAN}0{C.RESET}. Geri")
    choice = input("\n  Sat (numara): ").strip()
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(inv):
            item = inv[idx]
            sell_price = item.value // 2
            player.gold += sell_price
            player.inventory.remove(item)
            print(f"  {C.GREEN}{item.name} satıldı: +{sell_price}g{C.RESET}")
            time.sleep(1)
    except:
        pass

def create_character() -> Character:
    clr()
    print(f"""
{C.GOLD}{C.BOLD}
╔══════════════════════════════════════════════════════╗
║                                                      ║
║          ⚔️   EFSANE'NİN DÜNYASINA HOŞ GELDİN  ⚔️    ║
║                                                      ║
╚══════════════════════════════════════════════════════╝
{C.RESET}""")
    name = input(f"  {C.CYAN}Karakterin adı: {C.RESET}").strip()
    if not name:
        name = "Kahraman"

    print(f"\n{C.CYAN}  Sınıfını seç:{C.RESET}\n")
    for i, (cls_name, d) in enumerate(CLASSES.items(), 1):
        c = d["color"]
        print(f"  {C.YELLOW}{i}{C.RESET}. {c}{C.BOLD}{cls_name}{C.RESET}")
        print(f"     {d['desc']}")
        print(f"     HP: {C.GREEN}{d['hp']}{C.RESET}  Güç: {C.RED}{d['str']}{C.RESET}  Çeviklik: {C.BLUE}{d['agi']}{C.RESET}  Zeka: {C.PURPLE}{d['int']}{C.RESET}")
        print(f"     Skill: {C.GOLD}{d['skill']}{C.RESET} - {d['skill_desc']}\n")

    while True:
        choice = input(f"  {C.CYAN}Seçim (1-4): {C.RESET}").strip()
        cls_list = list(CLASSES.keys())
        try:
            idx = int(choice) - 1
            if 0 <= idx < len(cls_list):
                chosen = cls_list[idx]
                break
        except:
            pass
        print(f"  {C.RED}Geçersiz!{C.RESET}")

    player = Character(name=name, cls=chosen)
    print(f"\n  {C.GOLD}{player.name} - {chosen} oluşturuldu!{C.RESET}")
    time.sleep(1.5)
    return player

def main_menu(player: Character):
    while True:
        clr()
        header(f"⚔️  EFSANE'NİN DÜNYASI - {player.name}", player.color())
        player.status()

        bosses = get_available_bosses(player.level)
        print(f"  {C.CYAN}1{C.RESET}. ⚔️  Savaş (Normal Düşman)")
        if bosses:
            print(f"  {C.RED}2{C.RESET}. 👑 Boss Savaşı ({len(bosses)} boss mevcut)")
        print(f"  {C.YELLOW}3{C.RESET}. 🏪 Mağaza")
        print(f"  {C.GREEN}4{C.RESET}. 🧪 Envanteri Görüntüle")
        print(f"  {C.BLUE}5{C.RESET}. 📊 Karakter Detayları")
        print(f"  {C.WHITE}0{C.RESET}. 🚪 Çıkış\n")

        choice = input(f"  {C.CYAN}Seçim: {C.RESET}").strip()

        if choice == "1":
            enemy = spawn_enemy(player.level)
            alive = combat(player, enemy)
            if not alive:
                print(f"\n  {C.YELLOW}Oyun bitti. Yeniden başlatmak için ENTER'a bas.{C.RESET}")
                input()
                return

        elif choice == "2" and bosses:
            clr()
            header("👑 BOSS SEÇİMİ", C.RED)
            for i, b in enumerate(bosses, 1):
                print(f"  {C.RED}{i}{C.RESET}. {C.GOLD}{b['name']}{C.RESET} [{b['title']}]")
                print(f"     HP: {C.RED}{b['hp']}{C.RESET}  Min Seviye: {b['min_level']}")
                print(f"     Drop: {ITEM_RARITIES[b['drop_rarity']][0]}{b['drop_rarity']}{C.RESET}")
                print(f"     {C.PURPLE}\"{b['lore']}\"{C.RESET}\n")
            print(f"  {C.CYAN}0{C.RESET}. Geri")
            bc = input("  Boss seç: ").strip()
            try:
                bidx = int(bc) - 1
                if 0 <= bidx < len(bosses):
                    boss = spawn_boss(bosses[bidx])
                    alive = combat(player, boss)
                    if not alive:
                        print(f"\n  {C.YELLOW}Oyun bitti.{C.RESET}")
                        input()
                        return
            except:
                pass

        elif choice == "3":
            shop(player)

        elif choice == "4":
            clr()
            header("📦 ENVANTER", C.CYAN)
            if not player.inventory:
                print(f"  {C.RED}Envanter boş.{C.RESET}")
            else:
                for i, item in enumerate(player.inventory, 1):
                    print(f"  {i:2}. {item.display()}")
            print(f"\n  {C.CYAN}Toplam: {len(player.inventory)} eşya{C.RESET}")
            input(f"\n  {C.YELLOW}[ENTER]{C.RESET}")

        elif choice == "5":
            clr()
            player.status()
            d = CLASSES[player.cls]
            print(f"  {C.CYAN}Skill: {C.GOLD}{d['skill']}{C.RESET}")
            print(f"  {d['skill_desc']}")
            print(f"  Skill CD: {player.skill_cooldown}")
            input(f"\n  {C.YELLOW}[ENTER]{C.RESET}")

        elif choice == "0":
            print(f"\n  {C.YELLOW}Görüşmek üzere, {player.name}!{C.RESET}\n")
            sys.exit(0)

def title_screen():
    clr()
    print(f"""
{C.GOLD}{C.BOLD}
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║     ███████╗███████╗███████╗ █████╗ ███╗   ██╗███████╗   ║
║     ██╔════╝██╔════╝██╔════╝██╔══██╗████╗  ██║██╔════╝   ║
║     █████╗  █████╗  ███████╗███████║██╔██╗ ██║█████╗     ║
║     ██╔══╝  ██╔══╝  ╚════██║██╔══██║██║╚██╗██║██╔══╝     ║
║     ███████╗██║     ███████║██║  ██║██║ ╚████║███████╗   ║
║     ╚══════╝╚═╝     ╚══════╝╚═╝  ╚═╝╚═╝  ╚═══╝╚══════╝   ║
║                                                          ║
║              ⚔️  EFSANELERİN DÜNYASI  ⚔️                  ║
║                     Console RPG v1.0                     ║
╚══════════════════════════════════════════════════════════╝
{C.RESET}
{C.CYAN}  • 4 farklı sınıf (Savaşçı, Büyücü, Hırsız, Paladin)
  • Level sistemi ve stat gelişimi
  • Boss savaşları ve özel yetenekler
  • Loot sistemi (Common → Legendary)
  • Mağaza ve envanter yönetimi
{C.RESET}""")

if __name__ == "__main__":
    title_screen()
    input(f"\n  {C.GOLD}[ENTER ile başla]{C.RESET}")
    player = create_character()
    main_menu(player)
