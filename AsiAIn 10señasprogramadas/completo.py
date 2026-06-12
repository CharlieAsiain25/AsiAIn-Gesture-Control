# completo.py - Módulo de Control Gestual AsiAIn Nativo (Scroll Bidireccional + Marca de Agua)
import cv2
import threading
import time
import math
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from PIL import Image, ImageTk
from cvzone.HandTrackingModule import HandDetector
import pyautogui
import numpy as np

# Configuración de alta respuesta para el sistema operativo
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0

ctk.set_appearance_mode("Dark")        
ctk.set_default_color_theme("green")   

class AsiAInGUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.ancho_pantalla, self.alto_pantalla = pyautogui.size()

        self.title("AsiAIn - Ecosistema de Control Gestual Nativo-by Karla Delia")
        self.geometry("1100x680")
        self.resizable(False, False)

        # Variables de control lógico
        self.camara_activa = False
        self.cap = None
        self.detector = HandDetector(maxHands=1, detectionCon=0.75)
        self.ultimo_comando = 0
        self.click_izq_presionado = False  

        # Variables para el scroll proporcional bidireccional en tiempo real
        self.haciendo_scroll = False
        self.y_inicial_scroll = 0      
        self.sensibilidad_scroll = 1.2  

        # Mapeo visual de los comandos con la identidad AsiAIn
        self.acciones_info = [
            "1. Mover Cursor (Índice Levantado)",
            "2. Clic Izquierdo (Cerrar Pinza: Pulgar + Índice)",
            "3. Clic Derecho (Abrir Pinza / Pulgar solo)",
            "4. Doble Clic (Gesto de la L)",
            "5. SCROLL DINÁMICO TOTAL (Mano Abierta - Subir / Bajar)",
            "6. Puño Cerrado (Freno de Scroll / Neutro)",
            "7. Presionar Enter (Gesto Victoria)",
            "8. Retroceder / Backspace (Meñique Solo)",
            "9. Copiar Ctrl+C (Tres Dedos Levantados)",
            "10. Pegar Ctrl+V (Cuatro Dedos Levantados)"
        ]

        self.crear_interfaz_lateral()
        self.crear_interfaz_video()

    def crear_interfaz_lateral(self):
        panel_izquierdo = ctk.CTkFrame(self, width=380, corner_radius=0, fg_color="#1e1e24")
        panel_izquierdo.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)

        lbl_titulo = ctk.CTkLabel(panel_izquierdo, text="AsiAIn Control", font=ctk.CTkFont(family="Segoe UI", size=26, weight="bold"), text_color="#00ea97")
        lbl_titulo.pack(pady=(10, 5))

        lbl_subtitulo = ctk.CTkLabel(panel_izquierdo, text="Módulo de Visión Artificial Híbrido", font=ctk.CTkFont(family="Segoe UI", size=12), text_color="#a0a0a0")
        lbl_subtitulo.pack(pady=(0, 25))

        self.btn_accion = ctk.CTkButton(panel_izquierdo, text="🚀 Activar Visión", font=ctk.CTkFont(size=14, weight="bold"), height=45, command=self.conmutar_sistema)
        self.btn_accion.pack(fill="x", pady=10)

        self.frame_estado = ctk.CTkFrame(panel_izquierdo, height=50, fg_color="#2a2a35", corner_radius=8)
        self.frame_estado.pack(fill="x", pady=10)
        self.frame_estado.pack_propagate(False)

        self.lbl_estado = ctk.CTkLabel(self.frame_estado, text="Estado: Desconectado 🛑", font=ctk.CTkFont(size=13, weight="bold"), text_color="#ff4d4d")
        self.lbl_estado.pack(expand=True)

        lbl_lista_tit = ctk.CTkLabel(panel_izquierdo, text="Comandos del Sistema Operativo:", font=ctk.CTkFont(size=12, weight="bold"), text_color="#00ea97")
        lbl_lista_tit.pack(anchor="w", pady=(15, 5))

        frame_lista = ctk.CTkScrollableFrame(panel_izquierdo, height=280, fg_color="#15151a", corner_radius=8)
        frame_lista.pack(fill="x", pady=5)

        for accion in self.acciones_info:
            lbl_item = ctk.CTkLabel(frame_lista, text=accion, font=ctk.CTkFont(family="Consolas", size=11), text_color="#d0d0d0", anchor="w")
            lbl_item.pack(fill="x", pady=4, padx=5)

    def crear_interfaz_video(self):
        self.panel_derecho = ctk.CTkFrame(self, fg_color="#121214", corner_radius=0)
        self.panel_derecho.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.panel_derecho.grid_rowconfigure(0, weight=1)
        self.panel_derecho.grid_columnconfigure(0, weight=1)

        self.pantalla_video = ctk.CTkLabel(self.panel_derecho, text="Cámara Web Apagada\n\nHaz clic en 'Activar Visión' para iniciar el rastreador.", font=ctk.CTkFont(size=14), text_color="#606060", fg_color="#1a1a1f", corner_radius=12)
        self.pantalla_video.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

    def conmutar_sistema(self):
        if not self.camara_activa:
            self.cap = cv2.VideoCapture(0)
            if not self.cap.isOpened():
                messagebox.showerror("Error de Hardware", "No se detectó ninguna cámara web conectada al sistema.")
                return
            self.camara_activa = True
            self.btn_accion.configure(text="🛑 Detener Visión", fg_color="#ff4d4d", hover_color="#e60000")
            self.lbl_estado.configure(text="Estado: Escaneando Entorno... 🎥", text_color="#00ea97")
            self.hilo_video = threading.Thread(target=self.bucle_vision, daemon=True)
            self.hilo_video.start()
        else:
            self.apagar_sistema()

    def bucle_vision(self):
        while self.camara_activa:
            success, frame = self.cap.read()
            if not success: break

            frame = cv2.flip(frame, 1)
            alto_cam, ancho_cam, _ = frame.shape
            
            margen_x, margen_y = 110, 100
            hands, frame = self.detector.findHands(frame, draw=True, flipType=False)
            
            # Dibujar recuadro guía de interacción verde
            cv2.rectangle(frame, (margen_x, margen_y), (ancho_cam - margen_x, alto_cam - margen_y), (0, 234, 151), 2)

            # ─── INYECCIÓN DE LA MARCA DE AGUA PROFESIONAL "by Karla Delia" ───
            cv2.rectangle(frame, (ancho_cam - 260, margen_y + 5), (ancho_cam - margen_x - 5, margen_y + 32), (20, 20, 24), -1)
            
            # CORRECCIÓN REALIZADA AQUÍ (Línea 135)
            cv2.putText(
                frame, 
                "by Karla Delia", 
                (ancho_cam - 245, margen_y + 24), 
                cv2.FONT_HERSHEY_SIMPLEX, 
                0.6, 
                (0, 234, 151),
                2, 
                cv2.LINE_AA
            )

            if hands:
                mano = hands[0]
                landmarks = mano["lmList"]  
                dedos = self.detector.fingersUp(mano)

                x_pulgar, y_pulgar = landmarks[4][0], landmarks[4][1]
                x_indice, y_indice = landmarks[8][0], landmarks[8][1]
                y_centro_mano = landmarks[9][1]

                distancia_pinza = math.hypot(x_indice - x_pulgar, y_indice - y_pulgar)
                
                # Scroll dinámico proporcional total
                if dedos == [1, 1, 1, 1, 1]:
                    if not self.haciendo_scroll:
                        self.y_inicial_scroll = y_centro_mano
                        self.haciendo_scroll = True
                    
                    desplazamiento_y = self.y_inicial_scroll - y_centro_mano
                    if abs(desplazamiento_y) > 15:
                        fuerza_scroll = int(desplazamiento_y * self.sensibilidad_scroll)
                        pyautogui.scroll(fuerza_scroll)
                        direccion = "⬆️ Subiendo" if fuerza_scroll > 0 else "⬇️ Bajando"
                        self.lbl_estado.configure(text=f"{direccion} (Fuerza: {abs(fuerza_scroll)})", text_color="#00ea97")
                else:
                    self.haciendo_scroll = False

                # Navegación del cursor
                if (dedos == [0, 1, 0, 0, 0] or dedos == [1, 1, 0, 0, 0]) and distancia_pinza > 35:
                    x_mapeado = int(np.interp(x_indice, [margen_x, ancho_cam - margen_x], [0, self.ancho_pantalla]))
                    y_mapeado = int(np.interp(y_indice, [margen_y, alto_cam - margen_y], [0, self.alto_pantalla]))
                    x_mapeado = max(0, min(self.ancho_pantalla - 1, x_mapeado))
                    y_mapeado = max(0, min(self.alto_pantalla - 1, y_mapeado))

                    pyautogui.moveTo(x_mapeado, y_mapeado)
                    self.lbl_estado.configure(text="🖱️ Moviendo Cursor", text_color="#00ea97")
                    self.click_izq_presionado = False

                # Clic Izquierdo por pinza cerrada
                elif distancia_pinza <= 30 and (dedos[1] == 1 or dedos == [0, 0, 0, 0, 0]):
                    if not self.click_izq_presionado:
                        pyautogui.click()
                        self.click_izq_presionado = True
                        self.lbl_estado.configure(text="🚀 Clic Izquierdo (Pinza Cerrada)", text_color="#00ea97")

                # Resto de acciones discretas
                gesto_id = self.procesar_dedos_proyecto1(dedos)
                if gesto_id != -1 and dedos != [1, 1, 1, 1, 1]:
                    self.ejecutar_accion_sistema(gesto_id)

            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img_pil = Image.fromarray(frame_rgb)
            img_tk = ctk.CTkImage(light_image=img_pil, dark_image=img_pil, size=(640, 480))
            self.after(10, self.actualizar_pantalla_label, img_tk)

        if self.cap: self.cap.release()
        self.after(10, self.limpiar_pantalla_interfaz)

    def procesar_dedos_proyecto1(self, dedos):
        combinacion = ",".join(map(str, dedos))
        if combinacion in ["0,1,0,0,0", "1,1,0,0,0", "1,1,1,1,1"]: return -1 
        
        if combinacion == "1,0,0,0,0": return 2  
        if combinacion == "1,1,0,0,1": return 3  
        if combinacion == "0,0,0,0,0": return 5  
        if combinacion == "0,1,1,1,0": return 6  
        if combinacion == "0,0,0,0,1": return 7  
        if combinacion == "0,1,1,1,1": return 8  
        if combinacion == "0,1,0,0,1": return 9  
        return -1

    def ejecutar_accion_sistema(self, gesto_id):
        tiempo_actual = time.time()
        if tiempo_actual - self.ultimo_comando > 1.2:  
            nombre_accion = self.acciones_info[gesto_id]
            self.lbl_estado.configure(text=f"🚀 Acción: {nombre_accion.split(' (')[0]}", text_color="#ff9f1c")
            
            if gesto_id == 2: pyautogui.rightClick()
            elif gesto_id == 3: pyautogui.doubleClick()
            elif gesto_id == 5: pass 
            elif gesto_id == 6: pyautogui.press('enter')
            elif gesto_id == 7: pyautogui.press('backspace')
            elif gesto_id == 8: pyautogui.hotkey('ctrl', 'c')
            elif gesto_id == 9: pyautogui.hotkey('ctrl', 'v')
            self.ultimo_comando = tiempo_actual

    def actualizar_pantalla_label(self, img_tk):
        if self.camara_activa: self.pantalla_video.configure(image=img_tk, text="")

    def limpiar_pantalla_interfaz(self):
        self.pantalla_video.configure(image=None, text="Cámara Web Apagada\n\nHaz clic en 'Activar Visión' para iniciar el rastreador.")
        self.btn_accion.configure(text="🚀 Activar Visión", fg_color=["#2CC985", "#2FA572"], hover_color=["#209F6B", "#227C56"])
        self.lbl_estado.configure(text="Estado: Desconectado 🛑", text_color="#ff4d4d")

    def apagar_sistema(self): self.camara_activa = False

    def destroy(self):
        self.camara_activa = False
        if self.cap and self.cap.isOpened(): self.cap.release()
        super().destroy()

if __name__ == "__main__":
    app = AsiAInGUI()
    app.mainloop()