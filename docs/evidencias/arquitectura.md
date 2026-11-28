# Smart Parking TIC - Arquitectura técnica

## 1. Introducción

El presente documento describe la arquitectura técnica del
prototipo Smart Parking TIC, desarrollado mediante la integración
de Internet de las Cosas (IoT), automatización de procesos y
prácticas DevOps.

La solución adopta una arquitectura modular orientada a eventos,
en la cual los componentes mantienen responsabilidades
diferenciadas y se comunican mediante protocolos y formatos
estandarizados.

## 2. Principios de arquitectura

La solución considera los siguientes principios:

- Separación de responsabilidades.
- Modularidad de componentes.
- Comunicación orientada a eventos.
- Bajo acoplamiento entre componentes.
- Automatización de procesos.
- Tolerancia a fallos parciales.
- Reproducibilidad del entorno.
- Protección de información confidencial.

## 3. Arquitectura lógica

```mermaid
flowchart TD
    subgraph CAPA1["Capa de percepción IoT"]
        A["Sensores virtuales - Zona A"]
        B["Sensores virtuales - Zona B"]
        C["simulator.py"]
        A --> C
        B --> C
    end

    subgraph CAPA2["Capa de comunicación"]
        D["Broker Eclipse Mosquitto"]
        E["MQTTX"]
        D <-->|MQTT| E
    end

    subgraph CAPA3["Capa de procesamiento"]
        F["monitor.py"]
        G["Reglas de negocio"]
        H["data/parking.json"]
        F --> G
        G --> H
    end

    subgraph CAPA4["Capa de presentación"]
        I["Dashboard Streamlit"]
        J["Usuario operador"]
        I --> J
    end

    subgraph CAPA5["Capa de automatización"]
        K["Webhook n8n"]
        L{"Evaluar nivel"}
        M["Telegram Bot API"]
        N["Responsable del estacionamiento"]
        K --> L
        L -->|CRITICO o LLENO| M
        M --> N
    end

    C -->|MQTT| D
    D -->|MQTT| F
    H -->|JSON| I
    G -->|HTTP POST| K
```

La arquitectura lógica se encuentra organizada en cinco capas
funcionales.

| Capa | Responsabilidad |
|---|---|
| Percepción | Simulación del estado de los sensores |
| Comunicación | Distribución de eventos MQTT |
| Procesamiento | Consolidación de estados y reglas de negocio |
| Presentación | Visualización de indicadores |
| Automatización | Envío de notificaciones |

DevOps constituye un componente transversal que automatiza
la validación y entrega del software.

## 4. Arquitectura de componentes

### 4.1. Simulador IoT

Archivo: `simulator.py`

Responsabilidades:

- Representar 12 sensores virtuales.
- Simular la ocupación de espacios.
- Generar eventos de cambio de estado.
- Publicar mensajes JSON mediante MQTT.
- Ejecutar la simulación en intervalos configurables.

Los sensores se distribuyen de la siguiente manera:

| Zona | Identificadores | Cantidad |
|---|---|---:|
| A | A01 - A06 | 6 |
| B | B01 - B06 | 6 |
| Total | | 12 |

El intervalo de simulación utilizado es de cinco segundos.

### 4.2. Broker MQTT

Tecnología: Eclipse Mosquitto.

Responsabilidades:

- Recibir mensajes publicados por el simulador.
- Administrar las conexiones MQTT.
- Distribuir mensajes a los clientes suscritos.
- Desacoplar al productor del consumidor de eventos.

Configuración local:

| Parámetro | Valor |
|---|---|
| Host | 127.0.0.1 |
| Puerto | 1883 |
| Protocolo | MQTT |
| Topic base | smartparking/sensors |
| Suscripción | smartparking/sensors/+ |
| QoS utilizado | 1 |

QoS 1 garantiza la entrega al menos una vez entre los
participantes de la comunicación MQTT, por lo que pueden
existir mensajes duplicados.

### 4.3. Monitor IoT

Archivo: `monitor.py`

Constituye el componente central de procesamiento.

Responsabilidades:

- Suscribirse a los topics MQTT.
- Recibir y validar mensajes.
- Actualizar el estado de cada sensor.
- Calcular indicadores de ocupación.
- Determinar el nivel de alerta.
- Actualizar el archivo JSON consolidado.
- Identificar transiciones entre niveles.
- Enviar solicitudes HTTP a n8n.
- Controlar errores de comunicación con n8n.

