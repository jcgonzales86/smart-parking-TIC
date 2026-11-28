# Smart Parking TIC - Pruebas y validación

**Versión:** 1.0  
**Universidad:** Universidad Tecnológica del Perú (UTP)  
**Curso:** Herramientas de Desarrollo Profesional - TIC  
**Fecha de validación:** 27 de noviembre de 2026

## 1. Introducción

Este documento consolida las pruebas realizadas sobre el prototipo Smart Parking TIC, que integra IoT, automatización de procesos y prácticas DevOps. Se verifica el procesamiento de eventos, el cálculo de indicadores, las reglas de notificación, la continuidad del monitoreo ante fallos de n8n y la entrega automatizada de la imagen Docker del dashboard.

## 2. Objetivos de las pruebas

- Verificar la clasificación de los niveles de ocupación y el cálculo de indicadores.
- Comprobar la comunicación entre sensores simulados, Mosquitto, monitor y dashboard.
- Validar las alertas de Telegram y la prevención de notificaciones repetitivas.
- Comprobar la continuidad del monitoreo ante la indisponibilidad de n8n y su recuperación.
- Automatizar las pruebas unitarias y validar la construcción y publicación del contenedor.

## 3. Entorno de pruebas

| Componente | Configuración |
|---|---|
| Entorno local | Windows, PowerShell y Visual Studio Code |
| Python | 3.13.7 |
| pytest | 9.2.0 |
| Broker MQTT | Eclipse Mosquitto, puerto 1883 |
| Cliente MQTT | MQTTX, QoS 1 |
| Dashboard | Streamlit, puerto 8501 |
| Automatización | n8n, puerto 5678 |
| Notificaciones | Telegram Bot API |
| Capacidad | 12 espacios, 6 por zona |
| Simulación | Eventos automáticos cada 5 segundos |
| CI/CD | GitHub Actions, Ubuntu 24.04 |
| Contenedor | Python 3.13.7-slim, dashboard Streamlit |
| Registro | GitHub Container Registry (GHCR) |

## 4. Estrategia de pruebas

| Tipo | Técnica | Ejecución |
|---|---|---|
| Unitaria | Validación de funciones y valores límite | Automatizada con pytest |
| Integración | Publicación controlada de eventos MQTT | Manual con MQTTX |
| Integral | Simulación de operación normal | Automática, observación manual |
| Tolerancia a fallos | Interrupción y recuperación de n8n | Manual |
| CI/CD | Pruebas, construcción, health check y publicación | Automatizada en GitHub Actions |

## 5. Pruebas unitarias

### 5.1. Ejecución

