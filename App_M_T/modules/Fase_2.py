# modules/fase_2.py - FASE 2: SELECCIÓN (Método Troncoso)
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import random
import time
from datetime import datetime
from db import insertar_resultado
import os
import pyttsx3
import threading
from resource_path import resource_path

def abrir_libro_leoleo(ventana_anterior, estudiante_id, nombre_estudiante, nivel):
    """
    FASE 2: SELECCIÓN - Libro de Leo Leo
    El niño lee frases completas y selecciona la imagen correcta.
    Letras en MINÚSCULAS y COLOR ROJO según Método Troncoso.
    """
    ventana_anterior.destroy()
    from modules.estudiante_panel import mostrar_panel_juegos

    ventana = tk.Tk()
    ventana.title("📖 Fase 2: Selección")
    ventana.geometry("800x600")  # Reducido de 900x750
    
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
        'fondo': '#FFF5EE',          # Crema claro
        'primario': '#FF6347',       # Tomate
        'secundario': '#32CD32',     # Verde lima
        'exito': '#90EE90',
        'error': '#FFB6C1',
        'texto_frase': '#DC143C',    # ROJO para frases
        'card_bg': '#FFFAF0',
        'libro_bg': '#FFFFF0'
    }
    
    ventana.configure(bg=COLORES['fondo'])

    # ============================================
    # BANCO DE FRASES CON IMÁGENES
    # ============================================
    
    FRASES_IMAGENES = {
        # Frases sencillas - Nivel 1
        "el niño come pan": {
        "correcta": ("🧒🍞", resource_path("images/nino_come_pan.png")),
        "distractores": [
            ("🧒💤", resource_path("images/nino_duerme.png"), "el niño duerme"),
            ("🧒🏃", resource_path("images/nino_corre.png"), "el niño corre")
        ]
    },
        "el perro corre": {
        "correcta": ("🐕💨", resource_path("images/perro_corre.png")),
        "distractores": [
            ("🐕💤", resource_path("images/perro_duerme.png"), "el perro duerme"),
            ("🐕🍖", resource_path("images/perro_come.png"), "el perro come")
        ]
    },
    "la niña lee": {
        "correcta": ("👧📖", resource_path("images/nina_lee.png")),
        "distractores": [
            ("👧✏️", resource_path("images/nina_escribe.png"), "la niña escribe"),
            ("👧⚽", resource_path("images/nina_juega.png"), "la niña juega")
        ]
    },
    "el gato bebe agua": {
        "correcta": ("🐱💧", resource_path("images/gato_bebe.png")),
        "distractores": [
            ("🐱💤", resource_path("images/gato_duerme.png"), "el gato duerme"),
            ("🐱🐟", resource_path("images/gato_come.png"), "el gato come")
        ]
    },
    "mamá cocina": {
        "correcta": ("👩‍🍳🍲", resource_path("images/mama_cocina.png")),
        "distractores": [
            ("👩📖", resource_path("images/mama_lee.png"), "mamá lee"),
            ("👩🧹", resource_path("images/mama_limpia.png"), "mamá limpia")
        ]
    },
        "el pato nada en el agua": {
            "correcta": ("🦆💦", resource_path("images/pato_nada.png")),
            "distractores": [
                ("🦆🍞", resource_path("images/pato_come.png"), "el pato come"),
                ("🦆🪹", resource_path("images/pato_nido.png"), "el pato en su nido")
            ]
        },
        "el sol brilla en el cielo": {
            "correcta": ("☀️🌤️", resource_path("images/sol_brilla.png")),
            "distractores": [
                ("🌙⭐", resource_path("images/noche_luna.png"), "la luna y las estrellas"),
                ("🌧️☁️", resource_path("images/lluvia.png"), "llueve")
            ]
        },
        "la pelota rueda": {
            "correcta": ("⚽💨", resource_path("images/pelota_rueda.png")),
            "distractores": [
                ("⚽🧒", resource_path("images/nino_pelota.png"), "el niño con pelota"),
                ("⚽📦", resource_path("images/pelota_caja.png"), "pelota en caja")
            ]
        }
    }

    # ============================================
    # CLASE DEL JUEGO
    # ============================================
    class LibroLeoLeo:
        def __init__(self):
            self.errores = 0
            self.aciertos = 0
            self.inicio_tiempo = time.time()
            self.total_frases = 5  # Frases por sesión
            
            # Verificar si el motor de voz está disponible
            try:
                test_engine = pyttsx3.init()
                test_engine.stop()
                self.engine = True  # Marca que el motor está disponible
            except Exception as e:
                print(f"⚠️ Error verificando motor de voz: {e}")
                self.engine = False
            
            # Seleccionar frases aleatorias
            todas_frases = list(FRASES_IMAGENES.keys())
            random.shuffle(todas_frases)
            self.frases_juego = todas_frases[:self.total_frases]
            
            self.frase_actual = None
            self.pagina = 1  # Página del libro
            
            # Referencias UI
            self.label_frase = None
            self.label_stats = None
            self.frame_opciones = None
            self.btn_leer = None
            self.ventana_seleccion = None  # Para la subventana de selección
            
            self.setup_ui()

        def setup_ui(self):
            """Configura la interfaz del libro"""
            # HEADER - Más amigable con gradiente simulado
            header = tk.Frame(ventana, bg=COLORES['primario'], height=80)
            header.pack(fill='x')
            header.pack_propagate(False)
            
            # Título principal con emoji más grande
            tk.Label(
                header,
                text="📖 FASE 2: SELECCIÓN",
                font=("Comic Sans MS", 22, "bold"),
                bg=COLORES['primario'],
                fg="white"
            ).pack(pady=5)
            
            # Subtítulo más amigable
            tk.Label(
                header,
                text="Lee la frase y selecciona la imagen correcta",
                font=("Comic Sans MS", 12),
                bg=COLORES['primario'],
                fg="white"
            ).pack()

            # ESTADÍSTICAS - Más visual con emojis grandes
            stats_frame = tk.Frame(ventana, bg=COLORES['fondo'])
            stats_frame.pack(pady=8)
            
            self.label_stats = tk.Label(
                stats_frame,
                text=f"📚 Página: 1  |  ✅ {self.aciertos}/{self.total_frases}  |  ❌ Errores: 0",
                font=("Comic Sans MS", 13, "bold"),
                bg=COLORES['fondo'],
                fg="#444"
            )
            self.label_stats.pack()

            # CONTENEDOR PRINCIPAL DEL LIBRO - Diseño más amigable
            libro_container = tk.Frame(ventana, bg=COLORES['fondo'])
            libro_container.pack(pady=15, padx=30, fill='both', expand=True)
            
            # LIBRO (área de lectura) - Más amigable con bordes redondeados simulados
            libro_frame = tk.Frame(
                libro_container,
                bg=COLORES['libro_bg'],
                relief='groove',
                borderwidth=4
            )
            libro_frame.pack(fill='x', pady=5)
            
            # Decoración superior del libro
            tk.Label(
                libro_frame,
                text="📄 ✨ LEE LA FRASE ✨ 📄",
                font=("Comic Sans MS", 13, "bold"),
                bg=COLORES['libro_bg'],
                fg=COLORES['primario']
            ).pack(pady=8)
            
            # Frase en MINÚSCULAS y ROJO - Con más espacio
            self.label_frase = tk.Label(
                libro_frame,
                text="",
                font=("Comic Sans MS", 30, "bold"),  # Fuente más amigable
                bg=COLORES['libro_bg'],
                fg=COLORES['texto_frase'],  # ROJO según Método Troncoso
                wraplength=700,
                justify='center',
                pady=15
            )
            self.label_frase.pack(pady=5)
            
            # Frame para el botón - centrado y destacado
            btn_frame = tk.Frame(libro_frame, bg=COLORES['libro_bg'])
            btn_frame.pack(pady=10)
            
            # Botón para escuchar - Más grande y amigable
            self.btn_leer = tk.Button(
                btn_frame,
                text="🔊  ESCUCHAR FRASE  🎧",
                font=("Comic Sans MS", 12, "bold"),
                bg=COLORES['secundario'],
                fg="white",
                relief='raised',
                borderwidth=3,
                cursor='hand2',
                padx=25,
                pady=10,
                command=self.leer_frase_voz
            )
            self.btn_leer.pack()
            
            # Efecto hover para el botón
            def on_enter(e):
                self.btn_leer.config(bg='#2eb82e')  # Verde más brillante
            
            def on_leave(e):
                self.btn_leer.config(bg=COLORES['secundario'])
            
            self.btn_leer.bind('<Enter>', on_enter)
            self.btn_leer.bind('<Leave>', on_leave)

            # Mensaje de instrucción - Más amigable y colorido
            instruccion_frame = tk.Frame(
                libro_container, 
                bg='#FFE4B5',  # Color durazno claro
                relief='ridge', 
                borderwidth=3
            )
            instruccion_frame.pack(pady=10, fill='x')
            
            tk.Label(
                instruccion_frame,
                text="🎯 Presiona el botón para escuchar la frase 🎯",
                font=("Comic Sans MS", 11, "bold"),
                bg='#FFE4B5',
                fg='#FF6347',
                pady=10
            ).pack()
            
            tk.Label(
                instruccion_frame,
                text="Luego selecciona la imagen que representa lo que leíste",
                font=("Comic Sans MS", 10),
                bg='#FFE4B5',
                fg='#666',
                pady=2
            ).pack()

        def cargar_imagen(self, emoji, ruta):
            """Carga imagen real o emoji temporal"""
            if os.path.exists(ruta):
                try:
                    img = Image.open(ruta)
                    img = img.resize((140, 140), Image.Resampling.LANCZOS)  # Reducido de 180
                    return ImageTk.PhotoImage(img), "imagen"
                except Exception as e:
                    print(f"⚠️ Error cargando imagen: {e}")
                    return emoji, "emoji"
            else:
                return emoji, "emoji"

        def siguiente_frase(self):
            """Muestra la siguiente frase del libro"""
            if not self.frases_juego:
                self.finalizar_juego()
                return
            
            self.frase_actual = self.frases_juego.pop(0)
            self.pagina = self.total_frases - len(self.frases_juego)
            
            # Mostrar frase en minúsculas
            self.label_frase.config(text=self.frase_actual.lower())
            
            # Ya no creamos opciones aquí - se mostrarán en la subventana
            
            self.actualizar_stats()

        def leer_frase_voz(self):
            """Lee la frase en voz alta y muestra ventana de selección"""
            if self.engine:
                # Deshabilitar botón mientras se lee
                self.btn_leer.config(state='disabled', text='🔊 ESCUCHANDO...')
                
                def leer_en_thread():
                    try:
                        # Reinicializar el engine para cada frase
                        engine_temp = pyttsx3.init()
                        engine_temp.setProperty('rate', 150)
                        engine_temp.setProperty('volume', 1.0)
                        
                        # Intentar configurar voz en español
                        voices = engine_temp.getProperty('voices')
                        for voice in voices:
                            if 'spanish' in voice.name.lower() or 'español' in voice.name.lower():
                                engine_temp.setProperty('voice', voice.id)
                                break
                        
                        # Leer la frase
                        engine_temp.say(self.frase_actual)
                        engine_temp.runAndWait()
                        engine_temp.stop()
                        
                    except Exception as e:
                        print(f"Error al leer frase: {e}")
                    finally:
                        # Después de leer, mostrar ventana de selección
                        ventana.after(100, self.mostrar_ventana_seleccion)
                        # Rehabilitar botón
                        ventana.after(100, lambda: self.btn_leer.config(state='normal', text='🔊 ESCUCHAR FRASE'))
                
                # Ejecutar en thread separado para no bloquear la UI
                threading.Thread(target=leer_en_thread, daemon=True).start()
            else:
                # Si no hay motor de voz, solo mostrar la ventana
                self.mostrar_ventana_seleccion()
        
        def mostrar_ventana_seleccion(self):
            """Abre una subventana con las imágenes para seleccionar"""
            # Si ya hay una ventana abierta, cerrarla
            if self.ventana_seleccion and self.ventana_seleccion.winfo_exists():
                self.ventana_seleccion.destroy()
            
            # Crear ventana modal
            self.ventana_seleccion = tk.Toplevel(ventana)
            self.ventana_seleccion.title("🎯 Selecciona la imagen correcta")
            self.ventana_seleccion.geometry("750x500")
            self.ventana_seleccion.configure(bg='#FFF8DC')  # Fondo suave
            
            # Hacer la ventana modal
            self.ventana_seleccion.transient(ventana)
            self.ventana_seleccion.grab_set()
            
            # Centrar ventana
            self.ventana_seleccion.update_idletasks()
            width = self.ventana_seleccion.winfo_width()
            height = self.ventana_seleccion.winfo_height()
            x = (self.ventana_seleccion.winfo_screenwidth() // 2) - (width // 2)
            y = (self.ventana_seleccion.winfo_screenheight() // 2) - (height // 2)
            self.ventana_seleccion.geometry(f'{width}x{height}+{x}+{y}')
            
            # Header de la subventana - Más amigable
            header_sub = tk.Frame(self.ventana_seleccion, bg='#FFB347', height=70)  # Naranja suave
            header_sub.pack(fill='x')
            header_sub.pack_propagate(False)
            
            tk.Label(
                header_sub,
                text="🎯 ¡Elige la imagen correcta! 🎯",
                font=("Comic Sans MS", 18, "bold"),
                bg='#FFB347',
                fg="white"
            ).pack(pady=20)
            
            # Recordatorio de la frase - Más destacado y amigable
            frase_frame = tk.Frame(
                self.ventana_seleccion, 
                bg='#FFFACD',  # Amarillo limón claro
                relief='ridge', 
                borderwidth=4
            )
            frase_frame.pack(pady=20, padx=30, fill='x')
            
            tk.Label(
                frase_frame,
                text="📖 Recuerda la frase:",
                font=("Comic Sans MS", 11, "bold"),
                bg='#FFFACD',
                fg='#666'
            ).pack(pady=5)
            
            tk.Label(
                frase_frame,
                text=self.frase_actual.lower(),
                font=("Comic Sans MS", 26, "bold"),
                bg='#FFFACD',
                fg=COLORES['texto_frase'],  # Rojo
                pady=8
            ).pack()
            
            # Mensaje de instrucción
            tk.Label(
                self.ventana_seleccion,
                text="👇 Haz clic en la imagen que representa esta frase 👇",
                font=("Comic Sans MS", 11),
                bg='#FFF8DC',
                fg='#FF6347'
            ).pack(pady=5)
            
            # Frame para las opciones de imágenes
            opciones_frame = tk.Frame(self.ventana_seleccion, bg='#FFF8DC')
            opciones_frame.pack(pady=15, padx=40, fill='both', expand=True)
            
            # Configurar grid para centrar
            opciones_frame.grid_columnconfigure(0, weight=1)
            opciones_frame.grid_columnconfigure(1, weight=1)
            opciones_frame.grid_columnconfigure(2, weight=1)
            
            # Obtener imágenes
            datos_frase = FRASES_IMAGENES[self.frase_actual]
            correcta = datos_frase["correcta"]
            distractores = datos_frase["distractores"]
            
            # Mezclar opciones
            opciones = [("correcta", correcta)] + [("incorrecta", d) for d in distractores]
            random.shuffle(opciones)
            
            # Crear botones de imágenes - Más amigables
            for idx, (tipo, datos) in enumerate(opciones):
                if tipo == "correcta":
                    emoji, ruta = datos
                    img_data, img_tipo = self.cargar_imagen(emoji, ruta)
                    es_correcta = True
                else:
                    emoji, ruta, desc = datos
                    img_data, img_tipo = self.cargar_imagen(emoji, ruta)
                    es_correcta = False
                
                # Frame para imagen - Con sombra simulada
                shadow_frame = tk.Frame(
                    opciones_frame,
                    bg='#CCC',
                    relief='flat'
                )
                shadow_frame.grid(row=0, column=idx, padx=18, pady=12)
                
                img_frame = tk.Frame(
                    shadow_frame,
                    bg='white',
                    relief='raised',
                    borderwidth=4,
                    width=180,
                    height=180
                )
                img_frame.pack(padx=2, pady=2)
                img_frame.grid_propagate(False)
                
                if img_tipo == "emoji":
                    btn = tk.Button(
                        img_frame,
                        text=img_data,
                        font=("Arial", 75),
                        bg='white',
                        relief='flat',
                        cursor='hand2',
                        command=lambda c=es_correcta: self.verificar_seleccion_subventana(c)
                    )
                else:
                    btn = tk.Button(
                        img_frame,
                        image=img_data,
                        bg='white',
                        relief='flat',
                        cursor='hand2',
                        command=lambda c=es_correcta: self.verificar_seleccion_subventana(c)
                    )
                    btn.image = img_data
                
                btn.pack(expand=True, fill='both')
                
                # Efectos hover más pronunciados
                def make_hover(button, frame):
                    def on_enter(e):
                        button.config(bg='#FFFACD')
                        frame.config(borderwidth=5, relief='solid')
                    
                    def on_leave(e):
                        button.config(bg='white')
                        frame.config(borderwidth=4, relief='raised')
                    
                    return on_enter, on_leave
                
                enter_func, leave_func = make_hover(btn, img_frame)
                btn.bind('<Enter>', enter_func)
                btn.bind('<Leave>', leave_func)
        
        def verificar_seleccion_subventana(self, es_correcta):
            """Verifica la selección desde la subventana"""
            # Cerrar ventana de selección
            if self.ventana_seleccion and self.ventana_seleccion.winfo_exists():
                self.ventana_seleccion.destroy()
            
            # Verificar respuesta
            if es_correcta:
                self.respuesta_correcta()
            else:
                self.respuesta_incorrecta()

        def respuesta_correcta(self):
            """Maneja respuesta correcta"""
            self.aciertos += 1
            
            # Animación
            self.animar_frase_exito()
            
            messagebox.showinfo(
                "¡Excelente! 🎉",
                f"¡Muy bien!\n\n'{self.frase_actual}'\n\n✅ Seleccionaste la imagen correcta"
            )
            
            self.actualizar_stats()
            ventana.after(300, self.siguiente_frase)

        def respuesta_incorrecta(self):
            """Maneja respuesta incorrecta"""
            self.errores += 1
            
            # Animación
            self.animar_frase_error()
            
            messagebox.showwarning(
                "Intenta de nuevo",
                f"❌ No es correcta\n\nVuelve a leer:\n'{self.frase_actual}'\n\nY busca la imagen correcta"
            )
            
            self.actualizar_stats()

        def animar_frase_exito(self):
            """Animación de éxito"""
            def parpadear(veces):
                if veces < 6:
                    color = COLORES['secundario'] if veces % 2 == 0 else COLORES['texto_frase']
                    self.label_frase.config(fg=color)
                    ventana.after(150, lambda: parpadear(veces + 1))
                else:
                    self.label_frase.config(fg=COLORES['texto_frase'])
            
            parpadear(0)

        def animar_frase_error(self):
            """Animación de error"""
            def parpadear(veces):
                if veces < 4:
                    bg = COLORES['error'] if veces % 2 == 0 else COLORES['libro_bg']
                    self.label_frase.config(bg=bg)
                    ventana.after(200, lambda: parpadear(veces + 1))
                else:
                    self.label_frase.config(bg=COLORES['libro_bg'])
            
            parpadear(0)

        def actualizar_stats(self):
            """Actualiza estadísticas"""
            self.label_stats.config(
                text=f"📚 Página: {self.pagina}  |  ✅ {self.aciertos}/{self.total_frases}  |  ❌ Errores: {self.errores}"
            )

        def finalizar_juego(self):
            """Finaliza el juego"""
            tiempo_total = time.time() - self.inicio_tiempo
            puntaje = max(0, 100 - (self.errores * 15))
            
            mensaje = f"🎊 ¡LIBRO COMPLETADO! 🎊\n\n"
            mensaje += f"Leíste y comprendiste {self.aciertos} frases\n\n"
            mensaje += f"⏱️ Tiempo: {tiempo_total:.1f} segundos\n"
            mensaje += f"✅ Aciertos: {self.aciertos}\n"
            mensaje += f"❌ Errores: {self.errores}\n"
            mensaje += f"⭐ Puntaje: {puntaje}/100\n\n"
            
            if puntaje >= 90:
                mensaje += "🏆 ¡PERFECTO! ¡Excelente comprensión!"
            elif puntaje >= 70:
                mensaje += "👍 ¡MUY BIEN! Comprendes muy bien"
            else:
                mensaje += "💪 ¡Buen trabajo! Sigue leyendo"
            
            messagebox.showinfo("¡Completado!", mensaje)
            
            # Guardar resultado (actividad_id = 2)
            actividad_id = 2
            fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            insertar_resultado(estudiante_id, actividad_id, puntaje, tiempo_total, self.errores, fecha_actual)
            
            ventana.destroy()
            mostrar_panel_juegos(nombre_estudiante, estudiante_id, nivel)

    # Crear juego
    juego = LibroLeoLeo()

    # BOTÓN VOLVER - Más amigable
    def volver():
        ventana.destroy()
        mostrar_panel_juegos(nombre_estudiante, estudiante_id, nivel)
    
    btn_volver = tk.Button(
        ventana,
        text="🏠  VOLVER AL MENÚ  🏠",
        command=volver,
        font=("Comic Sans MS", 12, "bold"),
        bg='#FF6347',  # Tomate
        fg="white",
        padx=30,
        pady=12,
        relief='raised',
        borderwidth=4,
        cursor='hand2'
    )
    btn_volver.pack(side='bottom', pady=15)
    
    # Efecto hover para botón volver
    def on_enter_volver(e):
        btn_volver.config(bg='#FF4500')  # Naranja rojizo
    
    def on_leave_volver(e):
        btn_volver.config(bg='#FF6347')
    
    btn_volver.bind('<Enter>', on_enter_volver)
    btn_volver.bind('<Leave>', on_leave_volver)

    # Iniciar juego
    juego.siguiente_frase()

    ventana.mainloop()