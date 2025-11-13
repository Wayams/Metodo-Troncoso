# modules/fase_4.py - FASE 4: CONSTRUCCIÓN (Método Troncoso)
import tkinter as tk
import random
import time
from tkinter import messagebox
from datetime import datetime
from db import insertar_resultado
from PIL import Image, ImageTk
import os
from resource_path import resource_path

def abrir_ordenar_palabra(ventana_anterior, estudiante_id, nombre_estudiante, nivel):
    """
    FASE 4: CONSTRUCCIÓN
    Formar palabras ordenando sílabas correctamente.
    Letras en MINÚSCULAS y COLOR ROJO según Método Troncoso.
    """
    ventana_anterior.destroy()
    
    from modules.estudiante_panel import mostrar_panel_juegos
    
    ventana = tk.Tk()
    ventana.title("✏️ Fase 4: Construcción")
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
        'fondo': '#FFF9E6',          # Amarillo muy claro
        'primario': '#FF6B35',       # Naranja rojizo
        'secundario': '#4ECDC4',     # Turquesa
        'exito': '#A8E6CF',          # Verde menta
        'error': '#FFB3BA',          # Rosa claro
        'texto_silaba': '#D32F2F',   # ROJO para sílabas
        'silaba_bg': '#FFE082',      # Amarillo claro
        'area_construccion': '#FFFFFF'
    }
    
    ventana.configure(bg=COLORES['fondo'])

    # ============================================
    # BANCO DE PALABRAS CON SÍLABAS E IMÁGENES
    # ============================================
    
    PALABRAS_SILABAS = {
        # Palabras de 2 sílabas
        "casa": {
            "silabas": ["ca", "sa"],
            "imagen": ("🏠", resource_path("images/casa.png"))
        },
        "mesa": {
            "silabas": ["me", "sa"],
            "imagen": ("🪑", resource_path("images/mesa.png"))
        },
        "pato": {
            "silabas": ["pa", "to"],
            "imagen": ("🦆", resource_path("images/pato.png"))
        },
        "gato": {
            "silabas": ["ga", "to"],
            "imagen": ("🐱", resource_path("images/gato.png"))
        },
        "luna": {
            "silabas": ["lu", "na"],
            "imagen": ("🌙", resource_path("images/luna.png"))
        },
        "mano": {
            "silabas": ["ma", "no"],
            "imagen": ("✋", resource_path("images/mano.png"))
        },
        "pala": {
            "silabas": ["pa", "la"],
            "imagen": ("🏖️", resource_path("images/pala.png"))
        },
        
        # Palabras de 3 sílabas
        "pelota": {
            "silabas": ["pe", "lo", "ta"],
            "imagen": ("⚽", resource_path("images/pelota.png"))
        },
        "paloma": {
            "silabas": ["pa", "lo", "ma"],
            "imagen": ("🕊️", resource_path("images/paloma.png"))
        },
        "camisa": {
            "silabas": ["ca", "mi", "sa"],
            "imagen": ("👕", resource_path("images/camisa.png"))
        },
        "tomate": {
            "silabas": ["to", "ma", "te"],
            "imagen": ("🍅", resource_path("images/tomate.png"))
        },
        "maleta": {
            "silabas": ["ma", "le", "ta"],
            "imagen": ("🧳", resource_path("images/maleta.png"))
        }
    }

    # ============================================
    # CLASE DEL JUEGO
    # ============================================
    class OrdenarPalabra:
        def __init__(self):
            self.errores = 0
            self.palabras_completadas = 0
            self.total_palabras = 5
            self.inicio_tiempo = time.time()
            
            # Seleccionar palabras aleatorias
            todas_palabras = list(PALABRAS_SILABAS.keys())
            random.shuffle(todas_palabras)
            self.palabras_juego = todas_palabras[:self.total_palabras]
            
            self.palabra_actual = ""
            self.silabas_correctas = []
            self.silabas_desordenadas = []
            self.palabra_formada = []
            
            # Referencias UI
            self.label_imagen = None
            self.label_objetivo = None
            self.label_stats = None
            self.frame_silabas = None
            self.frame_construccion = None
            self.labels_construccion = []
            self.botones_silabas = []
            
            self.setup_ui()

        def setup_ui(self):
            """Configura la interfaz del juego"""
            # HEADER - Amigable
            header = tk.Frame(ventana, bg=COLORES['primario'], height=75)
            header.pack(fill='x')
            header.pack_propagate(False)
            
            tk.Label(
                header,
                text="✏️ FASE 4: CONSTRUCCIÓN",
                font=("Comic Sans MS", 20, "bold"),
                bg=COLORES['primario'],
                fg="white"
            ).pack(pady=3)
            
            tk.Label(
                header,
                text="Ordena las sílabas",
                font=("Comic Sans MS", 11),
                bg=COLORES['primario'],
                fg="white"
            ).pack()
            
            tk.Label(
                header,
                text="para formar palabras",
                font=("Comic Sans MS", 11),
                bg=COLORES['primario'],
                fg="white"
            ).pack()

            # ESTADÍSTICAS
            stats_frame = tk.Frame(ventana, bg=COLORES['fondo'])
            stats_frame.pack(pady=6)
            
            self.label_stats = tk.Label(
                stats_frame,
                text=f"📊 Progreso: 0/{self.total_palabras}  |  ❌ Errores: 0",
                font=("Comic Sans MS", 12, "bold"),
                bg=COLORES['fondo'],
                fg="#444"
            )
            self.label_stats.pack()

            # ÁREA DE IMAGEN Y OBJETIVO - Más compacta
            objetivo_frame = tk.Frame(ventana, bg=COLORES['fondo'])
            objetivo_frame.pack(pady=8)
            
            # Imagen - Más grande
            imagen_container = tk.Frame(
                objetivo_frame,
                bg=COLORES['area_construccion'],
                relief='groove',
                borderwidth=4,
                width=180,  # Aumentado de 140
                height=180  # Aumentado de 140
            )
            imagen_container.grid(row=0, column=0, padx=15)
            imagen_container.pack_propagate(False)
            
            self.label_imagen = tk.Label(
                imagen_container,
                text="",
                font=("Arial", 90),  # Aumentado de 70
                bg=COLORES['area_construccion']
            )
            self.label_imagen.pack(expand=True)
            
            # Palabra objetivo
            objetivo_text_frame = tk.Frame(objetivo_frame, bg=COLORES['fondo'])
            objetivo_text_frame.grid(row=0, column=1, padx=15)
            
            tk.Label(
                objetivo_text_frame,
                text="🎯 Forma esta palabra:",
                font=("Comic Sans MS", 12, "bold"),
                bg=COLORES['fondo'],
                fg=COLORES['primario']
            ).pack(pady=3)
            
            self.label_objetivo = tk.Label(
                objetivo_text_frame,
                text="",
                font=("Comic Sans MS", 38, "bold"),  # Aumentado de 32
                bg=COLORES['fondo'],
                fg=COLORES['texto_silaba']  # ROJO
            )
            self.label_objetivo.pack(pady=5)

            # ÁREA DE CONSTRUCCIÓN (donde se forma la palabra)
            tk.Label(
                ventana,
                text="✏️ Construye aquí la palabra:",
                font=("Comic Sans MS", 12, "bold"),
                bg=COLORES['fondo'],
                fg=COLORES['primario']
            ).pack(pady=5)
            
            self.frame_construccion = tk.Frame(
                ventana,
                bg=COLORES['area_construccion'],
                relief='groove',
                borderwidth=4
            )
            self.frame_construccion.pack(pady=5)
            
            # Labels para mostrar sílabas formadas (máximo 3 sílabas)
            for i in range(3):
                label = tk.Label(
                    self.frame_construccion,
                    text="___",
                    font=("Comic Sans MS", 32, "bold"),  # Aumentado de 28
                    bg=COLORES['area_construccion'],
                    fg=COLORES['texto_silaba'],
                    width=5,
                    height=1,
                    relief='sunken',
                    borderwidth=3
                )
                label.pack(side='left', padx=8, pady=10)
                self.labels_construccion.append(label)

            # INSTRUCCIÓN
            instruccion_frame = tk.Frame(ventana, bg='#FFE0B2', relief='ridge', borderwidth=3)
            instruccion_frame.pack(pady=8, padx=20, fill='x')
            
            tk.Label(
                instruccion_frame,
                text="👇 Haz clic en las sílabas en el orden correcto 👇",
                font=("Comic Sans MS", 11, "bold"),
                bg='#FFE0B2',
                fg=COLORES['primario'],
                pady=6
            ).pack()

            # ÁREA DE SÍLABAS DESORDENADAS
            self.frame_silabas = tk.Frame(ventana, bg=COLORES['fondo'])
            self.frame_silabas.pack(pady=8)

        def cargar_imagen(self, emoji, ruta_imagen):
            """Carga imagen real o emoji temporal"""
            if os.path.exists(ruta_imagen):
                try:
                    img = Image.open(ruta_imagen)
                    img = img.resize((160, 160), Image.Resampling.LANCZOS)  # Aumentado de 120
                    return ImageTk.PhotoImage(img), "imagen"
                except:
                    return emoji, "emoji"
            else:
                return emoji, "emoji"

        def nueva_palabra(self):
            """Carga una nueva palabra del juego"""
            if not self.palabras_juego:
                self.finalizar_juego()
                return
            
            # Seleccionar palabra
            self.palabra_actual = self.palabras_juego.pop(0)
            datos = PALABRAS_SILABAS[self.palabra_actual]
            
            self.silabas_correctas = datos["silabas"].copy()
            self.palabra_formada = []
            
            # Cargar imagen
            emoji, ruta = datos["imagen"]
            img_data, img_tipo = self.cargar_imagen(emoji, ruta)
            
            if img_tipo == "emoji":
                self.label_imagen.config(text=img_data, image='')
            else:
                self.label_imagen.config(image=img_data, text='')
                self.label_imagen.image = img_data
            
            # Mostrar palabra objetivo
            self.label_objetivo.config(text=self.palabra_actual.lower())
            
            # Desordenar sílabas
            self.silabas_desordenadas = self.silabas_correctas.copy()
            random.shuffle(self.silabas_desordenadas)
            
            # Crear botones de sílabas
            self.crear_botones_silabas()
            
            # Resetear área de construcción
            for label in self.labels_construccion:
                if self.labels_construccion.index(label) < len(self.silabas_correctas):
                    label.config(
                        text="___",
                        bg=COLORES['area_construccion'],
                        relief='sunken'
                    )
                else:
                    label.pack_forget()
            
            # Mostrar solo los labels necesarios
            for i, label in enumerate(self.labels_construccion):
                if i < len(self.silabas_correctas):
                    label.pack(side='left', padx=8, pady=10)

        def crear_botones_silabas(self):
            """Crea los botones de sílabas desordenadas"""
            # Limpiar botones anteriores
            for widget in self.frame_silabas.winfo_children():
                widget.destroy()
            self.botones_silabas = []
            
            # Crear nuevos botones
            for i, silaba in enumerate(self.silabas_desordenadas):
                # Frame con sombra
                shadow_frame = tk.Frame(self.frame_silabas, bg='#CCC')
                shadow_frame.grid(row=0, column=i, padx=12, pady=5)
                
                btn = tk.Button(
                    shadow_frame,
                    text=silaba.lower(),  # MINÚSCULAS
                    font=("Comic Sans MS", 30, "bold"),  # Aumentado de 26
                    fg=COLORES['texto_silaba'],  # ROJO
                    bg=COLORES['silaba_bg'],
                    width=4,
                    height=1,
                    relief='raised',
                    borderwidth=4,
                    cursor='hand2',
                    command=lambda s=silaba, b=None: self.clic_silaba(s, b)
                )
                btn.pack(padx=2, pady=2)
                self.botones_silabas.append(btn)
                
                # Actualizar comando con referencia al botón
                btn.config(command=lambda s=silaba, b=btn: self.clic_silaba(s, b))
                
                # Efectos hover
                btn.bind('<Enter>', lambda e, b=btn: b.config(bg='#FFD54F') if b['state'] == 'normal' else None)
                btn.bind('<Leave>', lambda e, b=btn: b.config(bg=COLORES['silaba_bg']) if b['state'] == 'normal' else None)

        def clic_silaba(self, silaba, boton):
            """Maneja el clic en una sílaba"""
            if boton['state'] == 'disabled':
                return
            
            # Agregar sílaba a la palabra formada
            self.palabra_formada.append(silaba)
            
            # Deshabilitar botón
            boton.config(
                state='disabled',
                bg='#C8E6C9',
                relief='sunken'
            )
            
            # Actualizar área de construcción
            self.actualizar_construccion()
            
            # Verificar si completó la palabra
            if len(self.palabra_formada) == len(self.silabas_correctas):
                ventana.after(300, self.verificar_palabra)

        def actualizar_construccion(self):
            """Actualiza la visualización de la palabra en construcción"""
            for i, label in enumerate(self.labels_construccion):
                if i < len(self.palabra_formada):
                    label.config(
                        text=self.palabra_formada[i].lower(),
                        bg=COLORES['silaba_bg'],
                        relief='solid'
                    )
                else:
                    label.config(
                        text="___",
                        bg=COLORES['area_construccion'],
                        relief='sunken'
                    )

        def verificar_palabra(self):
            """Verifica si la palabra está correctamente formada"""
            palabra_formada_str = "".join(self.palabra_formada)
            
            if palabra_formada_str == self.palabra_actual:
                self.palabra_correcta()
            else:
                self.palabra_incorrecta()

        def palabra_correcta(self):
            """Maneja palabra correctamente formada"""
            self.palabras_completadas += 1
            
            # Animación de éxito
            self.animar_construccion_exito()
            
            messagebox.showinfo(
                "¡Excelente! 🎉",
                f"¡MUY BIEN!\n\nFormaste correctamente:\n\n{' - '.join([s.lower() for s in self.silabas_correctas])}\n\n= {self.palabra_actual.lower()}"
            )
            
            self.actualizar_stats()
            ventana.after(500, self.nueva_palabra)

        def palabra_incorrecta(self):
            """Maneja palabra incorrectamente formada"""
            self.errores += 1
            
            # Animación de error
            self.animar_construccion_error()
            
            palabra_formada_str = "".join(self.palabra_formada)
            
            messagebox.showwarning(
                "¡Ups! 😅",
                f"No es correcto\n\nFormaste: {palabra_formada_str}\nDebía ser: {self.palabra_actual}\n\n¡Intenta de nuevo!"
            )
            
            self.actualizar_stats()
            self.resetear_intento()

        def resetear_intento(self):
            """Resetea el intento actual"""
            self.palabra_formada = []
            
            # Limpiar construcción
            for label in self.labels_construccion:
                label.config(
                    text="___",
                    bg=COLORES['area_construccion'],
                    relief='sunken'
                )
            
            # Rehabilitar todos los botones
            for btn in self.botones_silabas:
                btn.config(
                    state='normal',
                    bg=COLORES['silaba_bg'],
                    relief='raised'
                )

        def animar_construccion_exito(self):
            """Animación de éxito en área de construcción"""
            def parpadear(veces):
                if veces < 6:
                    bg = COLORES['exito'] if veces % 2 == 0 else COLORES['silaba_bg']
                    for label in self.labels_construccion:
                        if label.cget('text') != "___":
                            label.config(bg=bg)
                    ventana.after(150, lambda: parpadear(veces + 1))
            
            parpadear(0)

        def animar_construccion_error(self):
            """Animación de error en área de construcción"""
            def parpadear(veces):
                if veces < 4:
                    bg = COLORES['error'] if veces % 2 == 0 else COLORES['silaba_bg']
                    for label in self.labels_construccion:
                        if label.cget('text') != "___":
                            label.config(bg=bg)
                    ventana.after(200, lambda: parpadear(veces + 1))
                else:
                    for label in self.labels_construccion:
                        label.config(bg=COLORES['silaba_bg'])
            
            parpadear(0)

        def actualizar_stats(self):
            """Actualiza las estadísticas"""
            self.label_stats.config(
                text=f"📊 Progreso: {self.palabras_completadas}/{self.total_palabras}  |  ❌ Errores: {self.errores}"
            )

        def finalizar_juego(self):
            """Finaliza el juego"""
            tiempo_total = time.time() - self.inicio_tiempo
            puntaje = max(0, 100 - (self.errores * 15))
            
            mensaje = f"🎊 ¡JUEGO COMPLETADO! 🎊\n\n"
            mensaje += f"Formaste {self.palabras_completadas} palabras correctamente\n\n"
            mensaje += f"⏱️ Tiempo: {tiempo_total:.1f} segundos\n"
            mensaje += f"❌ Errores: {self.errores}\n"
            mensaje += f"⭐ Puntaje: {puntaje}/100\n\n"
            
            if puntaje >= 90:
                mensaje += "🏆 ¡PERFECTO! ¡Dominas las sílabas!"
            elif puntaje >= 70:
                mensaje += "👍 ¡MUY BIEN! Vas mejorando"
            else:
                mensaje += "💪 ¡Buen trabajo! Sigue practicando"
            
            messagebox.showinfo("¡Completado!", mensaje)
            
            # Guardar resultado (actividad_id = 4)
            actividad_id = 4
            fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            insertar_resultado(estudiante_id, actividad_id, puntaje, tiempo_total, self.errores, fecha_actual)
            
            ventana.destroy()
            mostrar_panel_juegos(nombre_estudiante, estudiante_id, nivel)

    # Crear el juego
    juego = OrdenarPalabra()

    # BOTONES DE ACCIÓN
    botones_frame = tk.Frame(ventana, bg=COLORES['fondo'])
    botones_frame.pack(pady=10)

    def reiniciar():
        """Reinicia el intento actual"""
        juego.resetear_intento()
    
    btn_reiniciar = tk.Button(
        botones_frame,
        text="🔄  REINICIAR  🔄",
        command=reiniciar,
        font=("Comic Sans MS", 11, "bold"),
        bg=COLORES['secundario'],
        fg="white",
        padx=25,
        pady=8,
        relief='raised',
        borderwidth=4,
        cursor='hand2'
    )
    btn_reiniciar.pack(side='left', padx=8)
    
    # Efecto hover reiniciar
    def on_enter_reiniciar(e):
        btn_reiniciar.config(bg='#5FD8CF')
    
    def on_leave_reiniciar(e):
        btn_reiniciar.config(bg=COLORES['secundario'])
    
    btn_reiniciar.bind('<Enter>', on_enter_reiniciar)
    btn_reiniciar.bind('<Leave>', on_leave_reiniciar)

    def volver():
        ventana.destroy()
        mostrar_panel_juegos(nombre_estudiante, estudiante_id, nivel)
    
    btn_volver = tk.Button(
        botones_frame,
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
    btn_volver.pack(side='left', padx=8)
    
    # Efecto hover volver
    def on_enter_volver(e):
        btn_volver.config(bg='#FF8555')
    
    def on_leave_volver(e):
        btn_volver.config(bg=COLORES['primario'])
    
    btn_volver.bind('<Enter>', on_enter_volver)
    btn_volver.bind('<Leave>', on_leave_volver)

    # Iniciar el juego
    juego.nueva_palabra()

    ventana.mainloop()