from __future__ import annotations

import importlib
import json
import math
import os
import sys
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageSequence

from rutas_app import resolver_base_dir, resolver_ruta_recurso

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
pygame = importlib.import_module("pygame")

BASE_DIR = resolver_base_dir()
PROYECTO_FILE = BASE_DIR / "Level01.json"
RECORD_FILE = BASE_DIR / "record.json"
NIVELES_DIR = BASE_DIR / "niveles"
LOGO_FILE = BASE_DIR / "icon.png"
SONIDOS_DIR = BASE_DIR / "assets" / "sounds"
EXTENSIONES_SONIDO = {".wav", ".ogg", ".mp3"}
SPRITE_CARRERA = BASE_DIR / "assets" / "sprites" / "k_run.gif"
SPRITE_REPOSO = BASE_DIR / "assets" / "sprites" / "k_rest.gif"
SPRITE_SALTO = BASE_DIR / "assets" / "sprites" / "k_jump.gif"
SPRITE_AGACHADO = BASE_DIR / "assets" / "sprites" / "k_down.gif"
SPRITE_VIDA = BASE_DIR / "assets" / "sprites" / "k_live.gif"
SPRITE_NUMEROS = BASE_DIR / "assets" / "sprites" / "numbers.gif"
SPRITE_ALFABETO = BASE_DIR / "assets" / "sprites" / "alphabet.gif"
SPRITE_SIMBOLOS = BASE_DIR / "assets" / "sprites" / "symbols.gif"
SIMBOLOS = "!()/?"
ESCALA_DURACION_REPOSO = 2.0
FACTOR_VELOCIDAD_ANIMACION = 0.5
NOMBRE_SPRITE_ASCENSOR = "elevator.gif"
FRAMES_PARADA_ASCENSOR = (1, 5, 9, 13, 17, 21)
DURACION_PARADA_ASCENSOR = 3.0
ASCENSOR_PARADAS_FRAMES = ((0, 8), (9, 16), (17, 24))
ASCENSOR_FRAMES_APERTURA = ((1, 7), (9, 15), (17, 23))
ASCENSOR_ALTURAS_PARADA = (224, 128, 32)
ASCENSOR_PARADA_SUPERIOR = len(ASCENSOR_ALTURAS_PARADA) - 1
AJUSTE_Y_ASCENSOR = -4
VELOCIDAD_ESCALONES = 40.0
TRANSPORTES_ESCALONES = {
    "steps_left.gif": (-VELOCIDAD_ESCALONES, -VELOCIDAD_ESCALONES),
    "steps_right.gif": (VELOCIDAD_ESCALONES, -VELOCIDAD_ESCALONES),
}

COLS = 20
FILAS = 15
TAM_BLOQUE = 32
VACIO = -1
ANCHO = COLS * TAM_BLOQUE
ALTO = FILAS * TAM_BLOQUE

CLAVES_BLOQUE = [format(numero, "X") for numero in range(16)]
CAPAS_NIVEL = ("background", "main", "foreground")
CONEXIONES = ("izquierda", "derecha", "arriba", "abajo")
VALOR_PELOTA = 2
CLAVE_PELOTA = CLAVES_BLOQUE[VALOR_PELOTA]
CLAVE_BIPLANO = CLAVES_BLOQUE[8]
CLAVE_MARKET_CAR = ""
CLAVE_HH = ""
VELOCIDAD_BIPLANO = 250.0
VELOCIDAD_MARKET_CAR = 150.0
VELOCIDAD_HH = 75.0
HH_TELEPORT_COOLDOWN = 0.5
CLAVE_RADIO = CLAVES_BLOQUE[11]
CLAVES_RECOGIBLES = (CLAVES_BLOQUE[9], CLAVES_BLOQUE[10], CLAVE_RADIO)
CLAVE_FINISH = CLAVES_BLOQUE[14]
TIEMPO_DETENIDO = 1.0
TIEMPO_PENALIZACION = 10.0
DURACION_ANIMACION_PENALIZACION = 1.0
VELOCIDAD_PENALIZACION = TIEMPO_PENALIZACION / DURACION_ANIMACION_PENALIZACION
VELOCIDAD_CUENTA_REGRESIVA_HH = 60.0
ESPERA_REINICIO_NIVEL = 3.0
FACTOR_VELOCIDAD_MOVILES = 1.1
PALETA_RETRO = [
    (210, 95, 25),
    (225, 195, 55),
    (45, 130, 220),
    (85, 200, 90),
    (215, 50, 65),
    (165, 85, 215),
    (240, 240, 240),
    (55, 65, 85),
    (255, 105, 180),
    (0, 200, 200),
    (180, 230, 70),
    (140, 90, 55),
    (0, 150, 130),
    (25, 45, 120),
    (250, 220, 90),
    (15, 15, 20),
]
EXTENSIONES_IMAGEN = {".png", ".gif", ".jpeg", ".jpg"}
NIVEL_INICIAL = "nivel1"
TITULO_JUEGO = "Keystone Kapers Tribute"

COLOR_FONDO_INICIAL = (50, 205, 50)
COLOR_BARRAS = (0, 0, 0)

VELOCIDAD = 225.0
GRAVEDAD = 1200.0
GRAVEDAD_PELOTA = 600.0
ALTURA_SALTO = 64.0
VELOCIDAD_SALTO = math.sqrt(2.0 * GRAVEDAD * ALTURA_SALTO)
ALTURA_REBOTE_PELOTA = 60.0
FACTOR_VELOCIDAD_REBOTE = 1.0244
VELOCIDAD_REBOTE_PELOTA = (
    math.sqrt(2.0 * GRAVEDAD_PELOTA * ALTURA_REBOTE_PELOTA) * FACTOR_VELOCIDAD_REBOTE
)
VELOCIDAD_LATERAL_PELOTA = -120.0
SILENCIO_ENTRE_PASOS = 0.020
DT_MAXIMO = 0.05
FPS = 60
TIEMPO_INICIAL = 90.0
VIDAS_MAXIMAS = 3
VIDAS_INICIALES = 3
PUNTOS_RECOGIBLE = 50
PUNTOS_POR_SEGUNDO = 100
ALTO_FRANJA_HUD = TAM_BLOQUE
TAMANO_INICIAL = (960, 720)
SCANLINE_ALFA = 70
MENU_SCANLINES = 0
MENU_CRT = 1
MENU_RESUME = 2
MENU_OPCIONES = 3


def _a_bool(valor) -> bool:
    if isinstance(valor, str):
        return valor.strip().lower() in {"true", "1", "si", "sí", "yes"}
    return bool(valor)


def _leer_json(ruta: Path):
    try:
        with open(ruta, encoding="utf-8") as archivo:
            return json.load(archivo)
    except (FileNotFoundError, json.JSONDecodeError):
        return None


def cargar_record() -> int:
    datos = _leer_json(RECORD_FILE)
    if isinstance(datos, dict):
        valor = datos.get("puntuacion", datos.get("record", 0))
    else:
        valor = datos
    try:
        return max(0, int(valor))
    except (TypeError, ValueError):
        return 0


def guardar_record(puntuacion: int) -> None:
    try:
        RECORD_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(RECORD_FILE, "w", encoding="utf-8") as archivo:
            json.dump({"puntuacion": int(puntuacion)}, archivo, ensure_ascii=False)
    except OSError:
        pass


def _normalizar_bloque(clave: str, datos) -> dict:
    if not isinstance(datos, dict):
        datos = {}
    letra = str(datos.get("letra", clave)).strip() or clave
    color = datos.get("color", [150, 150, 150])
    if not isinstance(color, (list, tuple)) or len(color) < 3:
        color = [150, 150, 150]
    try:
        color = tuple(max(0, min(255, int(canal))) for canal in list(color)[:3])
    except (TypeError, ValueError):
        color = (150, 150, 150)
    imagen = datos.get("imagen", "")
    if not isinstance(imagen, str):
        imagen = ""
    tipo = datos.get("tipo", "")
    if not isinstance(tipo, str):
        tipo = ""
    descripcion = datos.get("descripcion", "")
    if not isinstance(descripcion, str):
        descripcion = ""
    return {
        "letra": letra,
        "color": color,
        "tipo": tipo,
        "colisionable": _a_bool(datos.get("colisionable", False)),
        "imagen": imagen,
        "descripcion": descripcion,
        "redimensionar": _a_bool(datos.get("redimensionar", False)),
    }


def _ordenar_claves_bloques(bloques: dict[str, dict]) -> list[str]:
    hexset = set("0123456789ABCDEF")
    if bloques and all(len(clave) == 1 and clave in hexset for clave in bloques):
        for clave in "0123456789ABCDEF":
            bloques.setdefault(clave, _normalizar_bloque(clave, {}))
        return list("0123456789ABCDEF")
    return list(bloques.keys())


def _resolver_claves_especiales(bloques: dict[str, dict]) -> None:
    global CLAVE_PELOTA, CLAVE_BIPLANO, CLAVE_MARKET_CAR, CLAVE_HH, CLAVE_RADIO
    global CLAVES_RECOGIBLES, CLAVE_FINISH

    def buscar(palabras: tuple[str, ...], imagenes: tuple[str, ...] = ()) -> str:
        for clave, bloque in bloques.items():
            descripcion = str(bloque.get("descripcion", "")).lower()
            imagen = str(bloque.get("imagen", "")).lower().replace("\\", "/")
            if any(palabra in descripcion for palabra in palabras) or any(
                imagen.endswith(sufijo) for sufijo in imagenes
            ):
                return clave
        return ""

    claves = list(CLAVES_BLOQUE)

    def por_indice(indice: int) -> str:
        return claves[indice] if 0 <= indice < len(claves) else ""

    CLAVE_PELOTA = buscar(("pelota", "ball"), ("ball.gif",)) or por_indice(2)
    CLAVE_BIPLANO = buscar(("biplano", "plane"), ("biplane.gif",)) or por_indice(8)
    CLAVE_MARKET_CAR = buscar(("market car", "market", "coche"), ("market_car.gif",))
    CLAVE_HH = buscar(("harry", "hooligan"), ("harry.gif",)) or next(
        (clave for clave in bloques if clave.strip().lower() in {"hh", "harry hooligan"}),
        "",
    )
    CLAVE_RADIO = buscar(("radio",), ("radio.gif",)) or por_indice(11)
    suitcase = buscar(("suitcase", "maleta"), ("suitcase.gif",)) or por_indice(9)
    bolsa = buscar(("bag of gold", "bolsa", "gold", "oro"), ("bagofgold.gif",)) or por_indice(10)
    CLAVES_RECOGIBLES = tuple(clave for clave in (suitcase, bolsa, CLAVE_RADIO) if clave)
    CLAVE_FINISH = buscar(("finish", "meta", "final"), ("block_red.gif",)) or por_indice(14)


def cargar_bloques() -> dict[str, dict]:
    datos = _leer_json(PROYECTO_FILE)
    bloques_raw = datos.get("bloques") if isinstance(datos, dict) else None
    if not isinstance(bloques_raw, dict):
        bloques_raw = {}
    bloques = {
        str(clave): _normalizar_bloque(str(clave), valor)
        for clave, valor in bloques_raw.items()
        if isinstance(valor, dict)
    }
    if not bloques:
        bloques = {clave: _normalizar_bloque(clave, {}) for clave in "0123456789ABCDEF"}
    global CLAVES_BLOQUE
    CLAVES_BLOQUE = _ordenar_claves_bloques(bloques)
    _resolver_claves_especiales(bloques)
    return bloques


def _es_bloque_teleport(clave: object, bloque: dict) -> bool:
    if not isinstance(bloque, dict):
        return False
    if bloque.get("tipo") == "Teleport":
        return True
    if str(bloque.get("descripcion", "")).strip().lower() == "teleport":
        return True
    return str(clave).strip().lower() == "teleport"


def _normalizar_teleport_punto(datos) -> dict | None:
    if not isinstance(datos, dict):
        return None
    pantalla = datos.get("pantalla", "")
    if not isinstance(pantalla, str) or not pantalla.strip():
        return None
    try:
        fila = int(datos.get("fila", 0))
        col = int(datos.get("col", 0))
    except (TypeError, ValueError):
        return None
    if not (0 <= fila < FILAS and 0 <= col < COLS):
        return None
    return {"pantalla": pantalla.strip(), "fila": fila, "col": col}


def _normalizar_teleports(datos) -> list[dict]:
    if not isinstance(datos, list):
        return []
    enlaces = []
    for item in datos:
        if not isinstance(item, dict):
            continue
        salida = _normalizar_teleport_punto(item.get("salida"))
        entrada = _normalizar_teleport_punto(item.get("entrada"))
        if salida is None or entrada is None:
            continue
        enlaces.append(
            {
                "salida": salida,
                "entrada": entrada,
                "cambiar_sentido": _a_bool(item.get("cambiar_sentido", False)),
            }
        )
    return enlaces


def cargar_teleports() -> list[dict]:
    datos = _leer_json(PROYECTO_FILE)
    if not isinstance(datos, dict):
        return []
    return _normalizar_teleports(datos.get("teleports", []))


def _matriz_vacia() -> list[list[int]]:
    return [[VACIO for _ in range(COLS)] for _ in range(FILAS)]


def _matriz_valida(matriz) -> bool:
    if not isinstance(matriz, list) or len(matriz) != FILAS:
        return False
    for fila in matriz:
        if not isinstance(fila, list) or len(fila) != COLS:
            return False
        for valor in fila:
            if not isinstance(valor, int) or not (VACIO <= valor < max(len(CLAVES_BLOQUE), 16)):
                return False
    return True


def _normalizar_color_fondo(valor) -> tuple[int, int, int]:
    if not isinstance(valor, (list, tuple)) or len(valor) < 3:
        return COLOR_FONDO_INICIAL
    try:
        return tuple(max(0, min(255, int(canal))) for canal in list(valor)[:3])
    except (TypeError, ValueError):
        return COLOR_FONDO_INICIAL


def _capas_vacias() -> dict[str, list[list[int]]]:
    return {capa: _matriz_vacia() for capa in CAPAS_NIVEL}


def _conexiones_vacias() -> dict[str, str]:
    return {nombre: "" for nombre in CONEXIONES}


def _normalizar_conexiones(datos) -> dict[str, str]:
    conexiones = _conexiones_vacias()
    if isinstance(datos, dict):
        for nombre in CONEXIONES:
            valor = datos.get(nombre, "")
            if isinstance(valor, str):
                conexiones[nombre] = valor.strip()
    return conexiones


def _normalizar_capas(datos) -> dict[str, list[list[int]]]:
    capas = _capas_vacias()
    if _matriz_valida(datos):
        capas["main"] = [fila[:] for fila in datos]
        return capas
    if isinstance(datos, dict):
        fuente = datos.get("capas")
        main_desde_capas = False
        if isinstance(fuente, dict):
            for capa in CAPAS_NIVEL:
                if _matriz_valida(fuente.get(capa)):
                    capas[capa] = [fila[:] for fila in fuente[capa]]
                    if capa == "main":
                        main_desde_capas = True
        if not main_desde_capas and _matriz_valida(datos.get("matriz")):
            capas["main"] = [fila[:] for fila in datos["matriz"]]
    return capas