El envío de alertas se realiza de manera asíncrona para
evitar bloquear el procesamiento de eventos MQTT.

### 4.4. Almacenamiento del estado

Archivo: `data/parking.json`

El prototipo utiliza un archivo JSON como mecanismo de
intercambio de información entre el monitor y el dashboard.

Este archivo contiene una representación consolidada del
estado actual del estacionamiento.

No constituye una base de datos histórica.

### 4.5. Dashboard

Archivo: `app.py`

Tecnología: Streamlit.

Responsabilidades:

- Leer el estado consolidado del estacionamiento.
- Mostrar indicadores de capacidad y ocupación.
- Representar gráficamente los espacios.
- Mostrar disponibilidad por zona.
- Visualizar el nivel de alerta.
- Identificar información desactualizada.
- Actualizar periódicamente la interfaz.

El dashboard no se conecta directamente al broker MQTT.

Su fuente de información es el archivo `parking.json`,
generado por el monitor.

### 4.6. Automatización de alertas

Tecnología: n8n.

Archivo de distribución:

`automation/smart-parking-alert.json`

El workflow contiene tres nodos:

| Nodo | Responsabilidad |
|---|---|
| Webhook | Recepción de solicitudes HTTP POST |
| IF | Evaluación del nivel de ocupación |
| Telegram | Envío de mensajes dinámicos |

La configuración detallada se encuentra en:

[Guía de automatización](../automation/README.md)

## 5. Arquitectura de despliegue

```mermaid
flowchart TD
    subgraph LOCAL["Equipo local - Windows"]
        A["Simulador Python"]
        B["Mosquitto :1883"]
        C["Monitor Python"]
        D["parking.json"]
        E["Streamlit :8501"]
        F["n8n :5678"]
        G["MQTTX"]
        H["Navegador web"]

        A --> B
        B --> C
        B <--> G
        C --> D
        D --> E
        C --> F
        E --> H
    end

    subgraph EXTERNO["Servicios externos"]
        I["Telegram Bot API"]
        J["Aplicación Telegram"]
        K["Repositorio GitHub"]
        L["GitHub Actions - Ubuntu 24.04"]
        M["GitHub Container Registry"]
        I --> J
        K --> L
        L --> M
    end

    F -->|HTTPS| I
    LOCAL -->|Git push| K
```

### 5.1. Entorno local

El prototipo se ejecuta de manera nativa en Windows.

| Componente | Entorno |
|---|---|
| Simulador | Python 3.13.7 |
| Monitor | Python 3.13.7 |
| Broker MQTT | Eclipse Mosquitto |
| Dashboard | Streamlit |
| Automatización | n8n sobre Node.js |
| Cliente MQTT | MQTTX |

### 5.2. Entorno externo

| Componente | Servicio |
|---|---|
| Control de versiones | GitHub |
| Integración continua | GitHub Actions |
| Construcción Docker | Runner Ubuntu 24.04 |
| Registro de contenedores | GHCR |
| Notificaciones | Telegram Bot API |

La ejecución local no requiere Docker ni WSL.

La construcción y validación de la imagen Docker se realiza
en la infraestructura de GitHub Actions.

## 6. Contratos de comunicación

### 6.1. Evento MQTT

Topic de ejemplo:

`smartparking/sensors/A01`

Formato del mensaje:

```json
{
    "sensor_id": "A01",
    "zona": "A",
    "ocupado": 1,
    "estado": "OCUPADO",
    "timestamp": "2026-11-27T21:35:49"
}
```

Diccionario de datos:

| Campo | Tipo | Descripción |
|---|---|---|
| sensor_id | String | Identificador del sensor |
| zona | String | Zona A o B |
| ocupado | Integer | 0 libre, 1 ocupado |
| estado | String | Estado descriptivo |
| timestamp | String | Fecha y hora del evento |

### 6.2. Estado consolidado

Ejemplo del archivo `parking.json`:

