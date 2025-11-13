# modules/profesor_panel.py - Versión CORREGIDA con Scroll en Tablas

import tkinter as tk
from tkinter import messagebox, filedialog, ttk
from db import (obtener_metricas_profesor, obtener_actividad_reciente, obtener_usuarios,
                agregar_usuario, actualizar_usuario, eliminar_usuario, obtener_reporte_estudiante,
                obtener_estudiantes_para_reportes, obtener_actividades, insertar_actividad,
                obtener_datos_usuario, actualizar_contrasena_usuario,
                registrar_ingreso_profesor, cerrar_sesion_profesor,
                obtener_reporte_estudiante_por_dia, obtener_reporte_estudiante_por_mes,
                obtener_reporte_estudiante_por_rango)
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from datetime import datetime

def generar_retroalimentacion(actividad, puntaje, errores):
    """
    Genera un mensaje de retroalimentación personalizado según el desempeño
    
    Args:
        actividad: nombre de la actividad
        puntaje: puntaje obtenido (0-100)
        errores: número de errores cometidos
    
    Returns:
        str: mensaje de retroalimentación
    """
    # Detectar fase del Método Troncoso
    fase = "General"
    if "Fase 1" in actividad or "Percepción" in actividad:
        fase = "Fase 1 - Percepción Global"
    elif "Fase 2" in actividad or "Discriminación" in actividad:
        fase = "Fase 2 - Discriminación Visual"
    elif "Fase 3" in actividad or "Reconocimiento" in actividad:
        fase = "Fase 3 - Reconocimiento"
    elif "Fase 4" in actividad or "Lectura" in actividad:
        fase = "Fase 4 - Lectura"
    
    # Generar mensaje según puntaje (SIN EMOJIS para compatibilidad PDF)
    if puntaje >= 90:
        mensajes = [
            f"EXCELENTE - Domina {fase}",
            "Perfecto - Avanza al siguiente nivel",
            "Sobresaliente - Excelente comprensión"
        ]
    elif puntaje >= 70:
        mensajes = [
            f"MUY BIEN - Buen progreso en {fase}",
            "Bien hecho - Continúa practicando",
            "Buen trabajo - Vas por buen camino"
        ]
    elif puntaje >= 50:
        mensajes = [
            f"REGULAR - Necesita más práctica en {fase}",
            "Sigue intentando - Puedes mejorar",
            "Regular - Requiere refuerzo"
        ]
    elif puntaje >= 30:
        mensajes = [
            f"NECESITA MEJORAR - Reforzar {fase}",
            f"Bajo rendimiento - Repasar conceptos de {fase}",
            "Necesita apoyo adicional"
        ]
    else:
        mensajes = [
            f"REQUIERE ATENCION - Dificultades en {fase}",
            f"Atención urgente - Revisar estrategia en {fase}",
            "Necesita intervención individualizada"
        ]
    
    # Agregar nota sobre errores si son muchos
    mensaje = mensajes[0]
    if errores > 5:
        mensaje += f" ({errores} errores - Revisar)"
    elif errores > 3:
        mensaje += f" ({errores} errores)"
    
    return mensaje

