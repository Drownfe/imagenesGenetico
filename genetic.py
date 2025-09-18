# -*- coding: utf-8 -*-
"""
genetic.py
---------
Implementa el Algoritmo Genético que intentará evolucionar una población
de imágenes aleatorias hasta parecerse a una imagen objetivo.

Incluye dos modos de cruce:
- 'pixel': mezcla cada píxel al azar
- 'bloques': mezcla mitades (superior/inferior o izquierda/derecha)
"""

# ==============================
# 1) IMPORTACIONES Y UTILIDADES
# ==============================
from __future__ import annotations  # Soporte de anotaciones modernas
from dataclasses import dataclass   # Para definir la configuración del GA
import numpy as np                  # Para manejar los arreglos de píxeles
from PIL import Image               # Para crear y guardar imágenes
import io                           # Para convertir a bytes (PNG)

# Convierte un arreglo en formato válido de imagen (uint8 y rango 0-255)
def to_uint8(arr: np.ndarray) -> np.ndarray:
    arr = np.clip(arr, 0, 255)  # Recorta valores fuera de rango
    return arr.astype(np.uint8)

# Convierte un arreglo en bytes PNG (para mostrarlo en el navegador)
def image_bytes_from_array(arr: np.ndarray, format: str = "PNG") -> bytes:
    img = Image.fromarray(arr, mode="RGB")  # Crea imagen PIL
    buf = io.BytesIO()                      # Buffer en memoria
    img.save(buf, format=format)            # Guarda en PNG
    return buf.getvalue()                   # Devuelve los bytes

# ==============================
# 2) CONFIGURACIÓN DEL GA
# ==============================
@dataclass
class GAConfig:
    pop_size: int = 60           # Cantidad de individuos en la población
    elite_frac: float = 0.2      # Porcentaje de élite que pasa sin cambios
    mutation_rate: float = 0.05  # Probabilidad de mutación por píxel
    noise_sigma: float = 30.0    # Intensidad del cambio por mutación
    generations: int = 1000      # Total de generaciones
    report_every: int = 10       # Cada cuántas generaciones mostrar progreso
    crossover_mode: str = "bloques"  # Tipo de cruce: 'pixel' o 'bloques'

# ==============================
# 3) CLASE PRINCIPAL DEL GA
# ==============================
class GeneticImageEvolver:
    def __init__(self, target: np.ndarray, config: GAConfig):
        # Validamos que sea imagen RGB
        assert target.ndim == 3 and target.shape[2] == 3, "La imagen debe ser RGB"
        self.target = target.astype(np.uint8)   # Imagen objetivo
        self.H, self.W, self.C = self.target.shape  # Dimensiones
        self.config = config                    # Configuración GA
        self.n_elites = max(1, int(round(config.pop_size * config.elite_frac)))  # Número de élites

        # Generamos población inicial aleatoria (matrices de píxeles)
        self.population = np.random.randint(0, 256, size=(config.pop_size, self.H, self.W, self.C), dtype=np.uint8)

        # Variables de estado
        self.generation = 0
        self.best_fitness = float("inf")
        self.best_image = self.population[0].copy()

    # =========================
    # 4) FUNCIÓN DE FITNESS
    # =========================
    def fitness(self, individuals: np.ndarray) -> np.ndarray:
        # Calcula error medio absoluto entre cada individuo y la imagen objetivo
        diffs = np.abs(individuals.astype(np.int32) - self.target.astype(np.int32))
        return diffs.mean(axis=(1,2,3))  # MAE: menor = mejor

    # =========================
    # 5) SELECCIÓN DE ÉLITES
    # =========================
    def select_elites(self, individuals: np.ndarray, fitnesses: np.ndarray):
        order = np.argsort(fitnesses)             # Ordena de menor a mayor error
        elites = individuals[order[:self.n_elites]] # Toma los mejores n élites
        # Actualiza el mejor global
        if fitnesses[order[0]] < self.best_fitness:
            self.best_fitness = float(fitnesses[order[0]])
            self.best_image = individuals[order[0]].copy()
        return elites

    # =========================
    # 6) CRUCE DE PADRES
    # =========================
    def crossover(self, a: np.ndarray, b: np.ndarray) -> np.ndarray:
        if self.config.crossover_mode == "bloques":
            # Cruce por bloques: mezcla mitades grandes
            cut = self.H // 2 if np.random.rand() < 0.5 else self.W // 2
            if np.random.rand() < 0.5:
                child = np.vstack([a[:cut], b[cut:]])      # Mitad superior de A, inferior de B
            else:
                child = np.hstack([a[:, :cut], b[:, cut:]])# Mitad izquierda de A, derecha de B
        else:
            # Cruce píxel a píxel: mezcla individualmente
            mask = np.random.rand(self.H, self.W, self.C) < 0.5
            child = np.where(mask, a, b)
        return child.astype(np.uint8)

    # =========================
    # 7) MUTACIÓN
    # =========================
    def mutate(self, individual: np.ndarray) -> np.ndarray:
        mask = (np.random.rand(self.H, self.W, self.C) < self.config.mutation_rate)  # Dónde mutar
        noise = np.random.normal(0, self.config.noise_sigma, (self.H, self.W, self.C)) # Ruido gaussiano
        out = individual.astype(np.int32)
        out[mask] = out[mask] + noise[mask]  # Aplica mutaciones
        return to_uint8(out)                 # Recorta y devuelve uint8

    # =========================
    # 8) UNA GENERACIÓN COMPLETA
    # =========================
    def step(self):
        fitnesses = self.fitness(self.population)         # Evalúa población
        elites = self.select_elites(self.population, fitnesses) # Selecciona élites
        top_half = np.argsort(fitnesses)[:max(2, self.config.pop_size // 2)] # Mejores 50%

        # Crea hijos a partir de padres seleccionados
        new_children = []
        for _ in range(self.config.pop_size - self.n_elites):
            pa, pb = np.random.choice(top_half, 2, replace=True)
            child = self.crossover(self.population[pa], self.population[pb])
            child = self.mutate(child)
            new_children.append(child)

        # Forma la nueva población
        self.population = np.concatenate([elites, np.stack(new_children)], axis=0)
        self.generation += 1

    # =========================
    # 9) EJECUCIÓN COMPLETA
    # =========================
    def run(self, callback=None):
        for _ in range(self.config.generations):
            self.step()
            if callback and (self.generation % self.config.report_every == 0):
                callback(self.best_image, self.best_fitness, self.generation)

    # =========================
    # 10) EXPORTAR MEJOR IMAGEN
    # =========================
    def best_image_bytes(self) -> bytes:
        return image_bytes_from_array(self.best_image, "PNG")
