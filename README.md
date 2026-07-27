# 🧩 Laberinto – Generador & Solucionador Visual

Generador de laberintos perfectos con animación paso a paso y tres algoritmos de búsqueda de caminos (BFS, A*, DFS), todo con interfaz visual construida en **Pygame**.

## ✨ Características

- **Generación animada** con algoritmo Recursive Backtracker (DFS)
- **3 solucionadores**: BFS, A* (heurística Manhattan), DFS
- **Resolución instantánea** o animada paso a paso
- **5 temas visuales**: Neon Dark, Forest, Ocean, Sunset, Midnight
- **4 tamaños**: S (15×15), M (25×25), L (35×35), XL (50×50)
- **Panel lateral** con métricas en tiempo real, comparativa entre algoritmos y leyenda
- **Efectos visuales**: partículas, glow pulsante, mapa de calor, números de orden de visita
- **Pausa / reanudación** de la animación
- **Velocidad ajustable** en tiempo real

## 📦 Requisitos

- Python 3.10+
- Pygame 2.5+

## 🚀 Instalación y ejecución

```bash
# Clonar el repositorio
git clone https://github.com/bastianbalmaceda230-web/Laberinto-python.git
cd laberinto

# Instalar dependencias
pip install -r requirements.txt

# Ejecutar
python main.py
```

## 🎮 Controles

| Tecla       | Acción                     |
|-------------|----------------------------|
| `R`         | Nuevo laberinto            |
| `S`         | Cambiar tamaño             |
| `T`         | Ciclar tema visual         |
| `1`         | Resolver con BFS           |
| `2`         | Resolver con A*            |
| `3`         | Resolver con DFS           |
| `I + 1/2/3` | Resolución instantánea     |
| `Espacio`   | Pausar / Reanudar          |
| `+ / -`     | Velocidad de animación     |
| `H`         | Alternar mapa de calor     |
| `V`         | Alternar números de visita |
| `ESC / Q`   | Salir                      |

## 🧠 Algoritmos

| Algoritmo | Característica                                      |
|-----------|-----------------------------------------------------|
| **BFS**   | Camino más corto garantizado. Explora en anchura.  |
| **A\***   | Camino cercano al óptimo con heurística Manhattan. |
| **DFS**   | Rápido pero no óptimo. Explora en profundidad.     |

## 🎨 Temas

1. **Neon Dark** – oscuro con acentos neón azul y verde
2. **Forest** – verde bosque
3. **Ocean** – azul océano profundo
4. **Sunset** – tonos rosados y anaranjados
5. **Midnight** – púrpura oscuro

## 📁 Estructura del proyecto

```
laberinto/
├── main.py              # Aplicación principal (Pygame)
├── config.py            # Constantes, temas y configuración
├── maze_generator.py    # Generación del laberinto (Recursive Backtracker)
├── maze_solver.py       # Algoritmos de búsqueda (BFS, A*, DFS)
├── requirements.txt     # Dependencias
└── README.md            # Este archivo
```

## 🖼️ Vista previa

*(Agrega aquí una captura de pantalla o GIF animado del laberinto funcionando)*

## 📄 Licencia

MIT