Desde la raíz del proyecto:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pytest tests/ -v
```

Resultado observado en la terminal:

```text
collected 20 items
20 passed in 6.56s
```

### 5.2. Clasificación de niveles de ocupación

Archivo: `tests/test_ocupacion.py`.

| ID | Caso | Entrada: ocupados | Resultado esperado | Resultado |
|---|---|---:|---|---|
| UT01 | NORMAL mínimo | 0 | NORMAL | Aprobado |
| UT02 | NORMAL máximo | 6 | NORMAL | Aprobado |
| UT03 | ELEVADO mínimo | 7 | ELEVADO | Aprobado |
| UT04 | ELEVADO máximo | 9 | ELEVADO | Aprobado |
| UT05 | CRITICO mínimo | 10 | CRITICO | Aprobado |
| UT06 | CRITICO máximo | 11 | CRITICO | Aprobado |
| UT07 | LLENO | 12 | LLENO | Aprobado |

### 5.3. Indicadores de ocupación

Archivo: `tests/test_indicadores.py`.

| ID | Caso | Resultado esperado | Resultado |
|---|---|---|---|
| UT08 | Capacidad total | Capacidad de 12 espacios | Aprobado |
| UT09 | Espacios disponibles | Conteo correcto de espacios libres | Aprobado |
| UT10 | Porcentaje de ocupación | Cálculo correcto respecto a la capacidad total | Aprobado |
| UT11 | Disponibilidad zona A | Conteo correcto de espacios libres de A | Aprobado |
| UT12 | Disponibilidad zona B | Conteo correcto de espacios libres de B | Aprobado |
| UT13 | Sensores sin inicializar | Tratamiento correcto de sensores sin información | Aprobado |

Regla de consistencia: capacidad total = ocupados + disponibles + desconocidos.

### 5.4. Reglas de notificación

Archivo: `tests/test_notificaciones.py`.

| ID | Nivel anterior | Nuevo nivel | Resultado esperado | Resultado |
|---|---|---|---|---|
| UT14 | NORMAL | ELEVADO | No notificar | Aprobado |
| UT15 | ELEVADO | CRITICO | Notificar | Aprobado |
| UT16 | CRITICO | CRITICO | No notificar | Aprobado |
| UT17 | CRITICO | LLENO | Notificar | Aprobado |
| UT18 | LLENO | LLENO | No notificar | Aprobado |
| UT19 | LLENO | CRITICO | Notificar | Aprobado |
| UT20 | CRITICO | ELEVADO | No notificar | Aprobado |

### 5.5. Resumen de pruebas unitarias

| Categoría | Ejecutadas | Aprobadas | Fallidas |
|---|---:|---:|---:|
| Niveles de ocupación | 7 | 7 | 0 |
| Indicadores | 6 | 6 | 0 |
| Notificaciones | 7 | 7 | 0 |
| **Total** | **20** | **20** | **0** |

Tasa de aprobación: **100%**. Tiempo observado: **6.56 segundos**.

Los resultados corresponden a la ejecución registrada en la terminal. No se dispone de una medición de cobertura de código; los valores concretos de las entradas de UT08 a UT13 no se reproducen aquí porque no se han inspeccionado sus archivos fuente para este documento.

## 6. Pruebas de integración

### 6.1. Preparación

1. Iniciar Mosquitto y n8n; verificar que el workflow esté publicado.
2. Ejecutar `python monitor.py` y `streamlit run app.py` en terminales independientes.
3. Detener el simulador para evitar interferencias durante las publicaciones controladas.
4. Conectar MQTTX a `127.0.0.1:1883`.
5. Consultar `data/parking.json` para identificar el estado inicial de cada espacio.
6. Publicar en el topic correspondiente al sensor que se desea modificar.
7. Verificar la consola del monitor, el dashboard y Telegram.

Ejemplo de publicación MQTT en `smartparking/sensors/B03`, QoS 1:

```json
{
  "sensor_id": "B03",
  "zona": "B",
  "ocupado": 1,
  "estado": "OCUPADO",
  "timestamp": "2026-11-27T21:35:49"
}
```

Para reproducir la prueba, utilizar una fecha y hora actuales y ajustar el estado inicial de los sensores según el escenario. El timestamp mostrado pertenece al ejemplo histórico.

### 6.2. Matriz de resultados

| ID | Escenario | Resultado esperado | Resultado obtenido | Estado |
|---|---|---|---|---|
| CP01 | ELEVADO → CRITICO (9 → 10) | Actualizar indicadores y enviar alerta | 10 ocupados, 2 libres, 83.33%; alerta recibida | Aprobado |
| CP02 | CRITICO → CRITICO (10 → 11) | Actualizar indicadores sin nueva alerta | 11 ocupados, 1 libre, 91.67%; sin notificación adicional | Aprobado |
| CP03 | CRITICO → LLENO (11 → 12) | Notificar capacidad máxima | 12 ocupados, 0 libres, 100%; alerta recibida | Aprobado |
| CP04 | LLENO → CRITICO (12 → 11) | Notificar nuevo nivel CRITICO | 11 ocupados, 1 libre; alerta recibida | Aprobado |
| CP05 | CRITICO → ELEVADO (10 → 9) | Actualizar estado sin notificar | 9 ocupados, 3 libres, 75%; sin nueva alerta | Aprobado |
| CP06 | n8n indisponible | Controlar error y continuar monitoreo | Error de conexión registrado; dashboard siguió actualizándose | Aprobado |
| CP07 | Recuperación de n8n | Enviar alertas de nuevas transiciones | Webhook HTTP 200 y alerta LLENO recibida | Aprobado |

### 6.3. Evidencias de ejecución

| Caso | Hora registrada | Evidencia observada |
|---|---|---|
| CP01 | 21:35:49 | Evento B03 ocupado; ELEVADO → CRITICO; HTTP 200 y Telegram |
| CP02 | 21:37:47 | Evento B04 ocupado; nivel CRITICO sin cambio; sin alerta |
| CP03 | 21:39:07 | Evento B05 ocupado; CRITICO → LLENO; HTTP 200 y Telegram |
| CP04 | 21:40:32 | Evento B05 libre; LLENO → CRITICO; HTTP 200 y Telegram |
| CP05 | 21:45:17 | Evento B03 libre; CRITICO → ELEVADO; sin nueva alerta |
| CP06 | 21:48:26 y 21:50:03 | Dashboard con 10 y luego 11 ocupados; conexión a n8n rechazada |
| CP07 | 21:53:13 | Evento B05 ocupado; CRITICO → LLENO; HTTP 200 y Telegram |

Fecha de las evidencias: 27/11/2026.

### 6.4. Tolerancia a fallos y recuperación

Durante CP06 se detuvo n8n y se comprobó la indisponibilidad del puerto 5678:

```powershell
Test-NetConnection 127.0.0.1 -Port 5678
```

Resultado: `TcpTestSucceeded : False`.

El monitor registró un error HTTP de conexión (WinError 10061) al intentar notificar el nivel CRITICO. El procesamiento MQTT y la actualización del archivo JSON continuaron. El dashboard pasó de 10 a 11 espacios ocupados.

En CP07 se reinició n8n y se verificó `TcpTestSucceeded : True`. Al ocupar B05 se alcanzó el nivel LLENO, el webhook respondió HTTP 200 y Telegram recibió la notificación correspondiente.

```mermaid
flowchart TD
    A[Evento MQTT] --> B[Monitor actualiza JSON]
    B --> C[Dashboard actualizado]
    B --> D[Intento de notificación]
    D --> E{n8n disponible}
    E -->|Sí| F[Procesar alerta en n8n]
    F --> G[Telegram]
    E -->|No| H[Registrar error]
    H --> I[Continuar monitoreo]
