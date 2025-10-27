# adivina_quien_gui.py
# Versión visual 2D estilo caricatura (Fondo de Bikini) usando Pygame
# Autor: Adaptado para Adiel - Sistema Experto "Adivina Quién: Bob Esponja"
# Requisitos: pip install pygame

import pygame
import json
import os
import time
import random

# --------------------------
# Configuración y recursos
# --------------------------
pygame.init()
WIDTH, HEIGHT = 900, 700
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Adivina Quién - Bob Esponja (Visual)")

FPS = 60
CLOCK = pygame.time.Clock()

# Archivos
ARBOL_FILE = "arbol_bob.json"

# Colores
BG = (20, 100, 180)         # Azul mar
PANEL = (245, 245, 245)     # Blanco sucio
TEXT = (20, 30, 60)
BTN_YES = (70, 200, 120)
BTN_NO = (240, 90, 90)
BTN_HOVER = (200, 200, 200)
BUBBLE = (255, 255, 255, 100)

# Fuentes
FONT = pygame.font.Font(None, 30)
FONT_BIG = pygame.font.Font(None, 44)
FONT_LARGE = pygame.font.Font(None, 56)

# Recursos opcionales (si pones imágenes en carpeta 'assets' usará, si no, dibuja formas)
ASSETS_DIR = "assets"
IMG_BOB = os.path.join(ASSETS_DIR, "bob.png")  # opcional
IMG_PATRICIO = os.path.join(ASSETS_DIR, "patricio.png")

# -------------------------------------------------------------------
# IMÁGENES DE PERSONAJES (carpeta puede ser 'Imagenes' o 'imagenes')
# -------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CANDIDATE_IMG_DIRS = ["Imagenes", "imagenes"]  # probamos ambas por si cambias de SO

def _find_images_dir():
    for d in CANDIDATE_IMG_DIRS:
        p = os.path.join(BASE_DIR, d)
        if os.path.isdir(p):
            return p
    return os.path.join(BASE_DIR, CANDIDATE_IMG_DIRS[0])

IMAGENES_DIR = _find_images_dir()

# Mapa explícito (ajustado a tu captura de pantalla)
IMAGE_MAP = {
    "bob esponja": "Bob.PNG",
    "patricio": "Patricio.PNG",
    "calamardo": "calamardo.PNG",
    "don cangrejo": "don_cangrejo.PNG",
    "arenita": "arenita.PNG",
    "plankton": "plankton.PNG",
    # agrega más si los añades a tu árbol
}

def _norm_name(n):
    return n.strip().lower()

def _candidate_filenames(key):
    # soporta variantes: espacios/guiones/guion_bajo y extensiones en mayúsc/minúsc
    bases = {
        key,
        key.replace(" ", "_"),
        key.replace(" ", "-"),
    }
    # quitar acentos/ñ por si cambias nombres
    rep = (("á","a"),("é","e"),("í","i"),("ó","o"),("ú","u"),("ñ","n"))
    more = set()
    for s in list(bases):
        t = s
        for a,b in rep:
            t = t.replace(a,b)
        more.add(t)
    bases |= more

    exts = [".png",".PNG",".jpg",".JPG",".jpeg",".JPEG",".webp",".WEBP"]
    return [b + e for b in bases for e in exts]

def get_image_path_for(nombre):
    key = _norm_name(nombre)
    # 1) mapping explícito
    if key in IMAGE_MAP:
        p = os.path.join(IMAGENES_DIR, IMAGE_MAP[key])
        if os.path.isfile(p):
            return p
    # 2) heurística por nombre
    for fname in _candidate_filenames(key):
        p = os.path.join(IMAGENES_DIR, fname)
        if os.path.isfile(p):
            return p
    return None

# cache de Surfaces para no recargar en cada frame
_IMG_CACHE = {}