def abrir_profesor(nombre_profesor, profesor_id):
    """Panel del profesor mejorado con registro de ingresos"""
    
    # REGISTRAR INGRESO AL ABRIR
    registrar_ingreso_profesor(profesor_id, nombre_profesor)
    
    ventana = tk.Tk()
    ventana.title("PANEL PROFESOR - Método Troncoso")
    
    # Abrir en pantalla completa automáticamente
    ventana.attributes('-fullscreen', True)
    
    # Permitir salir de pantalla completa con ESC
    ventana.bind('<Escape>', lambda e: ventana.attributes('-fullscreen', False))
    
    ventana.configure(bg="#FFFFFF")
    
    COLORES = {
        'primario': '#1976D2',
        'secundario': '#4CAF50',
        'advertencia': '#FF9800',
        'error': '#F44336',
        'fondo': '#F5F5F5',
        'card_bg': '#FFFFFF',
        'texto': '#333333'
    }

    frames = {}
    
    # Variables globales para actualización dinámica
    estudiante_var = None
    combo_estudiantes = None
    
    def actualizar_combo_reportes():
        """Actualiza el combo de estudiantes en reportes"""
        nonlocal estudiante_var, combo_estudiantes
        if estudiante_var and combo_estudiantes:
            # Obtener estudiantes actualizados (filtrados por profesor)
            estudiantes = obtener_estudiantes_para_reportes(profesor_id)
            estudiante_nombres = [e[1] for e in estudiantes]
            
            # Guardar selección actual
            seleccion_actual = estudiante_var.get()
            
            # Recrear el menú
            menu = combo_estudiantes["menu"]
            menu.delete(0, "end")
            
            for nombre in estudiante_nombres:
                menu.add_command(label=nombre, command=lambda value=nombre: estudiante_var.set(value))
            
            # Restaurar selección o poner la primera
            if seleccion_actual in estudiante_nombres:
                estudiante_var.set(seleccion_actual)
            elif estudiante_nombres:
                estudiante_var.set(estudiante_nombres[0])
    
    def mostrar_frame(nombre_frame):
        for frame in frames.values():
            frame.pack_forget()
        frames[nombre_frame].pack(side="left", fill="both", expand=True)
        
        if nombre_frame == "dashboard":
            recargar_dashboard()
        elif nombre_frame == "gestion_estudiantes":
            recargar_tabla_estudiantes()
        elif nombre_frame == "gestion_actividades":
            recargar_tabla_actividades()
        elif nombre_frame == "configuracion":
            recargar_configuracion()
        elif nombre_frame == "reportes":
            actualizar_combo_reportes()
            # actualizar_tabla_reportes se llama automáticamente por el trace

    # ============================================
    # MENÚ LATERAL
    # ============================================
    frame_menu = tk.Frame(ventana, bg=COLORES['primario'], width=200)
    frame_menu.pack(side="left", fill="y")
    frame_menu.pack_propagate(False)

    tk.Label(
        frame_menu,
        text="PANEL PROFESOR",
        font=("Comic Sans MS", 16, "bold"),
        bg=COLORES['primario'],
        fg="white"
    ).pack(pady=20)

    tk.Label(
        frame_menu,
        text=f"👤 {nombre_profesor}",
        font=("Arial", 10),
        bg=COLORES['primario'],
        fg="#E3F2FD"
    ).pack(pady=5)

    opciones = [
        ("📊 Dashboard", "dashboard"),
        ("👥 Estudiantes", "gestion_estudiantes"),
        ("🎮 Actividades", "gestion_actividades"),
        ("📈 Reportes", "reportes"),
        ("⚙️ Configuración", "configuracion"),
    ]

    for texto, nombre_frame in opciones:
        tk.Button(
            frame_menu,
            text=texto,
            font=("Arial", 11, "bold"),
            fg="white",
            bg=COLORES['primario'],
            activebackground=COLORES['secundario'],
            relief="flat",
            width=20,
            height=2,
            command=lambda n=nombre_frame: mostrar_frame(n)
        ).pack(pady=5, padx=10)

    def cerrar_y_registrar():
        """Cierra la sesión del profesor y regresa al login"""
        if messagebox.askyesno("Cerrar Sesión", "¿Estás seguro que deseas cerrar sesión?"):
            cerrar_sesion_profesor(profesor_id)
            ventana.destroy()
            # Importar y ejecutar el login nuevamente
            import main
            main.ejecutar_login()

    tk.Button(
        frame_menu,
        text="🚪 CERRAR SESIÓN",
        font=("Arial", 11, "bold"),
        fg="white",
        bg=COLORES['error'],
        activebackground="#D32F2F",
        relief="flat",
        width=20,
        height=2,
        command=cerrar_y_registrar
    ).pack(pady=(50, 10), padx=10)

    # ============================================
    # FRAME: DASHBOARD
    # ============================================
    frames["dashboard"] = tk.Frame(ventana, bg=COLORES['fondo'])

    header_dashboard = tk.Frame(frames["dashboard"], bg=COLORES['primario'], height=60)
    header_dashboard.pack(fill='x')
    header_dashboard.pack_propagate(False)

    tk.Label(
        header_dashboard,
        text="📊 DASHBOARD - RESUMEN GENERAL",
        font=("Comic Sans MS", 18, "bold"),
        bg=COLORES['primario'],
        fg="white"
    ).pack(expand=True)

    # Contenedor principal del dashboard (se recargará dinámicamente)
    content_dash_container = tk.Frame(frames["dashboard"], bg=COLORES['fondo'])
    content_dash_container.pack(fill='both', expand=True)

    def recargar_dashboard():
        """Recarga el dashboard con datos actualizados"""
        # Limpiar contenido anterior
        for widget in content_dash_container.winfo_children():
            widget.destroy()
        
        content_dash = tk.Frame(content_dash_container, bg=COLORES['fondo'])
        content_dash.pack(fill='both', expand=True, padx=30, pady=30)

        # Obtener métricas actualizadas
        estudiantes_activos, actividades_completadas, promedio_aciertos, horas_uso = obtener_metricas_profesor(profesor_id)

        metricas_frame = tk.Frame(content_dash, bg=COLORES['fondo'])
        metricas_frame.pack(pady=20, padx=20, fill='x')

        metricas = [
            ("👥", "Estudiantes Activos", str(estudiantes_activos or 0), COLORES['secundario']),
            ("🎮", "Actividades Disponibles", str(actividades_completadas or 0), COLORES['advertencia']),
            ("⭐", "Promedio Aciertos", f"{promedio_aciertos:.1f}%" if promedio_aciertos else "0%", COLORES['primario']),
            ("⏱️", "Horas de Uso Hoy", str(horas_uso or 0), "#9C27B0"),
        ]

        for emoji, etiqueta, valor, color in metricas:
            card = tk.Frame(metricas_frame, bg=color, relief='solid', borderwidth=2, width=200, height=120)
            card.pack(side='left', padx=20, pady=10, fill='both', expand=True)
            card.pack_propagate(False)

            tk.Label(card, text=emoji, font=("Arial", 40), bg=color).pack(pady=(10, 0))
            tk.Label(card, text=valor, font=("Arial", 28, "bold"), bg=color, fg="white").pack()
            tk.Label(card, text=etiqueta, font=("Arial", 11), bg=color, fg="white").pack(pady=(0, 10))

        tk.Label(
            content_dash,
            text="📈 ACTIVIDAD RECIENTE",
            font=("Arial", 14, "bold"),
            bg=COLORES['fondo'],
            fg=COLORES['texto']
        ).pack(anchor='w', padx=20, pady=(20, 10))

        actividad_frame = tk.Frame(content_dash, bg=COLORES['fondo'])
        actividad_frame.pack(padx=20, fill='both')

        actividad_reciente = obtener_actividad_reciente(profesor_id)
        if actividad_reciente:
            for estudiante, actividad, puntaje, _ in actividad_reciente:
                item_frame = tk.Frame(actividad_frame, bg=COLORES['card_bg'], relief='solid', borderwidth=1)
                item_frame.pack(fill='x', pady=5)

                tk.Label(
                    item_frame,
                    text=f"✅ {estudiante} completó '{actividad}' con {puntaje:.0f}%",
                    font=("Arial", 11),
                    bg=COLORES['card_bg'],
                    fg=COLORES['texto']
                ).pack(side='left', padx=10, pady=8)
                
                tk.Label(
                    item_frame,
                    text="Hace poco",
                    font=("Arial", 10),
                    bg=COLORES['card_bg'],
                    fg="#999"
                ).pack(side='right', padx=10, pady=8)
        else:
            tk.Label(
                actividad_frame,
                text="No hay actividad reciente",
                font=("Arial", 11),
                bg=COLORES['fondo'],
                fg="#999"
            ).pack(pady=20)
    
    # Cargar dashboard inicial
    recargar_dashboard()

    # ============================================
    # FRAME: GESTIÓN DE ESTUDIANTES (CON SCROLL)
    # ============================================
    frames["gestion_estudiantes"] = tk.Frame(ventana, bg=COLORES['fondo'])

    header_est = tk.Frame(frames["gestion_estudiantes"], bg=COLORES['secundario'], height=60)
    header_est.pack(fill='x')
    header_est.pack_propagate(False)

    tk.Label(
        header_est,
        text="👥 GESTIÓN DE ESTUDIANTES",
        font=("Comic Sans MS", 18, "bold"),
        bg=COLORES['secundario'],
        fg="white"
    ).pack(expand=True)

    # ============================================
    # TABLA CON SCROLL VERTICAL
    # ============================================
    tabla_frame = tk.Frame(frames["gestion_estudiantes"], bg=COLORES['fondo'])
    tabla_frame.pack(padx=20, pady=20, fill='both', expand=True)

    # Crear canvas y scrollbar
    canvas_estudiantes = tk.Canvas(tabla_frame, bg=COLORES['card_bg'], highlightthickness=0)
    scrollbar_estudiantes = ttk.Scrollbar(tabla_frame, orient="vertical", command=canvas_estudiantes.yview)
    
    frame_tabla_estudiantes = tk.Frame(canvas_estudiantes, bg=COLORES['card_bg'], relief='solid', borderwidth=1)
    
    # Configurar scrollbar
    canvas_estudiantes.configure(yscrollcommand=scrollbar_estudiantes.set)
    
    scrollbar_estudiantes.pack(side="right", fill="y")
    canvas_estudiantes.pack(side="left", fill="both", expand=True)
    
    canvas_window_est = canvas_estudiantes.create_window((0, 0), window=frame_tabla_estudiantes, anchor="nw")
    
    # Actualizar scroll region
    def configurar_scroll_est(event):
        canvas_estudiantes.configure(scrollregion=canvas_estudiantes.bbox("all"))
        canvas_estudiantes.itemconfig(canvas_window_est, width=event.width)
    
    frame_tabla_estudiantes.bind("<Configure>", configurar_scroll_est)
    canvas_estudiantes.bind("<Configure>", configurar_scroll_est)
    
    # Scroll con rueda del mouse
    def scroll_mouse_est(event):
        canvas_estudiantes.yview_scroll(int(-1*(event.delta/120)), "units")
    
    canvas_estudiantes.bind_all("<MouseWheel>", scroll_mouse_est)

    def recargar_tabla_estudiantes():
        for widget in frame_tabla_estudiantes.winfo_children():
            widget.destroy()

        usuarios = obtener_usuarios(profesor_id)

        header_labels = ["N°", "Usuario", "Rol", "Estado", "Acciones"]
        for i, label in enumerate(header_labels):
            tk.Label(
                frame_tabla_estudiantes,
                text=label,
                font=("Arial", 10, "bold"),
                bg=COLORES['primario'],
                fg="white",
                padx=10,
                pady=10
            ).grid(row=0, column=i, sticky='ew')

        for row_idx, u in enumerate(usuarios, 1):
            # Ahora u tiene 5 elementos: (id, usuario, rol, activo, numero)
            usuario_id, usuario, rol, activo, numero = u
            estado = "✅ Activo" if activo == 1 else "❌ Inactivo"
            
            # Mostrar el número en lugar del ID
            numero_mostrar = numero if numero else usuario_id

            tk.Label(frame_tabla_estudiantes, text=str(numero_mostrar), padx=10, pady=8, bg=COLORES['card_bg']).grid(row=row_idx, column=0, sticky='w')
            tk.Label(frame_tabla_estudiantes, text=usuario, padx=10, pady=8, bg=COLORES['card_bg']).grid(row=row_idx, column=1, sticky='w')
            tk.Label(frame_tabla_estudiantes, text=rol, padx=10, pady=8, bg=COLORES['card_bg']).grid(row=row_idx, column=2, sticky='w')
            tk.Label(frame_tabla_estudiantes, text=estado, padx=10, pady=8, bg=COLORES['card_bg']).grid(row=row_idx, column=3, sticky='w')

            btn_frame = tk.Frame(frame_tabla_estudiantes, bg=COLORES['card_bg'])
            btn_frame.grid(row=row_idx, column=4, sticky='ew', padx=5, pady=5)

            tk.Button(
                btn_frame,
                text="✏️ Editar",
                font=("Arial", 9),
                bg=COLORES['advertencia'],
                fg="white",
                relief='flat',
                command=lambda id_u=usuario_id, user=usuario, rol=rol, activo=activo: editar_usuario_accion(id_u, user, rol, activo)
            ).pack(side='left', padx=2)

            tk.Button(
                btn_frame,
                text="📊 Ver Reporte",
                font=("Arial", 9),
                bg=COLORES['primario'],
                fg="white",
                relief='flat',
                command=lambda id_u=usuario_id, user=usuario: ver_reporte_estudiante(id_u, user)
            ).pack(side='left', padx=2)
        
        # Actualizar scroll region
        frame_tabla_estudiantes.update_idletasks()
        canvas_estudiantes.configure(scrollregion=canvas_estudiantes.bbox("all"))

    # ============================================
    # FORMULARIO MEJORADO: AGREGAR CON O SIN CONTRASEÑA
    # ============================================
    form_frame = tk.LabelFrame(
        frames["gestion_estudiantes"],
        text="➕ AGREGAR NUEVO ESTUDIANTE",
        font=("Arial", 12, "bold"),
        bg=COLORES['fondo'],
        fg=COLORES['texto']
    )
    form_frame.pack(padx=20, pady=10, fill='x')

    tk.Label(form_frame, text="Usuario:", font=("Arial", 10), bg=COLORES['fondo']).grid(row=0, column=0, sticky='w', padx=10, pady=8)
    entry_user = tk.Entry(form_frame, font=("Arial", 10), width=20)
    entry_user.grid(row=0, column=1, padx=10, pady=8)

    tk.Label(form_frame, text="Contraseña (opcional):", font=("Arial", 10), bg=COLORES['fondo']).grid(row=1, column=0, sticky='w', padx=10, pady=8)
    entry_pass = tk.Entry(form_frame, font=("Arial", 10), width=20, show="*")
    entry_pass.grid(row=1, column=1, padx=10, pady=8)

    # Checkbox para indicar si usar contraseña
    usar_contrasena_var = tk.BooleanVar(value=True)
    
    def toggle_contrasena():
        if usar_contrasena_var.get():
            entry_pass.config(state='normal')
        else:
            entry_pass.delete(0, tk.END)
            entry_pass.config(state='disabled')
    
    check_contrasena = tk.Checkbutton(
        form_frame,
        text="Usar contraseña",
        variable=usar_contrasena_var,
        bg=COLORES['fondo'],
        font=("Arial", 10),
        command=toggle_contrasena
    )
    check_contrasena.grid(row=1, column=2, sticky='w', padx=10)

    tk.Label(
        form_frame,
        text="💡 Si no marcas 'Usar contraseña', el estudiante entrará solo con su usuario",
        font=("Arial", 9, "italic"),
        bg=COLORES['fondo'],
        fg="#666"
    ).grid(row=2, column=0, columnspan=3, sticky='w', padx=10, pady=(0, 8))

    def agregar_usuario_accion():
        usuario = entry_user.get().strip()
        
        if not usuario:
            messagebox.showerror("Error", "Debes ingresar un nombre de usuario")
            return

        # Si está marcado usar contraseña
        if usar_contrasena_var.get():
            contrasena = entry_pass.get()
            if not contrasena:
                messagebox.showerror("Error", "Ingresa una contraseña o desmarca 'Usar contraseña'")
                return
        else:
            # Sin contraseña: usar el mismo usuario como contraseña
            contrasena = usuario

        # Agregar estudiante asociado al profesor actual
        agregar_usuario(usuario, contrasena, "estudiante", profesor_id=profesor_id)
        
        tipo_msg = "CON contraseña" if usar_contrasena_var.get() else "SIN contraseña (acceso directo)"
        messagebox.showinfo("Éxito", f"Estudiante '{usuario}' agregado correctamente\n{tipo_msg}")
        
        entry_user.delete(0, tk.END)
        entry_pass.delete(0, tk.END)
        recargar_tabla_estudiantes()
        
        # Actualizar combo de reportes
        actualizar_combo_reportes()

    tk.Button(
        form_frame,
        text="✅ AGREGAR ESTUDIANTE",
        font=("Arial", 11, "bold"),
        bg=COLORES['secundario'],
        fg="white",
        relief='flat',
        padx=15,
        pady=10,
        command=agregar_usuario_accion
    ).grid(row=3, column=0, columnspan=3, pady=15)

    def editar_usuario_accion(id_usuario, usuario, rol, activo):
        ventana_edicion = tk.Toplevel(ventana)
        ventana_edicion.title("Editar Estudiante")
        ventana_edicion.geometry("450x350")
        ventana_edicion.configure(bg=COLORES['fondo'])

        tk.Label(
            ventana_edicion, 
            text=f"Editando: {usuario}", 
            font=("Arial", 14, "bold"), 
            bg=COLORES['fondo']
        ).pack(pady=15)

        # Nuevo Usuario
        tk.Label(
            ventana_edicion, 
            text="Nuevo Usuario:", 
            bg=COLORES['fondo'],
            font=("Arial", 10)
        ).pack(anchor='w', padx=30, pady=(10, 5))
        entry_nuevo_user = tk.Entry(ventana_edicion, font=("Arial", 10))
        entry_nuevo_user.insert(0, usuario)
        entry_nuevo_user.pack(padx=30, pady=(0, 10), fill='x')

        # Frame para contraseña con checkbox
        pass_frame = tk.Frame(ventana_edicion, bg=COLORES['fondo'])
        pass_frame.pack(fill='x', padx=30, pady=(10, 5))

        usar_contrasena_edit_var = tk.BooleanVar(value=False)
        
        check_contrasena_edit = tk.Checkbutton(
            pass_frame,
            text="Cambiar/Configurar contraseña",
            variable=usar_contrasena_edit_var,
            bg=COLORES['fondo'],
            font=("Arial", 10, "bold"),
            command=lambda: toggle_contrasena_edit()
        )
        check_contrasena_edit.pack(anchor='w')

        tk.Label(
            ventana_edicion, 
            text="Nueva Contraseña (opcional):", 
            bg=COLORES['fondo'],
            font=("Arial", 10)
        ).pack(anchor='w', padx=30, pady=(5, 5))
        
        entry_nueva_pass = tk.Entry(ventana_edicion, font=("Arial", 10), show="*", state='disabled')
        entry_nueva_pass.pack(padx=30, pady=(0, 5), fill='x')

        # Opción: sin contraseña (acceso directo)
        sin_contrasena_var = tk.BooleanVar(value=False)
        
        check_sin_pass = tk.Checkbutton(
            ventana_edicion,
            text="🔓 Acceso directo (sin contraseña - solo usuario)",
            variable=sin_contrasena_var,
            bg=COLORES['fondo'],
            font=("Arial", 9, "italic"),
            state='disabled',
            command=lambda: toggle_sin_contrasena()
        )
        check_sin_pass.pack(anchor='w', padx=50, pady=(0, 10))

        def toggle_contrasena_edit():
            if usar_contrasena_edit_var.get():
                entry_nueva_pass.config(state='normal')
                check_sin_pass.config(state='normal')
            else:
                entry_nueva_pass.delete(0, tk.END)
                entry_nueva_pass.config(state='disabled')
                sin_contrasena_var.set(False)
                check_sin_pass.config(state='disabled')

        def toggle_sin_contrasena():
            if sin_contrasena_var.get():
                entry_nueva_pass.delete(0, tk.END)
                entry_nueva_pass.config(state='disabled')
            else:
                entry_nueva_pass.config(state='normal')

        # Mensaje informativo
        info_label = tk.Label(
            ventana_edicion,
            text="💡 Si no marcas 'Cambiar contraseña', se mantiene la actual",
            font=("Arial", 8, "italic"),
            bg=COLORES['fondo'],
            fg="#666"
        )
        info_label.pack(anchor='w', padx=30, pady=(0, 15))

        def guardar():
            nuevo_usuario = entry_nuevo_user.get().strip()

            if not nuevo_usuario:
                messagebox.showerror("Error", "El nombre de usuario no puede estar vacío")
                return

            # Lógica de contraseña
            if usar_contrasena_edit_var.get():
                # El usuario quiere cambiar la contraseña
                if sin_contrasena_var.get():
                    # Acceso directo: contraseña = usuario
                    nueva_contrasena = nuevo_usuario
                    tipo_acceso = "SIN contraseña (acceso directo)"
                else:
                    # Contraseña personalizada
                    nueva_contrasena = entry_nueva_pass.get()
                    if not nueva_contrasena:
                        messagebox.showerror("Error", "Ingresa una contraseña o marca 'Acceso directo'")
                        return
                    tipo_acceso = "CON contraseña"
                
                # Actualizar con nueva contraseña (mantener activo)
                actualizar_usuario(id_usuario, nuevo_usuario, nueva_contrasena, rol, 1)
                messagebox.showinfo("Éxito", f"Estudiante actualizado correctamente\nTipo: {tipo_acceso}")
            else:
                # No cambiar contraseña - mantener la actual
                # Necesitamos obtener la contraseña actual
                from db import obtener_contrasena_usuario
                contrasena_actual = obtener_contrasena_usuario(id_usuario)
                
                if contrasena_actual:
                    actualizar_usuario(id_usuario, nuevo_usuario, contrasena_actual, rol, 1)
                    messagebox.showinfo("Éxito", "Estudiante actualizado\n(Contraseña sin cambios)")
                else:
                    messagebox.showerror("Error", "No se pudo obtener la contraseña actual")
                    return
            
            ventana_edicion.destroy()
            recargar_tabla_estudiantes()
            
            # ¡ACTUALIZAR REPORTES INSTANTÁNEAMENTE!
            actualizar_combo_reportes()
            actualizar_tabla_reportes()

        tk.Button(
            ventana_edicion,
            text="💾 GUARDAR CAMBIOS",
            font=("Arial", 11, "bold"),
            bg=COLORES['secundario'],
            fg="white",
            relief='flat',
            command=guardar
        ).pack(pady=15, padx=30, fill='x')

    # ============================================
    # FRAME: GESTIÓN DE ACTIVIDADES
    # ============================================
    frames["gestion_actividades"] = tk.Frame(ventana, bg=COLORES['fondo'])

    header_act = tk.Frame(frames["gestion_actividades"], bg=COLORES['advertencia'], height=60)
    header_act.pack(fill='x')
    header_act.pack_propagate(False)

    tk.Label(
        header_act,
        text="🎮 GESTIÓN DE ACTIVIDADES",
        font=("Comic Sans MS", 18, "bold"),
        bg=COLORES['advertencia'],
        fg="white"
    ).pack(expand=True)

    tabla_act_frame = tk.Frame(frames["gestion_actividades"], bg=COLORES['fondo'])
    tabla_act_frame.pack(padx=20, pady=10, fill='both', expand=True)

    frame_tabla_actividades = tk.Frame(tabla_act_frame, bg=COLORES['card_bg'], relief='solid', borderwidth=1)
    frame_tabla_actividades.pack(fill='both', expand=True)

    def recargar_tabla_actividades():
        for widget in frame_tabla_actividades.winfo_children():
            widget.destroy()

        actividades = obtener_actividades()
        
        # Ordenar actividades por ID para que aparezcan en orden 1, 2, 3, 4
        actividades = sorted(actividades, key=lambda x: x[0])
        
        # Mapeo de nombres completos a "Fase X"
        nombre_a_fase = {
            "Lotería de Palabras": "Fase 1",
            "Libro de Leo Leo": "Fase 2",
            "Carrera de Palabras": "Fase 3",
            "Ordenar la Palabra": "Fase 4"
        }

        headers = ["ID", "Nombre", "Descripción", "Tipo"]
        for i, label in enumerate(headers):
            tk.Label(
                frame_tabla_actividades,
                text=label,
                font=("Arial", 10, "bold"),
                bg=COLORES['advertencia'],
                fg="white",
                padx=10,
                pady=10
            ).grid(row=0, column=i, sticky='ew')

        for row_idx, a in enumerate(actividades, 1):
            act_id, nombre, descripcion, tipo = a
            
            # Convertir nombre a "Fase X" si está en el mapeo
            nombre_mostrar = nombre_a_fase.get(nombre, nombre)
            
            tk.Label(frame_tabla_actividades, text=str(act_id), padx=10, pady=8).grid(row=row_idx, column=0)
            tk.Label(frame_tabla_actividades, text=nombre_mostrar, padx=10, pady=8).grid(row=row_idx, column=1)
            tk.Label(frame_tabla_actividades, text=descripcion, padx=10, pady=8, wraplength=200).grid(row=row_idx, column=2)
            tk.Label(frame_tabla_actividades, text=tipo, padx=10, pady=8).grid(row=row_idx, column=3)

    # ============================================
    # FRAME: REPORTES - CON SCROLL Y ACTUALIZACIÓN INSTANTÁNEA
    # ============================================
    frames["reportes"] = tk.Frame(ventana, bg=COLORES['fondo'])

    header_rep = tk.Frame(frames["reportes"], bg=COLORES['primario'], height=60)
    header_rep.pack(fill='x')
    header_rep.pack_propagate(False)

    tk.Label(
        header_rep,
        text="📈 REPORTES Y ANÁLISIS",
        font=("Comic Sans MS", 18, "bold"),
        bg=COLORES['primario'],
        fg="white"
    ).pack(expand=True)

    rep_content = tk.Frame(frames["reportes"], bg=COLORES['fondo'])
    rep_content.pack(fill='both', expand=True, padx=20, pady=20)

    # SECCIÓN DE SELECCIÓN Y FILTROS
    selector_frame = tk.Frame(rep_content, bg=COLORES['fondo'])
    selector_frame.pack(padx=20, pady=15, fill='x')

    # Frame para selección de estudiante
    estudiante_frame = tk.Frame(selector_frame, bg=COLORES['fondo'])
    estudiante_frame.pack(side='left', padx=10)
    
    tk.Label(estudiante_frame, text="Estudiante:", font=("Arial", 11, "bold"), bg=COLORES['fondo']).pack(side='left', padx=5)

    estudiante_var = tk.StringVar()
    estudiantes = obtener_estudiantes_para_reportes(profesor_id)
    estudiante_nombres = [e[1] for e in estudiantes]
    estudiante_ids = {e[1]: e[0] for e in estudiantes}

    # Validar que haya al menos un estudiante para el OptionMenu
    if not estudiante_nombres:
        estudiante_nombres = ['Sin estudiantes']
        estudiante_var.set('Sin estudiantes')
    else:
        estudiante_var.set(estudiante_nombres[0])

    combo_estudiantes = tk.OptionMenu(estudiante_frame, estudiante_var, *estudiante_nombres)
    combo_estudiantes.config(font=("Arial", 10), width=15)
    combo_estudiantes.pack(side='left', padx=5)

    # Frame para tipo de filtro
    filtro_frame = tk.Frame(selector_frame, bg=COLORES['fondo'])
    filtro_frame.pack(side='left', padx=20)
    
    tk.Label(filtro_frame, text="Filtrar por:", font=("Arial", 11, "bold"), bg=COLORES['fondo']).pack(side='left', padx=5)
    
    tipo_filtro_var = tk.StringVar(value="todo")
    
    filtros_opciones = [
        ("Todo", "todo"),
        ("Por Día", "dia"),
        ("Por Mes", "mes"),
        ("Por Rango", "rango")
    ]
    
    for texto, valor in filtros_opciones:
        tk.Radiobutton(
            filtro_frame,
            text=texto,
            variable=tipo_filtro_var,
            value=valor,
            font=("Arial", 9),
            bg=COLORES['fondo'],
            activebackground=COLORES['fondo']
        ).pack(side='left', padx=5)
    
    # Frame para controles de fecha
    fecha_controls_frame = tk.Frame(rep_content, bg=COLORES['fondo'])
    fecha_controls_frame.pack(padx=20, pady=10, fill='x')
    
    # Contenedores para cada tipo de filtro
    dia_frame = tk.Frame(fecha_controls_frame, bg=COLORES['card_bg'], relief='solid', borderwidth=1, padx=15, pady=10)
    mes_frame = tk.Frame(fecha_controls_frame, bg=COLORES['card_bg'], relief='solid', borderwidth=1, padx=15, pady=10)
    rango_frame = tk.Frame(fecha_controls_frame, bg=COLORES['card_bg'], relief='solid', borderwidth=1, padx=15, pady=10)
    
    # FILTRO POR DÍA
    tk.Label(dia_frame, text="Selecciona el día:", font=("Arial", 10, "bold"), bg=COLORES['card_bg']).pack(side='left', padx=5)
    fecha_dia_entry = tk.Entry(dia_frame, font=("Arial", 10), width=12)
    fecha_dia_entry.pack(side='left', padx=5)
    fecha_dia_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
    tk.Label(dia_frame, text="(Formato: YYYY-MM-DD)", font=("Arial", 8, "italic"), bg=COLORES['card_bg'], fg="#666").pack(side='left', padx=5)
    
    # FILTRO POR MES
    tk.Label(mes_frame, text="Año:", font=("Arial", 10, "bold"), bg=COLORES['card_bg']).pack(side='left', padx=5)
    año_var = tk.StringVar(value=str(datetime.now().year))
    año_spinbox = tk.Spinbox(mes_frame, from_=2020, to=2030, textvariable=año_var, width=6, font=("Arial", 10))
    año_spinbox.pack(side='left', padx=5)
    
    tk.Label(mes_frame, text="Mes:", font=("Arial", 10, "bold"), bg=COLORES['card_bg']).pack(side='left', padx=10)
    mes_var = tk.StringVar(value=str(datetime.now().month))
    meses_nombres = ["1-Ene", "2-Feb", "3-Mar", "4-Abr", "5-May", "6-Jun", 
                     "7-Jul", "8-Ago", "9-Sep", "10-Oct", "11-Nov", "12-Dic"]
    mes_combo = ttk.Combobox(mes_frame, values=meses_nombres, width=8, font=("Arial", 10), state='readonly')
    mes_combo.set(f"{datetime.now().month}-{meses_nombres[datetime.now().month-1].split('-')[1]}")
    mes_combo.pack(side='left', padx=5)
    
    # FILTRO POR RANGO
    tk.Label(rango_frame, text="Desde:", font=("Arial", 10, "bold"), bg=COLORES['card_bg']).pack(side='left', padx=5)
    fecha_inicio_entry = tk.Entry(rango_frame, font=("Arial", 10), width=12)
    fecha_inicio_entry.pack(side='left', padx=5)
    fecha_inicio_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
    
    tk.Label(rango_frame, text="Hasta:", font=("Arial", 10, "bold"), bg=COLORES['card_bg']).pack(side='left', padx=10)
    fecha_fin_entry = tk.Entry(rango_frame, font=("Arial", 10), width=12)
    fecha_fin_entry.pack(side='left', padx=5)
    fecha_fin_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
    
    tk.Label(rango_frame, text="(Formato: YYYY-MM-DD)", font=("Arial", 8, "italic"), bg=COLORES['card_bg'], fg="#666").pack(side='left', padx=5)
    
    # Función para mostrar/ocultar controles según el filtro seleccionado
    def actualizar_controles_fecha(*args):
        dia_frame.pack_forget()
        mes_frame.pack_forget()
        rango_frame.pack_forget()
        
        tipo = tipo_filtro_var.get()
        if tipo == "dia":
            dia_frame.pack(fill='x', pady=5)
        elif tipo == "mes":
            mes_frame.pack(fill='x', pady=5)
        elif tipo == "rango":
            rango_frame.pack(fill='x', pady=5)
    
    tipo_filtro_var.trace('w', actualizar_controles_fecha)
    
    # Botones de exportación y aplicar filtro
    botones_frame = tk.Frame(rep_content, bg=COLORES['fondo'])
    botones_frame.pack(padx=20, pady=10, fill='x')
    
    def aplicar_filtro():
        actualizar_tabla_reportes()
    
    tk.Button(
        botones_frame,
        text="🔍 APLICAR FILTRO",
        font=("Arial", 11, "bold"),
        bg="#9C27B0",
        fg="white",
        relief='flat',
        padx=20,
        pady=10,
        command=aplicar_filtro
    ).pack(side='left', padx=5)

    def exportar_reporte_pdf():
        est_nombre = estudiante_var.get()
        if not est_nombre:
            messagebox.showwarning("Advertencia", "Selecciona un estudiante")
            return

        est_id = estudiante_ids.get(est_nombre)
        if not est_id:
            messagebox.showerror("Error", "Estudiante no encontrado")
            return

        # Obtener datos según el filtro
        tipo_filtro = tipo_filtro_var.get()
        
        if tipo_filtro == "todo":
            reporte_datos = obtener_reporte_estudiante(est_id)
            filtro_texto = "Todos los registros"
        elif tipo_filtro == "dia":
            fecha = fecha_dia_entry.get()
            reporte_datos = obtener_reporte_estudiante_por_dia(est_id, fecha)
            filtro_texto = f"Día: {fecha}"
        elif tipo_filtro == "mes":
            año = int(año_var.get())
            mes_texto = mes_combo.get()
            mes = int(mes_texto.split('-')[0])
            reporte_datos = obtener_reporte_estudiante_por_mes(est_id, año, mes)
            filtro_texto = f"Mes: {mes_texto} de {año}"
        elif tipo_filtro == "rango":
            fecha_inicio = fecha_inicio_entry.get()
            fecha_fin = fecha_fin_entry.get()
            reporte_datos = obtener_reporte_estudiante_por_rango(est_id, fecha_inicio, fecha_fin)
            filtro_texto = f"Rango: {fecha_inicio} a {fecha_fin}"
        
        if not reporte_datos:
            messagebox.showwarning("Advertencia", "Sin actividades para este filtro")
            return

        archivo = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            initialfile=f"Reporte_{est_nombre}_{datetime.now().strftime('%Y%m%d')}.pdf"
        )

        if not archivo:
            return

        try:
            doc = SimpleDocTemplate(archivo, pagesize=letter)
            story = []

            styles = getSampleStyleSheet()
            titulo_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=18,
                textColor=colors.HexColor('#1976D2'),
                spaceAfter=12,
                alignment=1
            )

            story.append(Paragraph(f"Reporte de Actividades - {est_nombre}", titulo_style))
            story.append(Paragraph(f"Filtro aplicado: {filtro_texto}", styles['Normal']))
            story.append(Paragraph(f"Fecha de generación: {datetime.now().strftime('%d/%m/%Y %H:%M')}", styles['Normal']))
            story.append(Spacer(1, 0.3 * inch))

            # Estilo para texto pequeño en celdas
            small_style = ParagraphStyle(
                'SmallText',
                parent=styles['Normal'],
                fontSize=8,
                leading=10
            )

            data = [["Actividad", "Puntaje", "Tiempo (s)", "Errores", "Fecha", "Retroalimentación"]]
            for r in reporte_datos:
                mensaje_retro = generar_retroalimentacion(r[0], r[1], r[3])
                # Usar Paragraph para texto largo que necesita wrap
                data.append([
                    Paragraph(r[0], small_style),
                    f"{r[1]:.1f}",
                    f"{r[2]:.1f}",
                    str(r[3]),
                    r[4],
                    Paragraph(mensaje_retro, small_style)
                ])

            # Ajustar anchos de columna: Total ~7 pulgadas (cabe en letter con márgenes)
            table = Table(data, colWidths=[1.5 * inch, 0.6 * inch, 0.7 * inch, 0.6 * inch, 0.9 * inch, 2.3 * inch])
            table.setStyle(TableStyle([
                # Encabezado
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1976D2')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                ('TOPPADDING', (0, 0), (-1, 0), 8),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                
                # Contenido
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
                ('TOPPADDING', (0, 1), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
                ('LEFTPADDING', (0, 1), (-1, -1), 4),
                ('RIGHTPADDING', (0, 1), (-1, -1), 4),
                
                # Alineación
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),  # Alinear arriba
                ('ALIGN', (0, 1), (0, -1), 'LEFT'),  # Actividad a la izquierda
                ('ALIGN', (1, 1), (4, -1), 'CENTER'),  # Números centrados
                ('ALIGN', (5, 1), (5, -1), 'LEFT'),  # Retroalimentación a la izquierda
                
                # Bordes
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ]))

            story.append(table)
            doc.build(story)
            messagebox.showinfo("Éxito", f"Reporte exportado a:\n{archivo}")
        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar: {str(e)}")

    def exportar_reporte_excel():
        est_nombre = estudiante_var.get()
        if not est_nombre:
            messagebox.showwarning("Advertencia", "Selecciona un estudiante")
            return

        est_id = estudiante_ids.get(est_nombre)
        if not est_id:
            messagebox.showerror("Error", "Estudiante no encontrado")
            return

        # Obtener datos según el filtro
        tipo_filtro = tipo_filtro_var.get()
        
        if tipo_filtro == "todo":
            reporte_datos = obtener_reporte_estudiante(est_id)
            filtro_texto = "Todos los registros"
        elif tipo_filtro == "dia":
            fecha = fecha_dia_entry.get()
            reporte_datos = obtener_reporte_estudiante_por_dia(est_id, fecha)
            filtro_texto = f"Día: {fecha}"
        elif tipo_filtro == "mes":
            año = int(año_var.get())
            mes_texto = mes_combo.get()
            mes = int(mes_texto.split('-')[0])
            reporte_datos = obtener_reporte_estudiante_por_mes(est_id, año, mes)
            filtro_texto = f"Mes: {mes_texto} de {año}"
        elif tipo_filtro == "rango":
            fecha_inicio = fecha_inicio_entry.get()
            fecha_fin = fecha_fin_entry.get()
            reporte_datos = obtener_reporte_estudiante_por_rango(est_id, fecha_inicio, fecha_fin)
            filtro_texto = f"Rango: {fecha_inicio} a {fecha_fin}"

        if not reporte_datos:
            messagebox.showwarning("Advertencia", "Sin actividades para este filtro")
            return

        archivo = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            initialfile=f"Reporte_{est_nombre}_{datetime.now().strftime('%Y%m%d')}.xlsx"
        )

        if not archivo:
            return

        try:
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Reporte"

            ws['A1'] = f"Reporte de {est_nombre}"
            ws['A1'].font = Font(size=14, bold=True, color="FFFFFF")
            ws['A1'].fill = PatternFill(start_color="1976D2", end_color="1976D2", fill_type="solid")
            
            ws['A2'] = f"Filtro: {filtro_texto}"
            ws['A2'].font = Font(size=10, italic=True)

            ws['A4'] = "Actividad"
            ws['B4'] = "Puntaje"
            ws['C4'] = "Tiempo (s)"
            ws['D4'] = "Errores"
            ws['E4'] = "Fecha"
            ws['F4'] = "Retroalimentación"

            for cell in ['A4', 'B4', 'C4', 'D4', 'E4', 'F4']:
                ws[cell].font = Font(bold=True, color="FFFFFF")
                ws[cell].fill = PatternFill(start_color="FF9800", end_color="FF9800", fill_type="solid")

            for row_idx, r in enumerate(reporte_datos, 5):
                mensaje_retro = generar_retroalimentacion(r[0], r[1], r[3])
                
                ws[f'A{row_idx}'] = r[0]
                ws[f'B{row_idx}'] = round(r[1], 2)
                ws[f'C{row_idx}'] = round(r[2], 2)
                ws[f'D{row_idx}'] = r[3]
                ws[f'E{row_idx}'] = r[4]
                ws[f'F{row_idx}'] = mensaje_retro

                if r[1] >= 70:
                    ws[f'B{row_idx}'].fill = PatternFill(start_color="C8E6C9", end_color="C8E6C9", fill_type="solid")

            ws.column_dimensions['A'].width = 25
            ws.column_dimensions['B'].width = 12
            ws.column_dimensions['C'].width = 12
            ws.column_dimensions['D'].width = 10
            ws.column_dimensions['E'].width = 18
            ws.column_dimensions['F'].width = 40

            wb.save(archivo)
            messagebox.showinfo("Éxito", f"Reporte exportado a:\n{archivo}")
        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar: {str(e)}")

    tk.Button(
        botones_frame,
        text="📄 EXPORTAR PDF",
        font=("Arial", 10, "bold"),
        bg=COLORES['primario'],
        fg="white",
        relief='flat',
        padx=15,
        pady=8,
        command=exportar_reporte_pdf
    ).pack(side='left', padx=5)

    tk.Button(
        botones_frame,
        text="📊 EXPORTAR EXCEL",
        font=("Arial", 10, "bold"),
        bg=COLORES['secundario'],
        fg="white",
        relief='flat',
        padx=15,
        pady=8,
        command=exportar_reporte_excel
    ).pack(side='left', padx=5)

    # ============================================
    # TABLA DE REPORTES CON SCROLL VERTICAL
    # ============================================
    rep_frame = tk.Frame(rep_content, bg=COLORES['fondo'])
    rep_frame.pack(padx=20, pady=10, fill='both', expand=True)

    # Canvas y scrollbar para reportes
    canvas_reportes = tk.Canvas(rep_frame, bg=COLORES['card_bg'], highlightthickness=0)
    scrollbar_reportes = ttk.Scrollbar(rep_frame, orient="vertical", command=canvas_reportes.yview)
    
    tabla_frame = tk.Frame(canvas_reportes, bg=COLORES['card_bg'], relief='solid', borderwidth=1)
    
    canvas_reportes.configure(yscrollcommand=scrollbar_reportes.set)
    
    scrollbar_reportes.pack(side="right", fill="y")
    canvas_reportes.pack(side="left", fill="both", expand=True)
    
    canvas_window_rep = canvas_reportes.create_window((0, 0), window=tabla_frame, anchor="nw")
    
    def configurar_scroll_rep(event):
        canvas_reportes.configure(scrollregion=canvas_reportes.bbox("all"))
        canvas_reportes.itemconfig(canvas_window_rep, width=event.width)
    
    tabla_frame.bind("<Configure>", configurar_scroll_rep)
    canvas_reportes.bind("<Configure>", configurar_scroll_rep)
    
    def scroll_mouse_rep(event):
        canvas_reportes.yview_scroll(int(-1*(event.delta/120)), "units")
    
    canvas_reportes.bind_all("<MouseWheel>", scroll_mouse_rep)

    def actualizar_tabla_reportes(*args):
        """Actualiza la tabla según el estudiante y filtro seleccionado"""
        for widget in tabla_frame.winfo_children():
            widget.destroy()

        headers = ["Actividad", "Puntaje", "Tiempo (s)", "Errores", "Fecha", "Retroalimentación"]
        for col, header in enumerate(headers):
            tk.Label(
                tabla_frame,
                text=header,
                font=("Arial", 10, "bold"),
                bg=COLORES['primario'],
                fg="white",
                padx=10,
                pady=10
            ).grid(row=0, column=col, sticky='ew')

        est_nombre = estudiante_var.get()
        if est_nombre and est_nombre in estudiante_ids:
            est_id = estudiante_ids[est_nombre]
            
            # Obtener datos según el filtro
            tipo_filtro = tipo_filtro_var.get()
            
            try:
                if tipo_filtro == "todo":
                    reporte_datos = obtener_reporte_estudiante(est_id)
                elif tipo_filtro == "dia":
                    fecha = fecha_dia_entry.get()
                    reporte_datos = obtener_reporte_estudiante_por_dia(est_id, fecha)
                elif tipo_filtro == "mes":
                    año = int(año_var.get())
                    mes_texto = mes_combo.get()
                    mes = int(mes_texto.split('-')[0])
                    reporte_datos = obtener_reporte_estudiante_por_mes(est_id, año, mes)
                elif tipo_filtro == "rango":
                    fecha_inicio = fecha_inicio_entry.get()
                    fecha_fin = fecha_fin_entry.get()
                    reporte_datos = obtener_reporte_estudiante_por_rango(est_id, fecha_inicio, fecha_fin)
                else:
                    reporte_datos = obtener_reporte_estudiante(est_id)
            except:
                reporte_datos = []
                messagebox.showerror("Error", "Formato de fecha inválido. Use YYYY-MM-DD")

            if reporte_datos:
                for row_idx, r in enumerate(reporte_datos, 1):
                    color_bg = "#E8F5E9" if r[1] >= 70 else "#FFEBEE"
                    
                    # Generar mensaje de retroalimentación
                    mensaje_retro = generar_retroalimentacion(r[0], r[1], r[3])
                    
                    tk.Label(tabla_frame, text=r[0], bg=color_bg, padx=10, pady=8).grid(row=row_idx, column=0, sticky='w')
                    tk.Label(tabla_frame, text=f"{r[1]:.1f}", bg=color_bg, padx=10, pady=8).grid(row=row_idx, column=1)
                    tk.Label(tabla_frame, text=f"{r[2]:.1f}", bg=color_bg, padx=10, pady=8).grid(row=row_idx, column=2)
                    tk.Label(tabla_frame, text=str(r[3]), bg=color_bg, padx=10, pady=8).grid(row=row_idx, column=3)
                    tk.Label(tabla_frame, text=r[4], bg=color_bg, padx=10, pady=8).grid(row=row_idx, column=4)
                    tk.Label(tabla_frame, text=mensaje_retro, bg=color_bg, padx=10, pady=8, wraplength=200, justify='left').grid(row=row_idx, column=5, sticky='w')
            else:
                tk.Label(
                    tabla_frame,
                    text="Sin actividades para el filtro seleccionado",
                    font=("Arial", 11),
                    bg=COLORES['fondo'],
                    fg="#999"
                ).grid(row=1, column=0, columnspan=6, pady=20)
        
        # Actualizar scroll region
        tabla_frame.update_idletasks()
        canvas_reportes.configure(scrollregion=canvas_reportes.bbox("all"))

    # Vincular cambios con actualización de tabla
    estudiante_var.trace('w', actualizar_tabla_reportes)
    tipo_filtro_var.trace('w', actualizar_tabla_reportes)
    
    # Cargar tabla inicial
    actualizar_tabla_reportes()

    def ver_reporte_estudiante(est_id, est_nombre):
        ventana_rep = tk.Toplevel(ventana)
        ventana_rep.title(f"Reporte - {est_nombre}")
        ventana_rep.geometry("900x700")
        ventana_rep.configure(bg=COLORES['fondo'])

        header = tk.Frame(ventana_rep, bg=COLORES['primario'], height=50)
        header.pack(fill='x')
        header.pack_propagate(False)

        tk.Label(
            header,
            text=f"📊 REPORTE - {est_nombre.upper()}",
            font=("Comic Sans MS", 14, "bold"),
            bg=COLORES['primario'],
            fg="white"
        ).pack(expand=True)

        reporte_datos = obtener_reporte_estudiante(est_id)

        if not reporte_datos:
            tk.Label(
                ventana_rep,
                text="Sin actividades registradas",
                font=("Arial", 12),
                bg=COLORES['fondo']
            ).pack(pady=20)
            return

        # Tabla modal con scroll
        tabla_container = tk.Frame(ventana_rep, bg=COLORES['fondo'])
        tabla_container.pack(padx=20, pady=20, fill='both', expand=True)

        canvas_modal = tk.Canvas(tabla_container, bg=COLORES['card_bg'], highlightthickness=0)
        scrollbar_modal = ttk.Scrollbar(tabla_container, orient="vertical", command=canvas_modal.yview)
        
        tabla_frame_modal = tk.Frame(canvas_modal, bg=COLORES['card_bg'], relief='solid', borderwidth=1)
        
        canvas_modal.configure(yscrollcommand=scrollbar_modal.set)
        
        scrollbar_modal.pack(side="right", fill="y")
        canvas_modal.pack(side="left", fill="both", expand=True)
        
        canvas_window_modal = canvas_modal.create_window((0, 0), window=tabla_frame_modal, anchor="nw")
        
        def configurar_scroll_modal(event):
            canvas_modal.configure(scrollregion=canvas_modal.bbox("all"))
            canvas_modal.itemconfig(canvas_window_modal, width=event.width)
        
        tabla_frame_modal.bind("<Configure>", configurar_scroll_modal)
        canvas_modal.bind("<Configure>", configurar_scroll_modal)
        
        def scroll_mouse_modal(event):
            canvas_modal.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas_modal.bind_all("<MouseWheel>", scroll_mouse_modal)

        headers = ["Actividad", "Puntaje", "Tiempo (s)", "Errores", "Fecha", "Retroalimentación"]
        for col, header_text in enumerate(headers):
            tk.Label(
                tabla_frame_modal,
                text=header_text,
                font=("Arial", 10, "bold"),
                bg=COLORES['primario'],
                fg="white",
                padx=10,
                pady=10
            ).grid(row=0, column=col, sticky='ew')

        for row_idx, r in enumerate(reporte_datos, 1):
            color = "#E8F5E9" if r[1] >= 70 else "#FFEBEE"
            mensaje_retro = generar_retroalimentacion(r[0], r[1], r[3])
            
            tk.Label(tabla_frame_modal, text=r[0], bg=color, padx=10, pady=8).grid(row=row_idx, column=0, sticky='w')
            tk.Label(tabla_frame_modal, text=f"{r[1]:.1f}", bg=color, padx=10, pady=8).grid(row=row_idx, column=1)
            tk.Label(tabla_frame_modal, text=f"{r[2]:.1f}", bg=color, padx=10, pady=8).grid(row=row_idx, column=2)
            tk.Label(tabla_frame_modal, text=str(r[3]), bg=color, padx=10, pady=8).grid(row=row_idx, column=3)
            tk.Label(tabla_frame_modal, text=r[4], bg=color, padx=10, pady=8).grid(row=row_idx, column=4)
            tk.Label(tabla_frame_modal, text=mensaje_retro, bg=color, padx=10, pady=8, wraplength=180, justify='left').grid(row=row_idx, column=5, sticky='w')

        tabla_frame_modal.update_idletasks()
        canvas_modal.configure(scrollregion=canvas_modal.bbox("all"))

    # ============================================
    # FRAME: CONFIGURACIÓN
    # ============================================
    frames["configuracion"] = tk.Frame(ventana, bg=COLORES['fondo'])

    header_config = tk.Frame(frames["configuracion"], bg="#9C27B0", height=60)
    header_config.pack(fill='x')
    header_config.pack_propagate(False)

    tk.Label(
        header_config,
        text="⚙️ CONFIGURACIÓN",
        font=("Comic Sans MS", 18, "bold"),
        bg="#9C27B0",
        fg="white"
    ).pack(expand=True)

    def recargar_configuracion():
        for widget in frames["configuracion"].winfo_children()[1:]:
            widget.destroy()

        config_frame = tk.Frame(frames["configuracion"], bg=COLORES['fondo'])
        config_frame.pack(padx=40, pady=40, fill='both', expand=True)

        tk.Label(
            config_frame,
            text=f"👤 Profesor Actual: {nombre_profesor}",
            font=("Arial", 14, "bold"),
            bg=COLORES['fondo'],
            fg=COLORES['texto']
        ).pack(pady=20)

        tk.Label(
            config_frame,
            text="🔐 CAMBIAR CONTRASEÑA",
            font=("Arial", 13, "bold"),
            bg=COLORES['fondo'],
            fg=COLORES['texto']
        ).pack(pady=(30, 20), anchor='w')

        tk.Label(config_frame, text="Nueva Contraseña:", font=("Arial", 11), bg=COLORES['fondo']).pack(anchor='w', pady=(10, 5))
        entry_pass_nueva = tk.Entry(config_frame, font=("Arial", 11), show="*", width=30)
        entry_pass_nueva.pack(anchor='w', pady=(0, 10))

        tk.Label(config_frame, text="Confirmar Contraseña:", font=("Arial", 11), bg=COLORES['fondo']).pack(anchor='w', pady=(10, 5))
        entry_pass_confirmar = tk.Entry(config_frame, font=("Arial", 11), show="*", width=30)
        entry_pass_confirmar.pack(anchor='w', pady=(0, 20))

        def guardar_contrasena():
            nueva = entry_pass_nueva.get()
            confirmar = entry_pass_confirmar.get()

            if not nueva or not confirmar:
                messagebox.showerror("Error", "Completa ambos campos")
                return

            if nueva != confirmar:
                messagebox.showerror("Error", "Las contraseñas no coinciden")
                return

            if len(nueva) < 4:
                messagebox.showerror("Error", "La contraseña debe tener mínimo 4 caracteres")
                return

            actualizar_contrasena_usuario(nombre_profesor, nueva)
            messagebox.showinfo("Éxito", "Contraseña actualizada correctamente")
            entry_pass_nueva.delete(0, tk.END)
            entry_pass_confirmar.delete(0, tk.END)

        tk.Button(
            config_frame,
            text="💾 GUARDAR CONTRASEÑA",
            font=("Arial", 11, "bold"),
            bg=COLORES['secundario'],
            fg="white",
            relief='flat',
            padx=20,
            pady=10,
            command=guardar_contrasena
        ).pack(anchor='w', pady=10)

        tk.Label(
            config_frame,
            text="ℹ️ INFORMACIÓN DEL SISTEMA",
            font=("Arial", 13, "bold"),
            bg=COLORES['fondo'],
            fg=COLORES['texto']
        ).pack(pady=(40, 20), anchor='w')

        info_frame = tk.Frame(config_frame, bg=COLORES['card_bg'], relief='solid', borderwidth=1, padx=15, pady=15)
        info_frame.pack(anchor='w', fill='x')

        tk.Label(
            info_frame,
            text=f"Aplicación: Método Troncoso v1.0\n"
                 f"Fecha Actual: {datetime.now().strftime('%d/%m/%Y')}\n"
                 f"Hora Actual: {datetime.now().strftime('%H:%M:%S')}\n"
                 f"Rol: Profesor\n"
                 f"Estado: ✅ Operativo",
            font=("Arial", 11),
            bg=COLORES['card_bg'],
            fg=COLORES['texto'],
            justify='left'
        ).pack(anchor='w')

    mostrar_frame("dashboard")

    ventana.mainloop()