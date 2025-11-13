# modules/fase_3.py - FASE 3: CLASIFICACIÓN (Método Troncoso)
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import random
import time
from datetime import datetime
from db import insertar_resultado
import os
from resource_path import resource_path

def abrir_carrera_palabras(ventana_anterior, estudiante_id, nombre_estudiante, nivel):
    """
    FASE 3: CLASIFICACIÓN
    Discriminación visual: distinguir palabras similares con velocidad.
    Letras en MINÚSCULAS y COLOR ROJO según Método Troncoso.
    """
    ventana_anterior.destroy()
    from modules.estudiante_panel import mostrar_panel_juegos

    ventana = tk.Tk()
    ventana.title("🏁 Fase 3: Clasificación")
    ventana.geometry("800x600")  # Optimizado
    
    # Centrar ventana
    ventana.update_idletasks()
    width = ventana.winfo_width()
    height = ventana.winfo_height()
    x = (ventana.winfo_screenwidth() // 2) - (width // 2)
    y = (ventana.winfo_screenheight() // 2) - (height // 2)
    ventana.geometry(f'{width}x{height}+{x}+{y}')
    
    # ============================================
    # COLORES - MÉTODO TRONCOSO
    # ============================================
    COLORES = {
        'fondo': '#E0F7FA',          # Azul cyan muy claro
        'primario': '#00838F',       # Azul petróleo
        'secundario': '#00C853',     # Verde brillante
        'exito': '#B2DFDB',
        'error': '#FFCDD2',
        'texto_palabra': '#D32F2F',  # ROJO para palabras
        'card_bg': '#FFFFFF',
        'timer_bg': '#FFF59D'        # Amarillo para cronómetro
    }
    
    ventana.configure(bg=COLORES['fondo'])

    # ============================================
    # BANCO DE PALABRAS SIMILARES
    # ============================================
    
    # Palabras que se parecen visualmente (discriminación)
    
    PALABRAS_SIMILARES = {
        "pato": {
        "imagen": ("🦆", resource_path("images/pato.png")),
        "distractores": ["gato", "palo", "dato"]
        },
        "casa": {
            "imagen": ("🏠", resource_path("images/casa.png")),
            "distractores": ["cama", "masa", "saca"]
        },
        "mesa": {
            "imagen": ("🪑", resource_path("images/mesa.png")),
            "distractores": ["misa", "masa", "pesa"]
        },
        "gato": {
            "imagen": ("🐱", resource_path("images/gato.png")),
            "distractores": ["pato", "dato", "rato"]
        },
        "perro": {
            "imagen": ("🐕", resource_path("images/perro.png")),
            "distractores": ["cerro", "perno", "ferro"]
        },
        "pelo": {
            "imagen": ("💇", resource_path("images/pelo.png")),
            "distractores": ["palo", "polo", "pele"]
        },
        "boca": {
            "imagen": ("👄", resource_path("images/boca.png")),
            "distractores": ["bota", "bola", "bosa"]
        },
        "pera": {
            "imagen": ("🍐", resource_path("images/pera.png")),
            "distractores": ["pera", "para", "sera"]
        },
        "lata": {
            "imagen": ("🥫", resource_path("images/lata.png")),
            "distractores": ["rata", "mata", "pata"]
        },
        "luna": {
            "imagen": ("🌙", resource_path("images/luna.png")),
            "distractores": ["lina", "tuna", "runa"]
        }
    }

    # ============================================
    # CLASE DEL JUEGO
    # ============================================
    class CarreraPalabras:
        def __init__(self):
            self.errores = 0
            self.aciertos = 0
            self.inicio_tiempo = time.time()
            self.total_palabras = 8
            self.tiempo_limite = 15  # 15 segundos por palabra
            
            # Seleccionar palabras aleatorias
            todas_palabras = list(PALABRAS_SIMILARES.keys())
            random.shuffle(todas_palabras)
            self.palabras_juego = todas_palabras[:self.total_palabras]
            
            self.palabra_actual = None
            self.tiempo_inicio_palabra = None
            self.timer_activo = False
            self.timer_id = None
            
            # Referencias UI
            self.label_imagen = None
            self.label_timer = None
            self.label_stats = None
            self.frame_opciones = None
            self.botones_palabras = []
            
            self.setup_ui()

        def setup_ui(self):
            """Configura la interfaz del juego"""
            # HEADER - Amigable y compacto
            header = tk.Frame(ventana, bg=COLORES['primario'], height=80)
            header.pack(fill='x')
            header.pack_propagate(False)
            
            tk.Label(
                header,
                text="🏁 FASE 3: CLASIFICACIÓN",
                font=("Comic Sans MS", 20, "bold"),
                bg=COLORES['primario'],
                fg="white"
            ).pack(pady=5)
            
            tk.Label(
                header,
                text="Discrimina palabras similares ¡Rápido y con atención!",
                font=("Comic Sans MS", 11),
                bg=COLORES['primario'],
                fg="white"
            ).pack()

            # ESTADÍSTICAS Y CRONÓMETRO - Más compacto
            stats_container = tk.Frame(ventana, bg=COLORES['fondo'])
            stats_container.pack(pady=5)  # Reducido de 8
            
            stats_frame = tk.Frame(stats_container, bg=COLORES['fondo'])
            stats_frame.pack()
            
            self.label_stats = tk.Label(
                stats_frame,
                text=f"✅ {self.aciertos}/{self.total_palabras}  |  ❌ Errores: 0",
                font=("Comic Sans MS", 13, "bold"),
                bg=COLORES['fondo'],
                fg="#444"
            )
            self.label_stats.grid(row=0, column=0, padx=15)
            
            # CRONÓMETRO - Más amigable
            timer_frame = tk.Frame(stats_frame, bg=COLORES['timer_bg'], relief='groove', borderwidth=4)
            timer_frame.grid(row=0, column=1, padx=15)
            
            self.label_timer = tk.Label(
                timer_frame,
                text=f"⏱️ {self.tiempo_limite}",
                font=("Comic Sans MS", 24, "bold"),
                bg=COLORES['timer_bg'],
                fg=COLORES['primario'],
                padx=15,
                pady=5
            )
            self.label_timer.pack()

            # INSTRUCCIÓN - Más amigable
            instruccion_frame = tk.Frame(ventana, bg='#B2EBF2', relief='ridge', borderwidth=3)
            instruccion_frame.pack(pady=5, padx=20, fill='x')  # Reducido de 8
            
            tk.Label(
                instruccion_frame,
                text="👀 Mira la imagen y selecciona la palabra correcta",
                font=("Comic Sans MS", 11, "bold"),
                bg='#B2EBF2',
                fg=COLORES['primario'],
                pady=6  # Reducido de 8
            ).pack()

            # ÁREA DE IMAGEN - Más grande
            imagen_frame = tk.Frame(
                ventana,
                bg=COLORES['card_bg'],
                relief='groove',
                borderwidth=4,
                width=200,  # Aumentado de 160
                height=200  # Aumentado de 160
            )
            imagen_frame.pack(pady=8)
            imagen_frame.pack_propagate(False)
            
            self.label_imagen = tk.Label(
                imagen_frame,
                text="",
                font=("Arial", 90),  # Aumentado de 70
                bg=COLORES['card_bg']
            )
            self.label_imagen.pack(expand=True)

            # ÁREA DE OPCIONES DE PALABRAS
            self.frame_opciones = tk.Frame(ventana, bg=COLORES['fondo'])
            self.frame_opciones.pack(pady=8, fill='both', expand=True)

        def cargar_imagen(self, emoji, ruta_imagen):
            """Carga imagen real o emoji temporal"""
            if os.path.exists(ruta_imagen):
                try:
                    img = Image.open(ruta_imagen)
                    img = img.resize((180, 180), Image.Resampling.LANCZOS)  # Aumentado de 140
                    return ImageTk.PhotoImage(img), "imagen"
                except:
                    return emoji, "emoji"
            else:
                return emoji, "emoji"

        def siguiente_palabra(self):
            """Muestra la siguiente palabra del juego"""
            if not self.palabras_juego:
                self.finalizar_juego()
                return
            
            # Seleccionar palabra actual
            self.palabra_actual = self.palabras_juego.pop(0)
            datos = PALABRAS_SIMILARES[self.palabra_actual]
            
            # Mostrar imagen
            emoji, ruta = datos["imagen"]
            img_data, img_tipo = self.cargar_imagen(emoji, ruta)
            
            if img_tipo == "emoji":
                self.label_imagen.config(text=img_data, image='')
            else:
                self.label_imagen.config(image=img_data, text='')
                self.label_imagen.image = img_data
            
            # Crear opciones de palabras
            self.crear_opciones()
            
            # Iniciar cronómetro
            self.iniciar_cronometro()
            
            self.actualizar_stats()

        def crear_opciones(self):
            """Crea los botones con las opciones de palabras"""
            # Limpiar opciones anteriores
            for widget in self.frame_opciones.winfo_children():
                widget.destroy()
            self.botones_palabras = []
            
            # Obtener palabras (correcta + distractores)
            datos = PALABRAS_SIMILARES[self.palabra_actual]
            palabras = [self.palabra_actual] + datos["distractores"]
            random.shuffle(palabras)
            
            # Crear botones en UNA FILA HORIZONTAL (4 columnas)
            for idx, palabra in enumerate(palabras):
                # Frame con sombra para cada botón
                shadow_frame = tk.Frame(self.frame_opciones, bg='#AAA')
                shadow_frame.grid(row=0, column=idx, padx=10, pady=10)
                
                btn = tk.Button(
                    shadow_frame,
                    text=palabra.lower(),  # MINÚSCULAS
                    font=("Comic Sans MS", 22, "bold"),  # Aumentado de 20
                    fg=COLORES['texto_palabra'],  # ROJO
                    bg='white',
                    width=8,  # Reducido de 9 para que quepan 4 en fila
                    height=2,  # Aumentado de 1
                    relief='raised',
                    borderwidth=4,
                    cursor='hand2',
                    command=lambda p=palabra: self.verificar_seleccion(p)
                )
                btn.pack(padx=2, pady=2)
                self.botones_palabras.append(btn)
                
                # Efectos hover mejorados
                def make_hover(button):
                    def on_enter(e):
                        button.config(bg='#FFFACD', borderwidth=5)
                    def on_leave(e):
                        button.config(bg='white', borderwidth=4)
                    return on_enter, on_leave
                
                enter_func, leave_func = make_hover(btn)
                btn.bind('<Enter>', enter_func)
                btn.bind('<Leave>', leave_func)
            
            # Centrar el grid - configurar las 4 columnas
            for i in range(4):
                self.frame_opciones.grid_columnconfigure(i, weight=1)

        def iniciar_cronometro(self):
            """Inicia el cronómetro de cuenta regresiva"""
            self.tiempo_inicio_palabra = time.time()
            self.timer_activo = True
            self.actualizar_cronometro()

        def actualizar_cronometro(self):
            """Actualiza el cronómetro cada segundo"""
            if not self.timer_activo:
                return
            
            tiempo_transcurrido = time.time() - self.tiempo_inicio_palabra
            tiempo_restante = max(0, self.tiempo_limite - int(tiempo_transcurrido))
            
            # Cambiar color según tiempo restante
            if tiempo_restante <= 3:
                color_fondo = '#FFCDD2'  # Rojo claro
            elif tiempo_restante <= 7:
                color_fondo = '#FFECB3'  # Naranja claro
            else:
                color_fondo = COLORES['timer_bg']
            
            self.label_timer.config(
                text=f"⏱️ {tiempo_restante}",
                bg=color_fondo
            )
            
            if tiempo_restante <= 0:
                # Tiempo agotado
                self.tiempo_agotado()
            else:
                # Continuar actualizando
                self.timer_id = ventana.after(1000, self.actualizar_cronometro)

        def detener_cronometro(self):
            """Detiene el cronómetro"""
            self.timer_activo = False
            if self.timer_id:
                ventana.after_cancel(self.timer_id)

        def verificar_seleccion(self, palabra_seleccionada):
            """Verifica si la palabra seleccionada es correcta"""
            # Detener cronómetro
            self.detener_cronometro()
            
            # Deshabilitar todos los botones
            for btn in self.botones_palabras:
                btn.config(state='disabled')
            
            if palabra_seleccionada == self.palabra_actual:
                self.respuesta_correcta()
            else:
                self.respuesta_incorrecta(palabra_seleccionada)

        def tiempo_agotado(self):
            """Maneja cuando se agota el tiempo"""
            self.detener_cronometro()
            self.errores += 1
            
            # Deshabilitar botones
            for btn in self.botones_palabras:
                btn.config(state='disabled')
            
            messagebox.showwarning(
                "⏰ ¡Tiempo agotado!",
                f"Se acabó el tiempo ⏰\n\nLa palabra correcta era:\n\n'{self.palabra_actual}'\n\n¡Intenta ser más rápido!"
            )
            
            self.actualizar_stats()
            ventana.after(500, self.siguiente_palabra)

        def respuesta_correcta(self):
            """Maneja respuesta correcta"""
            self.aciertos += 1
            
            # Calcular tiempo usado
            tiempo_usado = time.time() - self.tiempo_inicio_palabra
            
            # Animación
            self.animar_timer_exito()
            
            mensaje = f"¡CORRECTO! ⚡\n\n'{self.palabra_actual}'\n\n"
            if tiempo_usado < 5:
                mensaje += "⚡⚡⚡ ¡SÚPER RÁPIDO!"
            elif tiempo_usado < 10:
                mensaje += "⚡⚡ ¡MUY RÁPIDO!"
            else:
                mensaje += "⚡ ¡Lo lograste!"
            
            messagebox.showinfo("¡Excelente! 🎉", mensaje)
            
            self.actualizar_stats()
            ventana.after(300, self.siguiente_palabra)

        def respuesta_incorrecta(self, palabra_seleccionada):
            """Maneja respuesta incorrecta"""
            self.errores += 1
            
            # Animación
            self.animar_timer_error()
            
            messagebox.showerror(
                "❌ Incorrecto",
                f"Seleccionaste:\n'{palabra_seleccionada}'\n\nLa correcta era:\n'{self.palabra_actual}'\n\n¡Lee con más atención!"
            )
            
            self.actualizar_stats()
            ventana.after(500, self.siguiente_palabra)

        def animar_timer_exito(self):
            """Animación de éxito en el cronómetro"""
            def parpadear(veces):
                if veces < 6:
                    bg = COLORES['secundario'] if veces % 2 == 0 else COLORES['timer_bg']
                    self.label_timer.config(bg=bg)
                    ventana.after(100, lambda: parpadear(veces + 1))
                else:
                    self.label_timer.config(bg=COLORES['timer_bg'])
            
            parpadear(0)

        def animar_timer_error(self):
            """Animación de error en el cronómetro"""
            def parpadear(veces):
                if veces < 4:
                    bg = COLORES['error'] if veces % 2 == 0 else COLORES['timer_bg']
                    self.label_timer.config(bg=bg)
                    ventana.after(150, lambda: parpadear(veces + 1))
                else:
                    self.label_timer.config(bg=COLORES['timer_bg'])
            
            parpadear(0)

        def actualizar_stats(self):
            """Actualiza estadísticas"""
            self.label_stats.config(
                text=f"✅ {self.aciertos}/{self.total_palabras}  |  ❌ Errores: {self.errores}"
            )

        def finalizar_juego(self):
            """Finaliza el juego"""
            self.detener_cronometro()
            
            tiempo_total = time.time() - self.inicio_tiempo
            puntaje = max(0, 100 - (self.errores * 12))
            
            mensaje = f"🏁 ¡CARRERA COMPLETADA! 🏁\n\n"
            mensaje += f"Discriminaste {self.aciertos} palabras correctamente\n\n"
            mensaje += f"⏱️ Tiempo total: {tiempo_total:.1f} segundos\n"
            mensaje += f"✅ Aciertos: {self.aciertos}\n"
            mensaje += f"❌ Errores: {self.errores}\n"
            mensaje += f"⭐ Puntaje: {puntaje}/100\n\n"
            
            if puntaje >= 90:
                mensaje += "🏆 ¡CAMPEÓN! ¡Velocidad y precisión!"
            elif puntaje >= 70:
                mensaje += "🥈 ¡MUY BIEN! Buen ritmo"
            else:
                mensaje += "💪 ¡Buen intento! Practica más"
            
            messagebox.showinfo("¡Completado!", mensaje)
            
            # Guardar resultado (actividad_id = 3)
            actividad_id = 3
            fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            insertar_resultado(estudiante_id, actividad_id, puntaje, tiempo_total, self.errores, fecha_actual)
            
            ventana.destroy()
            mostrar_panel_juegos(nombre_estudiante, estudiante_id, nivel)

    # Crear juego
    juego = CarreraPalabras()

    # BOTÓN VOLVER - Amigable
    def volver():
        juego.detener_cronometro()
        ventana.destroy()
        mostrar_panel_juegos(nombre_estudiante, estudiante_id, nivel)
    
    btn_volver = tk.Button(
        ventana,
        text="🏠  VOLVER AL MENÚ  🏠",
        command=volver,
        font=("Comic Sans MS", 11, "bold"),
        bg=COLORES['primario'],
        fg="white",
        padx=25,
        pady=8,
        relief='raised',
        borderwidth=4,
        cursor='hand2'
    )
    btn_volver.pack(side='bottom', pady=8)
    
    # Efecto hover
    def on_enter_volver(e):
        btn_volver.config(bg='#006064')
    
    def on_leave_volver(e):
        btn_volver.config(bg=COLORES['primario'])
    
    btn_volver.bind('<Enter>', on_enter_volver)
    btn_volver.bind('<Leave>', on_leave_volver)

    # Iniciar juego
    juego.siguiente_palabra()

    ventana.mainloop()