def load_image_scaled(nombre, max_w, max_h):
    """
    Carga desde /Imagenes y escala manteniendo aspecto (cache por tamaño).
    """
    cache_key = (_norm_name(nombre), max_w, max_h)
    if cache_key in _IMG_CACHE:
        return _IMG_CACHE[cache_key]

    path = get_image_path_for(nombre)
    if not path:
        return None
    try:
        img = pygame.image.load(path).convert_alpha()
        w, h = img.get_size()
        scale = min(max_w / w, max_h / h, 1.0)  # no agrandar más de lo necesario
        new_size = (int(w * scale), int(h * scale))
        if new_size != (w, h):
            img = pygame.transform.smoothscale(img, new_size)
        _IMG_CACHE[cache_key] = img
        return img
    except Exception as e:
        print(f"[AVISO] No pude cargar {path}: {e}")
        return None

# --------------------------
# Árbol inicial (base)
# --------------------------
arbol_inicial = {
    "pregunta": "¿Vive en Fondo de Bikini?",
    "si": {
        "pregunta": "¿Trabaja en el Crustáceo Cascarudo?",
        "si": {"personaje": "Bob Esponja"},
        "no": {
            "pregunta": "¿Es una ardilla?",
            "si": {"personaje": "Arenita"},
            "no": {
                "pregunta": "¿Vive bajo una roca?",
                "si": {"personaje": "Patricio"},
                "no": {
                    "pregunta": "¿Es una computadora?",
                    "si": {"personaje": "Karen"},
                    "no": {
                        "pregunta": "¿Es muy pequeño?",
                        "si": {"personaje": "Plankton"},
                        "no": {
                            "pregunta": "¿Es un villano?",
                            "si": {"personaje": "Man Ray"},
                            "no": {"personaje": "Calamardo"}
                        }
                    }
                }
            }
        }
    },
    "no": {"personaje": "No pertenece al universo de Bob Esponja"}
}

# --------------------------
# Cargar / Guardar árbol
# --------------------------
def cargar_arbol():
    if os.path.exists(ARBOL_FILE):
        try:
            with open(ARBOL_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return arbol_inicial
    else:
        return arbol_inicial

def guardar_arbol(arbol):
    with open(ARBOL_FILE, "w", encoding="utf-8") as f:
        json.dump(arbol, f, ensure_ascii=False, indent=4)

arbol = cargar_arbol()

# --------------------------
# Utilidades UI
# --------------------------
def dibujar_texto(texto, font, color, x, y, center=False):
    surf = font.render(texto, True, color)
    rect = surf.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    SCREEN.blit(surf, rect)
    return rect

class Button:
    def __init__(self, rect, color, text, text_color=(0,0,0)):
        self.rect = pygame.Rect(rect)
        self.color = color
        self.text = text
        self.text_color = text_color
    def draw(self, mouse_pos):
        col = self.color if not self.rect.collidepoint(mouse_pos) else BTN_HOVER
        pygame.draw.rect(SCREEN, col, self.rect, border_radius=10)
        dibujar_texto(self.text, FONT, self.text_color, self.rect.centerx, self.rect.centery, center=True)
    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

# --------------------------
# Animaciones: burbujas y typing
# --------------------------
class Bubble:
    def __init__(self):
        self.x = random.randint(50, WIDTH-50)
        self.y = HEIGHT + random.randint(0, 400)
        self.r = random.randint(6, 20)
        self.speed = random.uniform(0.3, 1.2)
        self.alpha = random.randint(40, 160)
    def update(self):
        self.y -= self.speed
        self.x += random.uniform(-0.4, 0.4)
        if self.y < -50:
            self.y = HEIGHT + random.randint(0, 200)
            self.x = random.randint(50, WIDTH-50)
    def draw(self):
        s = pygame.Surface((self.r*2, self.r*2), pygame.SRCALPHA)
        pygame.draw.circle(s, (255,255,255,self.alpha), (self.r,self.r), self.r)
        SCREEN.blit(s, (self.x-self.r, self.y-self.r))

burbujas = [Bubble() for _ in range(18)]

def typing_text(full_text, x, y, font=FONT_BIG, speed=30):
    # Animación tipo máquina de escribir. speed = caracteres/segundo
    start = time.time()
    out = ""
    total = len(full_text)
    for i in range(total+1):
        # control external events lightly
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); exit()
        current = int((time.time() - start)*speed)
        if current > total: current = total
        out = full_text[:current]
        # draw background panel partly
        panel_rect = pygame.Rect(60, 120, WIDTH-120, 120)
        pygame.draw.rect(SCREEN, PANEL, panel_rect, border_radius=12)
        dibujar_texto(out, font, TEXT, x, y)
        pygame.display.flip()
        CLOCK.tick(60)
        if current == total:
            break