def _nivel_vacio() -> dict:
    return {
        "capas": _capas_vacias(),
        "conexiones": _conexiones_vacias(),
        "fondo": COLOR_FONDO_INICIAL,
    }


def cargar_nivel(nombre: str) -> dict:
    if not nombre or nombre != nombre.strip() or nombre.startswith("."):
        return _nivel_vacio()
    if set(nombre) & {"/", "\\"}:
        return _nivel_vacio()
    datos = _leer_json(PROYECTO_FILE)
    pantallas = datos.get("pantallas") if isinstance(datos, dict) else None
    pantalla = None
    if isinstance(pantallas, list):
        for candidata in pantallas:
            if isinstance(candidata, dict) and candidata.get("nombre") == nombre:
                pantalla = candidata
                break
    if pantalla is None:
        pantalla = _leer_json(NIVELES_DIR / f"{nombre}.json")
    if not isinstance(pantalla, dict):
        return _nivel_vacio()
    capas = _normalizar_capas(pantalla)
    conexiones = _normalizar_conexiones(pantalla.get("conexiones"))
    fondo = _normalizar_color_fondo(pantalla.get("fondo"))
    return {"capas": capas, "conexiones": conexiones, "fondo": fondo}


def listar_niveles() -> list[str]:
    datos = _leer_json(PROYECTO_FILE)
    pantallas = datos.get("pantallas") if isinstance(datos, dict) else None
    if isinstance(pantallas, list):
        nombres = [
            candidata.get("nombre")
            for candidata in pantallas
            if isinstance(candidata, dict) and candidata.get("nombre")
        ]
        if nombres:
            return nombres
    if NIVELES_DIR.is_dir():
        return sorted(ruta.stem for ruta in NIVELES_DIR.glob("*.json") if ruta.is_file())
    return []


def pantalla_inicial() -> str:
    """Pantalla que contiene el bloque de tipo 'Player One'."""
    bloques = cargar_bloques()
    jugador = next(
        (clave for clave, bloque in bloques.items() if bloque.get("tipo") == "Player One"),
        "",
    )
    nombres = listar_niveles()
    if jugador and jugador in CLAVES_BLOQUE:
        indice = CLAVES_BLOQUE.index(jugador)
        for nombre in nombres:
            nivel = cargar_nivel(nombre)
            for capa in CAPAS_NIVEL:
                for fila in nivel["capas"][capa]:
                    if indice in fila:
                        return nombre
    if NIVEL_INICIAL in nombres:
        return NIVEL_INICIAL
    return nombres[0] if nombres else NIVEL_INICIAL


def cargar_primera_pantalla() -> str:
    return pantalla_inicial()


def _ruta_imagen(valor: str) -> Path | None:
    if not valor:
        return None
    ruta = resolver_ruta_recurso(valor, BASE_DIR)
    if ruta.suffix.lower() not in EXTENSIONES_IMAGEN:
        return None
    return ruta if ruta.is_file() else None


def _cargar_frames_gif(
    ruta: Path, redimensionar: bool = False
) -> tuple[list[pygame.Surface], list[float]]:
    if not ruta.is_file():
        return [], []
    try:
        with Image.open(ruta) as imagen:
            frames = []
            duraciones = []
            for frame in ImageSequence.Iterator(imagen):
                rgba = frame.convert("RGBA")
                superficie = pygame.image.fromstring(
                    rgba.tobytes(), rgba.size, "RGBA"
                ).convert_alpha()
                if redimensionar and superficie.get_size() != (TAM_BLOQUE, TAM_BLOQUE):
                    superficie = pygame.transform.smoothscale(superficie, (TAM_BLOQUE, TAM_BLOQUE))
                frames.append(superficie)
                duracion = frame.info.get("duration", 100)
                duraciones.append(max(0.01, float(duracion) / 1000.0))
            return frames, duraciones
    except (OSError, ValueError, pygame.error):
        return [], []


def _ajustar_duraciones_animacion(ruta: Path, duraciones: list[float]) -> list[float]:
    if ruta.name.lower() == NOMBRE_SPRITE_ASCENSOR:
        for frame in FRAMES_PARADA_ASCENSOR:
            indice = frame - 1
            if indice < len(duraciones):
                duraciones[indice] = DURACION_PARADA_ASCENSOR
    return duraciones


def calcular_destino(ancho_ventana: int, alto_ventana: int) -> tuple[int, int, int, int]:
    ancho_ventana = max(1, ancho_ventana)
    alto_ventana = max(1, alto_ventana)
    escala = min(ancho_ventana / ANCHO, alto_ventana / ALTO)
    ancho_destino = max(1, int(round(ANCHO * escala)))
    alto_destino = max(1, int(round(ALTO * escala)))
    x = (ancho_ventana - ancho_destino) // 2
    y = (alto_ventana - alto_destino) // 2
    return x, y, ancho_destino, alto_destino


@dataclass
class Pelota:
    x: float
    y: float
    vy: float
    vx: float
    x_inicial: float = 0.0
    y_inicial: float = 0.0
    vx_inicial: float = 0.0


@dataclass
class ActorHH:
    pantalla: str
    x: float
    y: float
    direccion: int = 1


@dataclass
class BloqueMovil:
    clave: str
    capa: str
    x: float
    y: int
    x_inicial: float = 0.0
    velocidad: float = VELOCIDAD_BIPLANO
    velocidad_inicial: float = 0.0
    ancho_sprite: float = float(TAM_BLOQUE)


@dataclass
class Escalon:
    clave: str
    capa: str
    x: int
    y: int
    vx: float
    vy: float


@dataclass
class Ascensor:
    clave: str
    capa: str
    x: int
    y: int


@dataclass
class Recogible:
    clave: str
    capa: str
    x: float
    y: float
    vy: float
    offset: tuple[int, int]
    mascara: pygame.Mask


@dataclass
class EstadoPantalla:
    nombre: str
    capas: dict[str, list[list[int]]]
    conexiones: dict[str, str]
    color_fondo: tuple[int, int, int]
    recogibles: list[Recogible]
    pelotas: list[Pelota]
    bloques_moviles: list[BloqueMovil]
    escalones: list[Escalon]
    ascensores: list[Ascensor]
    mascara_colision: pygame.Mask
    mascara_finish: pygame.Mask
    fondo: pygame.Surface
    capa_main: pygame.Surface
    frente: pygame.Surface
    inicio_k: tuple[int, int] | None = None