```

La recuperación se verificó para una nueva transición. No se comprobó ni se garantiza la recuperación de alertas perdidas durante la interrupción. HTTP 200 confirma la aceptación del webhook, no la entrega efectiva por Telegram; esta última se comprobó visualmente.

## 7. Validación integral

Después de las pruebas controladas, se reanudó el simulador automático. Se observó el funcionamiento coordinado de los componentes sin publicaciones manuales.

| Criterio | Resultado observado |
|---|---|
| Generación de eventos IoT | Correcto |
| Comunicación MQTT | Correcto |
| Procesamiento de eventos | Correcto |
| Actualización de indicadores y mapa | Correcto |
| Automatización n8n | Correcto |
| Recepción de alertas Telegram | Correcto |
| Indicador de datos actualizados | Correcto durante la validación final |
| Estabilidad durante la observación | Sin errores reportados por el operador |

Durante algunas pruebas manuales, el dashboard mostró `DATOS DESACTUALIZADOS` al transcurrir tiempo sin nuevos eventos. Al publicar nuevos mensajes se observó la actualización del estado. Esto es coherente con el indicador de vigencia de datos y no implica por sí solo una caída del dashboard.

No se dispone de un registro cronometrado independiente de la duración exacta de la validación integral ni de pruebas prolongadas de carga.

## 8. Validación DevOps y CI/CD

### 8.1. Flujo automatizado

Archivo: `.github/workflows/ci-cd.yml`.

```mermaid
flowchart LR
    A[Git push] --> B[GitHub Actions]
    B --> C[Pruebas Python]
    C --> D{Aprobadas}
    D -->|Sí| E[Docker Build]
    D -->|No| F[Pipeline fallido]
    E --> G[Health Check]
    G --> H{Salud correcta}
    H -->|Sí, publicación habilitada| I[GHCR]
    H -->|No| F