# --------------------------
# Interfaz y lógica del árbol (recursiva visual)
# --------------------------
BTN_Y = Button((WIDTH//2 - 180, HEIGHT-220, 150, 60), BTN_YES, "SÍ", text_color=(255,255,255))
BTN_N = Button((WIDTH//2 + 30, HEIGHT-220, 150, 60), BTN_NO, "NO", text_color=(255,255,255))
BTN_NEXT = Button((WIDTH//2 - 75, HEIGHT-120, 150, 50), (120,180,220), "SIGUIENTE", text_color=(0,0,0))

def dibujar_fondo():
    SCREEN.fill(BG)
    # fondo con degradado de mar
    for i in range(0, HEIGHT, 8):
        col = (20, min(100 + i//8, 220), min(180 + i//15, 255))
        pygame.draw.rect(SCREEN, col, (0, i, WIDTH, 8))
    # burbujas
    for b in burbujas:
        b.update()
        b.draw()

# --------- NUEVA versión que usa imágenes reales si existen ---------
def mostrar_personaje_visual(nombre, small=False):
    """
    Dibuja tarjeta de personaje.
    - Si existe imagen en /Imagenes (o /imagenes), la muestra.
    - Si no, usa figuras de respaldo.
    """
    panel_h = 260 if not small else 160
    panel = pygame.Rect(60, 260, WIDTH-120, panel_h)
    pygame.draw.rect(SCREEN, PANEL, panel, border_radius=12)

    # Área reservada para imagen a la izquierda
    max_w = 220 if not small else 150
    max_h = 200 if not small else 120
    img_surface = load_image_scaled(nombre, max_w=max_w, max_h=max_h)

    if img_surface:
        img_x = 90
        img_y = panel.y + 20
        guide = pygame.Rect(img_x-4, img_y-4, max_w+8, max_h+8)
        pygame.draw.rect(SCREEN, (235,235,235), guide, border_radius=12)
        iw, ih = img_surface.get_size()
        SCREEN.blit(img_surface, (img_x + (max_w - iw)//2, img_y + (max_h - ih)//2))
    else:
        # ---- fallback a tus formas existentes ----
        if "bob" in nombre.lower():
            rect = pygame.Rect(90, panel.y+20, 180, 180 if not small else 120)
            pygame.draw.rect(SCREEN, (255,230,90), rect, border_radius=16)
            dibujar_texto(":)", FONT_LARGE, (30,30,30), rect.centerx, rect.centery, center=True)
        elif "patricio" in nombre.lower():
            rect = pygame.Rect(90, panel.y+40, 160, 120)
            pygame.draw.ellipse(SCREEN, (255,180,180), rect)
        elif "arenita" in nombre.lower():
            rect = pygame.Rect(90, panel.y+40, 140, 140)
            pygame.draw.circle(SCREEN, (200,160,120), rect.center, 70)
        elif "gary" in nombre.lower():
            rect = pygame.Rect(90, panel.y+40, 140, 140)
            pygame.draw.circle(SCREEN, (200,200,200), rect.center, 40)
        else:
            rect = pygame.Rect(90, panel.y+40, 160, 160)
            pygame.draw.rect(SCREEN, (220,220,220), rect, border_radius=12)
            dibujar_texto("?", FONT_LARGE, (80,80,80), rect.centerx, rect.centery, center=True)

    # Texto a la derecha
    dibujar_texto(nombre, FONT_BIG, TEXT, panel.centerx + 40, panel.y + 40, center=False)

# --------------------------
# Entrada de texto simple (para aprender)
# --------------------------
def input_text(prompt):
    text = ""
    active = True
    while active:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    active = False
                elif event.key == pygame.K_BACKSPACE:
                    text = text[:-1]
                else:
                    if len(event.unicode) > 0:
                        text += event.unicode
        dibujar_fondo()
        dibujar_texto(prompt, FONT_BIG, (255,255,255), WIDTH//2, 60, center=True)
        panel = pygame.Rect(100, 200, WIDTH-200, 60)
        pygame.draw.rect(SCREEN, PANEL, panel, border_radius=8)
        dibujar_texto(text, FONT_BIG, TEXT, panel.x+12, panel.y+12)
        pygame.display.flip()
        CLOCK.tick(FPS)
    return text.strip()

# --------------------------
# Pop-up de acierto con imagen grande (opcional)
# --------------------------
def popup_personaje(nombre, dur_ms=1100):
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0,0,0,130))
    SCREEN.blit(overlay, (0,0))

    img = load_image_scaled(nombre, max_w=420, max_h=320)
    cx, cy = WIDTH//2, HEIGHT//2
    box_w, box_h = 520, 440
    box = pygame.Rect(cx - box_w//2, cy - box_h//2, box_w, box_h)
    pygame.draw.rect(SCREEN, (245,245,245), box, border_radius=18)
    dibujar_texto("¡Lo adiviné! 🎉", FONT_LARGE, TEXT, cx, box.y + 22, center=True)

    if img:
        iw, ih = img.get_size()
        SCREEN.blit(img, (cx - iw//2, cy - ih//2 + 20))
    else:
        dibujar_texto(nombre, FONT_BIG, TEXT, cx, cy, center=True)

    pygame.display.flip()
    pygame.time.delay(dur_ms)

# --------------------------
# Recorrido visual del árbol (con botones)
# --------------------------
def recorrer_nodo(nodo):
    """
    Muestra la pregunta en pantalla y espera botón SÍ/NO.
    Si nodo contiene 'personaje' hace la confirmación final.
    """
    answering = True
    result = None
    if "personaje" in nodo:
        # Confirmación final (sospecha)
        while True:
            dibujar_fondo()
            dibujar_texto("¿Estás pensando en:", FONT_BIG, (255,255,255), WIDTH//2, 40, center=True)
            mostrar_personaje_visual(nodo["personaje"])
            BTN_Y.draw(pygame.mouse.get_pos())
            BTN_N.draw(pygame.mouse.get_pos())
            dibujar_texto("SÍ", FONT, (255,255,255), BTN_Y.rect.centerx, BTN_Y.rect.centery, center=True)
            dibujar_texto("NO", FONT, (255,255,255), BTN_N.rect.centerx, BTN_N.rect.centery, center=True)
            pygame.display.flip()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); exit()
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if BTN_Y.is_clicked(event.pos):
                        # Acertó
                        dibujar_fondo()
                        dibujar_texto("¡Lo adiviné! 🎉", FONT_LARGE, (255,255,255), WIDTH//2, 60, center=True)
                        mostrar_personaje_visual(nodo["personaje"], small=True)
                        pygame.display.flip()
                        popup_personaje(nodo["personaje"])  # muestra imagen grande si existe
                        return True
                    if BTN_N.is_clicked(event.pos):
                        # No acertó, activar aprendizaje
                        return False
    else:
        # Mostrar pregunta y esperar respuesta
        question = nodo.get("pregunta", "¿?")
        typed = False
        while answering:
            dibujar_fondo()
            # panel de texto pregunta
            panel = pygame.Rect(60, 40, WIDTH-120, 140)
            pygame.draw.rect(SCREEN, PANEL, panel, border_radius=12)
            typing_text(question, 120, 80, font=FONT_BIG, speed=60) if not typed else dibujar_texto(question, FONT_BIG, TEXT, 120, 80)
            typed = True
            # botones
            BTN_Y.draw(pygame.mouse.get_pos())
            BTN_N.draw(pygame.mouse.get_pos())
            pygame.display.flip()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit(); exit()
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if BTN_Y.is_clicked(event.pos):
                        return recorrer_nodo(nodo["si"])
                    if BTN_N.is_clicked(event.pos):
                        return recorrer_nodo(nodo["no"])

# --------------------------
# Aprendizaje: agregar nueva pregunta/nodo
# --------------------------
def aprender_nodo(nodo):
    # pedir nombre del personaje (entrada)
    nombre = input_text("¿En quién estabas pensando? (Enter para terminar)")
    if not nombre:
        return
    # pedir pregunta que distinga el nuevo personaje del actual
    actual = nodo.get("personaje", "este personaje")
    prompt_q = f"Escribe una pregunta que sea VERDADERA para {nombre} pero FALSA para {actual} (Enter cuando termines):"
    nueva_preg = input_text(prompt_q)
    # preguntamos cuál respuesta corresponde al nuevo personaje (sí/no)
    dibujar_fondo()
    dibujar_texto("¿Para " + nombre + ", la respuesta a esa pregunta sería 'sí'?", FONT_BIG, (255,255,255), WIDTH//2, 60, center=True)
    pygame.display.flip()
    time.sleep(0.4)
    respuesta = None
    while respuesta is None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_y:  # Y para sí
                    respuesta = True
                if event.key == pygame.K_n:  # N para no
                    respuesta = False
    # construir subárbol
    if respuesta:
        nuevo_si = {"personaje": nombre}
        nuevo_no = {"personaje": actual}
    else:
        nuevo_si = {"personaje": actual}
        nuevo_no = {"personaje": nombre}

    # Reemplazar nodo por nueva pregunta
    nodo.clear()
    nodo["pregunta"] = nueva_preg
    nodo["si"] = nuevo_si
    nodo["no"] = nuevo_no
    guardar_arbol(arbol)

# --------------------------
# Flujo principal del juego (visual)
# --------------------------
def juego_visual():
    running = True
    while running:
        dibujar_fondo()
        dibujar_texto("Adivina Quién - Bob Esponja (Visual)", FONT_LARGE, (255,255,255), WIDTH//2, 20, center=True)
        dibujar_texto("Haz clic en 'Iniciar' para jugar", FONT, (255,255,255), WIDTH//2, 80, center=True)
        start_btn = Button((WIDTH//2-75, HEIGHT//2-30, 150, 60), (100,220,200), "Iniciar", text_color=(0,0,0))
        start_btn.draw(pygame.mouse.get_pos())
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running=False
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if start_btn.is_clicked(event.pos):
                    # iniciar recorrido
                    correcto = recorrer_nodo(arbol)
                    if not correcto:
                        # si no supo: aprendizaje simple
                        dibujar_fondo()
                        dibujar_texto("No lo adiviné. Pulsa 'Enter' para enseñarme (o Esc para cancelar).", FONT_BIG, (255,255,255), WIDTH//2, 60, center=True)
                        pygame.display.flip()
                        waiting = True
                        while waiting:
                            for ev in pygame.event.get():
                                if ev.type == pygame.QUIT:
                                    pygame.quit(); exit()
                                if ev.type == pygame.KEYDOWN:
                                    if ev.key == pygame.K_RETURN:
                                        nombre = input_text("Nombre del personaje que querías (Enter):")
                                        if not nombre:
                                            waiting = False; break
                                        pregunta_nueva = input_text(f"Pregunta que distingue {nombre} (Enter):")
                                        # Inserción rápida en la rama 'no' de la raíz
                                        if "no" in arbol and isinstance(arbol["no"], dict):
                                            arbol_no = arbol["no"]
                                            newnode = {"pregunta": pregunta_nueva, "si": {"personaje": nombre}, "no": arbol_no}
                                            arbol["no"] = newnode
                                        else:
                                            arbol["si"] = {"pregunta": pregunta_nueva, "si": {"personaje": nombre}, "no": arbol.get("si", {"personaje":"Calamardo"})}
                                        guardar_arbol(arbol)
                                        dibujar_fondo()
                                        dibujar_texto("¡He aprendido! Reinicia el juego para probar.", FONT_BIG, (255,255,255), WIDTH//2, 60, center=True)
                                        pygame.display.flip()
                                        pygame.time.delay(1000)
                                        waiting = False
                                    if ev.key == pygame.K_ESCAPE:
                                        waiting = False
        CLOCK.tick(FPS)

    pygame.quit()

# --------------------------
# Ejecutar juego
# --------------------------
if __name__ == "__main__":
    try:
        juego_visual()
    except Exception as e:
        print("Ocurrió un error:", e)
        pygame.quit()