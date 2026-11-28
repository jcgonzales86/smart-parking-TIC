# Smart Parking TIC - Automatización de alertas

## 1. Descripción

Este módulo implementa la automatización de notificaciones del sistema
Smart Parking TIC mediante n8n y Telegram.

Su objetivo es informar oportunamente al responsable del estacionamiento
cuando la ocupación alcanza un nivel crítico o la capacidad máxima,
permitiendo tomar decisiones sobre el ingreso de nuevos vehículos.

## 2. Tecnologías utilizadas

| Tecnología | Función |
|---|---|
| n8n | Automatización de procesos |
| Telegram Bot API | Envío de notificaciones |
| HTTP Webhook | Recepción de eventos |
| JSON | Intercambio de información |
| Python | Procesamiento y generación de alertas |

## 3. Arquitectura de la automatización

```mermaid
flowchart TD
    A[Monitor Python] -->|HTTP POST - JSON| B[Webhook n8n]
    B --> C{Nivel CRITICO o LLENO}
    C -->|Sí| D[Enviar mensaje Telegram]
    C -->|No| E[Finalizar ejecución]
    D --> F[Responsable del estacionamiento]
```

El workflow está compuesto por tres nodos:

- **Webhook:** recibe las solicitudes HTTP POST del monitor Python.
- **IF:** evalúa si el nivel de ocupación es CRITICO o LLENO.
- **Telegram:** genera y envía una notificación dinámica.

## 4. Requisitos previos

- Node.js y npm instalados.
- n8n instalado y disponible en el puerto 5678.
- Una cuenta de Telegram.
- Un bot de Telegram creado mediante BotFather.
- Token de acceso del bot.
- Chat ID del destinatario.
- Conexión a Internet para acceder a Telegram.

## 5. Instalación y ejecución de n8n

Para instalar n8n mediante npm:

```powershell
npm install -g n8n
```

Iniciar el servicio:

```powershell
n8n start
```

Acceder a la interfaz web:

http://localhost:5678

Verificar la disponibilidad del servicio:

```powershell
Test-NetConnection 127.0.0.1 -Port 5678
```

El resultado esperado es `TcpTestSucceeded : True`.

## 6. Importación del workflow

1. Ingresar a la interfaz web de n8n.
2. Crear un nuevo workflow.
3. Seleccionar la opción Import from File.
4. Seleccionar el archivo `smart-parking-alert.json`.
5. Verificar que los tres nodos estén correctamente conectados.
6. Configurar las credenciales de Telegram.
7. Guardar y publicar el workflow.

El archivo se distribuye sin credenciales personales y con el workflow
inactivo para facilitar su configuración segura.

Si ya existe un workflow publicado con la misma ruta de webhook,
no publicar una segunda copia simultáneamente.

## 7. Configuración de Telegram

### 7.1. Creación del bot

1. Buscar @BotFather en Telegram.
2. Ejecutar el comando `/newbot`.
3. Asignar un nombre y un nombre de usuario al bot.
4. Guardar el token generado en un lugar seguro.
5. Abrir una conversación con el nuevo bot.
6. Enviar el comando `/start`.

### 7.2. Obtener el Chat ID

Desde PowerShell:

```powershell
$token = Read-Host "Ingrese el token del bot" -AsSecureString
$plainToken = [System.Net.NetworkCredential]::new("", $token).Password

try {
    $response = Invoke-RestMethod `
        -Uri "https://api.telegram.org/bot$plainToken/getUpdates"

    $response.result | ForEach-Object {
        $_.message.chat.id
    }
}
finally {
    Remove-Variable token, plainToken -ErrorAction SilentlyContinue
}
```

Identificar el Chat ID correspondiente al destinatario.

Si no aparecen resultados, enviar un nuevo mensaje al bot y volver
a ejecutar la consulta.

### 7.3. Configuración del nodo Telegram

Abrir el nodo `Send a text message` del workflow y realizar lo siguiente:

1. Crear una nueva credencial de tipo Telegram API.
2. Ingresar el token generado por BotFather.
3. Guardar la credencial.
4. Seleccionar la credencial creada.
5. Reemplazar `REEMPLAZAR_CHAT_ID` por el Chat ID obtenido.
6. Mantener la expresión dinámica del mensaje.
7. Guardar los cambios.

## 8. Configuración del webhook

| Parámetro | Valor |
|---|---|
| HTTP Method | POST |
| Path | smart-parking-alert |
| Authentication | None |
| Respond | Immediately |
| Content-Type | application/json |

URL de producción:

```text
http://localhost:5678/webhook/smart-parking-alert
```

Configurar la siguiente variable en el archivo `.env` ubicado
en la raíz del proyecto Smart Parking TIC:

```env
N8N_WEBHOOK_URL=http://localhost:5678/webhook/smart-parking-alert
```

Si n8n se ejecuta en otro servidor, actualizar la URL correspondiente.

El workflow debe estar publicado para utilizar la URL de producción.

## 9. Reglas de negocio

El estacionamiento cuenta con 12 espacios distribuidos en dos zonas.

| Nivel | Espacios ocupados | Alerta Telegram |
|---|---:|---|
| INICIALIZANDO | Estado de sensores incompleto | No |
| NORMAL | 0 a 6 | No |
| ELEVADO | 7 a 9 | No |
| CRITICO | 10 a 11 | Sí |
| LLENO | 12 | Sí |

El monitor Python controla las transiciones entre niveles y evita
el envío repetitivo de alertas mientras se mantiene el mismo nivel.

El workflow de n8n realiza una segunda validación del nivel recibido,
permitiendo únicamente las alertas CRITICO y LLENO.

### Comportamiento de las transiciones

| Nivel anterior | Nuevo nivel | Notificación |
|---|---|---|
| NORMAL | ELEVADO | No |
| ELEVADO | CRITICO | Sí |
| CRITICO | CRITICO | No |
| CRITICO | LLENO | Sí |
| LLENO | LLENO | No |
| LLENO | CRITICO | Sí |
| CRITICO | ELEVADO | No |

La prevención de notificaciones duplicadas se realiza en el monitor
Python, no directamente en el workflow de n8n.

## 10. Prueba manual del webhook

Ejecutar el siguiente comando desde PowerShell con n8n iniciado
y el workflow publicado:

```powershell
$body = @{
    capacidad_total       = 12
    ocupados              = 10
    disponibles           = 2
    desconocidos          = 0
    porcentaje_ocupacion  = 83.33
    zona_a_disponibles    = 0
    zona_b_disponibles    = 2
    nivel                 = "CRITICO"
    ultima_actualizacion  = (Get-Date -Format "yyyy-MM-ddTHH:mm:ss")
} | ConvertTo-Json

