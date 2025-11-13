# modules/estudiante_panel.py - ACTUALIZADO con Método Troncoso
import tkinter as tk
from tkinter import messagebox
from db import obtener_actividades, obtener_nivel_estudiante, guardar_nivel_estudiante
from .Fase_1 import abrir_loteria_palabras
from .Fase_2 import abrir_libro_leoleo
from .Fase_3 import abrir_carrera_palabras
from .Fase_4 import abrir_ordenar_palabra
import pygame
import os

# ============================================
# INICIALIZAR PYGAME PARA SONIDOS
# ============================================
pygame.mixer.init()

if not os.path.exists("sounds"):
    os.makedirs("sounds")

def reproducir_sonido(tipo):
    """Reproduce sonidos del sistema"""
    try:
        if tipo == "correcto":
            pygame.mixer.Sound("sounds/correcto.wav").play()
        elif tipo == "incorrecto":
            pygame.mixer.Sound("sounds/incorrecto.wav").play()
        elif tipo == "click":
            pygame.mixer.Sound("sounds/click.wav").play()
        elif tipo == "completado":
            pygame.mixer.Sound("sounds/completado.wav").play()
    except:
        pass

def abrir_estudiante(nombre_estudiante, estudiante_id):
    """Panel del estudiante con examen de admisión cada vez que inicia sesión."""
    
    # SIEMPRE mostrar el examen de admisión cada vez que el estudiante entre
    mostrar_examen_admision(nombre_estudiante, estudiante_id)