```json
{
    "capacidad_total": 12,
    "ocupados": 10,
    "disponibles": 2,
    "desconocidos": 0,
    "porcentaje_ocupacion": 83.33,
    "zona_a_disponibles": 0,
    "zona_b_disponibles": 2,
    "nivel": "CRITICO",
    "ultima_actualizacion": "2026-11-27T21:35:49",
    "espacios": {
        "A01": 1,
        "A02": 1,
        "A03": 1,
        "A04": 1,
        "A05": 1,
        "A06": 1,
        "B01": 1,
        "B02": 1,
        "B03": 1,
        "B04": 0,
        "B05": 0,
        "B06": 1
    }
}
```

| Campo | Tipo | Descripción |
|---|---|---|
| capacidad_total | Integer | Capacidad del estacionamiento |
| ocupados | Integer | Espacios ocupados |
| disponibles | Integer | Espacios libres |
| desconocidos | Integer | Sensores sin información |
| porcentaje_ocupacion | Float | Porcentaje de ocupación |
| zona_a_disponibles | Integer | Espacios libres de zona A |
| zona_b_disponibles | Integer | Espacios libres de zona B |
| nivel | String | Nivel de ocupación |
| ultima_actualizacion | String | Fecha y hora del último evento |
| espacios | Object | Estado individual de los sensores |

### 6.3. Comunicación HTTP con n8n

| Parámetro | Valor |
|---|---|
| Método | POST |
| Content-Type | application/json |
| Host | localhost |
| Puerto | 5678 |
| Ruta | /webhook/smart-parking-alert |
| Autenticación | Ninguna en entorno local |

El monitor envía los indicadores consolidados cuando detecta
una transición hacia un nivel que requiere notificación.

## 7. Reglas de negocio

### 7.1. Cálculo de indicadores

Capacidad total:

12 espacios.

Espacios ocupados:

Cantidad de sensores cuyo estado es 1.

Espacios disponibles:

Cantidad de sensores cuyo estado es 0.

Espacios desconocidos:

Cantidad de sensores que todavía no han reportado su estado.

Porcentaje de ocupación:

Ocupación (%) = (Espacios ocupados / Capacidad total) x 100

Invariante del sistema:

Capacidad total = Ocupados + Disponibles + Desconocidos

### 7.2. Clasificación de niveles

| Nivel | Ocupados | Porcentaje aproximado |
|---|---:|---|
| INICIALIZANDO | Información incompleta | No aplica |
| NORMAL | 0 - 6 | 0% - 50% |
| ELEVADO | 7 - 9 | 58.33% - 75% |
| CRITICO | 10 - 11 | 83.33% - 91.67% |
| LLENO | 12 | 100% |

### 7.3. Máquina de estados

```mermaid
stateDiagram-v2
    [*] --> INICIALIZANDO

    INICIALIZANDO --> NORMAL
    INICIALIZANDO --> ELEVADO
    INICIALIZANDO --> CRITICO
    INICIALIZANDO --> LLENO

    NORMAL --> ELEVADO
    ELEVADO --> NORMAL
    ELEVADO --> CRITICO
    CRITICO --> ELEVADO
    CRITICO --> LLENO
    LLENO --> CRITICO
```

El diagrama representa las transiciones habituales cuando
los espacios cambian de estado individualmente.

### 7.4. Política de notificaciones

Se genera una alerta cuando:

- El nuevo nivel es diferente del nivel anterior.
- El nuevo nivel es CRITICO o LLENO.

| Transición | Notificación |
|---|---|
| NORMAL a ELEVADO | No |
| ELEVADO a CRITICO | Sí |
| CRITICO a CRITICO | No |
| CRITICO a LLENO | Sí |
| LLENO a LLENO | No |
| LLENO a CRITICO | Sí |
| CRITICO a ELEVADO | No |

El último nivel se mantiene en memoria durante la ejecución
del monitor.

Este mecanismo evita alertas repetitivas mientras se conserva
el mismo nivel de ocupación.

## 8. Diagramas de secuencia

### 8.1. Procesamiento normal de un evento IoT

```mermaid
sequenceDiagram
    participant S as Simulador
    participant B as Mosquitto
    participant M as Monitor
    participant J as parking.json
    participant D as Dashboard

    S->>B: Publicar evento MQTT
    B->>M: Entregar evento
    M->>M: Validar mensaje
    M->>M: Actualizar estado del sensor
    M->>M: Calcular indicadores
    M->>J: Actualizar estado consolidado
    D->>J: Consultar estado
    J-->>D: Retornar indicadores
    D->>D: Actualizar interfaz
```

