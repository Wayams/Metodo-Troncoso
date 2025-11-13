# modules/fase_1.py - FASE 1: ASOCIACIÓN (Método Troncoso)
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import random
import time
from datetime import datetime
from db import insertar_resultado
import os
from resource_path import resource_path

def abrir_loteria_palabras(ventana_anterior, estudiante_id, nombre_estudiante, nivel):
    """
    FASE 1: ASOCIACIÓN
    El niño relaciona la palabra escrita con la imagen que la representa.
    Letras en MINÚSCULAS y COLOR ROJO según Método Troncoso.
    """
    ventana_anterior.destroy()
    from modules.estudiante_panel import mostrar_panel_juegos

    ventana = tk.Tk()
    ventana.title("🎯 Fase 1: Asociación")
    ventana.geometry("800x600")  # Reducido de 900x700
    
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
        'fondo': '#FFF8DC',          # Beige muy claro
        'primario': '#4169E1',       # Azul royal
        'secundario': '#32CD32',     # Verde lima
        'exito': '#90EE90',          # Verde claro
        'error': '#FFB6C1',          # Rosa claro
        'texto_palabra': '#DC143C',  # ROJO CRIMSON para palabras (Método Troncoso)
        'card_bg': '#FFFFFF',
        'tablero': '#F0E68C'         # Amarillo claro para tablero
    }
    
    ventana.configure(bg=COLORES['fondo'])

    # ============================================
    # BANCO DE PALABRAS CON IMÁGENES
    # ============================================
    
    # PALABRAS según Método Troncoso (sustantivos concretos)
    # Formato: palabra: (emoji_temporal, ruta_imagen_real)
    PALABRAS_IMAGENES = {
        # Nivel 1: Palabras básicas
        "casa": ("🏠", resource_path("images/casa.png")),
        "pelota": ("⚽", resource_path("images/pelota.png")),
        "mesa": ("🪑", resource_path("images/mesa.png")),
        "silla": ("🪑", resource_path("images/silla.png")),
        "árbol": ("🌳", resource_path("images/arbol.png")),
        "flor": ("🌸", resource_path("images/flor.png")),
    
        # Nivel 2: Animales
        "perro": ("🐕", resource_path("images/perro.png")),
        "gato": ("🐱", resource_path("images/gato.png")),
        "pato": ("🦆", resource_path("images/pato.png")),
        "pez": ("🐟", resource_path("images/pez.png")),
    
        # Nivel 3: Objetos cotidianos
        "pan": ("🍞", resource_path("images/pan.png")),
        "libro": ("📖", resource_path("images/libro.png")),
        "cama": ("🛏️", resource_path("images/cama.png")),
        "sol": ("☀️", resource_path("images/sol.png")),
    }

    # ============================================
    # CLASE DEL JUEGO
    # ============================================
    class LoteriaJuego:
        def __init__(self):
            self.errores = 0
            self.aciertos = 0
            self.inicio_tiempo = time.time()
            self.total_palabras = 6  # Palabras por partida
            
            # Seleccionar palabras aleatorias
            todas_palabras = list(PALABRAS_IMAGENES.keys())
            random.shuffle(todas_palabras)
            self.palabras_juego = todas_palabras[:self.total_palabras]
            
            # Palabra actual a asociar
            self.palabra_actual = None
            self.imagenes_tablero = []
            
            # Referencias UI
            self.label_palabra_mostrar = None
            self.label_stats = None
            self.frame_tablero = None
            self.botones_imagenes = []
            
            self.setup_ui()

        def setup_ui(self):
            """Configura la interfaz del juego"""
            # HEADER - Más compacto
            header = tk.Frame(ventana, bg=COLORES['primario'], height=70)
            header.pack(fill='x')
            header.pack_propagate(False)
            
            # Título principal
            tk.Label(
                header,
                text="🎯 FASE 1: ASOCIACIÓN",
                font=("Comic Sans MS", 20, "bold"),  # Reducido de 24
                bg=COLORES['primario'],
                fg="white"
            ).pack(pady=3)
            
            # Subtítulo en dos líneas
            tk.Label(
                header,
                text="Relaciona la palabra con la imagen",
                font=("Arial", 12),  # Reducido de 12
                bg=COLORES['primario'],
                fg="white"
            ).pack()

            # ESTADÍSTICAS - Más compacto
            stats_frame = tk.Frame(ventana, bg=COLORES['fondo'])
            stats_frame.pack(pady=5)  # Reducido de 10
            
            self.label_stats = tk.Label(
                stats_frame,
                text=f"✅ Aciertos: 0 | ❌ Errores: 0 | 📊 Progreso: 0/{self.total_palabras}",
                font=("Arial", 12, "bold"),  # Reducido de 14
                bg=COLORES['fondo'],
                fg="#333"
            )
            self.label_stats.pack()

            # INSTRUCCIÓN - Más compacta
            instruccion_frame = tk.Frame(ventana, bg=COLORES['card_bg'], relief='solid', borderwidth=2)
            instruccion_frame.pack(pady=8, padx=20, fill='x')  # Reducido padding
            
            tk.Label(
                instruccion_frame,
                text="📖 LEE LA PALABRA Y HAZ CLIC EN SU IMAGEN",
                font=("Arial", 13, "bold"),  # Reducido de 16
                bg=COLORES['card_bg'],
                fg=COLORES['primario'],
                pady=6  # Reducido de 10
            ).pack()

            # ÁREA DE PALABRA - LETRAS ROJAS MINÚSCULAS
            palabra_frame = tk.Frame(ventana, bg=COLORES['card_bg'], relief='raised', borderwidth=3)
            palabra_frame.pack(pady=10, padx=20, fill='x')  # Reducido padding
            
            self.label_palabra_mostrar = tk.Label(
                palabra_frame,
                text="",
                font=("Arial", 40, "bold"),  # Reducido de 48
                bg=COLORES['card_bg'],
                fg=COLORES['texto_palabra'],  # ROJO según Método Troncoso
                pady=12  # Reducido de 20
            )
            self.label_palabra_mostrar.pack()

            # TABLERO DE IMÁGENES (3x2) - Más compacto
            self.frame_tablero = tk.Frame(ventana, bg=COLORES['tablero'], relief='solid', borderwidth=3)
            self.frame_tablero.pack(pady=10, padx=30, fill='both', expand=True)  # Reducido padding
            
            # Configurar el grid para centrar las columnas
            self.frame_tablero.grid_columnconfigure(0, weight=1)
            self.frame_tablero.grid_columnconfigure(1, weight=1)
            self.frame_tablero.grid_columnconfigure(2, weight=1)

        def cargar_imagen(self, palabra):
            """Carga imagen real o emoji temporal"""
            emoji, ruta_imagen = PALABRAS_IMAGENES[palabra]
            
            # Intentar cargar imagen real
            if os.path.exists(ruta_imagen):
                try:
                    img = Image.open(ruta_imagen)
                    img = img.resize((140, 140), Image.Resampling.LANCZOS)  # Aumentado a 140x140
                    return ImageTk.PhotoImage(img), "imagen"
                except Exception as e:
                    print(f"⚠️ Error cargando imagen {ruta_imagen}: {e}")
                    return emoji, "emoji"
            else:
                # Usar emoji temporal
                return emoji, "emoji"

        def siguiente_palabra(self):
            """Muestra la siguiente palabra del juego"""
            if not self.palabras_juego:
                self.finalizar_juego()
                return
            
            # Seleccionar palabra actual
            self.palabra_actual = self.palabras_juego.pop(0)
            
            # Mostrar palabra en MINÚSCULAS y ROJO
            self.label_palabra_mostrar.config(text=self.palabra_actual.lower())
            
            # Preparar tablero de imágenes
            self.crear_tablero()
            
            self.actualizar_stats()

        def crear_tablero(self):
            """Crea el tablero con 6 imágenes (incluye la correcta + distractores)"""
            # Limpiar tablero anterior
            for widget in self.frame_tablero.winfo_children():
                widget.destroy()
            self.botones_imagenes = []
            
            # Seleccionar imágenes: correcta + 5 distractores
            todas_palabras = list(PALABRAS_IMAGENES.keys())
            distractores = [p for p in todas_palabras if p != self.palabra_actual]
            random.shuffle(distractores)
            
            imagenes_mostrar = [self.palabra_actual] + distractores[:5]
            random.shuffle(imagenes_mostrar)
            
            # Crear botones de imágenes (3 columnas x 2 filas) - Centrados y más grandes
            for idx, palabra in enumerate(imagenes_mostrar):
                fila = idx // 3
                columna = idx % 3
                
                # Frame para cada imagen - más grande
                img_frame = tk.Frame(
                    self.frame_tablero,
                    bg='white',
                    relief='raised',
                    borderwidth=3,
                    width=170,  # Aumentado a 170
                    height=170  # Aumentado a 170
                )
                img_frame.grid(row=fila, column=columna, padx=15, pady=15)  # Más espacio entre imágenes
                img_frame.grid_propagate(False)
                
                # Cargar imagen
                img_data, tipo = self.cargar_imagen(palabra)
                
                if tipo == "emoji":
                    # Usar emoji - más grande
                    btn = tk.Button(
                        img_frame,
                        text=img_data,
                        font=("Arial", 75),  # Aumentado a 75
                        bg='white',
                        relief='flat',
                        cursor='hand2',
                        command=lambda p=palabra: self.verificar_seleccion(p)
                    )
                else:
                    # Usar imagen real
                    btn = tk.Button(
                        img_frame,
                        image=img_data,
                        bg='white',
                        relief='flat',
                        cursor='hand2',
                        command=lambda p=palabra: self.verificar_seleccion(p)
                    )
                    btn.image = img_data  # Mantener referencia
                
                btn.pack(expand=True, fill='both')
                self.botones_imagenes.append((btn, palabra))
                
                # Efectos hover
                btn.bind('<Enter>', lambda e, b=btn: b.config(bg='#FFFACD'))
                btn.bind('<Leave>', lambda e, b=btn: b.config(bg='white'))

        def verificar_seleccion(self, palabra_seleccionada):
            """Verifica si la imagen seleccionada es correcta"""
            if palabra_seleccionada == self.palabra_actual:
                self.respuesta_correcta()
            else:
                self.respuesta_incorrecta(palabra_seleccionada)

        def respuesta_correcta(self):
            """Maneja respuesta correcta con animación"""
            self.aciertos += 1
            
            # Animación de éxito
            self.animar_palabra_exito()
            
            # Mensaje motivacional
            mensajes = [
                "¡EXCELENTE! 🌟",
                "¡MUY BIEN! 👏",
                "¡PERFECTO! 🎉",
                "¡GENIAL! ⭐",
                "¡CORRECTO! ✨"
            ]
            
            messagebox.showinfo(
                "¡Muy bien!",
                f"{random.choice(mensajes)}\n\n'{self.palabra_actual}' es correcto"
            )
            
            self.actualizar_stats()
            
            # Siguiente palabra
            ventana.after(300, self.siguiente_palabra)

        def respuesta_incorrecta(self, palabra_seleccionada):
            """Maneja respuesta incorrecta"""
            self.errores += 1
            
            # Animación de error
            self.animar_palabra_error()
            
            messagebox.showwarning(
                "¡Intenta de nuevo!",
                f"❌ No es correcto\n\nBusca la imagen de: '{self.palabra_actual}'"
            )
            
            self.actualizar_stats()

        def animar_palabra_exito(self):
            """Animación verde para acierto"""
            def parpadear(veces):
                if veces < 6:
                    color = COLORES['secundario'] if veces % 2 == 0 else COLORES['texto_palabra']
                    self.label_palabra_mostrar.config(fg=color)
                    ventana.after(150, lambda: parpadear(veces + 1))
                else:
                    self.label_palabra_mostrar.config(fg=COLORES['texto_palabra'])
            
            parpadear(0)

        def animar_palabra_error(self):
            """Animación para error"""
            def parpadear(veces):
                if veces < 4:
                    bg = COLORES['error'] if veces % 2 == 0 else COLORES['card_bg']
                    self.label_palabra_mostrar.config(bg=bg)
                    ventana.after(200, lambda: parpadear(veces + 1))
                else:
                    self.label_palabra_mostrar.config(bg=COLORES['card_bg'])
            
            parpadear(0)

        def actualizar_stats(self):
            """Actualiza las estadísticas"""
            completadas = self.aciertos
            total = self.total_palabras
            
            self.label_stats.config(
                text=f"✅ Aciertos: {self.aciertos} | ❌ Errores: {self.errores} | 📊 Progreso: {completadas}/{total}"
            )

        def finalizar_juego(self):
            """Finaliza el juego y guarda resultados"""
            tiempo_total = time.time() - self.inicio_tiempo
            puntaje = max(0, 100 - (self.errores * 15))
            
            mensaje = f"🎊 ¡JUEGO COMPLETADO! 🎊\n\n"
            mensaje += f"Asociaste {self.aciertos} palabras correctamente\n\n"
            mensaje += f"⏱️ Tiempo: {tiempo_total:.1f} segundos\n"
            mensaje += f"✅ Aciertos: {self.aciertos}\n"
            mensaje += f"❌ Errores: {self.errores}\n"
            mensaje += f"⭐ Puntaje: {puntaje}/100\n\n"
            
            if puntaje >= 90:
                mensaje += "🏆 ¡PERFECTO! ¡Dominas la asociación!"
            elif puntaje >= 70:
                mensaje += "👍 ¡MUY BIEN! Vas progresando"
            else:
                mensaje += "💪 ¡Buen trabajo! Sigue practicando"
            
            messagebox.showinfo("¡Completado!", mensaje)
            
            # Guardar resultado (actividad_id = 1 para Lotería)
            actividad_id = 1
            fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            insertar_resultado(estudiante_id, actividad_id, puntaje, tiempo_total, self.errores, fecha_actual)
            
            ventana.destroy()
            mostrar_panel_juegos(nombre_estudiante, estudiante_id, nivel)

    # Crear juego
    juego = LoteriaJuego()

    # BOTÓN VOLVER - Más compacto
    def volver():
        ventana.destroy()
        mostrar_panel_juegos(nombre_estudiante, estudiante_id, nivel)
    
    btn_volver = tk.Button(
        ventana,
        text="🏠 VOLVER AL MENÚ",
        command=volver,
        font=("Arial", 11, "bold"),  # Reducido de 12
        bg=COLORES['primario'],
        fg="white",
        padx=20,  # Reducido de 25
        pady=8,   # Reducido de 10
        relief='raised',
        borderwidth=3,
        cursor='hand2'
    )
    btn_volver.pack(side='bottom', pady=10)  # Reducido de 15

    # Iniciar juego
    juego.siguiente_palabra()

    ventana.mainloop()