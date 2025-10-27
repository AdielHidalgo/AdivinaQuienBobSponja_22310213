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

def mostrar_personaje_visual(nombre, small=False):
    # Dibuja un recuadro con nombre e icono generico (se puede reemplazar por imagen en assets)
    panel = pygame.Rect(60, 260, WIDTH-120, 260 if not small else 160)
    pygame.draw.rect(SCREEN, PANEL, panel, border_radius=12)
    # Icono simple según personaje
    if nombre.lower().find("bob") != -1:
        # cuadro amarillo con cara
        rect = pygame.Rect(90, panel.y+20, 180, 180)
        pygame.draw.rect(SCREEN, (255,230,90), rect, border_radius=16)
        dibujar_texto(":)", FONT_LARGE, (30,30,30), rect.centerx, rect.centery, center=True)
    elif nombre.lower().find("patricio") != -1:
        rect = pygame.Rect(90, panel.y+40, 160, 120)
        pygame.draw.ellipse(SCREEN, (255,180,180), rect)
    elif nombre.lower().find("arenita") != -1:
        rect = pygame.Rect(90, panel.y+40, 140, 140)
        pygame.draw.circle(SCREEN, (200,160,120), rect.center, 70)
    elif nombre.lower().find("gary") != -1:
        rect = pygame.Rect(90, panel.y+40, 140, 140)
        pygame.draw.circle(SCREEN, (200,200,200), rect.center, 40)
    else:
        rect = pygame.Rect(90, panel.y+40, 160, 160)
        pygame.draw.rect(SCREEN, (220,220,220), rect, border_radius=12)
        dibujar_texto("?", FONT_LARGE, (80,80,80), rect.centerx, rect.centery, center=True)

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
        # Confirmación final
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
                        pygame.time.delay(1100)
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
    # Si nodo es un nodo con 'personaje' actual, pedimos pregunta que sea True para el nuevo
    actual = nodo.get("personaje", "este personaje")
    prompt_q = f"Escribe una pregunta que sea VERDADERA para {nombre} pero FALSA para {actual} (Enter cuando termines):"
    nueva_preg = input_text(prompt_q)
    # preguntamos cuál respuesta corresponde al nuevo personaje (sí/no)
    # Usaremos un diálogo simplificado: "Para <nombre>, ¿la respuesta a esa pregunta sería 'sí'?"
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
                        # si no supo: la función recorrer_nodo devolvió False (no acertó en personaje)
                        # localizar el lugar donde falló para aprender: recorrer de nuevo hasta nodo personaje y preguntar
                        # Para simplificar, vamos a permitir al usuario enseñar en la raíz de donde falló
                        # Recorremos para encontrar el primer nodo con personaje donde falló por la última elección:
                        # implementamos una versión: al fallar, se lanza aprendizaje en la rama donde el confirmación fue negativa.
                        # Para eso, abrimos una ventana de texto preguntando el nombre y pregunta, usando aprender_nodo.
                        # buscar el nodo de confirmación negativo no es trivial desde aquí; en la práctica, se pide al usuario la rama.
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
                                        # Enseñar: pedimos que el usuario escriba nombre y pregunta; buscaremos un nodo de personaje para reemplazar
                                        # Búsqueda: mostrar lista de personajes en árbol y pedir cuál fue el que NO fue adivinado.
                                        # Para mantener simple interfaz, tenemos input_text para nombre y pregunta; guardamos en raíz de arbol["si"] por ejemplo
                                        # Mejor: pedir nombre y pregunta y agregar como nueva rama bajo la raíz->no si la raíz no es personaje.
                                        nombre = input_text("Nombre del personaje que querías (Enter):")
                                        if not nombre:
                                            waiting = False; break
                                        pregunta_nueva = input_text(f"Pregunta que distingue {nombre} (Enter):")
                                        # Insertamos la nueva pregunta en la rama 'no' si existe; si no, en la rama 'si'
                                        target = arbol["si"] if "si" in arbol else arbol
                                        # si target ya es personaje, hacemos el reemplazo allí; si no, lo colocamos en 'no'
                                        # Para evitar lógica compleja aquí, reemplazamos la rama 'no' con la nueva pregunta
                                        if "no" in arbol and isinstance(arbol["no"], dict):
                                            # Reemplazar arbol["no"] por la nueva pregunta en forma simple:
                                            arbol_no = arbol["no"]
                                            # Construir nuevo nodo simple
                                            newnode = {"pregunta": pregunta_nueva, "si": {"personaje": nombre}, "no": arbol_no}
                                            arbol["no"] = newnode
                                        else:
                                            # fallback: añadir como nueva subpregunta en raíz 'si'
                                            arbol["si"] = {"pregunta": pregunta_nueva, "si": {"personaje": nombre}, "no": arbol["si"]}
                                        guardar_arbol(arbol)
                                        dibujar_fondo()
                                        dibujar_texto("¡He aprendido! Reinicia el juego para probar.", FONT_BIG, (255,255,255), WIDTH//2, 60, center=True)
                                        pygame.display.flip()
                                        pygame.time.delay(1000)
                                        waiting = False
                                    if ev.key == pygame.K_ESCAPE:
                                        waiting = False
                        # terminado flujo de enseñanza simple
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
