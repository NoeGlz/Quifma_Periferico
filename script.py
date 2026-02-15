from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import serial
from pynput.keyboard import Controller, Key
import threading
import time
import tkinter as tk
from contextlib import asynccontextmanager
import os

sistema_habilitado = False
estado_conexion = "No activo"
periferico_activo = False
arduino = None
puerto = 'COM3'

keyboard = Controller()

def presionar_tecla(tecla):
    tecla = tecla.upper()
    if tecla == "F1":
        keyboard.press(Key.f1); keyboard.release(Key.f1)
    elif tecla == "F2":
        keyboard.press(Key.f2); keyboard.release(Key.f2)
    elif tecla == "F3":
        keyboard.press(Key.f3); keyboard.release(Key.f3)
    elif tecla == "F4":
        keyboard.press(Key.f4); keyboard.release(Key.f4)
    elif tecla == "F5":
        keyboard.press(Key.f5); keyboard.release(Key.f5)

def leer_arduino():
    global periferico_activo, estado_conexion, arduino

    while True:
        if not sistema_habilitado:
            if arduino:
                arduino.close()
                arduino = None
            periferico_activo = False
            estado_conexion = "No activo"
            time.sleep(1)
            continue

        if arduino is None:
            try:
                arduino = serial.Serial(puerto, 9600, timeout=1)
                periferico_activo = True
                estado_conexion = "Activo"
                print("Arduino conectado")
            except:
                estado_conexion = "Desconectado"
                time.sleep(2)
                continue

        try:
            data = arduino.readline().decode().strip()
        except:
            arduino = None
            periferico_activo = False
            estado_conexion = "Desconectado"
            continue

        if data:
            presionar_tecla(data)

@asynccontextmanager
async def lifespan(app: FastAPI):
    threading.Thread(target=leer_arduino, daemon=True).start()
    threading.Thread(target=iniciar_gui, daemon=True).start()
    yield

app = FastAPI(
    title="Quifma Periferico API",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def estado():
    return {"periferico_activo": periferico_activo}

def toggle_sistema():
    global sistema_habilitado
    sistema_habilitado = not sistema_habilitado

    if sistema_habilitado:
        btn_toggle.config(text="Detener periférico", bg="#8b1f1f")
    else:
        btn_toggle.config(text="Activar periférico", bg="#1f8b4c")

def cerrar_app():
    global arduino
    sistema_habilitado = False
    if arduino:
        arduino.close()
    root.destroy()
    os._exit(0)

def actualizar_label():
    if estado_conexion == "Activo":
        lbl_estado.config(text="🟢 Activo", fg="green")
    elif estado_conexion == "No activo":
        lbl_estado.config(text="🔴 No activo", fg="red")
    else:
        lbl_estado.config(text="⚠️ Desconectado", fg="orange")

    root.after(1000, actualizar_label)

def iniciar_gui():
    global root, lbl_estado, btn_toggle

    root = tk.Tk()
    root.title("Periférico Quifma")
    root.geometry("320x260")
    root.configure(bg="#111")

    titulo = tk.Label(root, text="Periférico Quifma",
                      font=("Arial", 16, "bold"),
                      bg="#111", fg="white")
    titulo.pack(pady=10)

    lbl_estado = tk.Label(root, text="Estado",
                          font=("Arial", 14),
                          bg="#111")
    lbl_estado.pack(pady=10)

    btn_toggle = tk.Button(root,
                           text="Activar periférico",
                           font=("Arial", 12),
                           width=18, height=2,
                           bg="#1f8b4c", fg="white",
                           command=toggle_sistema)
    btn_toggle.pack(pady=10)

    btn_cerrar = tk.Button(root,
                           text="Cerrar aplicación",
                           font=("Arial", 11),
                           width=18, height=2,
                           bg="#333",
                           fg="white",
                           command=cerrar_app)
    btn_cerrar.pack(pady=5)

    actualizar_label()
    root.mainloop()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "script:app",
        host="127.0.0.1",
        port=8000,
        log_config=None
    )
