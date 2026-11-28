# Smart Parking TIC

![Python](https://img.shields.io/badge/Python-3.13.7-blue)
![IoT](https://img.shields.io/badge/IoT-MQTT-green)
![Streamlit](https://img.shields.io/badge/Dashboard-Streamlit-red)
![Automation](https://img.shields.io/badge/Automation-n8n-orange)
![Docker](https://img.shields.io/badge/Docker-Enabled-blue)
![CI/CD](https://github.com/jcgonzales86/smart-parking-TIC/actions/workflows/ci-cd.yml/badge.svg)

## 1. Descripción del proyecto

Smart Parking TIC es un prototipo de estacionamiento inteligente
que permite monitorear la disponibilidad de espacios mediante
sensores IoT simulados, visualizar indicadores de ocupación y
generar notificaciones automáticas cuando se alcanzan niveles
críticos de capacidad.

El proyecto integra tecnologías emergentes relacionadas con
Internet de las Cosas, automatización de procesos y prácticas
DevOps, como parte del curso Herramientas de Desarrollo
Profesional - TIC de la Universidad Tecnológica del Perú.

## 2. Problemática

La gestión tradicional de estacionamientos presenta dificultades
para conocer oportunamente la disponibilidad de espacios,
identificar niveles elevados de ocupación y comunicar situaciones
de saturación al personal responsable.

La ausencia de información actualizada puede ocasionar:

- Demoras en la búsqueda de espacios disponibles.
- Congestión vehicular.
- Deficiencias en el control de ingreso de vehículos.
- Dependencia de verificaciones manuales.
- Demoras en la toma de decisiones operativas.

Smart Parking TIC propone automatizar el monitoreo y la
comunicación de alertas mediante una solución tecnológica
integrada.

## 3. Objetivos

### 3.1. Objetivo general

Diseñar e implementar un prototipo de estacionamiento inteligente
mediante la integración de tecnologías IoT, automatización de
procesos y prácticas DevOps, que permita monitorear la ocupación
y generar alertas automáticas.

### 3.2. Objetivos específicos

- Simular sensores IoT para detectar la ocupación de espacios.
- Implementar la comunicación de eventos mediante MQTT.
- Procesar y consolidar los indicadores de disponibilidad.
- Visualizar el estado del estacionamiento mediante un dashboard.
- Automatizar las alertas de ocupación mediante n8n y Telegram.
- Implementar un pipeline CI/CD con pruebas automatizadas.
- Construir y publicar una imagen Docker del dashboard.
- Validar la integración y tolerancia a fallos del prototipo.

## 4. Ejes tecnológicos implementados

| Eje tecnológico | Implementación |
|---|---|
| Internet de las Cosas | Sensores simulados, MQTT, Mosquitto y MQTTX |
| Automatización de procesos | n8n, Webhooks y Telegram Bot API |
| DevOps y CI/CD | GitHub Actions, pytest, Docker y GHCR |

El prototipo integra tres ejes tecnológicos mediante componentes
que trabajan de manera coordinada.

## 5. Tecnologías utilizadas

| Tecnología | Función |
|---|---|
| Python 3.13.7 | Simulación y procesamiento de eventos |
| Eclipse Mosquitto | Broker MQTT |
| MQTTX | Inspección y publicación manual de mensajes MQTT |
| Paho MQTT | Comunicación MQTT desde Python |
| Streamlit | Dashboard interactivo |
| Pandas | Procesamiento de datos |
| Requests | Comunicación HTTP con n8n |
| Python-dotenv | Configuración de variables de entorno |
| n8n | Automatización de procesos |
| Telegram Bot API | Notificaciones automáticas |
| Node.js y npm | Entorno de ejecución e instalación de n8n |
| pytest | Pruebas unitarias |
| Git | Control de versiones |
| GitHub | Repositorio de código fuente |
| GitHub Actions | Pipeline CI/CD |
| Docker | Contenerización del dashboard |
| GHCR | Registro de imágenes de contenedores |

## 6. Arquitectura de la solución

```mermaid
flowchart TD
    subgraph IOT["Internet de las Cosas"]
        A["Simulador de 12 sensores IoT"]
        B["Broker Mosquitto"]
        C["MQTTX"]
        A -->|Publicación MQTT| B
        B -->|Suscripción MQTT| C
    end

    subgraph PROCESAMIENTO["Procesamiento de datos"]
        D["Monitor Python"]
        E["parking.json"]
        F["Dashboard Streamlit"]
        D -->|Actualización de estado| E
        E -->|Lectura de indicadores| F
    end

    subgraph AUTOMATIZACION["Automatización"]
        G["Webhook n8n"]
        H{"CRITICO o LLENO"}
        I["Telegram Bot API"]
        J["Responsable del estacionamiento"]
        G --> H
        H -->|Sí| I
        I --> J
    end

    B -->|Eventos MQTT| D
    D -->|HTTP POST| G

    subgraph DEVOPS["DevOps y CI/CD"]
        K["Repositorio GitHub"]
        L["GitHub Actions"]
        M["Pruebas pytest"]
        N["Construcción Docker"]
        O["Validación Health Check"]
        P["GitHub Container Registry"]
        K --> L
        L --> M
        M --> N
        N --> O
        O --> P
    end
```

### 6.1. Flujo de funcionamiento

1. El simulador genera eventos de ocupación de 12 espacios.
2. Los eventos se publican mediante MQTT.
3. Mosquitto distribuye los mensajes a los clientes suscritos.
4. El monitor Python recibe y procesa los eventos.
5. Se calculan los indicadores de ocupación y disponibilidad.
6. El estado consolidado se almacena en `data/parking.json`.
7. Streamlit visualiza los indicadores y el mapa.
8. El monitor detecta cambios hacia niveles críticos.
9. n8n recibe las alertas mediante un webhook HTTP.
10. Telegram notifica al responsable del estacionamiento.

El pipeline CI/CD funciona de manera independiente al flujo
operativo del estacionamiento.

## 7. Distribución del estacionamiento

El prototipo simula 12 espacios distribuidos en dos zonas.

| Zona | Espacios | Capacidad |
|---|---|---:|
| A | A01, A02, A03, A04, A05, A06 | 6 |
| B | B01, B02, B03, B04, B05, B06 | 6 |
| Total | | 12 |

Cada sensor representa un espacio de estacionamiento y comunica
su estado mediante mensajes MQTT.

### 7.1. Estados de los sensores

| Valor | Estado |
|---|---|
| 0 | LIBRE |
| 1 | OCUPADO |
| Sin información | DESCONOCIDO |

### 7.2. Niveles de ocupación

| Nivel | Espacios ocupados | Notificación |
|---|---:|---|
| INICIALIZANDO | Información incompleta | No |
| NORMAL | 0 a 6 | No |
| ELEVADO | 7 a 9 | No |
| CRITICO | 10 a 11 | Sí |
| LLENO | 12 | Sí |

Las notificaciones se generan cuando existe una transición
hacia CRITICO o LLENO.

Mientras se mantiene el mismo nivel, no se generan alertas
repetitivas.

## 8. Estructura del proyecto

```text
smart-parking-TIC/
├── .github/
│   └── workflows/
│       └── ci-cd.yml
├── .streamlit/
│   └── config.toml
├── automation/
│   ├── README.md
│   └── smart-parking-alert.json
├── data/
│   └── parking.json
├── docs/
├── tests/
│   ├── test_indicadores.py
│   ├── test_notificaciones.py
│   └── test_ocupacion.py
├── .dockerignore
├── .env.example
├── .gitignore
├── app.py
├── Dockerfile
├── monitor.py
├── README.md
├── requirements.txt
└── simulator.py
```

El archivo `data/parking.json` se genera durante la ejecución
del monitor y no se almacena en el repositorio Git.

Los archivos de configuración privada y el entorno virtual
también se encuentran excluidos del control de versiones.

## 9. Instalación y configuración local

### 9.1. Requisitos previos

- Windows 10 u 11.
- Python 3.13.7.
- Git.
- Eclipse Mosquitto.
- MQTTX (opcional para inspección de mensajes).
- Node.js y npm.
- n8n.
- Cuenta y bot de Telegram.
- Acceso autorizado al repositorio GitHub.

No es necesario instalar Docker ni WSL para ejecutar el
prototipo de manera local.

### 9.2. Clonar el repositorio

```powershell
git clone https://github.com/jcgonzales86/smart-parking-TIC.git
cd smart-parking-TIC
```

El repositorio es privado. Se requiere contar con los permisos
correspondientes para clonarlo.

### 9.3. Crear el entorno virtual

```powershell
python -m venv .venv
```

Activar el entorno virtual:

```powershell
.\.venv\Scripts\Activate.ps1
```

Instalar las dependencias:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 9.4. Configurar variables de entorno

```powershell
Copy-Item .env.example .env
```

Contenido de referencia:

```env
MQTT_HOST=127.0.0.1
MQTT_PORT=1883
MQTT_TOPIC=smartparking/sensors
MQTT_CLIENT_ID=smart-parking-simulator
SIMULATION_INTERVAL=5
MQTT_MONITOR_CLIENT_ID=smart-parking-monitor
PARKING_DATA_FILE=data/parking.json
N8N_WEBHOOK_URL=http://localhost:5678/webhook/smart-parking-alert
```

### 9.5. Configurar Mosquitto

Iniciar el broker MQTT mediante el servicio o ejecutable
de Mosquitto instalado en el equipo.

Verificar el puerto:

```powershell
Test-NetConnection 127.0.0.1 -Port 1883
```

El resultado esperado es:

```text
TcpTestSucceeded : True
```

### 9.6. Configurar n8n

Instalar n8n mediante npm:

```powershell
npm install -g n8n
```

Iniciar el servicio:

```powershell
n8n start
```

Acceder a:

http://localhost:5678

Importar el workflow disponible en:

`automation/smart-parking-alert.json`

Configurar las credenciales de Telegram, establecer el Chat ID
y publicar el workflow.

Consultar la guía detallada:

[Documentación de automatización](automation/README.md)

## 10. Ejecución del prototipo

Verificar previamente que Mosquitto y n8n estén disponibles.

Abrir tres terminales independientes desde la raíz del proyecto
y activar el entorno virtual en cada una.

### Terminal 1 - Monitor IoT

```powershell
.\.venv\Scripts\Activate.ps1
python monitor.py
```

### Terminal 2 - Simulador IoT

```powershell
.\.venv\Scripts\Activate.ps1
python simulator.py
```

### Terminal 3 - Dashboard

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run app.py
```

Acceder al dashboard:

http://localhost:8501

### 10.1. Servicios y puertos

| Servicio | Puerto |
|---|---:|
| Mosquitto | 1883 |
| n8n | 5678 |
| Streamlit | 8501 |

### 10.2. Comunicación MQTT

Topic de suscripción:

```text
smartparking/sensors/+
```

Ejemplo de topic individual:

```text
smartparking/sensors/A01
```

Ejemplo de mensaje JSON:

```json
{
    "sensor_id": "A01",
    "zona": "A",
    "ocupado": 1,
    "estado": "OCUPADO",
    "timestamp": "2026-11-27T21:00:00"
}
```

Los mensajes pueden inspeccionarse mediante MQTTX.

### 10.3. Dashboard

El dashboard presenta:

- Capacidad total del estacionamiento.
- Cantidad de espacios ocupados.
- Cantidad de espacios disponibles.
- Porcentaje de ocupación.
- Mapa visual de las zonas A y B.
- Disponibilidad por zona.
- Nivel de alerta.
- Fecha y hora de última actualización.
- Indicador de vigencia de los datos.

## 11. Automatización de notificaciones

La automatización se implementa mediante un workflow n8n
compuesto por tres nodos:

- Webhook HTTP POST.
- Condición IF.
- Telegram Send Message.

URL del webhook de producción:

```text
http://localhost:5678/webhook/smart-parking-alert
```

Cuando se alcanza un nuevo nivel CRITICO o LLENO, el monitor
envía los indicadores consolidados a n8n.

La notificación incluye:

- Nivel de ocupación.
- Cantidad de espacios ocupados y disponibles.
- Porcentaje de ocupación.
- Disponibilidad por zona.
- Recomendación operativa.
- Fecha y hora del evento.

Consultar:

[Guía de automatización](automation/README.md)

## 12. DevOps, CI/CD y Docker

El proyecto utiliza GitHub Actions para automatizar la
validación, construcción y publicación de la imagen Docker.

El workflow se encuentra en:

`.github/workflows/ci-cd.yml`

### 12.1. Eventos de ejecución

- Push hacia la rama main.
- Pull request hacia la rama main.
- Ejecución manual mediante workflow_dispatch.

### 12.2. Integración continua

El primer job del pipeline ejecuta:

1. Descarga del código fuente.
2. Configuración de Python 3.13.7.
3. Instalación de dependencias.
4. Validación de sintaxis Python.
5. Ejecución de pruebas unitarias.
6. Publicación del reporte XML de pruebas.

El entorno de ejecución utiliza Ubuntu 24.04.

### 12.3. Construcción y validación Docker

El segundo job depende del resultado satisfactorio del primero.

Sus actividades son:

1. Verificación de Docker.
2. Construcción de la imagen.
3. Inicio de un contenedor temporal.
4. Validación del endpoint de salud de Streamlit.
5. Autenticación en GitHub Container Registry.
6. Publicación de la imagen cuando corresponde.
7. Registro de logs y eliminación del contenedor temporal.

Endpoint de salud:

```text
http://localhost:8501/_stcore/health
```

### 12.4. Imagen Docker

La imagen utiliza como base:

```dockerfile
FROM python:3.13.7-slim
```

El contenedor incluye el dashboard Streamlit, sus dependencias
y la configuración visual.

La imagen no contiene el broker Mosquitto, el simulador,
el monitor Python ni el servicio n8n.

### 12.5. GitHub Container Registry

Imagen publicada:

```text
ghcr.io/jcgonzales86/smart-parking-tic:latest
```

También se publica una versión identificada mediante el SHA
del commit correspondiente.

La publicación se realiza desde la rama main, excluyendo
las ejecuciones de pull request.

El paquete es privado y requiere permisos de acceso.

### 12.6. Ejecución opcional mediante Docker

Esta modalidad requiere Docker en el equipo de destino.

Autenticarse en GHCR con una credencial autorizada:

```powershell
docker login ghcr.io
```

Descargar la imagen:

```powershell
docker pull ghcr.io/jcgonzales86/smart-parking-tic:latest
```

Desde la raíz del proyecto, ejecutar:

```powershell
docker run --rm `
    --name smart-parking-dashboard `
    -p 8501:8501 `
    --mount "type=bind,source=$($PWD.Path)\data,target=/app/data,readonly" `
    ghcr.io/jcgonzales86/smart-parking-tic:latest
```

La carpeta local `data` debe existir y el monitor Python debe
generar y actualizar el archivo `parking.json`.

Si el dashboard local ya utiliza el puerto 8501, detenerlo
antes de iniciar el contenedor o utilizar otro puerto del host.

### 12.7. Alcance de CI/CD

El pipeline implementa integración continua, construcción,
validación y entrega automatizada de una imagen de contenedor.

No se contempla el despliegue permanente en un servidor
productivo.

La construcción y validación Docker se realiza en los runners
de GitHub Actions, sin requerir Docker ni WSL en el equipo
utilizado para desarrollar el prototipo.

## 13. Pruebas y validación

### 13.1. Pruebas unitarias

Ejecutar:

```powershell
python -m pytest tests/ -v
```

Las pruebas evalúan:

| Categoría | Cantidad | Aprobadas |
|---|---:|---:|
| Niveles de ocupación | 7 | 7 |
| Indicadores | 6 | 6 |
| Reglas de notificación | 7 | 7 |
| Total | 20 | 20 |

Resultado obtenido: 100% de pruebas unitarias aprobadas.

### 13.2. Pruebas de integración

| ID | Caso de prueba | Resultado |
|---|---|---|
| CP01 | ELEVADO a CRITICO | Aprobado |
| CP02 | Prevención de alertas duplicadas | Aprobado |
| CP03 | CRITICO a LLENO | Aprobado |
| CP04 | LLENO a CRITICO | Aprobado |
| CP05 | CRITICO a ELEVADO | Aprobado |
| CP06 | Indisponibilidad de n8n | Aprobado |
| CP07 | Recuperación del servicio n8n | Aprobado |

Resultado obtenido: 100% de pruebas de integración aprobadas.

### 13.3. Validación integral

Se verificó el funcionamiento automático del simulador,
la comunicación MQTT, el procesamiento de eventos, la
actualización del dashboard y la recepción de notificaciones
en Telegram.

### 13.4. Resumen de resultados

| Tipo de prueba | Ejecutadas | Aprobadas |
|---|---:|---:|
| Unitarias | 20 | 20 |
| Integración | 7 | 7 |
| Total | 27 | 27 |

Adicionalmente, se validó la construcción y publicación
automatizada de la imagen Docker mediante GitHub Actions.

## 14. Seguridad, limitaciones y mejoras futuras

### 14.1. Seguridad

- Las credenciales de Telegram se configuran en n8n.
- El archivo .env se excluye del repositorio.
- El workflow distribuido no contiene credenciales personales.
- El repositorio y la imagen Docker tienen acceso privado.
- El webhook sin autenticación se utiliza únicamente
  en el entorno local del prototipo.

### 14.2. Limitaciones

- Los sensores IoT son simulados.
- El estacionamiento cuenta con una capacidad fija de 12 espacios.
- El estado actual se almacena en un archivo JSON.
- No existe una base de datos histórica de ocupación.
- Las alertas fallidas no se recuperan automáticamente.
- No existe una cola persistente de notificaciones.
- No se contempla un despliegue productivo permanente.
- La importación del workflow sanitizado en una instancia
  independiente de n8n está pendiente de validación.

### 14.3. Mejoras futuras

- Incorporar sensores IoT físicos.
- Implementar una base de datos histórica.
- Configurar autenticación y cifrado en las comunicaciones.
- Incorporar una cola persistente de alertas.
- Implementar políticas de reintentos.
- Desarrollar reportes históricos de ocupación.
- Permitir la configuración dinámica de espacios y zonas.
- Implementar un despliegue automatizado en infraestructura cloud.

## 15. Información académica

| Campo | Información |
|---|---|
| Universidad | Universidad Tecnológica del Perú |
| Carrera | Ingeniería de Software |
| Curso | Herramientas de Desarrollo Profesional - TIC |
| Proyecto | Smart Parking TIC |
| Tipo | Proyecto final |
| Año | 2026 |

---

Proyecto académico desarrollado para demostrar la integración
de Internet de las Cosas, automatización de procesos y
prácticas DevOps mediante un prototipo funcional.
