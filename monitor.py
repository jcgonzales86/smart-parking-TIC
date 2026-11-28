
import os
import json
from concurrent.futures import ThreadPoolExecutor

import requests
from pathlib import Path
from datetime import datetime

import paho.mqtt.client as mqtt
from dotenv import load_dotenv


# Configuración
load_dotenv()

MQTT_HOST = os.getenv("MQTT_HOST", "127.0.0.1")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "smartparking/sensors")

CLIENT_ID = os.getenv(
    "MQTT_MONITOR_CLIENT_ID",
    "smart-parking-monitor"
)

DATA_FILE = Path(os.getenv(
    "PARKING_DATA_FILE",
    "data/parking.json"
))

# Automatización n8n
N8N_WEBHOOK_URL = os.getenv(
    "N8N_WEBHOOK_URL",
    "http://localhost:5678/webhook/smart-parking-alert"
)
NIVELES_ALERTA = {"CRITICO", "LLENO"}
ultimo_nivel = "INICIALIZANDO"


def enviar_alerta(resumen):
    try:
        respuesta = requests.post(
            N8N_WEBHOOK_URL, json=resumen, timeout=(3, 5)
        )
        respuesta.raise_for_status()
        print(f"[N8N] Webhook aceptado: {resumen['nivel']} (HTTP {respuesta.status_code})")
    except requests.RequestException as error:
        print(f"[N8N] Error enviando alerta {resumen['nivel']}: {error}")


def evaluar_alerta(resumen, executor):
    global ultimo_nivel
    nivel = resumen["nivel"]
    anterior = ultimo_nivel
    ultimo_nivel = nivel

    if nivel != anterior:
        print(f"[ALERTA] Cambio de nivel: {anterior} -> {nivel}")
        if nivel in NIVELES_ALERTA:
            executor.submit(enviar_alerta, resumen)


# Estado inicial desconocido de los sensores
ESPACIOS = {
    f"{zona}{numero:02d}": None
    for zona in ["A", "B"]
    for numero in range(1, 7)
}


# Determinar nivel de ocupación
def obtener_nivel(ocupados):
    if ocupados == 12:
        return "LLENO"
    elif ocupados >= 10:
        return "CRITICO"
    elif ocupados >= 7:
        return "ELEVADO"
    else:
        return "NORMAL"


# Calcular indicadores
def calcular_resumen():
    total = len(ESPACIOS)
    ocupados = sum(v == 1 for v in ESPACIOS.values())
    libres = sum(v == 0 for v in ESPACIOS.values())
    desconocidos = sum(v is None for v in ESPACIOS.values())

    zona_a_libres = sum(
        v == 0
        for k, v in ESPACIOS.items()
        if k.startswith("A")
    )

    zona_b_libres = sum(
        v == 0
        for k, v in ESPACIOS.items()
        if k.startswith("B")
    )

    return {
        "capacidad_total": total,
        "ocupados": ocupados,
        "disponibles": libres,
        "desconocidos": desconocidos,
        "porcentaje_ocupacion": round(
            ocupados / total * 100, 2
        ) if desconocidos == 0 else None,
        "zona_a_disponibles": zona_a_libres,
        "zona_b_disponibles": zona_b_libres,
        "nivel": obtener_nivel(ocupados)
        if desconocidos == 0 else "INICIALIZANDO",
        "ultima_actualizacion": datetime.now().isoformat(
            timespec="seconds"
        ),
        "espacios": ESPACIOS.copy()
    }


# Guardar estado en archivo JSON
def guardar_estado(resumen):
    DATA_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    temporal = DATA_FILE.with_suffix(".tmp")

    with temporal.open("w", encoding="utf-8") as archivo:
        json.dump(
            resumen,
            archivo,
            indent=4,
            ensure_ascii=False
        )

    temporal.replace(DATA_FILE)


# Mostrar indicadores en consola
def mostrar_resumen(resumen):
    print("-" * 45)
    print(f"Capacidad total : {resumen['capacidad_total']}")
    print(f"Ocupados        : {resumen['ocupados']}")
    print(f"Disponibles     : {resumen['disponibles']}")
    print(f"Sin datos       : {resumen['desconocidos']}")

    porcentaje = resumen["porcentaje_ocupacion"]

    if porcentaje is not None:
        print(f"Ocupacion       : {porcentaje:.2f}%")
    else:
        print("Ocupacion       : Pendiente")

    print(f"Zona A libres   : {resumen['zona_a_disponibles']}")
    print(f"Zona B libres   : {resumen['zona_b_disponibles']}")
    print(f"Nivel           : {resumen['nivel']}")
    print("-" * 45)


# Conexión MQTT
def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("[MQTT] Monitor conectado a Mosquitto")

        topic = f"{MQTT_TOPIC}/+"

        client.subscribe(topic, qos=1)

        print(f"[MQTT] Suscrito a: {topic}")
    else:
        print(f"[MQTT] Error de conexion: {reason_code}")


# Recepción de eventos
def on_message(client, userdata, message):
    try:
        evento = json.loads(
            message.payload.decode("utf-8")
        )

        sensor = evento["sensor_id"]
        ocupado = evento["ocupado"]

        # Validar sensor
        if sensor not in ESPACIOS:
            print(f"[ERROR] Sensor desconocido: {sensor}")
            return

        # Validar estado
        if type(ocupado) is not int or ocupado not in (0, 1):
            print("[ERROR] Estado de sensor invalido")
            return

        # Validar tópico
        if message.topic != f"{MQTT_TOPIC}/{sensor}":
            print("[ERROR] Topico incorrecto")
            return

        # Actualizar estado
        ESPACIOS[sensor] = ocupado

        estado = "OCUPADO" if ocupado == 1 else "LIBRE"

        print(f"\n[MQTT] Evento recibido: {sensor}")
        print(f"Estado: {estado}")

        # Calcular y almacenar indicadores
        resumen = calcular_resumen()

        guardar_estado(resumen)
        mostrar_resumen(resumen)

        print(f"[JSON] Actualizado: {DATA_FILE}")

        evaluar_alerta(resumen, userdata)

    except Exception as error:
        print(f"[ERROR] {error}")


def main():
    print("=" * 45)
    print("SMART PARKING - MONITOR IoT")
    print("=" * 45)

    executor = ThreadPoolExecutor(max_workers=1)

    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id=CLIENT_ID,
        userdata=executor,
        protocol=mqtt.MQTTv311
    )

    client.on_connect = on_connect
    client.on_message = on_message

    try:
        guardar_estado(calcular_resumen())

        print(f"Conectando a {MQTT_HOST}:{MQTT_PORT}")

        client.connect(MQTT_HOST, MQTT_PORT, 60)

        client.loop_forever()

    except KeyboardInterrupt:
        print("\nMonitor detenido correctamente.")

    except Exception as error:
        print(f"[ERROR] {error}")

    finally:
        client.disconnect()
        executor.shutdown(wait=True)


if __name__ == "__main__":
    main()