Invoke-RestMethod `
    -Uri "http://localhost:5678/webhook/smart-parking-alert" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body
```

### Resultado esperado

El bot de Telegram debe enviar un mensaje similar al siguiente:

```text
SMART PARKING TIC
ALERTA DE OCUPACIÓN

Nivel: CRITICO

Ocupados: 10/12
Disponibles: 2
Ocupación: 83.33%

DISTRIBUCIÓN POR ZONAS
Zona A: 0 disponibles
Zona B: 2 disponibles

Monitorear el ingreso de nuevos vehículos.

Fecha: [fecha y hora del evento]

Smart Parking | Monitoreo IoT
```

La prueba directa del webhook valida la automatización de n8n,
pero no la prevención de duplicados ni la actualización del dashboard,
ya que no pasa por el monitor Python.

Una respuesta HTTP 200 indica que n8n aceptó la solicitud.
La entrega efectiva debe verificarse en Telegram y en el historial
de ejecuciones de n8n.

## 11. Pruebas de integración

Las siguientes pruebas fueron ejecutadas satisfactoriamente
el 27 de noviembre de 2026.

| ID | Caso de prueba | Resultado |
|---|---|---|
| CP01 | Transición ELEVADO a CRITICO | Aprobado |
| CP02 | Prevención de alertas duplicadas | Aprobado |
| CP03 | Transición CRITICO a LLENO | Aprobado |
| CP04 | Transición LLENO a CRITICO | Aprobado |
| CP05 | Transición CRITICO a ELEVADO | Aprobado |
| CP06 | Indisponibilidad de n8n | Aprobado |
| CP07 | Recuperación del servicio n8n | Aprobado |

**Resultado: 7 de 7 pruebas aprobadas.**

También se verificó el funcionamiento automático de la solución
mediante el simulador de sensores IoT.

## 12. Tolerancia a fallos

Si n8n no se encuentra disponible, el monitor Python controla
la excepción de comunicación y continúa procesando los eventos MQTT.

Los indicadores de ocupación y el dashboard permanecen operativos,
aunque las notificaciones no puedan enviarse temporalmente.

Al restablecer n8n, las nuevas transiciones de alerta pueden generar
notificaciones sin reiniciar el monitor ni el dashboard.

### Limitaciones

- No se dispone de una cola persistente de notificaciones.
- No existen reintentos automáticos programados.
- Las alertas perdidas durante una interrupción no se recuperan.
- El último nivel de alerta se mantiene en memoria.

## 13. Seguridad

- No almacenar tokens de Telegram en el código fuente.
- No publicar credenciales ni Chat ID personales en GitHub.
- Configurar las credenciales directamente en n8n.
- Mantener el archivo `.env` excluido del control de versiones.
- No exponer el webhook sin autenticación a Internet.
- Utilizar HTTPS y autenticación para implementaciones productivas.

La configuración sin autenticación corresponde únicamente
al entorno local del prototipo académico.

## 14. Solución de problemas

| Problema | Posible solución |
|---|---|
| Error HTTP 404 | Verificar que el workflow esté publicado y la ruta sea correcta |
| Error de conexión | Verificar que n8n esté iniciado y el puerto 5678 disponible |
| Error de credenciales | Revisar el token configurado en n8n |
| Chat not found | Verificar el Chat ID e iniciar una conversación con el bot |
| HTTP 200 sin mensaje | Revisar el nivel recibido y las ejecuciones de n8n |
| Alertas repetidas en pruebas HTTP | Utilizar el monitor para validar el control de transiciones |

## 15. Mejoras futuras

- Implementar autenticación del webhook.
- Incorporar una cola persistente de notificaciones.
- Implementar políticas de reintentos.
- Registrar un historial de alertas.
- Incorporar mecanismos adicionales de notificación.
- Implementar monitoreo de disponibilidad de servicios.

---

**Proyecto:** Smart Parking TIC

**Curso:** Herramientas de Desarrollo Profesional - TIC

**Universidad:** Universidad Tecnológica del Perú (UTP)

**Año:** 2026