# ============================================
# EXAMEN DE ADMISIÓN
# ============================================
def mostrar_examen_admision(nombre_estudiante, estudiante_id):
    """Examen de admisión sencillo para clasificar al estudiante."""
    ventana = tk.Tk()
    ventana.title("🎯 Examen de Admisión")
    ventana.geometry("900x700")
    ventana.configure(bg="#E3F2FD")
    
    # Variables del examen
    pregunta_actual = [0]
    respuestas_correctas = [0]
    
    # Preguntas del examen
    preguntas = [
        {
            "pregunta": "¿Qué letra viene después de la A?",
            "opciones": ["B", "C", "D", "E"],
            "correcta": 0,
            "tipo": "letra"
        },
        {
            "pregunta": "¿Cuántos dedos tienes en UNA mano?",
            "opciones": ["3", "5", "7", "10"],
            "correcta": 1,
            "tipo": "numero"
        },
        {
            "pregunta": "¿De qué color es el sol?",
            "opciones": ["Azul", "Verde", "Amarillo", "Rojo"],
            "correcta": 2,
            "tipo": "color"
        },
        {
            "pregunta": "¿Qué animal hace 'GUAU GUAU'?",
            "opciones": ["Gato", "Perro", "Vaca", "Pato"],
            "correcta": 1,
            "tipo": "animal"
        },
        {
            "pregunta": "¿Cuánto es 2 + 2?",
            "opciones": ["3", "4", "5", "6"],
            "correcta": 1,
            "tipo": "suma"
        },
        {
            "pregunta": "¿Qué fruta es ROJA y redonda?",
            "opciones": ["Plátano", "Manzana", "Naranja", "Uva"],
            "correcta": 1,
            "tipo": "fruta"
        },
        {
            "pregunta": "La palabra 'CASA' empieza con:",
            "opciones": ["A", "S", "C", "H"],
            "correcta": 2,
            "tipo": "lectura"
        },
        {
            "pregunta": "¿Qué necesitas para escribir en un papel?",
            "opciones": ["Lápiz", "Cuchara", "Pelota", "Zapato"],
            "correcta": 0,
            "tipo": "logica"
        },
        {
            "pregunta": "¿Cuál es MÁS GRANDE?",
            "opciones": ["Hormiga", "Perro", "Ratón", "Gato"],
            "correcta": 1,
            "tipo": "tamaño"
        },
        {
            "pregunta": "¿Qué forma tiene una PELOTA?",
            "opciones": ["Cuadrado", "Triángulo", "Círculo", "Rectángulo"],
            "correcta": 2,
            "tipo": "forma"
        }
    ]
    
    # Header
    header = tk.Frame(ventana, bg="#1976D2", height=100)
    header.pack(fill='x')
    header.pack_propagate(False)
    
    tk.Label(
        header,
        text=f"¡Hola {nombre_estudiante}! 👋",
        font=("Comic Sans MS", 24, "bold"),
        bg="#1976D2",
        fg="white"
    ).pack(pady=10)
    
    tk.Label(
        header,
        text="🎯 Responde estas preguntas para empezar",
        font=("Arial", 14),
        bg="#1976D2",
        fg="white"
    ).pack()
    
    # Área de contenido
    content_frame = tk.Frame(ventana, bg="#E3F2FD")
    content_frame.pack(fill='both', expand=True, padx=40, pady=40)
    
    # Barra de progreso
    progreso_frame = tk.Frame(content_frame, bg="white", relief='solid', borderwidth=2, height=50)
    progreso_frame.pack(fill='x', pady=(0, 30))
    progreso_frame.pack_propagate(False)
    
    progreso_label = tk.Label(
        progreso_frame,
        text="Pregunta 1 de 10",
        font=("Arial", 12, "bold"),
        bg="white",
        fg="#1976D2"
    )
    progreso_label.pack(expand=True)
    
    # Frame de pregunta
    pregunta_frame = tk.Frame(content_frame, bg="white", relief='solid', borderwidth=3, padx=30, pady=30)
    pregunta_frame.pack(fill='both', expand=True)
    
    # Label de pregunta
    pregunta_label = tk.Label(
        pregunta_frame,
        text="",
        font=("Comic Sans MS", 20, "bold"),
        bg="white",
        fg="#333",
        wraplength=700,
        justify='center'
    )
    pregunta_label.pack(pady=30)
    
    # Frame de opciones
    opciones_frame = tk.Frame(pregunta_frame, bg="white")
    opciones_frame.pack(expand=True)
    
    def mostrar_pregunta():
        """Muestra la pregunta actual"""
        idx = pregunta_actual[0]
        
        if idx >= len(preguntas):
            finalizar_examen()
            return
        
        # Actualizar progreso
        progreso_label.config(text=f"Pregunta {idx + 1} de {len(preguntas)}")
        
        # Mostrar pregunta
        pregunta_label.config(text=preguntas[idx]["pregunta"])
        
        # Limpiar opciones anteriores
        for widget in opciones_frame.winfo_children():
            widget.destroy()
        
        # Crear botones de opciones
        colores_opciones = ["#FF9800", "#4CAF50", "#2196F3", "#E91E63"]
        
        for i, opcion in enumerate(preguntas[idx]["opciones"]):
            fila = i // 2
            columna = i % 2
            
            btn = tk.Button(
                opciones_frame,
                text=opcion,
                font=("Arial", 16, "bold"),
                bg=colores_opciones[i],
                fg="white",
                width=15,
                height=3,
                relief='raised',
                borderwidth=4,
                cursor='hand2',
                command=lambda i=i: verificar_respuesta(i)
            )
            btn.grid(row=fila, column=columna, padx=20, pady=15)
            
            # Efecto hover
            def on_enter(e, btn=btn):
                btn.config(relief='solid', borderwidth=5)
            
            def on_leave(e, btn=btn):
                btn.config(relief='raised', borderwidth=4)
            
            btn.bind('<Enter>', on_enter)
            btn.bind('<Leave>', on_leave)
    
    def verificar_respuesta(opcion_seleccionada):
        """Verifica si la respuesta es correcta"""
        idx = pregunta_actual[0]
        correcta = preguntas[idx]["correcta"]
        
        if opcion_seleccionada == correcta:
            respuestas_correctas[0] += 1
            reproducir_sonido("correcto")
            messagebox.showinfo("¡Correcto! 🎉", "¡Muy bien! Respuesta correcta")
        else:
            reproducir_sonido("incorrecto")
            messagebox.showinfo("Intenta de nuevo 💪", "No es correcta, pero sigue adelante")
        
        # Siguiente pregunta
        pregunta_actual[0] += 1
        mostrar_pregunta()
    
    def finalizar_examen():
        """Finaliza el examen y determina el nivel"""
        puntaje = respuestas_correctas[0]
        total = len(preguntas)
        porcentaje = (puntaje / total) * 100
        
        # Determinar nivel basado en porcentaje
        # 70% o menos → Nivel 1 (Solo Fase 1 y 2)
        # Más de 70% → Nivel 2 (Las 4 fases)
        if porcentaje > 70:
            nivel = 2
            mensaje = "¡EXCELENTE! 🌟\n\nHas demostrado un nivel AVANZADO\n\nTendrás acceso a las 4 fases"
            color = "#4CAF50"
        else:
            nivel = 1
            mensaje = "¡BUEN INICIO! 🎯\n\nComenzarás con las fases básicas\n\nFase 1 y Fase 2 disponibles"
            color = "#2196F3"
        
        # Guardar nivel en base de datos
        guardar_nivel_estudiante(estudiante_id, nivel)
        
        # Mostrar resultado
        reproducir_sonido("completado")
        
        resultado_ventana = tk.Toplevel(ventana)
        resultado_ventana.title("Resultado")
        resultado_ventana.geometry("600x550")  # Aumentado de 500x400 a 600x550
        resultado_ventana.configure(bg=color)
        resultado_ventana.transient(ventana)
        resultado_ventana.grab_set()
        
        # Centrar ventana
        resultado_ventana.update_idletasks()
        width = resultado_ventana.winfo_width()
        height = resultado_ventana.winfo_height()
        x = (resultado_ventana.winfo_screenwidth() // 2) - (width // 2)
        y = (resultado_ventana.winfo_screenheight() // 2) - (height // 2)
        resultado_ventana.geometry(f'{width}x{height}+{x}+{y}')
        
        tk.Label(
            resultado_ventana,
            text="🎓 RESULTADO DEL EXAMEN 🎓",
            font=("Comic Sans MS", 18, "bold"),
            bg=color,
            fg="white"
        ).pack(pady=25)
        
        tk.Label(
            resultado_ventana,
            text=mensaje,
            font=("Arial", 15, "bold"),  # Reducido de 16 a 15
            bg=color,
            fg="white",
            justify='center'
        ).pack(pady=20)
        
        tk.Label(
            resultado_ventana,
            text=f"Respuestas correctas: {puntaje}/{total}",
            font=("Arial", 14),
            bg=color,
            fg="white"
        ).pack(pady=12)
        
        tk.Label(
            resultado_ventana,
            text=f"Porcentaje: {porcentaje:.0f}%",
            font=("Arial", 14),
            bg=color,
            fg="white"
        ).pack(pady=12)
        
        def continuar():
            resultado_ventana.destroy()
            ventana.destroy()
            mostrar_panel_juegos(nombre_estudiante, estudiante_id, nivel)
        
        tk.Button(
            resultado_ventana,
            text="🎮 COMENZAR A JUGAR",
            font=("Arial", 14, "bold"),
            bg="white",
            fg=color,
            relief='raised',
            borderwidth=4,
            cursor='hand2',
            padx=30,
            pady=15,
            command=continuar
        ).pack(pady=35)  # Aumentado el espacio final para mejor visibilidad
    
    # Mostrar primera pregunta
    mostrar_pregunta()
    
    ventana.mainloop()

# ============================================
# PANEL DE JUEGOS - MÉTODO TRONCOSO
# ============================================
def mostrar_panel_juegos(nombre_estudiante, estudiante_id, nivel):
    """Panel de juegos con actividades según el Método Troncoso."""
    ventana = tk.Tk()
    ventana.title("🎮 MI ESPACIO DE JUEGOS")
    
    # Abrir en pantalla completa automáticamente
    ventana.attributes('-fullscreen', True)
    
    # Permitir salir de pantalla completa con ESC
    ventana.bind('<Escape>', lambda e: ventana.attributes('-fullscreen', False))
    
    COLORES = {
        'fondo': '#F3E5F5',
        'primario': '#9C27B0',
        'secundario': '#FF9800',
        'card_1': '#FFE0B2',
        'card_2': '#C8E6C9',
        'card_3': '#B3E5FC',
        'card_4': '#F8BBD0',
        'texto': '#4A148C',
        'boton_jugar': '#4CAF50'
    }
    
    ventana.configure(bg=COLORES['fondo'])

    # Header con nivel
    header_frame = tk.Frame(ventana, bg=COLORES['primario'], height=120)
    header_frame.pack(fill='x')
    header_frame.pack_propagate(False)
    
    tk.Label(
        header_frame,
        text=f"¡Hola, {nombre_estudiante}! 👋",
        font=("Comic Sans MS", 28, "bold"),
        bg=COLORES['primario'],
        fg="white"
    ).pack(pady=5)
    
    # Mostrar nivel
    niveles_texto = {
        1: "📘 NIVEL BÁSICO",
        2: "📗 NIVEL INTERMEDIO",
        3: "📕 NIVEL AVANZADO"
    }
    
    tk.Label(
        header_frame,
        text=niveles_texto.get(nivel, "📘 NIVEL BÁSICO"),
        font=("Arial", 14, "bold"),
        bg=COLORES['primario'],
        fg="#FFD700"
    ).pack()
    
    tk.Label(
        header_frame,
        text="✨ Método Troncoso - Aprendizaje Efectivo ✨",
        font=("Arial", 12),
        bg=COLORES['primario'],
        fg="white"
    ).pack()

    # Área de actividades con scroll
    canvas_frame = tk.Frame(ventana, bg=COLORES['fondo'])
    canvas_frame.pack(fill='both', expand=True, padx=20, pady=20)
    
    canvas = tk.Canvas(canvas_frame, bg=COLORES['fondo'], highlightthickness=0)
    scrollbar = tk.Scrollbar(canvas_frame, orient='vertical', command=canvas.yview)
    scrollable_frame = tk.Frame(canvas, bg=COLORES['fondo'])
    
    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )
    
    canvas.create_window((0, 0), window=scrollable_frame, anchor='nw')
    canvas.configure(yscrollcommand=scrollbar.set)
    
    def iniciar_actividad(actividad_id, nombre_actividad):
        """Inicia la actividad seleccionada con sonido"""
        reproducir_sonido("click")
        
        if nombre_actividad == "Lotería de Palabras":
            abrir_loteria_palabras(ventana, estudiante_id, nombre_estudiante, nivel)
        elif nombre_actividad == "Libro de Leo Leo":
            abrir_libro_leoleo(ventana, estudiante_id, nombre_estudiante, nivel)
        elif nombre_actividad == "Carrera de Palabras":
            abrir_carrera_palabras(ventana, estudiante_id, nombre_estudiante, nivel)
        elif nombre_actividad == "Ordenar la Palabra":
            abrir_ordenar_palabra(ventana, estudiante_id, nombre_estudiante, nivel)
        else:
            messagebox.showinfo(
                "Próximamente", 
                f"🚧 {nombre_actividad}\nestá en desarrollo\n\n¡Pronto estará disponible! 🎉"
            )

    # Obtener actividades filtradas por nivel
    actividades = obtener_actividades()
    
    # Filtrar actividades según nivel (MÉTODO TRONCOSO)
    actividades_filtradas = []
    for act in actividades:
        act_id, nombre, descripcion, tipo = act
        # Nivel 1: Solo Fase 1 y Fase 2 (Básico - 70% o menos en examen)
        if nivel == 1 and nombre in ["Lotería de Palabras", "Libro de Leo Leo"]:
            actividades_filtradas.append(act)
        # Nivel 2: Las 4 Fases (Avanzado - Más de 70% en examen)
        elif nivel == 2 and nombre in ["Lotería de Palabras", "Libro de Leo Leo", "Carrera de Palabras", "Ordenar la Palabra"]:
            actividades_filtradas.append(act)
    
    if not actividades_filtradas:
        tk.Label(
            scrollable_frame,
            text="No hay actividades disponibles 😢\n\nPor favor contacta a tu profesor",
            font=("Arial", 16),
            bg=COLORES['fondo'],
            fg=COLORES['texto']
        ).pack(pady=50)
    else:
        # Configuración de actividades con título compacto (en orden 1-4)
        actividad_config = {
            "Lotería de Palabras": {
                "emoji": "🎯", 
                "color": COLORES['card_1'], 
                "titulo": "Fase 1 - Asociación",
                "descripcion": "Asocia la palabra escrita con la imagen correcta",
                "orden": 1
            },
            "Libro de Leo Leo": {
                "emoji": "📖", 
                "color": COLORES['card_2'], 
                "titulo": "Fase 2 - Selección",
                "descripcion": "Lee y selecciona la palabra correcta",
                "orden": 2
            },
            "Carrera de Palabras": {
                "emoji": "🏁", 
                "color": COLORES['card_3'], 
                "titulo": "Fase 3 - Clasificación",
                "descripcion": "Clasifica y agrupa palabras similares",
                "orden": 3
            },
            "Ordenar la Palabra": {
                "emoji": "✏️", 
                "color": COLORES['card_4'], 
                "titulo": "Fase 4 - Construcción",
                "descripcion": "Ordena las letras para formar palabras",
                "orden": 4
            }
        }
        
        # Ordenar actividades según el orden de las fases (1, 2, 3, 4)
        actividades_ordenadas = sorted(
            actividades_filtradas,
            key=lambda x: actividad_config.get(x[1], {"orden": 999})["orden"]
        )
        
        # Frame contenedor para centrar las cards
        juegos_container = tk.Frame(scrollable_frame, bg=COLORES['fondo'])
        juegos_container.pack(expand=True, anchor='center', pady=50)
        
        # Crear las 4 cards en una sola fila (ordenadas)
        for i, actividad in enumerate(actividades_ordenadas):
            actividad_id, nombre, descripcion_db, tipo = actividad
            config = actividad_config.get(nombre, {
                "emoji": "🎮", 
                "color": COLORES['card_1'], 
                "titulo": "Juego Educativo",
                "descripcion": descripcion_db
            })
            
            # Card con diseño mejorado
            card = tk.Frame(
                juegos_container,
                bg=config['color'],
                relief='raised',
                borderwidth=5,
                width=280,
                height=350
            )
            card.grid(row=0, column=i, padx=15, pady=10)
            card.grid_propagate(False)
            
            # Efectos hover más llamativos
            def on_enter(e, card=card):
                card.config(relief='solid', borderwidth=6, bg='#FFFACD')
            
            def on_leave(e, card=card, original_color=config['color']):
                card.config(relief='raised', borderwidth=5, bg=original_color)
            
            card.bind('<Enter>', on_enter)
            card.bind('<Leave>', on_leave)
            
            # Emoji grande
            tk.Label(
                card,
                text=config['emoji'],
                font=("Arial", 70),
                bg=config['color']
            ).pack(pady=(15, 10))
            
            # Título compacto (Fase + Tipo)
            tk.Label(
                card,
                text=config['titulo'],
                font=("Comic Sans MS", 13, "bold"),
                bg=config['color'],
                fg=COLORES['primario'],
                wraplength=240
            ).pack(pady=(0, 8))
            
            # Descripción
            tk.Label(
                card,
                text=config['descripcion'],
                font=("Arial", 10),
                bg=config['color'],
                fg=COLORES['texto'],
                wraplength=230,
                justify='center'
            ).pack(pady=(0, 15))
            
            # Botón jugar más atractivo
            btn_jugar = tk.Button(
                card,
                text="🎮 ¡JUGAR!",
                command=lambda a_id=actividad_id, a_nombre=nombre: iniciar_actividad(a_id, a_nombre),
                font=("Arial", 13, "bold"),
                bg=COLORES['boton_jugar'],
                fg="white",
                activebackground='#45a049',
                relief='raised',
                borderwidth=4,
                cursor="hand2",
                padx=25,
                pady=10
            )
            btn_jugar.pack(pady=(0, 15))
            
            # Efectos hover del botón
            def btn_enter(e, btn=btn_jugar):
                btn.config(bg='#45a049', font=("Arial", 14, "bold"))
            
            def btn_leave(e, btn=btn_jugar):
                btn.config(bg=COLORES['boton_jugar'], font=("Arial", 13, "bold"))
            
            btn_jugar.bind('<Enter>', btn_enter)
            btn_jugar.bind('<Leave>', btn_leave)

        # Configurar todas las columnas para que tengan el mismo peso
        for i in range(len(actividades_filtradas)):
            juegos_container.grid_columnconfigure(i, weight=1)

    canvas.pack(side='left', fill='both', expand=True)
    scrollbar.pack(side='right', fill='y')

    # Footer con botón de salir
    footer_frame = tk.Frame(ventana, bg=COLORES['primario'], height=70)
    footer_frame.pack(side='bottom', fill='x')
    footer_frame.pack_propagate(False)
    
    def cerrar_sesion_estudiante():
        """Cierra la sesión del estudiante y regresa al login"""
        if messagebox.askyesno("Salir", "¿Estás seguro que deseas salir?"):
            ventana.destroy()
            # Importar y ejecutar el login nuevamente
            import main
            main.ejecutar_login()
    
    btn_salir = tk.Button(
        footer_frame,
        text="👋 SALIR",
        command=cerrar_sesion_estudiante,
        font=("Arial", 16, "bold"),
        bg=COLORES['secundario'],
        fg="white",
        relief='raised',
        borderwidth=3,
        cursor="hand2",
        padx=40,
        pady=10
    )
    btn_salir.pack(expand=True)
    
    def salir_enter(e):
        btn_salir.config(bg='#F57C00')
    
    def salir_leave(e):
        btn_salir.config(bg=COLORES['secundario'])
    
    btn_salir.bind('<Enter>', salir_enter)
    btn_salir.bind('<Leave>', salir_leave)

    ventana.mainloop()