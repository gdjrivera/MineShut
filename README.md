# MineShut - Automatizador Selenium para Cierre de Registros

> **MineShut** (Mine + Shutdown) es un bot headless de Selenium diseñado para automatizar el cierre o aprobacion de registros en sistemas web internos, desarrollado originalmente para entornos de mineria en servidores Linux.

---

## Tabla de Contenidos

- [Proposito](#proposito)
- [Casos de Uso](#casos-de-uso)
- [Arquitectura](#arquitectura)
- [Requisitos](#requisitos)
- [Instalacion](#instalacion)
- [Configuracion](#configuracion)
- [Uso](#uso)
- [Escalabilidad](#escalabilidad)
- [Ejecucion en Linux (Servidor)](#ejecucion-en-linux-servidor)
- [Estructura del Proyecto](#estructura-del-proyecto)
- [Licencia](#licencia)

---

## Proposito

MineShut automatiza flujos repetitivos en dashboards web donde un operador debe hacer clic en un boton de accion (ej. "Cerrar registro", "Aprobar solicitud") y luego confirmar la operacion (ej. "Si", "Aceptar").

El script corre en segundo plano (modo **headless**) monitoreando la pagina en busca de estos elementos y ejecutando los clics automaticamente, ideal para servidores Linux sin interfaz grafica.

---

## Casos de Uso

| Escenario | Accion | Confirmacion | Ejemplo |
|---|---|---|---|
| Cierre de registros en mineria | "cerrar registro" | "si" | Dashboard de produccion minera |
| Aprobacion de tickets | "aprobar solicitud" | "aceptar" | Mesa de ayuda / Service Desk |
| Moderacion de contenido | "eliminar publicacion" | "confirmar" | Paneles de administracion |
| Procesamiento de pedidos | "procesar orden" | "si" | Ecommerce / ERP |
| Revision de documentos | "aprobar documento" | "confirmar" | Workflows de aprobacion |
| Batch de notificaciones | "descartar" | "si" | Paneles de alertas |

Cualquier flujo web que requiera **accion + confirmacion** puede ser automatizado con MineShut.

---

## Arquitectura

```
┌─────────────────────────────────────────────────────────┐
│                    MineShut Bot                          │
├─────────────────────────────────────────────────────────┤
│                                                         │
│   ┌──────────────┐    ┌──────────────────────┐          │
│   │ Config       │───>│   Navegador Headless  │          │
│   │ URL          │    │   (Chrome sin GUI)    │          │
│   │ texto_accion │    └──────────┬───────────┘          │
│   │ texto_confirm│               │                       │
│   └──────────────┘               │                       │
│                                  ▼                       │
│   ┌──────────────────────────────────────┐               │
│   │   Bucle Principal (while True)       │               │
│   │                                      │               │
│   │  1. Escanea botones de accion        │               │
│   │  2. Hace clic si coincide texto      │               │
│   │  3. Marca elemento como clickeado    │               │
│   │  4. Busca boton de confirmacion      │               │
│   │  5. Hace clic en confirmacion        │               │
│   │  6. Espera 1.5s y repite             │               │
│   └──────────────────────────────────────┘               │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

### Flujo de trabajo

1. El bot abre la URL configurada en Chrome headless
2. Escanea todos los botones, enlaces e inputs del DOM
3. Si encuentra un elemento con texto = `texto_accion`, hace clic (una sola vez, marcado con `data-auto-clicked`)
4. Busca un boton de confirmacion con texto = `texto_confirmacion` y hace clic
5. Espera 1.5 segundos y vuelve a escanear
6. El ciclo se repite hasta que el usuario lo detiene con Ctrl+C

### Protecciones incluidas

- **Evita clics repetidos**: cada elemento se marca con `data-auto-clicked` para no clickearlo dos veces
- **Normalizacion de texto**: convierte a minusculas y maneja acentos ("si" → "si")
- **Headless obligatorio**: corre en servidores sin pantalla
- **KeyboardInterrupt**: detencion limpia con Ctrl+C sin dejar procesos zombies

---

## Requisitos

- **Python** 3.8+
- **Google Chrome** o **Chromium** instalado en el sistema
- Conexion a internet (solo la primera vez, para descargar ChromeDriver)

---

## Instalacion

```bash
# Clonar el repositorio
git clone https://github.com/TU_USUARIO/auto-registro-selenium.git
cd auto-registro-selenium

# Crear entorno virtual
python -m venv venv

# Activar entorno
# Windows:
.\venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

---

## Configuracion

Edita `main.py` y modifica estos parametros en el bloque `if __name__ == "__main__":`:

```python
bot = AutomatizadorSelenium(
    url="https://tu-sistema-mina.internal/dashboard",  # URL del dashboard
    texto_accion="cerrar registro",                     # Texto del boton de accion
    texto_confirmacion="si"                             # Texto del boton de confirmacion
)
```

### Personalizacion avanzada

Puedes crear multiples instancias para distintos modulos:

```python
bot1 = AutomatizadorSelenium("https://sistema-mina/dash", "cerrar registro", "si")
bot2 = AutomatizadorSelenium("https://soporte/tickets", "aprobar", "aceptar")
```

O ejecutar cada uno en procesos separados para paralelismo real (ver [Escalabilidad](#escalabilidad)).

---

## Uso

```bash
# Activar entorno virtual (si no lo esta)
.\venv\Scripts\activate

# Ejecutar el bot
python main.py
```

El bot comenzara a monitorear la pagina automaticamente. Para detenerlo:

```
Ctrl + C
```

---

## Escalabilidad

### 1. Multiples instancias en paralelo

Crea un `launcher.py` para ejecutar varios bots simultaneamente:

```python
import multiprocessing
from main import AutomatizadorSelenium

def ejecutar_bot(url, accion, confirmacion):
    bot = AutomatizadorSelenium(url, accion, confirmacion)
    bot.ejecutar_flujo()

if __name__ == "__main__":
    modulos = [
        ("https://mina/dashboard", "cerrar registro", "si"),
        ("https://mina/reportes", "aprobar informe", "si"),
        ("https://mina/alertas", "descartar alerta", "confirmar"),
    ]

    procesos = []
    for url, accion, confirmacion in modulos:
        p = multiprocessing.Process(target=ejecutar_bot, args=(url, accion, confirmacion))
        p.start()
        procesos.append(p)

    for p in procesos:
        p.join()
```

### 2. Servicio systemd (Linux)

Crea `/etc/systemd/system/mineshut.service`:

```ini
[Unit]
Description=MineShut Bot - Automatizacion de cierre de registros
After=network.target

[Service]
Type=simple
User=tu_usuario
WorkingDirectory=/home/tu_usuario/auto-registro-selenium
ExecStart=/home/tu_usuario/auto-registro-selenium/venv/bin/python main.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now minesgut.service
```

### 3. Docker

```dockerfile
FROM python:3.11-slim

RUN apt-get update && apt-get install -y wget gnupg && \
    wget -q -O - https://dl-ssl.google.com/linux/linux_signing_key.pub | apt-key add - && \
    echo "deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main" >> /etc/apt/sources.list.d/google.list && \
    apt-get update && apt-get install -y google-chrome-stable

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .

CMD ["python", "main.py"]
```

```bash
docker build -t minesgut .
docker run -d --name minesgut minesgut
```

### 4. Logging profesional

Reemplaza los `print()` por logging para mejor trazabilidad:

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler("mineshut.log"),
        logging.StreamHandler()
    ]
)
```

---

## Ejecucion en Linux (Servidor)

MineShut esta optimizado para Linux headless. Las flags `--headless=new`, `--no-sandbox` y `--disable-dev-shm-usage` ya estan configuradas en el codigo.

```bash
# En un servidor Ubuntu/Debian sin GUI
python main.py &

# Para mantenerlo corriendo aunque cierres la sesion SSH
nohup python main.py > output.log 2>&1 &

# O mejor con screen/tmux
screen -S minesgut
python main.py
# Ctrl+A, D para desconectar
```

---

## Estructura del Proyecto

```
auto-registro-selenium/
├── .gitignore          # Archivos excluidos del repo
├── README.md           # Esta documentacion
├── requirements.txt    # Dependencias Python
└── main.py             # Script principal del bot
```

---

## Licencia

MIT
