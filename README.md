# 🧬 Algoritmo Genético sobre Imágenes

Este proyecto implementa un **Algoritmo Genético (GA)** que evoluciona imágenes aleatorias hasta asemejarse a una **imagen objetivo** 🎯.  
Se construyó con **Python + Flask** para mostrar el progreso de forma visual y en tiempo real desde el navegador.  

---

## 🚀 Características

- Interfaz web con Flask y HTML/CSS/JS  
- Evolución basada en selección, cruce por bloques y mutación  
- Visualización en vivo del mejor individuo y su fitness (MAE)  
- Configuración de todos los parámetros desde el navegador  
- Totalmente local, no requiere internet (excepto para descargar la imagen objetivo desde URL)

---

## ⚙️ Instalación

> 💡 Asegúrate de tener **Python 3.10+** instalado

```bash
# 1) Clonar el repositorio
git clone https://github.com/tuusuario/imagenesGenetico.git
cd imagenesGenetico

# 2) Crear entorno virtual
python -m venv venv

# 3) Activar entorno virtual
# En Windows
.env\Scriptsctivate
# En Linux / Mac
source venv/bin/activate

# 4) Instalar dependencias
pip install -r requirements.txt

# 5) Ejecutar el servidor Flask
python app.py
```

Luego abre tu navegador en:  
🌐 **http://127.0.0.1:5000/**

---

## 🖥️ Uso desde el navegador

1. Escribe una **URL de imagen objetivo** (usa imágenes pequeñas y de colores definidos al principio).
2. Ajusta los **parámetros** del GA:
   - Tamaño (ancho/alto)
   - Población
   - Generaciones
   - Tasa de mutación
   - Fracción de élite
   - Sigma (ruido de mutación)
   - Tipo de cruce (recomendado: `Por bloques`)
3. Haz clic en **▶ Empezar**
4. Observa en la sección **📈 Progreso** cómo evoluciona la imagen
5. Puedes detener el proceso en cualquier momento con **⏹ Detener**

---

## 🧠 Cómo funciona el algoritmo

Cada generación hace:

1. 🎲 **Inicialización**: crea imágenes aleatorias
2. 📏 **Fitness**: calcula el error medio absoluto (MAE) contra la imagen objetivo
3. 🏅 **Selección**: preserva los mejores individuos (élite)
4. 🧬 **Cruce**: combina dos padres (por bloques grandes) para crear hijos
5. ⚡ **Mutación**: altera píxeles aleatorios con ruido suave
6. ♻️ **Repetición**: forma una nueva población y se repite el ciclo

---

## ⚡ Configuraciones recomendadas por resolución

| Parámetro            | **32×32 (rápido y visual)** | **64×64 (detalles medios)** | **128×128 (alta fidelidad)** |
|------------------------|-------------------------------|-------------------------------|--------------------------------|
| Población               | 150                           | 200                           | 300                            |
| Generaciones            | 15000                          | 20000                          | 30000                           |
| Tasa de mutación         | 0.02                              | 0.015                              | 0.01                                |
| Élite (fracción)            | 0.3                                    | 0.35                                     | 0.4                                      |
| Reportar cada                  | 20                                           | 30                                            | 40                                         |
| Ruido mutación (σ)                  | 15                                                  | 10                                                   | 7                                              |
| Tipo de cruce                                        | Por bloques                                                     | Por bloques                                                      | Por bloques                                      |

📌 Recomendación:
- Empieza en **32×32** → cuando obtengas una imagen reconocible, aumenta a **64×64** usando esa imagen como base.
- Luego escala a **128×128** para más detalle si tu equipo lo permite.

---

## 📂 Estructura del proyecto

```
imagenesGenetico/
├── app.py                # Servidor Flask
├── genetic.py             # Núcleo del algoritmo genético
├── requirements.txt
├── templates/
│   └── index.html         # Interfaz web
└── static/
    ├── main.js             # Lógica del front
    └── styles.css           # Estilos visuales
```

---

## 💡 Consejos finales

- Usa imágenes pequeñas y simples para pruebas rápidas  
- La métrica `Fitness (MAE)` debe **disminuir** si está aprendiendo correctamente  
- Si el fitness deja de bajar, significa que **el algoritmo ya convergió**  
- No esperes obtener una copia perfecta píxel a píxel (el GA es estocástico)  
- Puedes usar el cruce **por píxeles** solo al inicio si necesitas más diversidad, pero es más lento

---

## 📜 Créditos

Proyecto desarrollado con ❤️ por [Tu Nombre].  
Ideal para prácticas académicas de **Inteligencia Artificial, Algoritmos Genéticos y Computación Evolutiva** 🧠  
