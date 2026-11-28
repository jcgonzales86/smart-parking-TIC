
import os
import json
import random
import time
import threading
from datetime import datetime

import paho.mqtt.client as mqtt
from dotenv import load_dotenv


# Configuración
load_dotenv()

MQTT_HOST = os.getenv("MQTT_HOST", "127.0.0.1")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_TOPIC = os.getenv("MQTT_TOPIC", "smartparking/sensors")
MQTT_CLIENT_ID = os.getenv(
    "MQTT_CLIENT_ID", "smart-parking-simulator"
)

INTERVALO = int(os.getenv("SIMULATION_INTERVAL", "5"))

# Inicialización de los 12 sensores
ESPACIOS = {
    f"{zona}{numero:02d}": 0
    for zona in ["A", "B"]
    for numero in range(1, 7)
}

CONECTADO = threading.Event()


# Evento de conexión MQTT
def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        print("[MQTT] Conexion exitosa con Mosquitto")
        CONECTADO.set()
    else:
        print(f"[MQTT] Error de conexion: {reason_code}")


def on_disconnect(client, userdata, flags, reason_code, properties):
    CONECTADO.clear()


# Generar evento de un sensor
def generar_evento(espacio):
    estado = ESPACIOS[espacio]

    return {
        "sensor_id": espacio,
        "zona": espacio[0],
        "ocupado": estado,
        "estado": "OCUPADO" if estado == 1 else "LIBRE",
        "timestamp": datetime.now().isoformat(timespec="seconds")
    }


# Simular ingreso o salida de un vehículo
def simular_evento():
    espacio = random.choice(list(ESPACIOS.keys()))

    ESPACIOS[espacio] = 1 - ESPACIOS[espacio]

    return generar_evento(espacio)


# Publicar evento mediante MQTT
def publicar_evento(client, evento):
    topic = f"{MQTT_TOPIC}/{evento['sensor_id']}"

    payload = json.dumps(evento)

    resultado = client.publish(
        topic,
        payload,
        qos=1,
        retain=True
    )

    if resultado.rc != mqtt.MQTT_ERR_SUCCESS:
        raise RuntimeError(f"Error al publicar: {topic}")

    resultado.wait_for_publish(timeout=5)

    if not resultado.is_published():
        raise RuntimeError(f"Publicacion no confirmada: {topic}")

    print(f"[MQTT] Publicado: {topic}")
    print(f"[MQTT] Payload: {payload}")


# Mostrar resumen del estacionamiento
def mostrar_resumen():
    total = len(ESPACIOS)
    ocupados = sum(ESPACIOS.values())
    libres = total - ocupados
    porcentaje = ocupados / total * 100

    print(f"Capacidad total : {total}")
    print(f"Ocupados        : {ocupados}")
    print(f"Disponibles     : {libres}")
    print(f"Ocupacion       : {porcentaje:.2f}%")
    print("-" * 45)


def main():
    print("=" * 45)
    print("SMART PARKING - SIMULADOR IoT MQTT")
    print("=" * 45)

    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id=MQTT_CLIENT_ID,
        protocol=mqtt.MQTTv311
    )

    client.on_connect = on_connect
    client.on_disconnect = on_disconnect

    try:
        print(f"Conectando a {MQTT_HOST}:{MQTT_PORT}")

        client.connect(MQTT_HOST, MQTT_PORT, 60)
        client.loop_start()

        if not CONECTADO.wait(timeout=10):
            raise RuntimeError("No se pudo conectar al broker MQTT")

        # Publicar estado inicial de los 12 sensores
        print("\nPublicando estado inicial...")

        for espacio in ESPACIOS:
            evento = generar_evento(espacio)
            publicar_evento(client, evento)

        mostrar_resumen()

        # Iniciar simulación
        while True:
            time.sleep(INTERVALO)

            if not CONECTADO.is_set():
                print("[MQTT] Esperando reconexion...")
                continue

            evento = simular_evento()

            print(f"\nSensor: {evento['sensor_id']}")
            print(f"Zona: {evento['zona']}")
            print(f"Estado: {evento['estado']}")

            publicar_evento(client, evento)

            mostrar_resumen()

    except KeyboardInterrupt:
        print("\nSimulador detenido correctamente.")

    except Exception as error:
        print(f"\n[ERROR] {error}")

    finally:
        client.disconnect()
        client.loop_stop()
        print("[MQTT] Cliente finalizado.")


if __name__ == "__main__":
    main()