### 8.2. Generación automática de una alerta

```mermaid
sequenceDiagram
    participant S as Simulador
    participant B as Mosquitto
    participant M as Monitor
    participant J as parking.json
    participant N as n8n
    participant T as Telegram
    participant U as Responsable

    S->>B: Sensor ocupado
    B->>M: Evento MQTT
    M->>M: Calcular ocupacion
    M->>J: Actualizar indicadores
    M->>M: Detectar nuevo nivel CRITICO
    M->>N: HTTP POST asincrono
    N-->>M: HTTP 200
    N->>N: Evaluar condicion IF
    N->>T: Enviar mensaje
    T->>U: Mostrar notificacion
```

La respuesta HTTP 200 confirma la aceptación de la solicitud
por n8n, pero no garantiza por sí sola la entrega del mensaje
en Telegram.

### 8.3. Indisponibilidad de n8n

```mermaid
sequenceDiagram
    participant B as Mosquitto
    participant M as Monitor
    participant J as parking.json
    participant N as n8n
    participant D as Dashboard

    B->>M: Evento MQTT
    M->>M: Detectar nivel CRITICO
    M->>J: Actualizar indicadores
    M->>N: Intentar enviar alerta
    N--xM: Error de conexion
    M->>M: Controlar excepcion
    B->>M: Nuevo evento MQTT
    M->>J: Actualizar indicadores
    D->>J: Consultar estado
    J-->>D: Retornar indicadores
    D->>D: Actualizar interfaz
```

La indisponibilidad del servicio de automatización no impide
que el monitor continúe procesando eventos MQTT.

Esta característica fue validada mediante la interrupción
controlada del servicio n8n.

## 9. Arquitectura DevOps

```mermaid
flowchart TD
    A["Desarrollador"]
    B["Repositorio GitHub"]
    C["GitHub Actions"]

    A -->|Git push| B
    B --> C

    subgraph CI["Integracion continua"]
        D["Checkout"]
        E["Configurar Python"]
        F["Instalar dependencias"]
        G["Validar sintaxis"]
        H["Ejecutar pytest"]
        I{"Pruebas exitosas"}
        J["Reporte de pruebas"]

        D --> E
        E --> F
        F --> G
        G --> H
        H --> J
        H --> I
    end

    subgraph CD["Entrega continua"]
        K["Docker Build"]
        L["Iniciar contenedor"]
        M["Health Check"]
        N{"Contenedor saludable"}
        O["Publicar imagen en GHCR"]

        K --> L
        L --> M
        M --> N
        N -->|Si, publicacion habilitada| O
    end

    C --> D
    I -->|Si| K
    I -->|No| P["Pipeline fallido"]
    N -->|No| P
```

### 9.1. Integración continua

El pipeline automatiza:

- Descarga del código fuente.
- Preparación del entorno Python.
- Instalación de dependencias.
- Validación de sintaxis.
- Ejecución de pruebas unitarias.
- Generación de evidencias de pruebas.

### 9.2. Entrega continua

Después de superar las pruebas unitarias, el pipeline realiza:

- Construcción de la imagen Docker.
- Ejecución temporal del contenedor.
- Validación del endpoint de salud.
- Publicación de la imagen en GHCR cuando corresponde.

### 9.3. Estrategia de versionamiento

Se utilizan dos referencias para la imagen Docker:

| Etiqueta | Finalidad |
|---|---|
| latest | Última imagen publicada |
| SHA del commit | Identificación de una versión específica |

Imagen del proyecto:

`ghcr.io/jcgonzales86/smart-parking-tic:latest`

### 9.4. Alcance de la contenerización

La imagen Docker contiene el dashboard Streamlit.

No incluye:

- Broker Mosquitto.
- Simulador IoT.
- Monitor Python.
- Servicio n8n.

La entrega continua se realiza mediante la publicación de la
imagen en GHCR.

No se implementó un despliegue permanente en producción.

## 10. Atributos de calidad

| Atributo | Implementación |
|---|---|
| Mantenibilidad | Separación de componentes y pruebas unitarias |
| Interoperabilidad | MQTT, HTTP y JSON |
| Usabilidad | Dashboard visual e indicadores de ocupación |
| Fiabilidad | Control de excepciones y validación de eventos |
| Portabilidad | Dependencias versionadas e imagen Docker |
| Seguridad | Exclusión de credenciales del repositorio |
| Trazabilidad | Commits, ejecuciones CI/CD y registros de eventos |
| Disponibilidad parcial | Continuidad del monitoreo ante fallos de n8n |