```

### 8.2. Historial de ejecuciones verificadas

| Ejecución | Descripción | Estado | Duración total |
|---|---|---|---|
| #1 | Implementación inicial del pipeline | Fallido | 9 s |
| #2 | Corrección de compatibilidad del runner | Exitoso | 1 min 26 s |
| #4 | Publicación automatizada en GHCR | Exitoso | 1 min 37 s |
| #5 | Incorporación del workflow n8n y su guía | Exitoso | 1 min 58 s |
| #6 | Actualización del README y plantilla de entorno | Exitoso | 1 min 45 s |

La ejecución #1 falló porque Python 3.13.7 x64 no estaba disponible para el runner Ubuntu 26.04 utilizado. Se corrigió fijando Ubuntu 24.04. La ejecución #2 confirmó el éxito de las pruebas Python y de la construcción y validación Docker. No se incluye la ejecución #3 porque no se dispone aquí de su resultado verificable.

### 8.3. Última ejecución documentada (#6)

Commit: `d2568e6`.

| Job | Resultado | Duración |
|---|---|---|
| CI - Python Tests | Exitoso | 35 s |
| Docker - Build, Test and Publish | Exitoso | 1 min 4 s |

Se registró un artefacto en la ejecución. El pipeline completó ambos jobs satisfactoriamente.

### 8.4. Validación del contenedor

El pipeline construye una imagen del dashboard, inicia un contenedor temporal y comprueba el endpoint de salud de Streamlit:

```text
http://localhost:8501/_stcore/health
```

La publicación en GHCR se verificó mediante la página del paquete privado:

```text
ghcr.io/jcgonzales86/smart-parking-tic:latest
```

También se observó una etiqueta basada en el SHA del commit en la ejecución #4.

El health check comprueba la disponibilidad del servicio Streamlit. No constituye una prueba de integración de todos los componentes dentro del contenedor. La imagen contiene únicamente el dashboard; Mosquitto, monitor, simulador y n8n se ejecutan por separado. No se realizó un despliegue permanente en producción.

## 9. Consolidación de resultados

| Tipo | Ejecutadas | Aprobadas | Fallidas | Aprobación |
|---|---:|---:|---:|---:|
| Unitarias | 20 | 20 | 0 | 100% |
| Integración | 7 | 7 | 0 | 100% |
| **Total** | **27** | **27** | **0** | **100%** |

Tasa de aprobación = (27 / 27) × 100 = 100%.

La validación integral y las ejecuciones CI/CD se reportan por separado para evitar contabilizar nuevamente las pruebas unitarias ejecutadas por el pipeline. El fallo inicial de CI/CD se conserva en el historial como incidencia corregida.

## 10. Evidencias para el informe final

Se recomienda incorporar las capturas reales de las siguientes actividades al informe académico:

| Referencia propuesta | Evidencia |
|---|---|
| EV01 | Terminal pytest: 20 passed in 6.56s |
| EV02 | MQTTX: topic y publicación de eventos |
| EV03 | Dashboard con 10 ocupados y alerta CRITICO en Telegram |
| EV04 | Dashboard con 11 ocupados sin alerta duplicada |
| EV05 | Dashboard con 12 ocupados y alerta LLENO |
| EV06 | Recuperación de un espacio y nueva alerta CRITICO |
| EV07 | Transición a ELEVADO sin notificación |
| EV08 | Puerto 5678 indisponible, error controlado y dashboard operativo |
| EV09 | Recuperación de n8n y alerta LLENO recibida |
| EV10 | Dashboard con indicador DATOS ACTUALIZADOS |
| EV11 | Pipeline inicial fallido y ejecución corregida |
| EV12 | Pipeline #6 exitoso |
| EV13 | Imagen publicada en GHCR |

Estas referencias son un índice propuesto para organizar las capturas existentes. No corresponden a archivos de imagen adjuntos a este documento. Ocultar tokens, credenciales y otros datos personales antes de publicar evidencias.

## 11. Limitaciones y pruebas pendientes

- No se ha medido cobertura de código, latencia de extremo a extremo ni rendimiento bajo carga.
- No se han utilizado sensores físicos.
- No se han realizado pruebas prolongadas de disponibilidad, seguridad o recuperación ante fallos del broker MQTT.
- No existe una cola persistente ni recuperación automática de alertas fallidas.
- La importación del workflow sanitizado en una instancia independiente de n8n sigue pendiente de validación.
- La ejecución opcional del dashboard Docker con datos reales montados mediante volumen no se ha validado de extremo a extremo.
- Los resultados no acreditan calidad productiva ni ausencia total de defectos.

## 12. Conclusiones

El prototipo superó las 20 pruebas unitarias y los 7 escenarios de integración documentados. Se comprobó la comunicación MQTT, el cálculo de indicadores, la actualización del dashboard y la automatización de alertas CRITICO y LLENO. El monitor continuó funcionando ante la indisponibilidad de n8n y volvió a enviar notificaciones de nuevas transiciones después de recuperar el servicio.

La integración y entrega continua permitieron automatizar las pruebas, construir y validar la imagen Docker del dashboard y publicarla en GHCR. Los resultados respaldan la viabilidad funcional del prototipo académico dentro del alcance evaluado.

## 13. Documentación relacionada

- [README principal](../README.md)
- [Arquitectura técnica](arquitectura.md)
- [Guía de automatización](../automation/README.md)
- [Pruebas unitarias](../tests/)
- [Pipeline CI/CD](../.github/workflows/ci-cd.yml)