class Juego:
    def __init__(self, nombre_nivel: str = NIVEL_INICIAL) -> None:
        self.nombre_nivel = nombre_nivel
        self.nombre_inicial = nombre_nivel
        self.bloques = cargar_bloques()
        self.teleports = cargar_teleports()
        nivel = cargar_nivel(nombre_nivel)
        self.capas = nivel["capas"]
        self.conexiones = nivel["conexiones"]
        self.color_fondo = nivel["fondo"]
        self.clave_jugador = ""
        self.hh: ActorHH | None = None
        self.hh_cooldown = 0.0
        self.escalon_montado: Escalon | None = None
        self.escalon_salto: Escalon | None = None
        self.acumulado_escalon_x = 0.0
        self.acumulado_escalon_y = 0.0
        self.ascensor_pasajero: Ascensor | None = None
        self.ascensores_indice_previo: dict[str, int] = {}
        self.x = 0
        self.y = 0
        self._buscar_jugador()
        if not self.clave_jugador:
            raise SystemExit(
                f'El nivel "{nombre_nivel}" no contiene ningún bloque de tipo "Player One".'
            )
        self.velocidad_y = 0.0
        self.acumulado_x = 0.0
        self.acumulado_y = 0.0
        self.invertido_horizontal = False
        self.teclas: set[int] = set()
        self.sonidos = self._cargar_sonidos()
        self.canal_crono: pygame.mixer.Channel | None = None
        sonido_paso = self.sonidos.get("step")
        duracion_paso = sonido_paso.get_length() if sonido_paso is not None else 0.0
        self.intervalo_paso = duracion_paso + SILENCIO_ENTRE_PASOS
        self.tiempo_paso = self.intervalo_paso
        self.cache_imagenes: dict[str, pygame.Surface | None] = {}
        self.superficies_bloques = self._preparar_bloques()
        self.animaciones_bloques = self._preparar_animaciones()
        self.indices_animacion = {clave: 0 for clave in self.animaciones_bloques}
        self.tiempos_animacion = {clave: 0.0 for clave in self.animaciones_bloques}
        self.superficie_pelota, self.offset_pelota = self.superficies_bloques.get(
            CLAVE_PELOTA, (None, (0, 0))
        )
        if self.superficie_pelota is not None:
            self.mascara_pelota = pygame.mask.from_surface(self.superficie_pelota, threshold=0)
            self.offset_colision_pelota = self.offset_pelota
        else:
            self.mascara_pelota = pygame.Mask((TAM_BLOQUE, TAM_BLOQUE), fill=True)
            self.offset_colision_pelota = (0, 0)
        self.superficie_jugador, self.offset_jugador = self.superficies_bloques.get(
            self.clave_jugador, (None, (0, 0))
        )
        self.superficie_jugador_espejo = (
            pygame.transform.flip(self.superficie_jugador, True, False)
            if self.superficie_jugador is not None
            else None
        )
        redimensionar_k = self.bloques[self.clave_jugador]["redimensionar"]
        self.frames_carrera, self.duraciones_carrera = _cargar_frames_gif(
            SPRITE_CARRERA, redimensionar_k
        )
        self.frames_carrera_espejo = [
            pygame.transform.flip(frame, True, False) for frame in self.frames_carrera
        ]
        self.indice_frame_carrera = 0
        self.tiempo_frame_carrera = 0.0
        self.frames_reposo, self.duraciones_reposo = _cargar_frames_gif(
            SPRITE_REPOSO, redimensionar_k
        )
        self.duraciones_reposo = [
            duracion * ESCALA_DURACION_REPOSO for duracion in self.duraciones_reposo
        ]
        self.frames_reposo_espejo = [
            pygame.transform.flip(frame, True, False) for frame in self.frames_reposo
        ]
        self.indice_frame_reposo = 0
        self.tiempo_frame_reposo = 0.0
        self.frames_salto, self.duraciones_salto = _cargar_frames_gif(SPRITE_SALTO, redimensionar_k)
        self.frames_salto_espejo = [
            pygame.transform.flip(frame, True, False) for frame in self.frames_salto
        ]
        self.indice_frame_salto = 0
        self.tiempo_frame_salto = 0.0
        self.frames_agachado, self.duraciones_agachado, self.offset_agachado = (
            self._preparar_frames_agachado()
        )
        self.frames_agachado_espejo = [
            pygame.transform.flip(frame, True, False) for frame in self.frames_agachado
        ]
        for duraciones in (
            self.duraciones_carrera,
            self.duraciones_reposo,
            self.duraciones_salto,
            self.duraciones_agachado,
        ):
            duraciones[:] = [d * FACTOR_VELOCIDAD_ANIMACION for d in duraciones]
        self.en_aire = False
        self.caminando = False
        self.tiempo_detenido = 0.0
        self.penalizacion_restante = 0.0
        self.bonus_hh_restante = 0
        self.bonus_hh_acumulado = 0.0
        self.tiempo_restante = TIEMPO_INICIAL
        self.juego_terminado = False
        self.nivel_completado = False
        self.nivel_completado_numero = 0
        self.puntuacion = 0
        self.record = cargar_record()
        self.nivel = 1
        self.nivel_pendiente = 0
        self.vidas = VIDAS_INICIALES
        self.vida_extra = True
        self.multiplicador_velocidad_moviles = 1.0
        self.tiempo_reinicio = 0.0
        self.frames_vida, self.duraciones_vida = _cargar_frames_gif(SPRITE_VIDA)
        self.frames_numeros, _ = _cargar_frames_gif(SPRITE_NUMEROS)
        self.frames_alfabeto, _ = _cargar_frames_gif(SPRITE_ALFABETO)
        self.frames_simbolos, _ = _cargar_frames_gif(SPRITE_SIMBOLOS)
        self.frames_numeros_media = [
            pygame.transform.scale(
                frame,
                (max(1, frame.get_width() // 2), max(1, frame.get_height() // 2)),
            )
            for frame in self.frames_numeros
        ]
        self.frames_alfabeto_media = [
            pygame.transform.scale(
                frame,
                (max(1, frame.get_width() // 2), max(1, frame.get_height() // 2)),
            )
            for frame in self.frames_alfabeto
        ]
        self.frames_simbolos_media = [
            pygame.transform.scale(
                frame,
                (max(1, frame.get_width() // 2), max(1, frame.get_height() // 2)),
            )
            for frame in self.frames_simbolos
        ]
        self.indice_frame_vida = 0
        self.tiempo_frame_vida = 0.0
        self.mascara_jugador, self.offset_colision_jugador = self._construir_mascara_jugador()
        self.mascara_erguido = self.mascara_jugador
        self.offset_colision_erguido = self.offset_colision_jugador
        self.ancho_erguido, self.alto_erguido = self.mascara_jugador.get_size()
        self.agachado = False
        self.mascara_agachado: pygame.Mask | None = None
        self.offset_colision_agachado = (0, 0)
        self.ancho_agachado = self.ancho_erguido
        self.alto_agachado = self.alto_erguido
        if self.frames_agachado:
            self.mascara_agachado, self.offset_colision_agachado = (
                self._construir_mascara_agachado()
            )
            self.ancho_agachado, self.alto_agachado = self.mascara_agachado.get_size()
        self.ancho_jugador, self.alto_jugador = self.ancho_erguido, self.alto_erguido
        self.estados_pantalla = self._cargar_estados_pantalla(nombre_nivel)
        self._aplicar_estado_pantalla(self.estados_pantalla[nombre_nivel])
        self.superficie_juego = pygame.Surface((ANCHO, ALTO)).convert()
        self.superficie_escalada: pygame.Surface | None = None
        self.reloj = pygame.time.Clock()
        self.corriendo = True
        self.reiniciar = False
        self.pantalla_completa = False
        self.tamano_ventana = TAMANO_INICIAL
        self.ayuda_visible = False
        self.confirmando_salida = False
        self.menu_visible = False
        self.menu_opcion = 0
        self.scanlines_activas = False
        self.superficie_scanlines: pygame.Surface | None = None
        self.tamano_scanlines: tuple[int, int] | None = None
        self.crt_activo = False
        self.superficie_crt: pygame.Surface | None = None
        self.tamano_crt: tuple[int, int] | None = None
        self.cache_digitos: dict[tuple[int, tuple[int, int, int], float], pygame.Surface] = {}
        self.cache_letras: dict[tuple[int, tuple[int, int, int], float], pygame.Surface] = {}
        self.cache_simbolos: dict[tuple[int, tuple[int, int, int], float], pygame.Surface] = {}

    def _extraer_jugador(self, capas: dict[str, list[list[int]]]) -> tuple[int, int] | None:
        for capa in ("main", "foreground", "background"):
            matriz = capas[capa]
            for fila in range(FILAS):
                for col in range(COLS):
                    valor = matriz[fila][col]
                    if valor == VACIO:
                        continue
                    clave = CLAVES_BLOQUE[valor]
                    if self._es_jugador(clave):
                        matriz[fila][col] = VACIO
                        return col * TAM_BLOQUE, fila * TAM_BLOQUE
        return None

    def _extraer_objetos(
        self, capas: dict[str, list[list[int]]]
    ) -> tuple[list[Recogible], list[Pelota], list[BloqueMovil]]:
        recogibles = []
        pelotas = []
        bloques_moviles = []
        for capa in CAPAS_NIVEL:
            matriz = capas[capa]
            for fila in range(FILAS):
                for col in range(COLS):
                    valor = matriz[fila][col]
                    if valor == VACIO:
                        continue
                    clave = CLAVES_BLOQUE[valor]
                    if clave == CLAVE_BIPLANO or (CLAVE_MARKET_CAR and clave == CLAVE_MARKET_CAR):
                        velocidad_base = (
                            VELOCIDAD_MARKET_CAR if clave == CLAVE_MARKET_CAR else VELOCIDAD_BIPLANO
                        )
                        x_inicial = float(col * TAM_BLOQUE)
                        velocidad = velocidad_base if x_inicial <= ANCHO / 2 else -velocidad_base
                        preparada = self._superficie_bloque(clave)
                        if preparada is not None:
                            ancho_sprite = float(preparada[0].get_width())
                        else:
                            ancho_sprite = float(TAM_BLOQUE)
                        movil = BloqueMovil(
                            clave=clave,
                            capa=capa,
                            x=x_inicial,
                            y=fila * TAM_BLOQUE,
                            x_inicial=x_inicial,
                            velocidad=velocidad,
                            velocidad_inicial=velocidad,
                            ancho_sprite=ancho_sprite,
                        )
                        bloques_moviles.append(movil)
                        matriz[fila][col] = VACIO
                    elif clave in CLAVES_RECOGIBLES:
                        preparada = self._superficie_bloque(clave)
                        if preparada is not None:
                            imagen, offset = preparada
                            mascara = pygame.mask.from_surface(imagen, threshold=0)
                        else:
                            offset = (0, 0)
                            mascara = pygame.Mask((TAM_BLOQUE, TAM_BLOQUE), fill=True)
                        recogibles.append(
                            Recogible(
                                clave=clave,
                                capa=capa,
                                x=float(col * TAM_BLOQUE),
                                y=float(fila * TAM_BLOQUE),
                                vy=0.0,
                                offset=offset,
                                mascara=mascara,
                            )
                        )
                        matriz[fila][col] = VACIO
                    elif clave == CLAVE_PELOTA:
                        x_inicial = float(col * TAM_BLOQUE)
                        if x_inicial > ANCHO / 2:
                            vx = VELOCIDAD_LATERAL_PELOTA
                        else:
                            vx = -VELOCIDAD_LATERAL_PELOTA
                        pelotas.append(
                            Pelota(
                                x=x_inicial,
                                y=float(fila * TAM_BLOQUE),
                                vy=0.0,
                                vx=vx,
                                x_inicial=x_inicial,
                                y_inicial=float(fila * TAM_BLOQUE),
                                vx_inicial=vx,
                            )
                        )
                        matriz[fila][col] = VACIO
        return recogibles, pelotas, bloques_moviles

    def _extraer_escalones(self, capas: dict[str, list[list[int]]]) -> list[Escalon]:
        escalones = []
        for capa in CAPAS_NIVEL:
            matriz = capas[capa]
            for fila in range(FILAS):
                for col in range(COLS):
                    valor = matriz[fila][col]
                    if valor == VACIO:
                        continue
                    clave = CLAVES_BLOQUE[valor]
                    traslacion = self.traslaciones_escalones.get(clave)
                    if traslacion is None:
                        continue
                    escalones.append(
                        Escalon(
                            clave=clave,
                            capa=capa,
                            x=col * TAM_BLOQUE,
                            y=fila * TAM_BLOQUE,
                            vx=traslacion[0],
                            vy=traslacion[1],
                        )
                    )
        return escalones

    def _extraer_ascensores(self, capas: dict[str, list[list[int]]]) -> list[Ascensor]:
        ascensores = []
        for capa in CAPAS_NIVEL:
            matriz = capas[capa]
            for fila in range(FILAS):
                for col in range(COLS):
                    valor = matriz[fila][col]
                    if valor == VACIO:
                        continue
                    clave = CLAVES_BLOQUE[valor]
                    if clave not in self.claves_ascensores:
                        continue
                    ascensores.append(
                        Ascensor(
                            clave=clave,
                            capa=capa,
                            x=col * TAM_BLOQUE,
                            y=fila * TAM_BLOQUE,
                        )
                    )
        return ascensores

    def _crear_estado_pantalla(self, nombre: str) -> EstadoPantalla:
        nivel = cargar_nivel(nombre)
        capas = nivel["capas"]
        self._extraer_hh(nombre, capas)
        inicio_k = self._extraer_jugador(capas)
        recogibles, pelotas, bloques_moviles = self._extraer_objetos(capas)
        estado = EstadoPantalla(
            nombre=nombre,
            capas=capas,
            conexiones=nivel["conexiones"],
            color_fondo=nivel["fondo"],
            recogibles=recogibles,
            pelotas=pelotas,
            bloques_moviles=bloques_moviles,
            escalones=self._extraer_escalones(capas),
            ascensores=self._extraer_ascensores(capas),
            mascara_colision=self._construir_mascara_colision(capas),
            mascara_finish=self._construir_mascara_finish(capas),
            fondo=pygame.Surface((ANCHO, ALTO)).convert(),
            capa_main=pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA).convert_alpha(),
            frente=pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA).convert_alpha(),
            inicio_k=inicio_k,
        )
        self._renderizar_capas_estaticas(estado)
        return estado

    def _cargar_estados_pantalla(self, nombre_inicial: str) -> dict[str, EstadoPantalla]:
        nombres = listar_niveles()
        if nombre_inicial not in nombres:
            nombres.insert(0, nombre_inicial)
        return {nombre: self._crear_estado_pantalla(nombre) for nombre in nombres}

    def _reiniciar_dinamicos(self) -> None:
        for pelota in self.pelotas:
            pelota.x = pelota.x_inicial
            pelota.y = pelota.y_inicial
            pelota.vy = 0.0
            pelota.vx = pelota.vx_inicial * self.multiplicador_velocidad_moviles
        for movil in self.bloques_moviles:
            movil.x = movil.x_inicial
            movil.velocidad = movil.velocidad_inicial * self.multiplicador_velocidad_moviles

    def _aplicar_estado_pantalla(self, estado: EstadoPantalla) -> None:
        self.estado_actual = estado
        self.nombre_nivel = estado.nombre
        self.capas = estado.capas
        self.conexiones = estado.conexiones
        self.color_fondo = estado.color_fondo
        self.recogibles = estado.recogibles
        self.pelotas = estado.pelotas
        self.bloques_moviles = estado.bloques_moviles
        self.escalones = estado.escalones
        self.escalon_montado = None
        self.escalon_salto = None
        self.acumulado_escalon_x = 0.0
        self.acumulado_escalon_y = 0.0
        self.ascensores = estado.ascensores
        self.ascensor_pasajero = None
        self.ascensores_indice_previo = {
            ascensor.clave: self.indices_animacion.get(ascensor.clave, 0)
            for ascensor in estado.ascensores
        }
        self._reiniciar_dinamicos()
        self.mascara_colision = estado.mascara_colision
        self.mascara_finish = estado.mascara_finish
        self.fondo = estado.fondo
        self.capa_main = estado.capa_main
        self.frente = estado.frente
        self._actualizar_mascara_moviles()
        pygame.display.set_caption(f"{TITULO_JUEGO} - {PROYECTO_FILE.stem}")

    def _es_jugador(self, clave: str) -> bool:
        bloque = self.bloques.get(clave)
        return bool(bloque and bloque.get("tipo") == "Player One")

    def _buscar_jugador(self) -> None:
        for capa in ("main", "foreground", "background"):
            matriz = self.capas[capa]
            for fila in range(FILAS):
                for col in range(COLS):
                    valor = matriz[fila][col]
                    if valor == VACIO:
                        continue
                    clave = CLAVES_BLOQUE[valor]
                    if self._es_jugador(clave):
                        self.clave_jugador = clave
                        matriz[fila][col] = VACIO
                        self.x = col * TAM_BLOQUE
                        self.y = fila * TAM_BLOQUE
                        return

    def _extraer_hh(self, nombre_pantalla: str, capas: dict[str, list[list[int]]]) -> None:
        if not CLAVE_HH:
            return
        for capa in CAPAS_NIVEL:
            matriz = capas[capa]
            for fila in range(FILAS):
                for col in range(COLS):
                    valor = matriz[fila][col]
                    if valor == VACIO or CLAVES_BLOQUE[valor] != CLAVE_HH:
                        continue
                    if self.hh is None:
                        self.hh = ActorHH(
                            pantalla=nombre_pantalla,
                            x=float(col * TAM_BLOQUE),
                            y=float(fila * TAM_BLOQUE),
                        )
                    matriz[fila][col] = VACIO

    def _conexion_destino(self, lado: str) -> str | None:
        nombre = self.conexiones.get(lado, "")
        if not nombre or nombre != nombre.strip():
            return None
        if nombre.startswith(".") or set(nombre) & {"/", "\\"}:
            return None
        if not (NIVELES_DIR / f"{nombre}.json").is_file():
            return None
        return nombre

    def _puede_salir(self, lado: str) -> bool:
        return self._conexion_destino(lado) is not None

    def _lado_salida(self) -> str | None:
        centro_x = self.x + self.ancho_jugador / 2
        centro_y = self.y + self.alto_jugador / 2
        if centro_x < 0:
            return "izquierda"
        if centro_x > ANCHO:
            return "derecha"
        if centro_y < 0:
            return "arriba"
        if centro_y > ALTO:
            return "abajo"
        return None

    def _intentar_cambio_pantalla(self) -> bool:
        lado = self._lado_salida()
        if lado is None:
            return False
        destino = self._conexion_destino(lado)
        if destino is None:
            return False
        self._cambiar_nivel(destino, lado)
        return True

    def _cambiar_nivel(self, nombre: str, lado: str) -> None:
        x_anterior = self.x
        y_anterior = self.y
        teclas = set(self.teclas)
        invertido = self.invertido_horizontal
        velocidad_y = self.velocidad_y
        pantalla_completa = self.pantalla_completa
        tamano_ventana = self.tamano_ventana
        estado = self.estados_pantalla.get(nombre)
        if estado is None:
            estado = self._crear_estado_pantalla(nombre)
            self.estados_pantalla[nombre] = estado
        self._aplicar_estado_pantalla(estado)

        if lado in ("izquierda", "derecha"):
            self.y = max(0, min(y_anterior, ALTO - self.alto_jugador))
            self.x = ANCHO - self.ancho_jugador if lado == "izquierda" else 0
        else:
            self.x = max(0, min(x_anterior, ANCHO - self.ancho_jugador))
            self.y = ALTO - self.alto_jugador if lado == "arriba" else 0

        self.teclas = teclas
        self.invertido_horizontal = invertido
        self.velocidad_y = velocidad_y if lado in ("izquierda", "derecha") else 0.0
        self.acumulado_x = 0.0
        self.acumulado_y = 0.0
        self.pantalla_completa = pantalla_completa
        self.tamano_ventana = tamano_ventana
        self.reiniciar = False
        self.ayuda_visible = False
        self.en_aire = False
        self.caminando = False

    def _cargar_imagen(self, ruta: Path) -> pygame.Surface | None:
        clave = str(ruta)
        if clave in self.cache_imagenes:
            return self.cache_imagenes[clave]
        try:
            imagen = pygame.image.load(clave).convert_alpha()
        except (pygame.error, OSError):
            imagen = None
        self.cache_imagenes[clave] = imagen
        return imagen

    def _cargar_sonidos(self) -> dict[str, pygame.mixer.Sound]:
        sonidos = {}
        if not pygame.mixer.get_init() or not SONIDOS_DIR.is_dir():
            return sonidos
        for ruta in sorted(SONIDOS_DIR.iterdir()):
            if not ruta.is_file() or ruta.suffix.lower() not in EXTENSIONES_SONIDO:
                continue
            try:
                sonidos[ruta.stem.lower()] = pygame.mixer.Sound(str(ruta))
            except pygame.error:
                continue
        return sonidos

    def _ajustar_superficie(
        self, imagen: pygame.Surface, bloque: dict
    ) -> tuple[pygame.Surface | None, tuple[int, int]]:
        ancho, alto = imagen.get_size()
        if ancho <= 0 or alto <= 0:
            return None, (0, 0)
        if bloque["redimensionar"]:
            return pygame.transform.smoothscale(imagen, (TAM_BLOQUE, TAM_BLOQUE)), (0, 0)
        if ancho > TAM_BLOQUE or alto > TAM_BLOQUE:
            return imagen, (0, 0)
        escala = min(TAM_BLOQUE / ancho, TAM_BLOQUE / alto)
        nuevo_ancho = max(1, int(ancho * escala))
        nuevo_alto = max(1, int(alto * escala))
        escalada = pygame.transform.smoothscale(imagen, (nuevo_ancho, nuevo_alto))
        offset = ((TAM_BLOQUE - nuevo_ancho) // 2, (TAM_BLOQUE - nuevo_alto) // 2)
        return escalada, offset

    def _preparar_imagen(self, bloque: dict) -> tuple[pygame.Surface | None, tuple[int, int]]:
        ruta = _ruta_imagen(bloque["imagen"])
        if ruta is None:
            return None, (0, 0)
        imagen = self._cargar_imagen(ruta)
        if imagen is None:
            return None, (0, 0)
        return self._ajustar_superficie(imagen, bloque)

    def _preparar_bloques(self) -> dict[str, tuple[pygame.Surface, tuple[int, int]]]:
        preparadas = {}
        for clave, bloque in self.bloques.items():
            imagen, offset = self._preparar_imagen(bloque)
            if imagen is not None:
                preparadas[clave] = (imagen, offset)
        return preparadas

    def _preparar_animaciones(
        self,
    ) -> dict[str, tuple[list[pygame.Surface], list[float], tuple[int, int]]]:
        animaciones = {}
        self.claves_ascensores: set[str] = set()
        self.traslaciones_escalones: dict[str, tuple[float, float]] = {}
        self.mascaras_animaciones_escalones: dict[str, list[pygame.Mask]] = {}
        for clave, bloque in self.bloques.items():
            ruta = _ruta_imagen(bloque["imagen"])
            if ruta is None or ruta.suffix.lower() != ".gif":
                continue
            frames, duraciones = _cargar_frames_gif(ruta)
            if len(frames) < 2:
                continue
            duraciones = _ajustar_duraciones_animacion(ruta, duraciones)
            if clave == CLAVE_HH:
                duraciones = [d * FACTOR_VELOCIDAD_ANIMACION for d in duraciones]
            preparadas = []
            offset = (0, 0)
            for frame in frames:
                preparada, offset = self._ajustar_superficie(frame, bloque)
                if preparada is None:
                    preparadas = []
                    break
                preparadas.append(preparada)
            if preparadas:
                animaciones[clave] = (preparadas, duraciones, offset)
                if ruta.name.lower() == NOMBRE_SPRITE_ASCENSOR:
                    self.claves_ascensores.add(clave)
                traslacion = TRANSPORTES_ESCALONES.get(ruta.name.lower())
                if traslacion is not None:
                    factor = preparadas[0].get_width() / max(1, frames[0].get_width())
                    self.traslaciones_escalones[clave] = (
                        traslacion[0] * factor,
                        traslacion[1] * factor,
                    )
                    self.mascaras_animaciones_escalones[clave] = [
                        pygame.mask.from_surface(frame, threshold=0) for frame in preparadas
                    ]
        return animaciones

    def _preparar_frames_agachado(
        self,
    ) -> tuple[list[pygame.Surface], list[float], tuple[int, int]]:
        frames, duraciones = _cargar_frames_gif(SPRITE_AGACHADO)
        if not frames:
            return [], [], (0, 0)
        tamano = (TAM_BLOQUE, TAM_BLOQUE * 2)
        preparadas = []
        for frame in frames:
            preparadas.append(pygame.transform.smoothscale(frame, tamano))
        return preparadas, duraciones, (0, -TAM_BLOQUE)

    def _construir_mascara_agachado(self) -> tuple[pygame.Mask, tuple[int, int]]:
        superficie = pygame.Surface((TAM_BLOQUE, TAM_BLOQUE), pygame.SRCALPHA)
        superficie.fill((0, 0, 0, 0))
        for frames in (self.frames_agachado, self.frames_agachado_espejo):
            for frame in frames:
                superficie.blit(frame, self.offset_agachado)
        return pygame.mask.from_surface(superficie, threshold=0), (0, 0)

    def _imagen_movil(self, movil: BloqueMovil) -> tuple[pygame.Surface, tuple[int, int]] | None:
        preparada = self._superficie_bloque(movil.clave)
        if preparada is None:
            return None
        imagen, offset = preparada
        if movil.velocidad < 0:
            imagen = pygame.transform.flip(imagen, True, False)
        return imagen, offset

    def _actualizar_mascara_moviles(self) -> None:
        self.mascaras_moviles = []
        for movil in self.bloques_moviles:
            if not self.bloques[movil.clave]["colisionable"]:
                continue
            preparada = self._imagen_movil(movil)
            if preparada is None:
                continue
            imagen, offset = preparada
            self.mascaras_moviles.append(
                (
                    movil,
                    pygame.mask.from_surface(imagen, threshold=0),
                    int(round(movil.x)) + offset[0],
                    movil.y + offset[1],
                )
            )

    def _actualizar_bloques_moviles(self, dt: float) -> None:
        for movil in self.bloques_moviles:
            movil.x += movil.velocidad * dt
            if movil.x > ANCHO:
                movil.x = -movil.ancho_sprite
            elif movil.x + movil.ancho_sprite < 0:
                movil.x = ANCHO
        self._actualizar_mascara_moviles()

    def _tamano_hh(self) -> tuple[int, int, tuple[int, int]]:
        preparada = self._superficie_bloque(CLAVE_HH) if CLAVE_HH else None
        if preparada is not None:
            imagen, offset = preparada
            return imagen.get_width(), imagen.get_height(), offset
        return TAM_BLOQUE, TAM_BLOQUE * 2, (0, 0)

    def _rect_hh(self) -> pygame.Rect:
        ancho, alto, offset = self._tamano_hh()
        return pygame.Rect(
            int(round(self.hh.x)) + offset[0],
            int(round(self.hh.y)) + offset[1],
            ancho,
            alto,
        )

    def _conexion_destino_pantalla(self, pantalla: str, lado: str) -> str | None:
        estado = self.estados_pantalla.get(pantalla)
        if estado is None:
            return None
        nombre = estado.conexiones.get(lado, "")
        if not nombre or nombre != nombre.strip():
            return None
        if nombre.startswith(".") or set(nombre) & {"/", "\\"}:
            return None
        if nombre not in self.estados_pantalla:
            return None
        return nombre

    def _teleport_rect_en(self, pantalla: str, fila: int, col: int) -> pygame.Rect | None:
        estado = self.estados_pantalla.get(pantalla)
        if estado is None:
            return None
        for capa in CAPAS_NIVEL:
            valor = estado.capas[capa][fila][col]
            if valor == VACIO:
                continue
            clave = CLAVES_BLOQUE[valor]
            bloque = self.bloques.get(clave)
            if not bloque or not _es_bloque_teleport(clave, bloque):
                continue
            preparada = self._superficie_bloque(clave)
            if preparada is None:
                return pygame.Rect(
                    col * TAM_BLOQUE,
                    fila * TAM_BLOQUE,
                    TAM_BLOQUE,
                    TAM_BLOQUE,
                )
            imagen, offset = preparada
            return pygame.Rect(
                col * TAM_BLOQUE + offset[0],
                fila * TAM_BLOQUE + offset[1],
                imagen.get_width(),
                imagen.get_height(),
            )
        return None

    def _teleport_para_hh(self) -> tuple[str, int, int, bool] | None:
        if self.hh is None:
            return None
        rect_hh = self._rect_hh()
        for enlace in self.teleports:
            salida = enlace["salida"]
            if salida["pantalla"] != self.hh.pantalla:
                continue
            rect = self._teleport_rect_en(salida["pantalla"], salida["fila"], salida["col"])
            if rect is None or not rect_hh.colliderect(rect):
                continue
            entrada = enlace["entrada"]
            if entrada["pantalla"] not in self.estados_pantalla:
                continue
            return (
                entrada["pantalla"],
                entrada["fila"],
                entrada["col"],
                enlace["cambiar_sentido"],
            )
        return None

    def _actualizar_hh(self, dt: float) -> None:
        if self.hh is None or self.juego_terminado:
            return
        self.hh_cooldown = max(0.0, self.hh_cooldown - dt)
        velocidad_hh = VELOCIDAD_HH * self.multiplicador_velocidad_moviles
        self.hh.x += velocidad_hh * self.hh.direccion * dt

        if self.hh_cooldown <= 0.0:
            teleport = self._teleport_para_hh()
            if teleport is not None:
                pantalla, fila, col, cambiar_sentido = teleport
                _, alto_hh, offset = self._tamano_hh()
                self.hh.pantalla = pantalla
                self.hh.x = float(col * TAM_BLOQUE)
                self.hh.y = float(min(fila * TAM_BLOQUE, ALTO - alto_hh - offset[1]))
                if cambiar_sentido:
                    self.hh.direccion *= -1
                self.hh_cooldown = HH_TELEPORT_COOLDOWN
                self._comprobar_colision_hh()
                return

        ancho_hh, alto_hh, offset = self._tamano_hh()
        if self.hh.direccion > 0 and self.hh.x + ancho_hh + offset[0] >= ANCHO:
            destino = self._conexion_destino_pantalla(self.hh.pantalla, "derecha")
            if destino is not None:
                self.hh.pantalla = destino
                self.hh.x = float(-offset[0])
                self.hh.y = float(max(0.0, min(self.hh.y, ALTO - alto_hh - offset[1])))
            else:
                self.hh.x = float(ANCHO - ancho_hh - offset[0])
        elif self.hh.direccion < 0 and self.hh.x + offset[0] <= 0:
            destino = self._conexion_destino_pantalla(self.hh.pantalla, "izquierda")
            if destino is not None:
                self.hh.pantalla = destino
                self.hh.x = float(ANCHO - ancho_hh - offset[0])
                self.hh.y = float(max(0.0, min(self.hh.y, ALTO - alto_hh - offset[1])))
            else:
                self.hh.x = float(-offset[0])
        self._comprobar_colision_hh()

    def _comprobar_colision_hh(self) -> None:
        if self.hh is None or self.hh.pantalla != self.nombre_nivel or not CLAVE_HH:
            return
        preparada = self._superficie_bloque(CLAVE_HH)
        if preparada is None:
            rect_hh = self._rect_hh()
            mascara_rect = pygame.Mask(rect_hh.size, fill=True)
            if self.mascara_finish.overlap(mascara_rect, rect_hh.topleft) is not None:
                self._game_over()
                return
            rect_jugador = pygame.Rect(
                int(round(self.x)), int(round(self.y)), self.ancho_jugador, self.alto_jugador
            )
            if rect_hh.colliderect(rect_jugador):
                self._iniciar_bonus_hh()
            return

        imagen, offset = preparada
        if self.hh.direccion < 0:
            imagen = pygame.transform.flip(imagen, True, False)
        mascara_hh = pygame.mask.from_surface(imagen, threshold=0)
        hh_x = int(round(self.hh.x)) + offset[0]
        hh_y = int(round(self.hh.y)) + offset[1]
        if self.mascara_finish.overlap(mascara_hh, (hh_x, hh_y)) is not None:
            self._game_over()
            return
        jugador_x = int(round(self.x)) + self.offset_colision_jugador[0]
        jugador_y = int(round(self.y)) + self.offset_colision_jugador[1]
        if (
            self.mascara_jugador.overlap(mascara_hh, (hh_x - jugador_x, hh_y - jugador_y))
            is not None
        ):
            self._iniciar_bonus_hh()

    def _colision_recogible(self, recogible: Recogible, y: float) -> bool:
        ancho, alto = recogible.mascara.get_size()
        x = int(round(recogible.x)) + recogible.offset[0]
        nuevo_y = int(round(y)) + recogible.offset[1]
        if x < 0 or x + ancho > ANCHO or nuevo_y + alto > ALTO:
            return True
        if self.mascara_colision.overlap(recogible.mascara, (x, nuevo_y)) is not None:
            return True
        if (
            self._escalon_colisionando(
                recogible.mascara,
                recogible.offset,
                int(round(recogible.x)),
                int(round(y)),
            )
            is not None
        ):
            return True
        for _movil, mascara, movil_x, movil_y in self.mascaras_moviles:
            if mascara.overlap(recogible.mascara, (x - movil_x, nuevo_y - movil_y)) is not None:
                return True
        return False

    def _actualizar_recogibles(self, dt: float) -> None:
        for recogible in self.recogibles:
            recogible.vy += GRAVEDAD * dt
            dy = recogible.vy * dt
            pasos = max(1, int(math.ceil(abs(dy))))
            paso = dy / pasos
            for _ in range(pasos):
                nuevo_y = recogible.y + paso
                if self._colision_recogible(recogible, nuevo_y):
                    recogible.vy = 0.0
                    break
                recogible.y = nuevo_y

    def _recoger(self) -> bool:
        offset_x, offset_y = self.offset_colision_jugador
        origen_x = self.x + offset_x
        origen_y = self.y + offset_y
        if self.mascara_finish.overlap(self.mascara_jugador, (origen_x, origen_y)) is not None:
            self._terminar_nivel()
            return True
        restantes = []
        recogidos = 0
        peligro = False
        for recogible in self.recogibles:
            x = int(round(recogible.x)) + recogible.offset[0]
            y = int(round(recogible.y)) + recogible.offset[1]
            if (
                recogible.mascara.overlap(
                    self.mascara_jugador,
                    (origen_x - x, origen_y - y),
                )
                is not None
            ):
                if recogible.clave == CLAVE_RADIO:
                    peligro = True
                else:
                    recogidos += 1
            else:
                restantes.append(recogible)
        self.recogibles[:] = restantes

        pelotas_restantes = []
        offset_pelota_x, offset_pelota_y = self.offset_colision_pelota
        for pelota in self.pelotas:
            pelota_x = int(round(pelota.x)) + offset_pelota_x
            pelota_y = int(round(pelota.y)) + offset_pelota_y
            if (
                self.mascara_pelota.overlap(
                    self.mascara_jugador,
                    (origen_x - pelota_x, origen_y - pelota_y),
                )
                is not None
            ):
                peligro = True
            else:
                pelotas_restantes.append(pelota)
        self.pelotas[:] = pelotas_restantes

        moviles_eliminados = set()
        colision_biplano = False
        for movil, mascara, movil_x, movil_y in self.mascaras_moviles:
            if (
                mascara.overlap(
                    self.mascara_jugador,
                    (origen_x - movil_x, origen_y - movil_y),
                )
                is not None
            ):
                if movil.clave == CLAVE_BIPLANO:
                    colision_biplano = True
                else:
                    peligro = True
                moviles_eliminados.add(id(movil))
        if moviles_eliminados:
            self.bloques_moviles[:] = [
                movil for movil in self.bloques_moviles if id(movil) not in moviles_eliminados
            ]
            self._actualizar_mascara_moviles()

        if recogidos:
            self._sumar_puntos(recogidos * PUNTOS_RECOGIBLE)
            self._reproducir_sonido("take")
        if colision_biplano:
            self._reproducir_sonido("loose")
            self._perder_vida_y_reiniciar()
            return True
        if peligro:
            self._reproducir_sonido("loose")
            self.tiempo_detenido = TIEMPO_DETENIDO
            self.penalizacion_restante += TIEMPO_PENALIZACION
        return False

    def _sumar_puntos(self, puntos: int) -> None:
        if puntos <= 0:
            return
        self.puntuacion += puntos
        if self.puntuacion > self.record:
            self.record = self.puntuacion
            guardar_record(self.record)

    def _subir_nivel(self) -> None:
        self.nivel_completado_numero = self.nivel
        self.nivel_pendiente = min(99, self.nivel + 1)

    def _perder_vida(self) -> None:
        if self.juego_terminado:
            return
        if self.vidas > 0:
            self.vidas -= 1
        if self.vidas == 0:
            if self.vida_extra:
                self.vida_extra = False
                return
            self.teclas.clear()
            self.juego_terminado = True

    def _perder_vida_y_reiniciar(self, aumentar_velocidad: bool = False) -> None:
        self._perder_vida()
        if self.juego_terminado:
            return
        self._reiniciar_nivel_automatico(aumentar_velocidad=aumentar_velocidad)

    def _game_over(self) -> None:
        self._detener_sonido_crono()
        self.vidas = 0
        self.vida_extra = False
        self.teclas.clear()
        self.juego_terminado = True
        self.nivel_completado = False

    def _agotar_tiempo(self) -> None:
        self._perder_vida_y_reiniciar()

    def _iniciar_bonus_hh(self) -> None:
        if self.juego_terminado or self.bonus_hh_restante > 0:
            return
        self.bonus_hh_restante = max(0, int(math.ceil(self.tiempo_restante)))
        self.bonus_hh_acumulado = 0.0
        self.hh = None
        self.teclas.clear()
        self.tiempo_detenido = 0.0
        if self.bonus_hh_restante <= 0:
            self._finalizar_bonus_hh()
            return
        self._iniciar_sonido_crono()

    def _actualizar_bonus_hh(self, dt: float) -> None:
        if self.bonus_hh_restante <= 0:
            return
        self.bonus_hh_acumulado += dt * VELOCIDAD_CUENTA_REGRESIVA_HH
        if self.bonus_hh_acumulado < 1.0:
            return
        self.bonus_hh_acumulado -= 1.0
        self.bonus_hh_restante -= 1
        self._sumar_puntos(PUNTOS_POR_SEGUNDO)
        self.tiempo_restante = max(0.0, self.tiempo_restante - 1.0)
        if self.bonus_hh_restante <= 0:
            self._finalizar_bonus_hh()

    def _finalizar_bonus_hh(self) -> None:
        self._detener_sonido_crono()
        self.bonus_hh_restante = 0
        self.bonus_hh_acumulado = 0.0
        self.tiempo_restante = 0.0
        self.juego_terminado = True
        self.nivel_completado = True
        self.tiempo_reinicio = ESPERA_REINICIO_NIVEL
        self.teclas.clear()
        self._subir_nivel()

    def _terminar_nivel(self) -> None:
        if self.juego_terminado:
            return
        segundos = max(0, int(math.ceil(self.tiempo_restante)))
        self._sumar_puntos(segundos * PUNTOS_POR_SEGUNDO)
        self.juego_terminado = True
        self.nivel_completado = True
        self.tiempo_reinicio = ESPERA_REINICIO_NIVEL
        self.teclas.clear()
        self._subir_nivel()

    def _construir_mascara_jugador(self) -> tuple[pygame.Mask, tuple[int, int]]:
        mascaras = []
        ancho = 0
        alto = 0
        for frames in (
            self.frames_reposo,
            self.frames_reposo_espejo,
            self.frames_carrera,
            self.frames_carrera_espejo,
            self.frames_salto,
            self.frames_salto_espejo,
        ):
            for frame in frames:
                mascara_frame = pygame.mask.from_surface(frame, threshold=0)
                mascaras.append(mascara_frame)
                ancho = max(ancho, mascara_frame.get_size()[0])
                alto = max(alto, mascara_frame.get_size()[1])
        if mascaras:
            mascara = pygame.Mask((ancho, alto))
            for mascara_frame in mascaras:
                mascara.draw(mascara_frame, (0, 0))
            if mascara.count():
                return mascara, (0, 0)
        if self.superficie_jugador is not None:
            return (
                pygame.mask.from_surface(self.superficie_jugador, threshold=0),
                self.offset_jugador,
            )
        return pygame.Mask((TAM_BLOQUE, TAM_BLOQUE), fill=True), (0, 0)

    def _construir_mascara_colision(self, capas: dict[str, list[list[int]]]) -> pygame.Mask:
        superficie = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        superficie.fill((0, 0, 0, 0))
        for capa in CAPAS_NIVEL:
            matriz = capas[capa]
            for fila in range(FILAS):
                for col in range(COLS):
                    valor = matriz[fila][col]
                    if valor == VACIO:
                        continue
                    clave = CLAVES_BLOQUE[valor]
                    bloque = self.bloques[clave]
                    if (
                        clave == CLAVE_FINISH
                        or clave in self.traslaciones_escalones
                        or not bloque["colisionable"]
                    ):
                        continue
                    rect = pygame.Rect(col * TAM_BLOQUE, fila * TAM_BLOQUE, TAM_BLOQUE, TAM_BLOQUE)
                    preparada = self.superficies_bloques.get(clave)
                    if preparada is not None:
                        imagen, offset = preparada
                        superficie.blit(imagen, (rect.x + offset[0], rect.y + offset[1]))
                    else:
                        superficie.fill((255, 255, 255, 255), rect)
        return pygame.mask.from_surface(superficie, threshold=0)

    def _construir_mascara_finish(self, capas: dict[str, list[list[int]]]) -> pygame.Mask:
        superficie = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        superficie.fill((0, 0, 0, 0))
        for capa in CAPAS_NIVEL:
            matriz = capas[capa]
            for fila in range(FILAS):
                for col in range(COLS):
                    valor = matriz[fila][col]
                    if valor == VACIO or CLAVES_BLOQUE[valor] != CLAVE_FINISH:
                        continue
                    rect = pygame.Rect(col * TAM_BLOQUE, fila * TAM_BLOQUE, TAM_BLOQUE, TAM_BLOQUE)
                    preparada = self._superficie_bloque(CLAVE_FINISH)
                    if preparada is not None:
                        imagen, offset = preparada
                        superficie.blit(imagen, (rect.x + offset[0], rect.y + offset[1]))
                    else:
                        superficie.fill((255, 255, 255, 255), rect)
        return pygame.mask.from_surface(superficie, threshold=0)

    def _superficie_bloque(self, clave: str) -> tuple[pygame.Surface, tuple[int, int]] | None:
        animacion = self.animaciones_bloques.get(clave)
        if animacion is not None:
            frames, _duraciones, offset = animacion
            return frames[self.indices_animacion[clave]], offset
        return self.superficies_bloques.get(clave)

    def _dibujar_capa_estatica(self, superficie: pygame.Surface, matriz: list[list[int]]) -> None:
        imagenes = []
        for fila in range(FILAS):
            for col in range(COLS):
                valor = matriz[fila][col]
                if valor == VACIO:
                    continue
                rect = pygame.Rect(col * TAM_BLOQUE, fila * TAM_BLOQUE, TAM_BLOQUE, TAM_BLOQUE)
                clave = CLAVES_BLOQUE[valor]
                if clave in self.animaciones_bloques:
                    continue
                bloque = self.bloques[clave]
                preparada = self._superficie_bloque(clave)
                if preparada is not None:
                    imagen, offset = preparada
                    imagenes.append((imagen, rect.x + offset[0], rect.y + offset[1]))
                    continue
                pygame.draw.rect(superficie, bloque["color"], rect)
        for imagen, x, y in imagenes:
            superficie.blit(imagen, (x, y))

    def _dibujar_tiles_animados(self, superficie: pygame.Surface, capa: str) -> None:
        if not self.animaciones_bloques:
            return
        matriz = self.capas[capa]
        for fila in range(FILAS):
            for col in range(COLS):
                valor = matriz[fila][col]
                if valor == VACIO:
                    continue
                clave = CLAVES_BLOQUE[valor]
                if clave not in self.animaciones_bloques:
                    continue
                if (
                    self.ascensor_pasajero is not None
                    and capa != "foreground"
                    and self.ascensor_pasajero.capa == capa
                    and self.ascensor_pasajero.clave == clave
                    and self.ascensor_pasajero.x == col * TAM_BLOQUE
                    and self.ascensor_pasajero.y == fila * TAM_BLOQUE
                ):
                    continue
                preparada = self._superficie_bloque(clave)
                if preparada is None:
                    continue
                imagen, offset = preparada
                superficie.blit(
                    imagen,
                    (col * TAM_BLOQUE + offset[0], fila * TAM_BLOQUE + offset[1]),
                )

    def _dibujar_ascensor_pasajero(self, superficie: pygame.Surface) -> None:
        ascensor = self.ascensor_pasajero
        if ascensor is None or ascensor.capa == "foreground":
            return
        preparada = self._superficie_bloque(ascensor.clave)
        if preparada is None:
            return
        imagen, offset = preparada
        superficie.blit(imagen, (ascensor.x + offset[0], ascensor.y + offset[1]))

    def _dibujar_dinamicos(self, superficie: pygame.Surface, capa: str) -> None:
        for movil in self.bloques_moviles:
            if movil.capa != capa:
                continue
            preparada = self._imagen_movil(movil)
            if preparada is None:
                continue
            imagen, offset = preparada
            superficie.blit(imagen, (int(round(movil.x)) + offset[0], movil.y + offset[1]))
        for recogible in self.recogibles:
            if recogible.capa != capa:
                continue
            x = int(round(recogible.x)) + recogible.offset[0]
            y = int(round(recogible.y)) + recogible.offset[1]
            preparada = self._superficie_bloque(recogible.clave)
            if preparada is not None:
                imagen, _offset = preparada
                superficie.blit(imagen, (x, y))
            else:
                bloque = self.bloques[recogible.clave]
                pygame.draw.rect(
                    superficie,
                    bloque["color"],
                    pygame.Rect(x, y, TAM_BLOQUE, TAM_BLOQUE),
                )

    def _renderizar_capas_estaticas(self, estado: EstadoPantalla) -> None:
        estado.fondo.fill(estado.color_fondo)
        self._dibujar_capa_estatica(estado.fondo, estado.capas["background"])
        estado.capa_main.fill((0, 0, 0, 0))
        self._dibujar_capa_estatica(estado.capa_main, estado.capas["main"])
        estado.frente.fill((0, 0, 0, 0))
        self._dibujar_capa_estatica(estado.frente, estado.capas["foreground"])

    def _parada_ascensor(self, clave: str, indice: int | None = None) -> int:
        animacion = self.animaciones_bloques.get(clave)
        if animacion is None or not animacion[0]:
            return 0
        if indice is None:
            indice = self.indices_animacion.get(clave, 0)
        indice %= len(animacion[0])
        for parada, (inicio, fin) in enumerate(ASCENSOR_PARADAS_FRAMES):
            if inicio <= indice <= fin:
                return parada
        return ASCENSOR_PARADA_SUPERIOR

    def _ascensor_abierto(self, clave: str, indice: int | None = None) -> bool:
        animacion = self.animaciones_bloques.get(clave)
        if animacion is None or not animacion[0]:
            return False
        if indice is None:
            indice = self.indices_animacion.get(clave, 0)
        indice %= len(animacion[0])
        parada = self._parada_ascensor(clave, indice)
        inicio, fin = ASCENSOR_FRAMES_APERTURA[parada]
        return inicio <= indice <= fin

    def _altura_parada_ascensor(self, ascensor: Ascensor, parada: int) -> int:
        return ascensor.y + ASCENSOR_ALTURAS_PARADA[parada]

    def _rect_ascensor(self, ascensor: Ascensor) -> pygame.Rect:
        preparada = self._superficie_bloque(ascensor.clave)
        if preparada is None:
            return pygame.Rect(ascensor.x, ascensor.y, TAM_BLOQUE, TAM_BLOQUE)
        imagen, offset = preparada
        return pygame.Rect(
            ascensor.x + offset[0],
            ascensor.y + offset[1],
            imagen.get_width(),
            imagen.get_height(),
        )

    def _x_en_ascensor(self, ascensor: Ascensor) -> int:
        rect = self._rect_ascensor(ascensor)
        return rect.x + (rect.width - self.ancho_jugador) // 2

    def _jugador_en_ascensor(self, ascensor: Ascensor, parada: int) -> bool:
        rect = self._rect_ascensor(ascensor)
        centro_x = self.x + self.ancho_jugador / 2
        dentro_x = rect.left <= centro_x <= rect.right
        return dentro_x and abs(self.y - self._altura_parada_ascensor(ascensor, parada)) <= 1

    def _tomar_ascensor(self) -> bool:
        if (
            self.ascensor_pasajero is not None
            or self.juego_terminado
            or self.tiempo_detenido > 0
            or self.agachado
            or self.en_aire
        ):
            return False
        for ascensor in self.ascensores:
            parada = self._parada_ascensor(ascensor.clave)
            if parada >= ASCENSOR_PARADA_SUPERIOR:
                continue
            if not self._ascensor_abierto(ascensor.clave):
                continue
            if not self._jugador_en_ascensor(ascensor, parada):
                continue
            self.ascensor_pasajero = ascensor
            self.x = self._x_en_ascensor(ascensor)
            self.y = self._altura_parada_ascensor(ascensor, parada)
            self.velocidad_y = 0.0
            self.acumulado_x = 0.0
            self.acumulado_y = 0.0
            self.en_aire = False
            self.caminando = False
            self.escalon_montado = None
            self.escalon_salto = None
            self.acumulado_escalon_x = 0.0
            self.acumulado_escalon_y = 0.0
            self.teclas.discard(pygame.K_DOWN)
            return True
        return False

    def _bajar_ascensor(self) -> bool:
        if self.ascensor_pasajero is None or self.tiempo_detenido > 0:
            return False
        ascensor = self.ascensor_pasajero
        parada = self._parada_ascensor(ascensor.clave)
        self.x = self._x_en_ascensor(ascensor)
        self.y = self._altura_parada_ascensor(ascensor, parada)
        self.ascensor_pasajero = None
        self.velocidad_y = 0.0
        self.acumulado_x = 0.0
        self.acumulado_y = 0.0
        self.en_aire = False
        self.caminando = False
        self.teclas.discard(pygame.K_DOWN)
        return True

    def _actualizar_ascensores(self) -> None:
        transiciones = []
        nuevos_indices = {}
        for ascensor in self.ascensores:
            clave = ascensor.clave
            indice_actual = self.indices_animacion.get(clave, 0)
            indice_previo = self.ascensores_indice_previo.get(clave, indice_actual)
            parada_previa = self._parada_ascensor(clave, indice_previo)
            parada_actual = self._parada_ascensor(clave, indice_actual)
            transiciones.append((ascensor, parada_previa, parada_actual))
            nuevos_indices[clave] = indice_actual
        for ascensor, parada_previa, parada_actual in transiciones:
            if self.ascensor_pasajero is not ascensor:
                continue
            if parada_actual > parada_previa:
                self.y = self._altura_parada_ascensor(ascensor, parada_actual)
                self.velocidad_y = 0.0
                self.acumulado_y = 0.0
            elif parada_actual < parada_previa:
                self.ascensor_pasajero = None
                self.velocidad_y = 0.0
                self.acumulado_y = 0.0
        self.ascensores_indice_previo.update(nuevos_indices)

    def _actualizar_jugador_en_ascensor(self, dt: float) -> None:
        self.velocidad_y = 0.0
        self.acumulado_x = 0.0
        self.acumulado_y = 0.0
        self.en_aire = False
        self.caminando = False
        self.escalon_montado = None
        self.escalon_salto = None
        self.tiempo_paso = self.intervalo_paso
        self.indice_frame_carrera = 0
        self.tiempo_frame_carrera = 0.0
        self.indice_frame_salto = 0
        self.tiempo_frame_salto = 0.0
        self.indice_frame_reposo, self.tiempo_frame_reposo = self._avanzar_frames(
            self.frames_reposo,
            self.duraciones_reposo,
            self.indice_frame_reposo,
            self.tiempo_frame_reposo,
            dt,
        )

    def _escalon_toca(self, escalon: Escalon, x: int, y: int) -> bool:
        animacion = self.animaciones_bloques.get(escalon.clave)
        mascaras = self.mascaras_animaciones_escalones.get(escalon.clave)
        if animacion is None or not mascaras:
            return False
        indice = self.indices_animacion.get(escalon.clave, 0) % len(mascaras)
        offset_animacion = animacion[2]
        escalon_x = escalon.x + offset_animacion[0]
        escalon_y = escalon.y + offset_animacion[1]
        origen_x = x + self.offset_colision_jugador[0]
        origen_y = y + self.offset_colision_jugador[1]
        return (
            mascaras[indice].overlap(
                self.mascara_jugador,
                (origen_x - escalon_x, origen_y - escalon_y),
            )
            is not None
        )

    def _escalon_colisionando(
        self,
        mascara: pygame.Mask,
        offset: tuple[int, int],
        x: int,
        y: int,
        ignorar: Escalon | None = None,
    ) -> Escalon | None:
        origen_x = x + offset[0]
        origen_y = y + offset[1]
        for escalon in self.escalones:
            if escalon is ignorar:
                continue
            animacion = self.animaciones_bloques.get(escalon.clave)
            mascaras = self.mascaras_animaciones_escalones.get(escalon.clave)
            if animacion is None or not mascaras:
                continue
            indice = self.indices_animacion.get(escalon.clave, 0) % len(mascaras)
            offset_animacion = animacion[2]
            escalon_x = escalon.x + offset_animacion[0]
            escalon_y = escalon.y + offset_animacion[1]
            if (
                mascaras[indice].overlap(
                    mascara,
                    (origen_x - escalon_x, origen_y - escalon_y),
                )
                is not None
            ):
                return escalon
        return None

    def _actualizar_escalon_montado(self, en_suelo: bool) -> None:
        if not en_suelo or self.velocidad_y < 0:
            self.escalon_montado = None
            self.acumulado_escalon_x = 0.0
            self.acumulado_escalon_y = 0.0
            return
        self.escalon_montado = self._escalon_colisionando(
            self.mascara_jugador,
            self.offset_colision_jugador,
            self.x,
            self.y + 1,
        )

    def _arrastrar_escalon(self, dt: float) -> None:
        if self.escalon_montado is None or self.velocidad_y < 0:
            self.escalon_montado = None
            self.acumulado_escalon_x = 0.0
            self.acumulado_escalon_y = 0.0
            return
        self.acumulado_escalon_x += self.escalon_montado.vx * dt
        self.acumulado_escalon_y += self.escalon_montado.vy * dt
        dx = int(self.acumulado_escalon_x)
        self.acumulado_escalon_x -= dx
        dy = int(self.acumulado_escalon_y)
        self.acumulado_escalon_y -= dy
        if dx or dy:
            self._mover_pixeles(dx, dy, self.escalon_montado, self.escalon_montado)

    def _colision(self, x: int, y: int, ignorar_escalon: Escalon | None = None) -> bool:
        if x < 0 and not self._puede_salir("izquierda"):
            return True
        if x + self.ancho_jugador > ANCHO and not self._puede_salir("derecha"):
            return True
        if y < 0 and not self._puede_salir("arriba"):
            return True
        if y + self.alto_jugador > ALTO and not self._puede_salir("abajo"):
            return True
        offset_x, offset_y = self.offset_colision_jugador
        origen_x = x + offset_x
        origen_y = y + offset_y
        if self.mascara_colision.overlap(self.mascara_jugador, (origen_x, origen_y)) is not None:
            return True
        return (
            self._escalon_colisionando(
                self.mascara_jugador,
                self.offset_colision_jugador,
                x,
                y,
                ignorar_escalon,
            )
            is not None
        )

    def _colision_pelota(self, x: int, y: int) -> bool:
        offset_x, offset_y = self.offset_colision_pelota
        pelota_x = x + offset_x
        pelota_y = y + offset_y
        if self.mascara_colision.overlap(self.mascara_pelota, (pelota_x, pelota_y)) is not None:
            return True
        if (
            self._escalon_colisionando(
                self.mascara_pelota,
                self.offset_colision_pelota,
                x,
                y,
            )
            is not None
        ):
            return True
        for _movil, mascara, movil_x, movil_y in self.mascaras_moviles:
            if mascara.overlap(self.mascara_pelota, (pelota_x - movil_x, pelota_y - movil_y)):
                return True
        return False

    def _mover_pixeles(
        self,
        dx: int,
        dy: int,
        ignorar_escalon_x: Escalon | None = None,
        ignorar_escalon_y: Escalon | None = None,
    ) -> tuple[int, int]:
        hechos_x = 0
        if dx:
            paso = 1 if dx > 0 else -1
            for _ in range(abs(dx)):
                if self._colision(self.x + paso, self.y, ignorar_escalon_x):
                    break
                self.x += paso
                hechos_x += paso
        hechos_y = 0
        if dy:
            paso = 1 if dy > 0 else -1
            for _ in range(abs(dy)):
                if self._colision(self.x, self.y + paso, ignorar_escalon_y):
                    break
                self.y += paso
                hechos_y += paso
        return hechos_x, hechos_y

    @staticmethod
    def _avanzar_frames(
        frames: list[pygame.Surface],
        duraciones: list[float],
        indice: int,
        tiempo: float,
        dt: float,
    ) -> tuple[int, float]:
        if not frames:
            return 0, 0.0
        tiempo += dt
        while True:
            duracion = duraciones[indice]
            if tiempo < duracion:
                break
            tiempo -= duracion
            indice = (indice + 1) % len(frames)
        return indice, tiempo

    def _actualizar_animaciones(self, dt: float) -> None:
        for clave, (frames, duraciones, _offset) in self.animaciones_bloques.items():
            self.indices_animacion[clave], self.tiempos_animacion[clave] = self._avanzar_frames(
                frames,
                duraciones,
                self.indices_animacion[clave],
                self.tiempos_animacion[clave],
                dt,
            )
        if self.frames_vida:
            self.indice_frame_vida, self.tiempo_frame_vida = self._avanzar_frames(
                self.frames_vida,
                self.duraciones_vida,
                self.indice_frame_vida,
                self.tiempo_frame_vida,
                dt,
            )

    def _reproducir_sonido(self, nombre: str) -> None:
        sonido = self.sonidos.get(nombre)
        if sonido is not None:
            sonido.play()

    def _iniciar_sonido_crono(self) -> None:
        self._detener_sonido_crono()
        sonido = self.sonidos.get("crono")
        if sonido is not None:
            self.canal_crono = sonido.play()

    def _detener_sonido_crono(self) -> None:
        if self.canal_crono is not None:
            self.canal_crono.stop()
            self.canal_crono = None

    def _agacharse(self) -> None:
        if self.agachado or self.mascara_agachado is None:
            return
        self.y += self.alto_erguido - self.alto_agachado
        self.mascara_jugador = self.mascara_agachado
        self.offset_colision_jugador = self.offset_colision_agachado
        self.ancho_jugador = self.ancho_agachado
        self.alto_jugador = self.alto_agachado
        self.agachado = True

    def _levantarse(self) -> bool:
        if not self.agachado:
            return False
        nuevo_y = self.y - (self.alto_erguido - self.alto_agachado)
        mascara_agachado = self.mascara_jugador
        offset_agachado = self.offset_colision_jugador
        ancho_agachado = self.ancho_jugador
        alto_agachado = self.alto_jugador
        self.mascara_jugador = self.mascara_erguido
        self.offset_colision_jugador = self.offset_colision_erguido
        self.ancho_jugador = self.ancho_erguido
        self.alto_jugador = self.alto_erguido
        if self._colision(self.x, nuevo_y):
            self.mascara_jugador = mascara_agachado
            self.offset_colision_jugador = offset_agachado
            self.ancho_jugador = ancho_agachado
            self.alto_jugador = alto_agachado
            return False
        self.y = nuevo_y
        self.agachado = False
        return True

    def _iniciar_salto(self) -> None:
        if self.ascensor_pasajero is not None or self.tiempo_detenido > 0 or self.agachado:
            return
        en_suelo = self.escalon_montado is not None or self._colision(self.x, self.y + 1)
        if self.velocidad_y < 0 or not en_suelo:
            return
        self.velocidad_y = -VELOCIDAD_SALTO
        self.acumulado_y = 0.0
        self.escalon_salto = self.escalon_montado
        self.escalon_montado = None
        self.acumulado_escalon_x = 0.0
        self.acumulado_escalon_y = 0.0
        self._reproducir_sonido("jump")

    def _actualizar_pelotas(self, dt: float) -> None:
        for pelota in self.pelotas:
            pelota.x += pelota.vx * dt
            if pelota.x > ANCHO:
                pelota.x = -TAM_BLOQUE
            elif pelota.x + TAM_BLOQUE < 0:
                pelota.x = ANCHO
                pelota.y = pelota.y_inicial

            pelota.vy += GRAVEDAD_PELOTA * dt
            dy = pelota.vy * dt
            pasos = max(1, int(math.ceil(abs(dy))))
            paso = dy / pasos
            for _ in range(pasos):
                nuevo_y = pelota.y + paso
                if self._colision_pelota(int(round(pelota.x)), int(round(nuevo_y))):
                    if pelota.vy > 0:
                        pelota.vy = -VELOCIDAD_REBOTE_PELOTA
                    else:
                        pelota.vy = 0.0
                    break
                pelota.y = nuevo_y

    def _actualizar_penalizacion(self, dt: float) -> None:
        if self.penalizacion_restante <= 0.0:
            return
        descuento = min(self.penalizacion_restante, VELOCIDAD_PENALIZACION * dt)
        self.tiempo_restante = max(0.0, self.tiempo_restante - descuento)
        self.penalizacion_restante -= descuento

    def _actualizar(self, dt: float) -> None:
        if self.confirmando_salida or self.menu_visible:
            return
        if self.bonus_hh_restante > 0:
            self._actualizar_bonus_hh(dt)
            return
        if self.juego_terminado:
            if self.nivel_completado:
                self.tiempo_reinicio -= dt
                if self.tiempo_reinicio <= 0.0:
                    self._reiniciar_nivel_automatico()
            return
        self.tiempo_restante = max(0.0, self.tiempo_restante - dt)
        self._actualizar_penalizacion(dt)
        if self.tiempo_restante <= 0.0:
            self._agotar_tiempo()
            return

        self._actualizar_animaciones(dt)
        self._actualizar_ascensores()
        self._arrastrar_escalon(dt)
        self._actualizar_hh(dt)
        if self.juego_terminado:
            return
        self._actualizar_bloques_moviles(dt)
        self._actualizar_recogibles(dt)
        self._actualizar_pelotas(dt)

        if self.ascensor_pasajero is not None:
            self._actualizar_jugador_en_ascensor(dt)
            if self.tiempo_detenido > 0:
                self.tiempo_detenido = max(0.0, self.tiempo_detenido - dt)
            return

        if self.tiempo_detenido > 0:
            self.velocidad_y += GRAVEDAD * dt
            self.acumulado_y += self.velocidad_y * dt
            pasos_y = int(self.acumulado_y)
            self.acumulado_y -= pasos_y
            if pasos_y:
                _, hechos_y = self._mover_pixeles(0, pasos_y)
                if hechos_y != pasos_y:
                    self.acumulado_y = 0.0
                    self.velocidad_y = 0.0
            if self._intentar_cambio_pantalla():
                return
            if self._recoger():
                return
            en_suelo = self.velocidad_y >= 0 and self._colision(self.x, self.y + 1)
            self._actualizar_escalon_montado(en_suelo)
            self.en_aire = not en_suelo
            self.caminando = False
            self.tiempo_detenido = max(0.0, self.tiempo_detenido - dt)
            return

        vx = 0.0
        if not self.agachado:
            if pygame.K_LEFT in self.teclas:
                vx -= 1.0
            if pygame.K_RIGHT in self.teclas:
                vx += 1.0
        if vx < 0:
            self.invertido_horizontal = True
        elif vx > 0:
            self.invertido_horizontal = False
        if vx:
            self.acumulado_x += vx * VELOCIDAD * dt
        else:
            self.acumulado_x = 0.0

        self.velocidad_y += GRAVEDAD * dt
        if pygame.K_DOWN in self.teclas and self.velocidad_y > 0:
            self.velocidad_y += GRAVEDAD * dt
        self.acumulado_y += self.velocidad_y * dt

        pasos_x = int(self.acumulado_x)
        self.acumulado_x -= pasos_x
        pasos_y = int(self.acumulado_y)
        self.acumulado_y -= pasos_y

        ignorar_x = None
        ignorar_y = None
        if self.escalon_salto is not None:
            if self.velocidad_y < 0 or self._escalon_toca(self.escalon_salto, self.x, self.y):
                ignorar_x = self.escalon_salto
                ignorar_y = self.escalon_salto
            else:
                self.escalon_salto = None
        elif self.escalon_montado is not None:
            ignorar_x = self.escalon_montado

        hechos_x = 0
        if pasos_x or pasos_y:
            hechos_x, hechos_y = self._mover_pixeles(pasos_x, pasos_y, ignorar_x, ignorar_y)
            if hechos_x != pasos_x:
                self.acumulado_x = 0.0
            if hechos_y != pasos_y:
                self.acumulado_y = 0.0
                self.velocidad_y = 0.0

        if self._intentar_cambio_pantalla():
            return

        if self._recoger():
            return

        en_suelo_actual = self.velocidad_y >= 0 and self._colision(self.x, self.y + 1)
        quiere_agacharse = pygame.K_DOWN in self.teclas and en_suelo_actual
        if quiere_agacharse:
            self._agacharse()
        elif self.agachado:
            self._levantarse()

        en_suelo = self.velocidad_y >= 0 and self._colision(self.x, self.y + 1)
        self._actualizar_escalon_montado(en_suelo)
        self.en_aire = not en_suelo
        self.caminando = bool(vx) and en_suelo and not self.agachado
        if self.en_aire:
            self.indice_frame_salto, self.tiempo_frame_salto = self._avanzar_frames(
                self.frames_salto,
                self.duraciones_salto,
                self.indice_frame_salto,
                self.tiempo_frame_salto,
                dt,
            )
            self.indice_frame_carrera = 0
            self.tiempo_frame_carrera = 0.0
            self.indice_frame_reposo = 0
            self.tiempo_frame_reposo = 0.0
        elif self.caminando:
            self.indice_frame_carrera, self.tiempo_frame_carrera = self._avanzar_frames(
                self.frames_carrera,
                self.duraciones_carrera,
                self.indice_frame_carrera,
                self.tiempo_frame_carrera,
                dt,
            )
            self.indice_frame_reposo = 0
            self.tiempo_frame_reposo = 0.0
            self.indice_frame_salto = 0
            self.tiempo_frame_salto = 0.0
        else:
            self.indice_frame_carrera = 0
            self.tiempo_frame_carrera = 0.0
            self.indice_frame_reposo, self.tiempo_frame_reposo = self._avanzar_frames(
                self.frames_reposo,
                self.duraciones_reposo,
                self.indice_frame_reposo,
                self.tiempo_frame_reposo,
                dt,
            )
            self.indice_frame_salto = 0
            self.tiempo_frame_salto = 0.0
        if bool(hechos_x) and en_suelo:
            self.tiempo_paso += dt
            if self.tiempo_paso >= self.intervalo_paso:
                self.tiempo_paso -= self.intervalo_paso
                self._reproducir_sonido("step")
        else:
            self.tiempo_paso = self.intervalo_paso

    def _alternar_scanlines(self) -> None:
        self.scanlines_activas = not self.scanlines_activas

    def _alternar_crt(self) -> None:
        self.crt_activo = not self.crt_activo

    def _alternar_opcion_menu(self) -> None:
        if self.menu_opcion == MENU_SCANLINES:
            self._alternar_scanlines()
        elif self.menu_opcion == MENU_CRT:
            self._alternar_crt()

    def _activar_opcion_menu(self) -> None:
        if self.menu_opcion == MENU_RESUME:
            self.menu_visible = False
            self.teclas.clear()
        else:
            self._alternar_opcion_menu()

    def _manejar_eventos(self) -> None:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self.corriendo = False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_F11:
                    self._alternar_pantalla_completa()
                    continue
                if evento.key == pygame.K_F3:
                    self._alternar_scanlines()
                    continue
                if evento.key == pygame.K_F4:
                    self._alternar_crt()
                    continue
                if self.ayuda_visible:
                    if evento.key in (pygame.K_F1, pygame.K_h, pygame.K_ESCAPE):
                        self.ayuda_visible = False
                        self.teclas.clear()
                    continue
                if self.confirmando_salida:
                    if evento.key == pygame.K_y:
                        self.corriendo = False
                    elif evento.key in (pygame.K_n, pygame.K_ESCAPE):
                        self.confirmando_salida = False
                        self.teclas.clear()
                    continue
                if self.menu_visible:
                    if evento.key in (pygame.K_m, pygame.K_ESCAPE):
                        self.menu_visible = False
                        self.teclas.clear()
                    elif evento.key in (pygame.K_UP, pygame.K_DOWN):
                        direccion = 1 if evento.key == pygame.K_DOWN else -1
                        self.menu_opcion = (self.menu_opcion + direccion) % MENU_OPCIONES
                    elif evento.key in (pygame.K_LEFT, pygame.K_RIGHT):
                        self._alternar_opcion_menu()
                    elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                        self._activar_opcion_menu()
                    continue
                if evento.key == pygame.K_ESCAPE:
                    self.confirmando_salida = True
                    self.teclas.clear()
                elif evento.key in (pygame.K_F1, pygame.K_h):
                    self.ayuda_visible = True
                    self.teclas.clear()
                elif evento.key == pygame.K_m:
                    self.menu_visible = True
                    self.menu_opcion = 0
                    self.teclas.clear()
                elif evento.key == pygame.K_LEFT:
                    self.teclas.add(pygame.K_LEFT)
                    self.invertido_horizontal = True
                elif evento.key == pygame.K_RIGHT:
                    self.teclas.add(pygame.K_RIGHT)
                    self.invertido_horizontal = False
                elif evento.key == pygame.K_UP:
                    self._tomar_ascensor()
                elif evento.key == pygame.K_DOWN:
                    if self.ascensor_pasajero is not None:
                        self._bajar_ascensor()
                        continue
                    self.teclas.add(pygame.K_DOWN)
                elif evento.key == pygame.K_SPACE:
                    self._iniciar_salto()
                elif evento.key == pygame.K_F2:
                    self.reiniciar = True
            elif evento.type == pygame.KEYUP:
                self.teclas.discard(evento.key)
            elif evento.type == pygame.WINDOWFOCUSLOST:
                self.teclas.clear()

    def _alternar_pantalla_completa(self) -> None:
        if self.pantalla_completa:
            pygame.display.set_mode(self.tamano_ventana, pygame.RESIZABLE)
            self.pantalla_completa = False
        else:
            self.tamano_ventana = pygame.display.get_surface().get_size()
            pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
            self.pantalla_completa = True

    def _reiniciar_juego(self) -> None:
        pantalla_completa = self.pantalla_completa
        tamano_ventana = self.tamano_ventana
        scanlines_activas = self.scanlines_activas
        crt_activo = self.crt_activo
        self._detener_sonido_crono()
        if pygame.mixer.get_init():
            pygame.mixer.stop()
        self.__init__(self.nombre_inicial)
        self.pantalla_completa = pantalla_completa
        self.tamano_ventana = tamano_ventana
        self.scanlines_activas = scanlines_activas
        self.crt_activo = crt_activo

    def _reiniciar_nivel_automatico(self, aumentar_velocidad: bool = True) -> None:
        puntuacion = self.puntuacion
        vidas = self.vidas
        vida_extra = self.vida_extra
        nivel = self.nivel
        nivel_pendiente = self.nivel_pendiente
        multiplicador = self.multiplicador_velocidad_moviles
        if aumentar_velocidad:
            multiplicador *= FACTOR_VELOCIDAD_MOVILES
        pantalla_completa = self.pantalla_completa
        tamano_ventana = self.tamano_ventana
        scanlines_activas = self.scanlines_activas
        crt_activo = self.crt_activo
        self._detener_sonido_crono()
        if pygame.mixer.get_init():
            pygame.mixer.stop()
        self.__init__(self.nombre_inicial)
        self.puntuacion = puntuacion
        self.vidas = vidas
        self.vida_extra = vida_extra
        self.nivel = nivel_pendiente or nivel
        self.nivel_pendiente = 0
        self.multiplicador_velocidad_moviles = multiplicador
        self.pantalla_completa = pantalla_completa
        self.tamano_ventana = tamano_ventana
        self.scanlines_activas = scanlines_activas
        self.crt_activo = crt_activo
        self._reiniciar_dinamicos()

    def _dibujar_pelotas(self, superficie: pygame.Surface) -> None:
        for pelota in self.pelotas:
            x = int(round(pelota.x))
            y = int(round(pelota.y))
            if self.superficie_pelota is not None:
                offset_x, offset_y = self.offset_pelota
                superficie.blit(self.superficie_pelota, (x + offset_x, y + offset_y))
                continue
            bloque = self.bloques.get(CLAVE_PELOTA)
            if bloque is None:
                continue
            rect = pygame.Rect(x, y, TAM_BLOQUE, TAM_BLOQUE)
            pygame.draw.rect(superficie, bloque["color"], rect)

    def _dibujar_jugador(self, superficie: pygame.Surface) -> None:
        ajuste_y = AJUSTE_Y_ASCENSOR if self.ascensor_pasajero is not None else 0
        if self.agachado and self.frames_agachado:
            frames = (
                self.frames_agachado_espejo if self.invertido_horizontal else self.frames_agachado
            )
            offset_x, offset_y = self.offset_agachado
            superficie.blit(frames[0], (self.x + offset_x, self.y + offset_y + ajuste_y))
            return
        if self.en_aire and self.frames_salto:
            frames = self.frames_salto_espejo if self.invertido_horizontal else self.frames_salto
            superficie.blit(frames[self.indice_frame_salto], (self.x, self.y + ajuste_y))
            return
        if self.caminando and self.frames_carrera:
            frames = (
                self.frames_carrera_espejo if self.invertido_horizontal else self.frames_carrera
            )
            superficie.blit(frames[self.indice_frame_carrera], (self.x, self.y + ajuste_y))
            return
        if self.frames_reposo:
            frames = self.frames_reposo_espejo if self.invertido_horizontal else self.frames_reposo
            superficie.blit(frames[self.indice_frame_reposo], (self.x, self.y + ajuste_y))
            return
        if self.superficie_jugador is not None:
            imagen = (
                self.superficie_jugador_espejo
                if self.invertido_horizontal
                else self.superficie_jugador
            )
            offset_x, offset_y = self.offset_jugador
            superficie.blit(imagen, (self.x + offset_x, self.y + offset_y + ajuste_y))
            return
        bloque = self.bloques[self.clave_jugador]
        pygame.draw.rect(
            superficie,
            bloque["color"],
            pygame.Rect(self.x, self.y + ajuste_y, TAM_BLOQUE, TAM_BLOQUE),
        )

    def _dibujar_hh(self, superficie: pygame.Surface) -> None:
        if not CLAVE_HH or self.hh is None or self.hh.pantalla != self.nombre_nivel:
            return
        preparada = self._superficie_bloque(CLAVE_HH)
        if preparada is not None:
            imagen, offset = preparada
            if self.hh.direccion < 0:
                imagen = pygame.transform.flip(imagen, True, False)
            superficie.blit(
                imagen,
                (int(round(self.hh.x)) + offset[0], int(round(self.hh.y)) + offset[1]),
            )
            return
        bloque = self.bloques.get(CLAVE_HH)
        if bloque is not None:
            pygame.draw.rect(
                superficie,
                bloque["color"],
                pygame.Rect(
                    int(round(self.hh.x)), int(round(self.hh.y)), TAM_BLOQUE, TAM_BLOQUE * 2
                ),
            )

    def _dibujar_ayuda(self, pantalla: pygame.Surface) -> None:
        ancho, alto = pantalla.get_size()
        velo = pygame.Surface((ancho, alto), pygame.SRCALPHA)
        velo.fill((0, 0, 0, 185))
        pantalla.blit(velo, (0, 0))

        ancho_panel = min(ancho - 40, max(460, int(ancho * 0.62)))
        alto_panel = min(alto - 40, max(340, int(alto * 0.70)))
        panel = pygame.Rect(
            (ancho - ancho_panel) // 2,
            (alto - alto_panel) // 2,
            ancho_panel,
            alto_panel,
        )
        pygame.draw.rect(pantalla, (28, 28, 36), panel)
        pygame.draw.rect(pantalla, (255, 152, 0), panel, 4)

        self._dibujar_texto_alfabeto(
            pantalla,
            "CONTROLS",
            (255, 184, 77),
            y=panel.y + int(alto_panel * 0.11),
            centro_x=panel.centerx,
            escala=1.0,
        )

        tamano_linea = max(16, int(alto * 0.025))
        filas = [
            ("LEFT RIGHT", "MOVE K"),
            ("SPACE", "JUMP"),
            ("DOWN", "CROUCH OR FALL"),
            ("F1 OR H", "TOGGLE HELP"),
            ("F3", "SCANLINES"),
            ("F4", "CRT TV"),
            ("M", "OPTIONS MENU"),
            ("F11", "FULLSCREEN"),
            ("F2", "RESTART GAME"),
            ("ESC", "CLOSE OR EXIT"),
        ]
        x_etiqueta = panel.x + int(ancho_panel * 0.08)
        x_accion = panel.x + int(ancho_panel * 0.44)
        y = panel.y + int(alto_panel * 0.22)
        y_pie = panel.bottom - int(alto_panel * 0.07)
        paso = min(
            int(tamano_linea * 1.65),
            max(8, (y_pie - 12 - y) // max(1, len(filas) - 1)),
        )
        for etiqueta, accion in filas:
            self._dibujar_texto_alfabeto(
                pantalla,
                etiqueta,
                (235, 235, 245),
                y=y,
                x=x_etiqueta,
                escala=0.5,
            )
            self._dibujar_texto_alfabeto(
                pantalla,
                accion,
                (235, 235, 245),
                y=y,
                x=x_accion,
                escala=0.5,
            )
            y += paso

        self._dibujar_texto_alfabeto(
            pantalla,
            "ESC TO CLOSE",
            (180, 180, 190),
            y=y_pie,
            centro_x=panel.centerx,
            escala=1.0,
        )

    def _dibujar_menu(self, pantalla: pygame.Surface) -> None:
        ancho, alto = pantalla.get_size()
        velo = pygame.Surface((ancho, alto), pygame.SRCALPHA)
        velo.fill((0, 0, 0, 185))
        pantalla.blit(velo, (0, 0))

        ancho_panel = min(ancho - 40, max(420, int(ancho * 0.52)))
        alto_panel = min(alto - 40, max(280, int(alto * 0.55)))
        panel = pygame.Rect(
            (ancho - ancho_panel) // 2,
            (alto - alto_panel) // 2,
            ancho_panel,
            alto_panel,
        )
        pygame.draw.rect(pantalla, (28, 28, 36), panel)
        pygame.draw.rect(pantalla, (255, 152, 0), panel, 4)

        self._dibujar_texto_alfabeto(
            pantalla,
            "OPTIONS",
            (255, 184, 77),
            y=panel.y + int(alto_panel * 0.11),
            centro_x=panel.centerx,
            escala=1.0,
        )

        opciones = [
            "SCANLINES ON" if self.scanlines_activas else "SCANLINES OFF",
            "CRT TV ON" if self.crt_activo else "CRT TV OFF",
            "RESUME",
        ]
        alto_fila = max(24, min(40, int(alto_panel * 0.08)))
        separacion = max(36, int(alto_panel * 0.14))
        y_fila = panel.y + int(alto_panel * 0.30)
        ancho_barra = min(ancho_panel - 60, 300)
        for indice, texto in enumerate(opciones):
            seleccionada = indice == self.menu_opcion
            fila = pygame.Rect(0, 0, ancho_barra, alto_fila)
            fila.center = (panel.centerx, y_fila + alto_fila // 2)
            if seleccionada:
                pygame.draw.rect(pantalla, (46, 46, 62), fila)
                pygame.draw.rect(pantalla, (255, 152, 0), fila, 2)
            self._dibujar_texto_alfabeto(
                pantalla,
                texto,
                (255, 184, 77) if seleccionada else (235, 235, 245),
                y=y_fila + (alto_fila - 8) // 2,
                centro_x=panel.centerx,
                escala=0.5,
            )
            y_fila += separacion

        self._dibujar_texto_alfabeto(
            pantalla,
            "UP DOWN SELECT",
            (180, 180, 190),
            y=panel.y + int(alto_panel * 0.70),
            centro_x=panel.centerx,
            escala=0.5,
        )
        self._dibujar_texto_alfabeto(
            pantalla,
            "ENTER ACTIVATE",
            (180, 180, 190),
            y=panel.y + int(alto_panel * 0.79),
            centro_x=panel.centerx,
            escala=0.5,
        )
        self._dibujar_texto_alfabeto(
            pantalla,
            "ESC TO CLOSE",
            (180, 180, 190),
            y=panel.bottom - int(alto_panel * 0.07),
            centro_x=panel.centerx,
            escala=1.0,
        )

    def _frame_digito_hud(
        self,
        digito: int,
        color: tuple[int, int, int],
        escala: float = 1.0,
    ) -> pygame.Surface | None:
        frames = self.frames_numeros_media if escala == 0.5 else self.frames_numeros
        if digito < 0 or digito >= len(frames):
            return None
        clave = (digito, color, escala)
        frame = self.cache_digitos.get(clave)
        if frame is None:
            mascara = pygame.mask.from_surface(frames[digito])
            frame = mascara.to_surface(setcolor=(*color, 255), unsetcolor=(0, 0, 0, 0))
            self.cache_digitos[clave] = frame
        return frame

    def _frame_letra_hud(
        self,
        letra: str,
        color: tuple[int, int, int],
        escala: float = 1.0,
    ) -> pygame.Surface | None:
        frames = self.frames_alfabeto_media if escala == 0.5 else self.frames_alfabeto
        if len(letra) != 1:
            return None
        indice = ord(letra.upper()) - ord("A")
        if indice < 0 or indice >= len(frames):
            return None
        clave = (indice, color, escala)
        frame = self.cache_letras.get(clave)
        if frame is None:
            mascara = pygame.mask.from_surface(frames[indice])
            frame = mascara.to_surface(setcolor=(*color, 255), unsetcolor=(0, 0, 0, 0))
            self.cache_letras[clave] = frame
        return frame

    def _frame_simbolo_hud(
        self,
        caracter: str,
        color: tuple[int, int, int],
        escala: float = 1.0,
    ) -> pygame.Surface | None:
        indice = SIMBOLOS.find(caracter)
        if indice < 0:
            return None
        frames = self.frames_simbolos_media if escala == 0.5 else self.frames_simbolos
        if indice >= len(frames):
            return self._simbolo_procedural(caracter, color, escala)
        clave = (indice, color, escala)
        frame = self.cache_simbolos.get(clave)
        if frame is None:
            mascara = pygame.mask.from_surface(frames[indice])
            frame = mascara.to_surface(setcolor=(*color, 255), unsetcolor=(0, 0, 0, 0))
            self.cache_simbolos[clave] = frame
        return frame

    def _simbolo_procedural(
        self,
        caracter: str,
        color: tuple[int, int, int],
        escala: float,
    ) -> pygame.Surface:
        ancho = max(1, int(8 * escala))
        alto = max(1, int(16 * escala))
        grosor = max(1, int(2 * escala))
        superficie = pygame.Surface((ancho, alto), pygame.SRCALPHA)
        if caracter == "!":
            x = (ancho - grosor) // 2
            alto_barra = max(1, int(10 * escala))
            alto_punto = max(1, int(3 * escala))
            pygame.draw.rect(superficie, color, (x, 0, grosor, alto_barra))
            pygame.draw.rect(
                superficie,
                color,
                (x, alto - alto_punto, grosor, alto_punto),
            )
        elif caracter == "(":
            pygame.draw.lines(
                superficie,
                color,
                False,
                [(ancho - 1, 1), (max(0, ancho // 3), alto // 2), (ancho - 1, alto - 2)],
                grosor,
            )
        elif caracter == ")":
            pygame.draw.lines(
                superficie,
                color,
                False,
                [(0, 1), (max(0, ancho - 1 - ancho // 3), alto // 2), (0, alto - 2)],
                grosor,
            )
        elif caracter == "/":
            pygame.draw.line(
                superficie,
                color,
                (max(0, ancho - 1), max(0, alto - 1)),
                (0, 0),
                grosor,
            )
        elif caracter == "?":
            pygame.draw.rect(superficie, color, (1, 0, max(1, ancho - 2), grosor))
            pygame.draw.rect(
                superficie,
                color,
                (max(0, ancho - 1 - grosor), 0, grosor, alto // 2),
            )
            pygame.draw.rect(
                superficie,
                color,
                (1, alto // 2 - grosor, max(1, ancho - 1 - grosor), grosor),
            )
            x = (ancho - grosor) // 2
            pygame.draw.rect(superficie, color, (x, alto // 2, grosor, alto // 4))
            pygame.draw.rect(
                superficie,
                color,
                (x, alto - grosor, grosor, grosor),
            )
        return superficie

    def _dibujar_hud_valor(
        self,
        superficie: pygame.Surface,
        texto: str,
        color: tuple[int, int, int],
        derecha: bool,
        x_izquierda: int = 4,
        y: int | None = None,
    ) -> None:
        frames = [self._frame_digito_hud(int(digito), color) for digito in texto]
        if not all(frames):
            return
        ancho = sum(frame.get_width() for frame in frames)
        alto = max(frame.get_height() for frame in frames)
        x = ANCHO - ancho - 4 if derecha else x_izquierda
        if y is None:
            y = (ALTO_FRANJA_HUD - alto) // 2
        for frame in frames:
            superficie.blit(frame, (x, y))
            x += frame.get_width()

    def _dibujar_puntuacion(self, superficie: pygame.Surface) -> None:
        texto = str(self.puntuacion)
        frames = [self._frame_digito_hud(int(d), (255, 255, 255)) for d in texto]
        if all(frames):
            total_width = sum(f.get_width() for f in frames)
            # dígito menos significativo en fila 0, columna 7 (x = 7 × TAM_BLOQUE)
            x = 7 * TAM_BLOQUE - total_width
        else:
            x = 7 * TAM_BLOQUE
        self._dibujar_hud_valor(superficie, texto, (255, 255, 255), False, x, y=4)

    def _dibujar_nivel(self, superficie: pygame.Surface) -> None:
        texto = f"{self.nivel:02d}"
        frames = [self._frame_digito_hud(int(digito), (255, 255, 255)) for digito in texto]
        if all(frames):
            ancho = sum(frame.get_width() for frame in frames)
            x = (ANCHO - ancho) // 2
        else:
            x = ANCHO // 2
        self._dibujar_hud_valor(superficie, texto, (255, 255, 255), False, x, y=4)

    def _dibujar_texto_alfabeto(
        self,
        superficie: pygame.Surface,
        texto: str,
        color: tuple[int, int, int],
        y: int,
        x: int | None = None,
        centro_x: int | None = None,
        escala: float = 1.0,
        sombra: bool = False,
    ) -> None:
        piezas = self._piezas_texto_alfabeto(texto, color, escala)
        ancho = sum(ancho for _, ancho in piezas)
        if centro_x is not None:
            x = centro_x - ancho // 2
        elif x is None:
            x = (ANCHO - ancho) // 2
        if sombra:
            sombra_piezas = self._piezas_texto_alfabeto(texto, (0, 0, 0), escala)
            sombra_x = x + 2
            for pieza, ancho_pieza in sombra_piezas:
                if pieza is not None:
                    superficie.blit(pieza, (sombra_x, y + 2))
                sombra_x += ancho_pieza
        for pieza, ancho_pieza in piezas:
            if pieza is not None:
                superficie.blit(pieza, (x, y))
            x += ancho_pieza

    def _piezas_texto_alfabeto(
        self,
        texto: str,
        color: tuple[int, int, int],
        escala: float = 1.0,
    ) -> list[tuple[pygame.Surface | None, int]]:
        piezas = []
        ancho_espacio = max(1, int((TAM_BLOQUE // 2) * escala))
        for caracter in texto:
            frame = self._frame_letra_hud(caracter, color, escala)
            if frame is None and caracter.isdigit():
                frame = self._frame_digito_hud(int(caracter), color, escala)
            if frame is None:
                frame = self._frame_simbolo_hud(caracter, color, escala)
            if frame is not None:
                piezas.append((frame, frame.get_width()))
            else:
                piezas.append((None, ancho_espacio))
        return piezas

    def _dibujar_record(self, superficie: pygame.Surface) -> None:
        color = (255, 255, 255)
        letras = [self._frame_letra_hud(letra, color) for letra in "HI"]
        frames = [self._frame_digito_hud(int(digito), color) for digito in str(self.record)]
        if not (all(letras) and frames and all(frames)):
            return
        ancho = sum(frame.get_width() for frame in letras) + 4
        ancho += sum(frame.get_width() for frame in frames)
        x = ANCHO - ancho - 4
        y = 4
        for frame in letras:
            superficie.blit(frame, (x, y))
            x += frame.get_width()
        x += 4
        for frame in frames:
            superficie.blit(frame, (x, y))
            x += frame.get_width()

    def _dibujar_vidas(self, superficie: pygame.Surface) -> None:
        if not self.frames_vida:
            return
        icono = self.frames_vida[self.indice_frame_vida]
        for i in range(min(self.vidas, 3)):
            x = i * TAM_BLOQUE
            y = ALTO_FRANJA_HUD
            superficie.blit(icono, (x, y))

    def _x_cronometro(self) -> int:
        ancho_icono = self.frames_vida[0].get_width() if self.frames_vida else TAM_BLOQUE
        return 4 + VIDAS_MAXIMAS * (ancho_icono + 2) + 4

    def _dibujar_cronometro(self, superficie: pygame.Surface) -> None:
        segundos = max(0, int(math.ceil(self.tiempo_restante)))
        texto = str(segundos)
        frames = [self._frame_digito_hud(int(d), (0, 0, 0)) for d in texto]
        if all(frames):
            total_width = sum(f.get_width() for f in frames)
            last_width = frames[-1].get_width()
            # dígito menos significativo en fila 1, columna 6 (x = 6 × TAM_BLOQUE)
            x = 6 * TAM_BLOQUE - total_width + last_width
        else:
            x = self._x_cronometro()
        self._dibujar_hud_valor(
            superficie,
            texto,
            (0, 0, 0),
            False,
            x,
            y=ALTO_FRANJA_HUD + 4,
        )

    def _dibujar_game_over(self, superficie: pygame.Surface) -> None:
        if not (self.juego_terminado and self.vidas <= 0):
            return
        alto = self.frames_alfabeto[0].get_height() if self.frames_alfabeto else 16
        self._dibujar_texto_alfabeto(
            superficie,
            "GAME OVER",
            (255, 80, 80),
            y=(ALTO - alto) // 2,
            sombra=True,
        )

    def _dibujar_confirmacion_salida(self, superficie: pygame.Surface) -> None:
        if not self.confirmando_salida:
            return
        velo = pygame.Surface((ANCHO, ALTO), pygame.SRCALPHA)
        velo.fill((0, 0, 0, 170))
        superficie.blit(velo, (0, 0))
        alto = self.frames_alfabeto[0].get_height() if self.frames_alfabeto else 16
        self._dibujar_texto_alfabeto(
            superficie,
            "ARE YOU SURE? (Y/N)",
            (255, 255, 255),
            y=(ALTO - alto) // 2,
        )

    def _dibujar_nivel_completado(self, superficie: pygame.Surface) -> None:
        if not self.nivel_completado or self.nivel_completado_numero <= 0:
            return
        texto = f"LEVEL {self.nivel_completado_numero:02d} COMPLETE!"
        alto = self.frames_alfabeto[0].get_height() if self.frames_alfabeto else 16
        self._dibujar_texto_alfabeto(
            superficie,
            texto,
            (255, 255, 255),
            y=(ALTO - alto) // 2,
            sombra=True,
        )

    def _crear_superficie_scanlines(self, ancho: int, alto: int) -> pygame.Surface:
        superficie = pygame.Surface((ancho, alto), pygame.SRCALPHA)
        for fila in range(0, alto, 2):
            superficie.fill((0, 0, 0, SCANLINE_ALFA), pygame.Rect(0, fila, ancho, 1))
        return superficie

    def _dibujar_scanlines(
        self, pantalla: pygame.Surface, x: int, y: int, ancho: int, alto: int
    ) -> None:
        if not self.scanlines_activas or ancho <= 0 or alto <= 0:
            return
        if self.superficie_scanlines is None or self.tamano_scanlines != (ancho, alto):
            self.superficie_scanlines = self._crear_superficie_scanlines(ancho, alto)
            self.tamano_scanlines = (ancho, alto)
        pantalla.blit(self.superficie_scanlines, (x, y))

    def _crear_superficie_crt(self, ancho: int, alto: int) -> pygame.Surface:
        superficie = pygame.Surface((ancho, alto), pygame.SRCALPHA)
        superficie.fill((0, 0, 0, 255))
        minimo = min(ancho, alto)
        margen = max(2, int(minimo * 0.006))
        radio = max(18, int(minimo * 0.055))
        interior = pygame.Rect(
            margen,
            margen,
            max(1, ancho - margen * 2),
            max(1, alto - margen * 2),
        )
        radio = min(radio, interior.width // 2, interior.height // 2)
        pygame.draw.rect(superficie, (0, 0, 0, 0), interior, border_radius=radio)
        for indice, alfa in enumerate((110, 75, 45, 20)):
            sombra = interior.inflate(-indice * 4, -indice * 4)
            if sombra.width <= 4 or sombra.height <= 4:
                break
            pygame.draw.rect(
                superficie,
                (0, 0, 0, alfa),
                sombra,
                width=2,
                border_radius=max(1, radio - indice * 2),
            )
        return superficie

    def _dibujar_crt(self, pantalla: pygame.Surface, x: int, y: int, ancho: int, alto: int) -> None:
        if not self.crt_activo or ancho <= 0 or alto <= 0:
            return
        if self.superficie_crt is None or self.tamano_crt != (ancho, alto):
            self.superficie_crt = self._crear_superficie_crt(ancho, alto)
            self.tamano_crt = (ancho, alto)
        pantalla.blit(self.superficie_crt, (x, y))

    def _dibujar(self) -> None:
        self.superficie_juego.blit(self.fondo, (0, 0))
        self._dibujar_tiles_animados(self.superficie_juego, "background")
        self._dibujar_dinamicos(self.superficie_juego, "background")
        self.superficie_juego.blit(self.capa_main, (0, 0))
        self._dibujar_tiles_animados(self.superficie_juego, "main")
        self._dibujar_dinamicos(self.superficie_juego, "main")
        self._dibujar_pelotas(self.superficie_juego)
        self._dibujar_jugador(self.superficie_juego)
        self._dibujar_ascensor_pasajero(self.superficie_juego)
        self._dibujar_hh(self.superficie_juego)
        self.superficie_juego.blit(self.frente, (0, 0))
        self._dibujar_tiles_animados(self.superficie_juego, "foreground")
        self._dibujar_dinamicos(self.superficie_juego, "foreground")
        self._dibujar_vidas(self.superficie_juego)
        self._dibujar_cronometro(self.superficie_juego)
        self._dibujar_puntuacion(self.superficie_juego)
        self._dibujar_nivel(self.superficie_juego)
        self._dibujar_record(self.superficie_juego)
        self._dibujar_game_over(self.superficie_juego)
        self._dibujar_nivel_completado(self.superficie_juego)
        self._dibujar_confirmacion_salida(self.superficie_juego)

        pantalla = pygame.display.get_surface()
        if pantalla is None:
            return
        ancho_ventana, alto_ventana = pantalla.get_size()
        x, y, ancho_destino, alto_destino = calcular_destino(ancho_ventana, alto_ventana)
        pantalla.fill(COLOR_BARRAS)
        if (ancho_destino, alto_destino) == (ANCHO, ALTO):
            imagen = self.superficie_juego
        else:
            if self.superficie_escalada is None or self.superficie_escalada.get_size() != (
                ancho_destino,
                alto_destino,
            ):
                self.superficie_escalada = pygame.Surface((ancho_destino, alto_destino)).convert()
            pygame.transform.scale(
                self.superficie_juego,
                (ancho_destino, alto_destino),
                self.superficie_escalada,
            )
            imagen = self.superficie_escalada
        pantalla.blit(imagen, (x, y))
        self._dibujar_scanlines(pantalla, x, y, ancho_destino, alto_destino)
        self._dibujar_crt(pantalla, x, y, ancho_destino, alto_destino)
        if self.ayuda_visible:
            self._dibujar_ayuda(pantalla)
        elif self.menu_visible:
            self._dibujar_menu(pantalla)
        pygame.display.flip()

    def ejecutar(self) -> None:
        while self.corriendo:
            dt = min(self.reloj.tick(FPS) / 1000.0, DT_MAXIMO)
            self._manejar_eventos()
            if self.reiniciar:
                self._reiniciar_juego()
                continue
            if not self.corriendo:
                break
            if not self.ayuda_visible and not self.confirmando_salida and not self.menu_visible:
                self._actualizar(dt)
            self._dibujar()


def main() -> int:
    pygame.mixer.pre_init(44100, -16, 2, 512)
    pygame.init()
    pygame.display.set_caption(TITULO_JUEGO)
    if LOGO_FILE.is_file():
        try:
            pygame.display.set_icon(pygame.image.load(str(LOGO_FILE)))
        except pygame.error:
            pass
    pygame.display.set_mode(TAMANO_INICIAL, pygame.RESIZABLE)
    nombre = sys.argv[1] if len(sys.argv) > 1 else cargar_primera_pantalla()
    try:
        Juego(nombre).ejecutar()
    finally:
        pygame.quit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
