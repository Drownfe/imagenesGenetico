# -*- coding: utf-8 -*-
"""
app.py
------
Controla el ciclo del algoritmo genético desde un servidor Flask
y expone endpoints para:
 - iniciar el algoritmo
 - detenerlo
 - consultar su estado
 - ver la mejor imagen encontrada
"""

# =========================
# 1) IMPORTACIONES
# =========================
import io                  # Para crear buffers en memoria
import threading           # Para ejecutar el GA en segundo plano (hilo separado)
from flask import Flask, render_template, request, jsonify, send_file
# Flask: framework web para crear el servidor
# render_template: carga archivos HTML
# request: recibe datos del navegador (JSON)
# jsonify: envía respuestas JSON al navegador
# send_file: envía archivos binarios (imágenes PNG)

import numpy as np
from PIL import Image       # Para manejar imágenes
import requests              # Para descargar la imagen objetivo desde una URL

from genetic import GeneticImageEvolver, GAConfig
# Importamos nuestra clase del algoritmo genético y la clase de configuración

# =========================
# 2) CONFIGURACIÓN BÁSICA DEL SERVIDOR
# =========================
app = Flask(__name__)  # Creamos la app Flask

# =========================
# 3) VARIABLES GLOBALES PARA CONTROLAR EL ESTADO
# =========================
state_lock = threading.Lock()   # Evita conflictos cuando varios hilos acceden al estado
evolver = None                  # Guardará el objeto del algoritmo genético en ejecución
runner_thread = None            # Guardará el hilo donde corre el GA
stop_flag = False                # Bandera para detener el algoritmo

last_best_png = b""              # Guardará los bytes PNG de la mejor imagen actual
last_status = {                  # Estado que el front leerá con /status
    "running": False,
    "generation": 0,
    "best_fitness": None,
    "message": "idle"
}

# =========================
# 4) FUNCIÓN AUXILIAR: DESCARGAR LA IMAGEN OBJETIVO
# =========================
def fetch_target_image(url: str, size: tuple[int,int]) -> np.ndarray:
    """
    Descarga la imagen de la URL dada, la redimensiona a 'size'
    y la devuelve como arreglo NumPy RGB uint8
    """
    r = requests.get(url, timeout=10)                      # Descarga la imagen
    r.raise_for_status()                                   # Lanza error si falla
    img = Image.open(io.BytesIO(r.content)).convert("RGB") # Abre imagen y convierte a RGB
    img = img.resize(size, Image.LANCZOS)                   # Cambia tamaño (32x32 por ejemplo)
    return np.array(img, dtype=np.uint8)                    # Devuelve como arreglo NumPy

# =========================
# 5) CALLBACK: GUARDAR PROGRESO
# =========================
def _callback_report(best_img: np.ndarray, best_fitness: float, generation: int):
    """
    Esta función se llama desde el GA cada cierto número de generaciones.
    Guarda la mejor imagen actual como PNG y actualiza el estado.
    """
    global last_best_png, last_status
    with state_lock:  # Bloqueamos para no tener conflictos de acceso
        buf = io.BytesIO()
        Image.fromarray(best_img).save(buf, format="PNG")  # Convertimos a PNG en memoria
        last_best_png = buf.getvalue()                     # Guardamos los bytes de la imagen
        last_status.update({                               # Actualizamos estado
            "generation": generation,
            "best_fitness": float(best_fitness),
            "message": "running"
        })

# =========================
# 6) HILO PRINCIPAL DEL GA
# =========================
def _runner(target_url: str, width: int, height: int, cfg: GAConfig):
    """
    Función que corre el GA en un hilo aparte.
    Descarga la imagen objetivo y ejecuta el ciclo evolutivo.
    """
    global evolver, stop_flag, last_status

    # 1. Descarga y prepara la imagen objetivo
    target = fetch_target_image(target_url, (width, height))
    
    # 2. Marca el estado como "inicializando"
    with state_lock:
        last_status.update({"running": True, "message": "inicializando"})

    # 3. Crea el objeto evolver con la imagen y la configuración
    evolver = GeneticImageEvolver(target, cfg)

    # 4. Bucle principal de generaciones
    for _ in range(cfg.generations):
        if stop_flag:  # Si el usuario hizo clic en detener, salimos
            break
        evolver.step() # Ejecuta una generación
        # Cada cierto número de generaciones, actualizamos el estado e imagen
        if evolver.generation % cfg.report_every == 0:
            _callback_report(evolver.best_image, evolver.best_fitness, evolver.generation)

    # 5. Reporte final cuando termina el ciclo
    _callback_report(evolver.best_image, evolver.best_fitness, evolver.generation)

    # 6. Actualizamos estado final
    with state_lock:
        last_status.update({"running": False, "message": "completado"})

# =========================
# 7) ENDPOINTS FLASK
# =========================

@app.get("/")
def home():
    """ Devuelve la página principal (index.html) """
    return render_template("index.html")


@app.post("/start")
def start():
    """
    Recibe un JSON con todos los parámetros del formulario:
     - URL, tamaño, población, generaciones, mutación, élite, etc.
    Inicia el hilo del algoritmo genético
    """
    global runner_thread, stop_flag
    data = request.get_json(force=True)

    # Creamos la configuración del GA con los parámetros enviados
    cfg = GAConfig(
        pop_size=int(data.get("pop_size", 60)),
        elite_frac=float(data.get("elite_frac", 0.2)),
        mutation_rate=float(data.get("mutation_rate", 0.05)),
        noise_sigma=float(data.get("noise_sigma", 30.0)),
        generations=int(data.get("generations", 1000)),
        report_every=int(data.get("report_every", 10)),
        crossover_mode=data.get("crossover_mode", "bloques")
    )

    # Iniciamos el hilo del GA
    stop_flag = False
    t = threading.Thread(
        target=_runner,
        args=(data["image_url"], int(data.get("width", 32)), int(data.get("height", 32)), cfg)
    )
    runner_thread = t
    t.start()

    # Actualizamos estado inicial
    with state_lock:
        last_status.update({"running": True, "message": "iniciado"})

    return jsonify({"ok": True})


@app.post("/stop")
def stop():
    """ Cambia la bandera stop_flag a True para detener el GA """
    global stop_flag
    stop_flag = True
    return jsonify({"ok": True})


@app.get("/status")
def status():
    """ Devuelve un JSON con el estado actual para el front """
    with state_lock:
        return jsonify(last_status)


@app.get("/best_image")
def best_image():
    """ Devuelve la mejor imagen actual en formato PNG """
    with state_lock:
        data = last_best_png or b""
    return send_file(io.BytesIO(data), mimetype="image/png") if data else ("", 204)


# =========================
# 8) INICIO DEL SERVIDOR
# =========================
if __name__ == "__main__":
    app.run(debug=True)