Los atributos descritos corresponden a mecanismos incorporados
en el prototipo y no representan una certificación formal.

## 11. Decisiones de arquitectura

### ADR-001: Uso de MQTT

Decisión:

Utilizar MQTT para la comunicación de eventos IoT.

Justificación:

Permite una comunicación ligera mediante el modelo
publicación-suscripción y reduce el acoplamiento entre
el simulador y el monitor.

### ADR-002: Simulación de sensores

Decisión:

Implementar sensores virtuales mediante Python.

Justificación:

Permite validar el comportamiento del sistema sin adquirir
dispositivos físicos durante el desarrollo académico.

### ADR-003: Almacenamiento mediante JSON

Decisión:

Utilizar un archivo JSON para el estado consolidado.

Justificación:

Reduce la complejidad de infraestructura y permite compartir
información entre el monitor y el dashboard.

Consecuencia:

No se dispone de almacenamiento histórico ni de capacidades
avanzadas de consulta.

### ADR-004: Uso de Streamlit

Decisión:

Implementar el dashboard mediante Streamlit.

Justificación:

Facilita la construcción de interfaces visuales utilizando
Python y reduce el esfuerzo de desarrollo frontend.

### ADR-005: Automatización mediante n8n

Decisión:

Utilizar n8n para gestionar las notificaciones.

Justificación:

Separa la lógica de automatización del procesamiento IoT y
facilita la integración con servicios externos.

### ADR-006: Construcción Docker en GitHub Actions

Decisión:

Realizar la construcción y validación Docker en runners
administrados por GitHub Actions.

Justificación:

Evita instalar Docker y WSL en el equipo de desarrollo y
permite reproducir automáticamente la construcción.

### ADR-007: Procesamiento asíncrono de alertas

Decisión:

Separar el envío HTTP de alertas del procesamiento MQTT.

Justificación:

Reduce el impacto de errores o demoras de n8n sobre el
procesamiento de eventos del estacionamiento.

Consecuencia:

No se garantiza la recuperación de notificaciones perdidas
durante una interrupción del servicio.

## 12. Seguridad

La solución considera las siguientes medidas:

- Exclusión del archivo `.env` mediante `.gitignore`.
- Distribución de una plantilla `.env.example`.
- Almacenamiento de credenciales Telegram en n8n.
- Sanitización del workflow exportado.
- Acceso privado al repositorio GitHub.
- Acceso privado a las imágenes publicadas en GHCR.
- Uso local del webhook sin autenticación.

Para un entorno productivo se recomienda incorporar:

- Autenticación MQTT.
- Cifrado TLS.
- Autenticación del webhook.
- Gestión centralizada de secretos.
- Control de acceso al dashboard.

## 13. Limitaciones técnicas

- Los sensores son virtuales.
- La capacidad se encuentra definida en 12 espacios.
- No existe una base de datos histórica.
- El estado de ocupación depende del archivo JSON.
- No se dispone de alta disponibilidad del broker.
- No existe una cola persistente de alertas.
- No se recuperan automáticamente las alertas fallidas.
- El último nivel de alerta se conserva en memoria.
- La imagen Docker contiene únicamente el dashboard.
- No existe un despliegue permanente en producción.

## 14. Evolución propuesta

```mermaid
flowchart LR
    A["Prototipo actual"]
    B["Sensores fisicos"]
    C["Base de datos historica"]
    D["Cola persistente de alertas"]
    E["Seguridad y autenticacion"]
    F["Despliegue cloud"]

    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
```

Las mejoras propuestas corresponden a una evolución futura
y no forman parte del alcance implementado.

## 15. Documentación relacionada

- [README principal](../README.md)
- [Guía de automatización](../automation/README.md)
- [Workflow n8n](../automation/smart-parking-alert.json)
- [Pipeline CI/CD](../.github/workflows/ci-cd.yml)

---

**Proyecto:** Smart Parking TIC

**Documento:** Arquitectura técnica

**Versión:** 1.0

**Universidad:** Universidad Tecnológica del Perú

**Curso:** Herramientas de Desarrollo Profesional - TIC

**Año:** 2026
