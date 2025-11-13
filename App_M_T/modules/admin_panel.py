# modules/admin_panel.py - Panel Director con Sistema de Configuración Persistente
import tkinter as tk
from tkinter import messagebox, filedialog, ttk
from db import (obtener_usuarios, agregar_usuario, actualizar_usuario, eliminar_usuario,
                obtener_actividades, insertar_actividad, obtener_datos_usuario, 
                actualizar_contrasena_usuario, obtener_reporte_estudiante,
                obtener_reporte_estudiante_por_dia, obtener_reporte_estudiante_por_mes,
                obtener_reporte_estudiante_por_rango, obtener_ingresos_por_dia,
                obtener_ingresos_por_mes, obtener_ingresos_por_rango,
                obtener_ingresos_por_profesor, obtener_ingresos_por_profesor_y_dia,
                obtener_ingresos_por_profesor_y_mes, obtener_ingresos_por_profesor_y_rango,
                obtener_nombres_profesores)
from datetime import datetime
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
import sqlite3

# ============================================
# SISTEMA DE CONFIGURACIÓN PERSISTENTE
# ============================================

def crear_tabla_configuracion():
    """Crea tabla para almacenar configuración del sistema"""
    conn = sqlite3.connect("usuarios.db")
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS configuracion_sistema (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            institucion TEXT DEFAULT 'Centro Educativo Especial',
            director TEXT DEFAULT 'Usuario Administrador',
            direccion TEXT DEFAULT 'Calle Principal #123',
            telefono TEXT DEFAULT '+34 555-1234',
            email TEXT DEFAULT 'director@institucion.edu',
            fecha_actualizacion TEXT
        )
    ''')
    
    # Insertar valores por defecto si no existen
    cursor.execute("SELECT COUNT(*) FROM configuracion_sistema")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
            INSERT INTO configuracion_sistema (id, institucion, director, direccion, telefono, email, fecha_actualizacion)
            VALUES (1, 'Centro Educativo Especial', 'Usuario Administrador', 'Calle Principal #123', 
                    '+34 555-1234', 'director@institucion.edu', ?)
        """, (datetime.now().strftime("%d/%m/%Y %H:%M:%S"),))
    
    conn.commit()
    conn.close()

def obtener_configuracion_sistema():
    """Obtiene la configuración actual del sistema"""
    conn = sqlite3.connect("usuarios.db")
    cursor = conn.cursor()
    cursor.execute("SELECT institucion, director, direccion, telefono, email FROM configuracion_sistema WHERE id = 1")
    config = cursor.fetchone()
    conn.close()
    
    if config:
        return {
            'institucion': config[0],
            'director': config[1],
            'direccion': config[2],
            'telefono': config[3],
            'email': config[4]
        }
    else:
        # Valores por defecto si no existe
        return {
            'institucion': 'Centro Educativo Especial',
            'director': 'Usuario Administrador',
            'direccion': 'Calle Principal #123',
            'telefono': '+34 555-1234',
            'email': 'director@institucion.edu'
        }

def actualizar_configuracion_sistema(institucion, director, direccion, telefono, email):
    """Actualiza la configuración del sistema"""
    conn = sqlite3.connect("usuarios.db")
    cursor = conn.cursor()
    
    fecha_actual = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    
    cursor.execute("""
        UPDATE configuracion_sistema 
        SET institucion = ?, director = ?, direccion = ?, telefono = ?, email = ?, fecha_actualizacion = ?
        WHERE id = 1
    """, (institucion, director, direccion, telefono, email, fecha_actual))
    
    conn.commit()
    conn.close()

# TABLA PARA REGISTRAR INGRESOS DE PROFESORES
def crear_tabla_ingresos():
    """Crea tabla para registrar ingresos de profesores"""
    conn = sqlite3.connect("usuarios.db")
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ingresos_profesores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            profesor_id INTEGER NOT NULL,
            profesor_nombre TEXT NOT NULL,
            fecha_ingreso TEXT NOT NULL,
            hora_ingreso TEXT NOT NULL,
            hora_salida TEXT,
            estado TEXT DEFAULT 'activo',
            FOREIGN KEY (profesor_id) REFERENCES usuarios(id)
        )
    ''')
    
    conn.commit()
    conn.close()

def obtener_todos_ingresos():
    """Obtiene todos los ingresos registrados"""
    conn = sqlite3.connect("usuarios.db")
    cursor = conn.cursor()
    
    cursor.execute("""SELECT id, profesor_nombre, fecha_ingreso, hora_ingreso, hora_salida, estado 
                      FROM ingresos_profesores ORDER BY fecha_ingreso DESC, hora_ingreso DESC""")
    ingresos = cursor.fetchall()
    conn.close()
    return ingresos

# Crear tablas al iniciar
crear_tabla_ingresos()
crear_tabla_configuracion()

def abrir_admin():
    """Panel del administrador/director mejorado"""
    ventana = tk.Tk()
    ventana.title("PANEL DIRECTOR - Método Troncoso")
    
    # Abrir en pantalla completa automáticamente
    ventana.attributes('-fullscreen', True)
    
    # Permitir salir de pantalla completa con ESC
    ventana.bind('<Escape>', lambda e: ventana.attributes('-fullscreen', False))
    ventana.configure(bg="#FFFFFF")

    COLORES = {
        'primario': '#D32F2F',
        'secundario': '#1976D2',
        'exito': '#4CAF50',
        'advertencia': '#FF9800',
        'fondo': '#F5F5F5',
        'card_bg': '#FFFFFF',
        'texto': '#212121'
    }

    frames = {}

    def mostrar_frame(nombre_frame):
        for frame in frames.values():
            frame.pack_forget()
        frames[nombre_frame].pack(side="left", fill="both", expand=True)

        if nombre_frame == "gestion_usuarios":
            recargar_tabla_usuarios()
        elif nombre_frame == "gestion_actividades":
            recargar_tabla_actividades()
        elif nombre_frame == "reportes":
            pass
        elif nombre_frame == "configuracion":
            recargar_configuracion()
        elif nombre_frame == "dashboard":
            recargar_dashboard()

    # ============================================
    # MENÚ LATERAL
    # ============================================
    frame_menu = tk.Frame(ventana, bg=COLORES['primario'], width=220)
    frame_menu.pack(side="left", fill="y")
    frame_menu.pack_propagate(False)

    titulo_frame = tk.Frame(frame_menu, bg=COLORES['primario'], height=100)
    titulo_frame.pack(fill='x')
    titulo_frame.pack_propagate(False)

    tk.Label(
        titulo_frame,
        text="DIRECTOR",
        font=("Comic Sans MS", 18, "bold"),
        bg=COLORES['primario'],
        fg="white"
    ).pack(pady=20)

    tk.Label(
        titulo_frame,
        text="Método Troncoso",
        font=("Arial", 10),
        bg=COLORES['primario'],
        fg="#FFE0E0"
    ).pack()

    opciones = [
        ("📊 Dashboard", "dashboard"),
        ("👥 Usuarios", "gestion_usuarios"),
        ("🎮 Actividades", "gestion_actividades"),
        ("📈 Reportes", "reportes"),
        ("⚙️ Configuración", "configuracion"),
    ]

    for texto, nombre_frame in opciones:
        tk.Button(
            frame_menu,
            text=texto,
            font=("Arial", 12, "bold"),
            fg="white",
            bg=COLORES['primario'],
            activebackground="#B71C1C",
            relief="flat",
            width=20,
            height=2,
            command=lambda n=nombre_frame: mostrar_frame(n)
        ).pack(pady=5, padx=10)

    def cerrar_sesion():
        """Cierra el panel de administrador y regresa al login"""
        if messagebox.askyesno("Cerrar Sesión", "¿Estás seguro que deseas cerrar sesión?"):
            ventana.destroy()
            # Importar y ejecutar el login nuevamente
            import main
            main.ejecutar_login()

    tk.Button(
        frame_menu,
        text="🚪 CERRAR SESIÓN",
        font=("Arial", 12, "bold"),
        fg="white",
        bg="#B71C1C",
        activebackground="#7D0000",
        relief="flat",
        width=20,
        height=2,
        command=cerrar_sesion
    ).pack(pady=(80, 10), padx=10)

    # ============================================
    # FRAME: DASHBOARD (CON RECARGA DINÁMICA)
    # ============================================
    frames["dashboard"] = tk.Frame(ventana, bg=COLORES['fondo'])

    def recargar_dashboard():
        """Recarga el dashboard con información actualizada"""
        for widget in frames["dashboard"].winfo_children():
            widget.destroy()

        header_dashboard = tk.Frame(frames["dashboard"], bg=COLORES['primario'], height=70)
        header_dashboard.pack(fill='x')
        header_dashboard.pack_propagate(False)

        tk.Label(
            header_dashboard,
            text="📊 DASHBOARD GENERAL - DIRECTOR",
            font=("Comic Sans MS", 20, "bold"),
            bg=COLORES['primario'],
            fg="white"
        ).pack(expand=True)

        content_dash = tk.Frame(frames["dashboard"], bg=COLORES['fondo'])
        content_dash.pack(fill='both', expand=True, padx=30, pady=30)

        metricas_frame = tk.Frame(content_dash, bg=COLORES['fondo'])
        metricas_frame.pack(fill='x', pady=(0, 30))

        # Obtener conteos reales de la base de datos
        conn = sqlite3.connect("usuarios.db")
        cursor = conn.cursor()
        
        # Contar total de usuarios (admin + profesor)
        cursor.execute("SELECT COUNT(*) FROM usuarios WHERE rol IN ('admin', 'profesor')")
        total_usuarios = cursor.fetchone()[0]
        
        # Contar solo profesores
        cursor.execute("SELECT COUNT(*) FROM usuarios WHERE rol = 'profesor'")
        total_profesores = cursor.fetchone()[0]
        
        # Contar estudiantes
        cursor.execute("SELECT COUNT(*) FROM usuarios WHERE rol = 'estudiante'")
        total_estudiantes = cursor.fetchone()[0]
        
        conn.close()

        metricas = [
            ("👥", "Total Usuarios", str(total_usuarios), COLORES['secundario']),
            ("🎓", "Profesores", str(total_profesores), COLORES['exito']),
            ("👦", "Estudiantes", str(total_estudiantes), COLORES['advertencia']),
            ("🎮", "Actividades", "4", COLORES['primario']),  # Fijo en 4 como solicitado
        ]


        for emoji, etiqueta, valor, color in metricas:
            card = tk.Frame(metricas_frame, bg=color, relief='solid', borderwidth=2, width=220, height=140)
            card.pack(side='left', padx=20, pady=10, fill='both', expand=True)
            card.pack_propagate(False)

            tk.Label(card, text=emoji, font=("Arial", 50), bg=color).pack(pady=(10, 0))
            tk.Label(card, text=valor, font=("Arial", 32, "bold"), bg=color, fg="white").pack()
            tk.Label(card, text=etiqueta, font=("Arial", 12), bg=color, fg="white").pack(pady=(0, 10))

        info_frame = tk.Frame(content_dash, bg=COLORES['card_bg'], relief='solid', borderwidth=2, padx=20, pady=20)
        info_frame.pack(fill='x', pady=20)

        tk.Label(
            info_frame,
            text="ℹ️ INFORMACIÓN DEL SISTEMA",
            font=("Arial", 14, "bold"),
            bg=COLORES['card_bg'],
            fg=COLORES['primario']
        ).pack(anchor='w')

        config = obtener_configuracion_sistema()

        info_texto = f"""
    Institución: {config['institucion']}
    Director: {config['director']}
    Dirección: {config['direccion']}
    Teléfono: {config['telefono']}
    Email: {config['email']}
    
    Sistema: Método Troncoso v1.0
    Fecha: {datetime.now().strftime("%d/%m/%Y")}
    Hora: {datetime.now().strftime("%H:%M:%S")}
    
    Estado del Sistema: ✅ OPERATIVO
    Última Actualización: {datetime.now().strftime("%d/%m/%Y")}
        """

        tk.Label(
            info_frame,
            text=info_texto,
            font=("Arial", 11),
            bg=COLORES['card_bg'],
            fg=COLORES['texto'],
            justify='left'
        ).pack(anchor='w', pady=10)

    recargar_dashboard()

    # ============================================
    # FRAME: GESTIÓN DE USUARIOS (CON SCROLL)
    # ============================================
    frames["gestion_usuarios"] = tk.Frame(ventana, bg=COLORES['fondo'])

    header_usuarios = tk.Frame(frames["gestion_usuarios"], bg=COLORES['secundario'], height=70)
    header_usuarios.pack(fill='x')
    header_usuarios.pack_propagate(False)

    tk.Label(
        header_usuarios,
        text="👥 GESTIÓN DE PROFESORES",
        font=("Comic Sans MS", 20, "bold"),
        bg=COLORES['secundario'],
        fg="white"
    ).pack(expand=True)

    # ============================================
    # TABLA CON SCROLL VERTICAL
    # ============================================
    tabla_frame = tk.Frame(frames["gestion_usuarios"], bg=COLORES['fondo'])
    tabla_frame.pack(padx=30, pady=20, fill='both', expand=True)

    # Crear canvas y scrollbar
    canvas_usuarios = tk.Canvas(tabla_frame, bg=COLORES['card_bg'], highlightthickness=0)
    scrollbar_usuarios = ttk.Scrollbar(tabla_frame, orient="vertical", command=canvas_usuarios.yview)
    
    frame_tabla_usuarios = tk.Frame(canvas_usuarios, bg=COLORES['card_bg'], relief='solid', borderwidth=1)
    
    # Configurar scrollbar
    canvas_usuarios.configure(yscrollcommand=scrollbar_usuarios.set)
    
    scrollbar_usuarios.pack(side="right", fill="y")
    canvas_usuarios.pack(side="left", fill="both", expand=True)
    
    canvas_window = canvas_usuarios.create_window((0, 0), window=frame_tabla_usuarios, anchor="nw")
    
    # Actualizar scroll region cuando cambie el tamaño
    def configurar_scroll(event):
        canvas_usuarios.configure(scrollregion=canvas_usuarios.bbox("all"))
        canvas_usuarios.itemconfig(canvas_window, width=event.width)
    
    frame_tabla_usuarios.bind("<Configure>", configurar_scroll)
    canvas_usuarios.bind("<Configure>", configurar_scroll)
    
    # Habilitar scroll con rueda del mouse
    def scroll_mouse(event):
        canvas_usuarios.yview_scroll(int(-1*(event.delta/120)), "units")
    
    canvas_usuarios.bind_all("<MouseWheel>", scroll_mouse)

    def recargar_tabla_usuarios():
        for widget in frame_tabla_usuarios.winfo_children():
            widget.destroy()

        # ============================================
        # CORRECCIÓN: Obtener TODOS los usuarios de la base de datos
        # ============================================
        conn = sqlite3.connect("usuarios.db")
        cursor = conn.cursor()
        cursor.execute("SELECT id, usuario, rol, activo FROM usuarios WHERE rol IN ('admin', 'profesor')")
        usuarios_completos = cursor.fetchall()
        conn.close()

        headers = ["ID", "Usuario", "Rol", "Estado", "Acciones"]
        for i, label in enumerate(headers):
            tk.Label(
                frame_tabla_usuarios,
                text=label,
                font=("Arial", 11, "bold"),
                bg=COLORES['secundario'],
                fg="white",
                padx=15,
                pady=12
            ).grid(row=0, column=i, sticky='ew')

        for row_idx, u in enumerate(usuarios_completos, 1):
            usuario_id, usuario, rol, activo = u
            estado = "✅ Activo" if activo == 1 else "❌ Inactivo"

            tk.Label(frame_tabla_usuarios, text=str(row_idx), padx=15, pady=10, bg=COLORES['card_bg']).grid(row=row_idx, column=0, sticky='w')
            tk.Label(frame_tabla_usuarios, text=usuario, padx=15, pady=10, bg=COLORES['card_bg']).grid(row=row_idx, column=1, sticky='w')
            tk.Label(frame_tabla_usuarios, text=rol.upper(), padx=15, pady=10, bg=COLORES['card_bg']).grid(row=row_idx, column=2, sticky='w')
            tk.Label(frame_tabla_usuarios, text=estado, padx=15, pady=10, bg=COLORES['card_bg']).grid(row=row_idx, column=3, sticky='w')

            btn_frame = tk.Frame(frame_tabla_usuarios, bg=COLORES['card_bg'])
            btn_frame.grid(row=row_idx, column=4, sticky='ew', padx=5, pady=5)

            if rol != "admin":
                tk.Button(
                    btn_frame,
                    text="✏️ Editar",
                    font=("Arial", 9),
                    bg=COLORES['advertencia'],
                    fg="white",
                    relief='flat',
                    padx=10,
                    command=lambda id_u=usuario_id, user=usuario, rol=rol, activo=activo: editar_usuario_accion(id_u, user, rol, activo)
                ).pack(side='left', padx=2)

                tk.Button(
                    btn_frame,
                    text="🗑️ Eliminar",
                    font=("Arial", 9),
                    bg=COLORES['primario'],
                    fg="white",
                    relief='flat',
                    padx=10,
                    command=lambda id_u=usuario_id, user=usuario: eliminar_usuario_accion(id_u, user)
                ).pack(side='left', padx=2)
        
        # Actualizar scroll region
        frame_tabla_usuarios.update_idletasks()
        canvas_usuarios.configure(scrollregion=canvas_usuarios.bbox("all"))

    form_frame = tk.LabelFrame(
        frames["gestion_usuarios"],
        text="➕ AGREGAR NUEVO PROFESOR",
        font=("Arial", 13, "bold"),
        bg=COLORES['fondo'],
        fg=COLORES['texto']
    )
    form_frame.pack(padx=30, pady=20, fill='x')

    tk.Label(form_frame, text="Usuario:", font=("Arial", 11), bg=COLORES['fondo']).grid(row=0, column=0, sticky='w', padx=15, pady=10)
    entry_user = tk.Entry(form_frame, font=("Arial", 11), width=25)
    entry_user.grid(row=0, column=1, padx=15, pady=10)

    tk.Label(form_frame, text="Contraseña:", font=("Arial", 11), bg=COLORES['fondo']).grid(row=1, column=0, sticky='w', padx=15, pady=10)
    entry_pass = tk.Entry(form_frame, font=("Arial", 11), width=25, show="*")
    entry_pass.grid(row=1, column=1, padx=15, pady=10)

    tk.Label(form_frame, text="Rol:", font=("Arial", 11), bg=COLORES['fondo']).grid(row=2, column=0, sticky='w', padx=15, pady=10)
    rol_var = tk.StringVar(value="profesor")
    # Solo permite crear profesores (los estudiantes se crean desde el panel del profesor)
    tk.Label(form_frame, text="PROFESOR", font=("Arial", 11, "bold"), bg=COLORES['fondo'], fg=COLORES['secundario']).grid(row=2, column=1, sticky='w', padx=15, pady=10)

    def agregar_usuario_accion():
        usuario = entry_user.get().strip()
        contrasena = entry_pass.get()
        rol = rol_var.get()

        if not usuario or not contrasena or not rol:
            messagebox.showerror("Error", "Completa todos los campos")
            return

        agregar_usuario(usuario, contrasena, rol)
        messagebox.showinfo("Éxito", f"Usuario '{usuario}' agregado correctamente")
        entry_user.delete(0, tk.END)
        entry_pass.delete(0, tk.END)
        recargar_tabla_usuarios()

    tk.Button(
        form_frame,
        text="✅ AGREGAR PROFESOR",
        font=("Arial", 12, "bold"),
        bg=COLORES['exito'],
        fg="white",
        relief='flat',
        padx=15,
        pady=10,
        command=agregar_usuario_accion
    ).grid(row=3, column=0, columnspan=2, pady=20)

    def editar_usuario_accion(id_usuario, usuario, rol, activo):
        ventana_edicion = tk.Toplevel(ventana)
        ventana_edicion.title("Editar Usuario")
        ventana_edicion.geometry("450x350")
        ventana_edicion.configure(bg=COLORES['fondo'])

        tk.Label(ventana_edicion, text=f"Editando: {usuario}", font=("Arial", 14, "bold"), bg=COLORES['fondo']).pack(pady=20)

        tk.Label(ventana_edicion, text="Nuevo Usuario:", bg=COLORES['fondo'], font=("Arial", 11)).pack(anchor='w', padx=30, pady=(10, 5))
        entry_nuevo_user = tk.Entry(ventana_edicion, font=("Arial", 11))
        entry_nuevo_user.insert(0, usuario)
        entry_nuevo_user.pack(padx=30, pady=(0, 15), fill='x')

        tk.Label(ventana_edicion, text="Nueva Contraseña:", bg=COLORES['fondo'], font=("Arial", 11)).pack(anchor='w', padx=30, pady=(10, 5))
        entry_nueva_pass = tk.Entry(ventana_edicion, font=("Arial", 11), show="*")
        entry_nueva_pass.pack(padx=30, pady=(0, 15), fill='x')

        tk.Label(ventana_edicion, text="Estado:", bg=COLORES['fondo'], font=("Arial", 11)).pack(anchor='w', padx=30, pady=(10, 5))
        estado_var = tk.IntVar(value=activo)
        tk.Radiobutton(ventana_edicion, text="✅ Activo", variable=estado_var, value=1, bg=COLORES['fondo'], font=("Arial", 10)).pack(anchor='w', padx=40)
        tk.Radiobutton(ventana_edicion, text="❌ Inactivo", variable=estado_var, value=0, bg=COLORES['fondo'], font=("Arial", 10)).pack(anchor='w', padx=40)

        def guardar():
            nuevo_usuario = entry_nuevo_user.get().strip()
            nueva_contrasena = entry_nueva_pass.get()
            nuevo_estado = estado_var.get()

            if not nueva_contrasena:
                messagebox.showerror("Error", "Ingresa una contraseña")
                return

            actualizar_usuario(id_usuario, nuevo_usuario, nueva_contrasena, rol, nuevo_estado)
            messagebox.showinfo("Éxito", "Usuario actualizado")
            ventana_edicion.destroy()
            recargar_tabla_usuarios()

        tk.Button(
            ventana_edicion,
            text="💾 GUARDAR CAMBIOS",
            font=("Arial", 12, "bold"),
            bg=COLORES['exito'],
            fg="white",
            relief='flat',
            command=guardar
        ).pack(pady=25, padx=30, fill='x')

    def eliminar_usuario_accion(id_usuario, usuario):
        if messagebox.askyesno("Confirmar", f"¿Eliminar usuario '{usuario}'? Esta acción no se puede deshacer"):
            eliminar_usuario(id_usuario)
            messagebox.showinfo("Éxito", "Usuario eliminado")
            recargar_tabla_usuarios()

    # ============================================
    # FRAME: GESTIÓN DE ACTIVIDADES
    # ============================================
    frames["gestion_actividades"] = tk.Frame(ventana, bg=COLORES['fondo'])

    header_act = tk.Frame(frames["gestion_actividades"], bg=COLORES['advertencia'], height=70)
    header_act.pack(fill='x')
    header_act.pack_propagate(False)

    tk.Label(
        header_act,
        text="🎮 GESTIÓN DE ACTIVIDADES",
        font=("Comic Sans MS", 20, "bold"),
        bg=COLORES['advertencia'],
        fg="white"
    ).pack(expand=True)

    tabla_act_frame = tk.Frame(frames["gestion_actividades"], bg=COLORES['fondo'])
    tabla_act_frame.pack(padx=30, pady=20, fill='both', expand=True)

    frame_tabla_actividades = tk.Frame(tabla_act_frame, bg=COLORES['card_bg'], relief='solid', borderwidth=1)
    frame_tabla_actividades.pack(fill='both', expand=True)

    def recargar_tabla_actividades():
        for widget in frame_tabla_actividades.winfo_children():
            widget.destroy()

        actividades = obtener_actividades()

        headers = ["ID", "Nombre", "Descripción", "Tipo"]
        for i, label in enumerate(headers):
            tk.Label(
                frame_tabla_actividades,
                text=label,
                font=("Arial", 11, "bold"),
                bg=COLORES['advertencia'],
                fg="white",
                padx=15,
                pady=12
            ).grid(row=0, column=i, sticky='ew')

        for row_idx, a in enumerate(actividades, 1):
            act_id, nombre, descripcion, tipo = a
            tk.Label(frame_tabla_actividades, text=str(act_id), padx=15, pady=10).grid(row=row_idx, column=0)
            tk.Label(frame_tabla_actividades, text=nombre, padx=15, pady=10).grid(row=row_idx, column=1)
            tk.Label(frame_tabla_actividades, text=descripcion, padx=15, pady=10, wraplength=250).grid(row=row_idx, column=2)
            tk.Label(frame_tabla_actividades, text=tipo, padx=15, pady=10).grid(row=row_idx, column=3)

    # ============================================
    # FRAME: REPORTES CON SCROLL Y EXPORTACIÓN
    # ============================================
    frames["reportes"] = tk.Frame(ventana, bg=COLORES['fondo'])

    header_rep = tk.Frame(frames["reportes"], bg=COLORES['secundario'], height=70)
    header_rep.pack(fill='x')
    header_rep.pack_propagate(False)

    tk.Label(
        header_rep,
        text="📈 REPORTES - INGRESOS Y RESULTADOS",
        font=("Comic Sans MS", 20, "bold"),
        bg=COLORES['secundario'],
        fg="white"
    ).pack(expand=True)

    rep_content = tk.Frame(frames["reportes"], bg=COLORES['fondo'])
    rep_content.pack(fill='both', expand=True, padx=30, pady=30)

    tabs_frame = tk.Frame(rep_content, bg=COLORES['fondo'])
    tabs_frame.pack(fill='x', pady=(0, 20))

    tab_var = tk.StringVar(value="ingresos")

    def mostrar_tab(tab):
        tab_var.set(tab)
        for widget in rep_display.winfo_children():
            widget.destroy()
        if tab == "ingresos":
            mostrar_ingresos()
        else:
            mostrar_resultados()

    tk.Button(
        tabs_frame,
        text="🚪 INGRESOS DE PROFESORES",
        font=("Arial", 11, "bold"),
        bg=COLORES['secundario'],
        fg="white",
        relief='flat',
        padx=20,
        pady=10,
        command=lambda: mostrar_tab("ingresos")
    ).pack(side='left', padx=10)

    tk.Button(
        tabs_frame,
        text="📊 RESULTADOS DE ESTUDIANTES",
        font=("Arial", 11, "bold"),
        bg=COLORES['advertencia'],
        fg="white",
        relief='flat',
        padx=20,
        pady=10,
        command=lambda: mostrar_tab("resultados")
    ).pack(side='left', padx=10)

    rep_display = tk.Frame(rep_content, bg=COLORES['fondo'])
    rep_display.pack(fill='both', expand=True)

    def mostrar_ingresos():
        """Muestra ingresos REALES de profesores CON SCROLL Y FILTROS"""
        tk.Label(
            rep_display,
            text="🚪 REGISTRO DE INGRESOS - PROFESORES (DATOS REALES)",
            font=("Arial", 13, "bold"),
            bg=COLORES['fondo'],
            fg=COLORES['texto']
        ).pack(pady=(0, 15), anchor='w')

        # ============================================
        # FILTROS
        # ============================================
        filtros_container = tk.Frame(rep_display, bg=COLORES['card_bg'], relief='solid', borderwidth=2, padx=15, pady=15)
        filtros_container.pack(fill='x', pady=(0, 15))
        
        # Fila 1: Tipo de filtro
        filtro_tipo_frame = tk.Frame(filtros_container, bg=COLORES['card_bg'])
        filtro_tipo_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(filtro_tipo_frame, text="Filtrar por:", font=("Arial", 11, "bold"), bg=COLORES['card_bg']).pack(side='left', padx=5)
        
        tipo_filtro_var = tk.StringVar(value="todo")
        
        filtros_opciones = [
            ("Todo", "todo"),
            ("Por Día", "dia"),
            ("Por Mes", "mes"),
            ("Por Rango", "rango"),
            ("Por Profesor", "profesor")
        ]
        
        for texto, valor in filtros_opciones:
            tk.Radiobutton(
                filtro_tipo_frame,
                text=texto,
                variable=tipo_filtro_var,
                value=valor,
                font=("Arial", 9),
                bg=COLORES['card_bg'],
                activebackground=COLORES['card_bg']
            ).pack(side='left', padx=5)
        
        # Fila 2: Selector de profesor
        profesor_frame = tk.Frame(filtros_container, bg=COLORES['card_bg'])
        
        tk.Label(profesor_frame, text="Profesor:", font=("Arial", 10, "bold"), bg=COLORES['card_bg']).pack(side='left', padx=5)
        
        profesor_var = tk.StringVar()
        profesores = obtener_nombres_profesores()
        
        if profesores:
            profesor_combo = ttk.Combobox(profesor_frame, textvariable=profesor_var, values=profesores, width=20, font=("Arial", 10), state='readonly')
            profesor_combo.set(profesores[0] if profesores else "")
        else:
            profesor_combo = ttk.Combobox(profesor_frame, textvariable=profesor_var, values=["Sin profesores"], width=20, font=("Arial", 10), state='readonly')
            profesor_combo.set("Sin profesores")
        
        profesor_combo.pack(side='left', padx=5)
        
        # Fila 3: Controles de fecha
        fecha_controls_frame = tk.Frame(filtros_container, bg=COLORES['card_bg'])
        
        # DÍA
        dia_controls = tk.Frame(fecha_controls_frame, bg=COLORES['card_bg'])
        tk.Label(dia_controls, text="Día:", font=("Arial", 10, "bold"), bg=COLORES['card_bg']).pack(side='left', padx=5)
        fecha_dia_entry = tk.Entry(dia_controls, font=("Arial", 10), width=12)
        fecha_dia_entry.pack(side='left', padx=5)
        fecha_dia_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        tk.Label(dia_controls, text="(YYYY-MM-DD)", font=("Arial", 8, "italic"), bg=COLORES['card_bg'], fg="#666").pack(side='left', padx=5)
        
        # MES
        mes_controls = tk.Frame(fecha_controls_frame, bg=COLORES['card_bg'])
        tk.Label(mes_controls, text="Año:", font=("Arial", 10, "bold"), bg=COLORES['card_bg']).pack(side='left', padx=5)
        año_var = tk.StringVar(value=str(datetime.now().year))
        año_spinbox = tk.Spinbox(mes_controls, from_=2020, to=2030, textvariable=año_var, width=6, font=("Arial", 10))
        año_spinbox.pack(side='left', padx=5)
        
        tk.Label(mes_controls, text="Mes:", font=("Arial", 10, "bold"), bg=COLORES['card_bg']).pack(side='left', padx=10)
        mes_var = tk.StringVar()
        meses_nombres = ["1-Ene", "2-Feb", "3-Mar", "4-Abr", "5-May", "6-Jun", 
                         "7-Jul", "8-Ago", "9-Sep", "10-Oct", "11-Nov", "12-Dic"]
        mes_combo = ttk.Combobox(mes_controls, values=meses_nombres, width=8, font=("Arial", 10), state='readonly')
        mes_combo.set(f"{datetime.now().month}-{meses_nombres[datetime.now().month-1].split('-')[1]}")
        mes_combo.pack(side='left', padx=5)
        
        # RANGO
        rango_controls = tk.Frame(fecha_controls_frame, bg=COLORES['card_bg'])
        tk.Label(rango_controls, text="Desde:", font=("Arial", 10, "bold"), bg=COLORES['card_bg']).pack(side='left', padx=5)
        fecha_inicio_entry = tk.Entry(rango_controls, font=("Arial", 10), width=12)
        fecha_inicio_entry.pack(side='left', padx=5)
        fecha_inicio_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        
        tk.Label(rango_controls, text="Hasta:", font=("Arial", 10, "bold"), bg=COLORES['card_bg']).pack(side='left', padx=10)
        fecha_fin_entry = tk.Entry(rango_controls, font=("Arial", 10), width=12)
        fecha_fin_entry.pack(side='left', padx=5)
        fecha_fin_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        
        tk.Label(rango_controls, text="(YYYY-MM-DD)", font=("Arial", 8, "italic"), bg=COLORES['card_bg'], fg="#666").pack(side='left', padx=5)
        
        def actualizar_controles_filtro(*args):
            profesor_frame.pack_forget()
            fecha_controls_frame.pack_forget()
            dia_controls.pack_forget()
            mes_controls.pack_forget()
            rango_controls.pack_forget()
            
            tipo = tipo_filtro_var.get()
            
            if tipo == "profesor":
                profesor_frame.pack(fill='x', pady=5)
                fecha_controls_frame.pack(fill='x', pady=5)
                dia_controls.pack(fill='x', pady=5)
            elif tipo == "dia":
                fecha_controls_frame.pack(fill='x', pady=5)
                dia_controls.pack(fill='x', pady=5)
            elif tipo == "mes":
                fecha_controls_frame.pack(fill='x', pady=5)
                mes_controls.pack(fill='x', pady=5)
            elif tipo == "rango":
                fecha_controls_frame.pack(fill='x', pady=5)
                rango_controls.pack(fill='x', pady=5)
        
        tipo_filtro_var.trace('w', actualizar_controles_filtro)

        btn_frame = tk.Frame(rep_display, bg=COLORES['fondo'])
        btn_frame.pack(fill='x', pady=(0, 15))
        
        def aplicar_filtro_ingresos():
            actualizar_tabla_ingresos()
        
        tk.Button(
            btn_frame,
            text="🔍 APLICAR FILTRO",
            font=("Arial", 11, "bold"),
            bg="#9C27B0",
            fg="white",
            relief='flat',
            padx=20,
            pady=10,
            command=aplicar_filtro_ingresos
        ).pack(side='left', padx=5)

        def exportar_ingresos_pdf():
            archivo = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf")],
                initialfile=f"Ingresos_Profesores_{datetime.now().strftime('%Y%m%d')}.pdf"
            )

            if not archivo:
                return

            try:
                # Obtener datos según filtro
                tipo_filtro = tipo_filtro_var.get()
                
                if tipo_filtro == "todo":
                    ingresos = obtener_todos_ingresos()
                    filtro_texto = "Todos los registros"
                elif tipo_filtro == "dia":
                    fecha = fecha_dia_entry.get()
                    ingresos = obtener_ingresos_por_dia(fecha)
                    filtro_texto = f"Día: {fecha}"
                elif tipo_filtro == "mes":
                    año = int(año_var.get())
                    mes_texto = mes_combo.get()
                    mes = int(mes_texto.split('-')[0])
                    ingresos = obtener_ingresos_por_mes(año, mes)
                    filtro_texto = f"Mes: {mes_texto} de {año}"
                elif tipo_filtro == "rango":
                    fecha_inicio = fecha_inicio_entry.get()
                    fecha_fin = fecha_fin_entry.get()
                    ingresos = obtener_ingresos_por_rango(fecha_inicio, fecha_fin)
                    filtro_texto = f"Rango: {fecha_inicio} a {fecha_fin}"
                elif tipo_filtro == "profesor":
                    profesor = profesor_var.get()
                    fecha = fecha_dia_entry.get()
                    ingresos = obtener_ingresos_por_profesor_y_dia(profesor, fecha)
                    filtro_texto = f"Profesor: {profesor} - Día: {fecha}"
                
                if not ingresos:
                    messagebox.showwarning("Advertencia", "No hay ingresos para este filtro")
                    return

                doc = SimpleDocTemplate(archivo, pagesize=letter)
                story = []
                styles = getSampleStyleSheet()

                title_style = ParagraphStyle(
                    'CustomTitle',
                    parent=styles['Heading1'],
                    fontSize=16,
                    textColor=colors.HexColor('#D32F2F'),
                    spaceAfter=30,
                    alignment=1
                )

                story.append(Paragraph("REPORTE DE INGRESOS - PROFESORES", title_style))
                story.append(Paragraph(f"Filtro: {filtro_texto}", styles['Normal']))
                story.append(Paragraph(f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", styles['Normal']))
                story.append(Spacer(1, 0.3*inch))

                data = [['Profesor', 'Fecha', 'Hora Ingreso', 'Hora Salida', 'Estado']]
                for ingr in ingresos:
                    _, profesor, fecha, hora_ing, hora_sal, estado = ingr
                    hora_salida = hora_sal if hora_sal else "---"
                    data.append([profesor, fecha, hora_ing, hora_salida, estado.upper()])

                table = Table(data, colWidths=[1.8*inch, 1.2*inch, 1.2*inch, 1.2*inch, 1*inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#D32F2F')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 11),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('FONTSIZE', (0, 1), (-1, -1), 9),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
                ]))

                story.append(table)
                doc.build(story)
                messagebox.showinfo("Éxito", f"Reporte PDF exportado exitosamente:\n{archivo}")
            except Exception as e:
                messagebox.showerror("Error", f"Error al exportar PDF: {str(e)}")

        def exportar_ingresos_excel():
            archivo = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx")],
                initialfile=f"Ingresos_Profesores_{datetime.now().strftime('%Y%m%d')}.xlsx"
            )

            if not archivo:
                return

            try:
                # Obtener datos según filtro
                tipo_filtro = tipo_filtro_var.get()
                
                if tipo_filtro == "todo":
                    ingresos = obtener_todos_ingresos()
                    filtro_texto = "Todos los registros"
                elif tipo_filtro == "dia":
                    fecha = fecha_dia_entry.get()
                    ingresos = obtener_ingresos_por_dia(fecha)
                    filtro_texto = f"Día: {fecha}"
                elif tipo_filtro == "mes":
                    año = int(año_var.get())
                    mes_texto = mes_combo.get()
                    mes = int(mes_texto.split('-')[0])
                    ingresos = obtener_ingresos_por_mes(año, mes)
                    filtro_texto = f"Mes: {mes_texto} de {año}"
                elif tipo_filtro == "rango":
                    fecha_inicio = fecha_inicio_entry.get()
                    fecha_fin = fecha_fin_entry.get()
                    ingresos = obtener_ingresos_por_rango(fecha_inicio, fecha_fin)
                    filtro_texto = f"Rango: {fecha_inicio} a {fecha_fin}"
                elif tipo_filtro == "profesor":
                    profesor = profesor_var.get()
                    fecha = fecha_dia_entry.get()
                    ingresos = obtener_ingresos_por_profesor_y_dia(profesor, fecha)
                    filtro_texto = f"Profesor: {profesor} - Día: {fecha}"
                    
                if not ingresos:
                    messagebox.showwarning("Advertencia", "No hay ingresos para este filtro")
                    return

                wb = openpyxl.Workbook()
                ws = wb.active
                ws.title = "Ingresos"

                ws['A1'] = "REPORTE DE INGRESOS - PROFESORES"
                ws['A1'].font = Font(size=14, bold=True, color="FFFFFF")
                ws['A1'].fill = PatternFill(start_color="D32F2F", end_color="D32F2F", fill_type="solid")

                ws['A2'] = f"Filtro: {filtro_texto}"
                ws['A2'].font = Font(size=10, italic=True)
                
                ws['A3'] = f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}"
                ws['A3'].font = Font(size=10, italic=True)

                ws['A5'] = "Profesor"
                ws['B5'] = "Fecha"
                ws['C5'] = "Hora Ingreso"
                ws['D5'] = "Hora Salida"
                ws['E5'] = "Estado"

                for col in ['A5', 'B5', 'C5', 'D5', 'E5']:
                    ws[col].font = Font(bold=True, color="FFFFFF")
                    ws[col].fill = PatternFill(start_color="FF9800", end_color="FF9800", fill_type="solid")
                    ws[col].alignment = Alignment(horizontal='center')

                row = 6
                for ingr in ingresos:
                    _, profesor, fecha, hora_ing, hora_sal, estado = ingr
                    hora_salida = hora_sal if hora_sal else "---"
                    
                    ws[f'A{row}'] = profesor
                    ws[f'B{row}'] = fecha
                    ws[f'C{row}'] = hora_ing
                    ws[f'D{row}'] = hora_salida
                    ws[f'E{row}'] = estado.upper()

                    if estado == "activo":
                        ws[f'E{row}'].fill = PatternFill(start_color="C8E6C9", end_color="C8E6C9", fill_type="solid")
                    else:
                        ws[f'E{row}'].fill = PatternFill(start_color="FFCCCC", end_color="FFCCCC", fill_type="solid")
                    
                    row += 1

                ws.column_dimensions['A'].width = 25
                ws.column_dimensions['B'].width = 15
                ws.column_dimensions['C'].width = 15
                ws.column_dimensions['D'].width = 15
                ws.column_dimensions['E'].width = 12

                wb.save(archivo)
                messagebox.showinfo("Éxito", f"Reporte Excel exportado exitosamente:\n{archivo}")
            except Exception as e:
                messagebox.showerror("Error", f"Error al exportar Excel: {str(e)}")

        tk.Button(
            btn_frame,
            text="📄 EXPORTAR PDF",
            font=("Arial", 10, "bold"),
            bg=COLORES['secundario'],
            fg="white",
            relief='flat',
            padx=15,
            pady=8,
            command=exportar_ingresos_pdf
        ).pack(side='left', padx=5)

        tk.Button(
            btn_frame,
            text="📊 EXPORTAR EXCEL",
            font=("Arial", 10, "bold"),
            bg=COLORES['exito'],
            fg="white",
            relief='flat',
            padx=15,
            pady=8,
            command=exportar_ingresos_excel
        ).pack(side='left', padx=5)

        # ============================================
        # TABLA DE INGRESOS CON SCROLL VERTICAL
        # ============================================
        tabla_container = tk.Frame(rep_display, bg=COLORES['fondo'])
        tabla_container.pack(fill='both', expand=True)

        canvas_ingresos = tk.Canvas(tabla_container, bg=COLORES['card_bg'], highlightthickness=0)
        scrollbar_ingresos = ttk.Scrollbar(tabla_container, orient="vertical", command=canvas_ingresos.yview)
        
        tabla_ingresos = tk.Frame(canvas_ingresos, bg=COLORES['card_bg'], relief='solid', borderwidth=1)
        
        canvas_ingresos.configure(yscrollcommand=scrollbar_ingresos.set)
        
        scrollbar_ingresos.pack(side="right", fill="y")
        canvas_ingresos.pack(side="left", fill="both", expand=True)
        
        canvas_window_ing = canvas_ingresos.create_window((0, 0), window=tabla_ingresos, anchor="nw")
        
        def configurar_scroll_ing(event):
            canvas_ingresos.configure(scrollregion=canvas_ingresos.bbox("all"))
            canvas_ingresos.itemconfig(canvas_window_ing, width=event.width)
        
        tabla_ingresos.bind("<Configure>", configurar_scroll_ing)
        canvas_ingresos.bind("<Configure>", configurar_scroll_ing)
        
        def scroll_mouse_ing(event):
            canvas_ingresos.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas_ingresos.bind_all("<MouseWheel>", scroll_mouse_ing)

        def actualizar_tabla_ingresos(*args):
            for widget in tabla_ingresos.winfo_children():
                widget.destroy()

            headers_ingr = ["ID", "Profesor", "Fecha Ingreso", "Hora Ingreso", "Hora Salida", "Estado"]
            for i, header in enumerate(headers_ingr):
                tk.Label(
                    tabla_ingresos,
                    text=header,
                    font=("Arial", 10, "bold"),
                    bg=COLORES['secundario'],
                    fg="white",
                    padx=12,
                    pady=10
                ).grid(row=0, column=i, sticky='ew')

            # Obtener datos según filtro
            tipo_filtro = tipo_filtro_var.get()
            
            try:
                if tipo_filtro == "todo":
                    ingresos_datos = obtener_todos_ingresos()
                elif tipo_filtro == "dia":
                    fecha = fecha_dia_entry.get()
                    ingresos_datos = obtener_ingresos_por_dia(fecha)
                elif tipo_filtro == "mes":
                    año = int(año_var.get())
                    mes_texto = mes_combo.get()
                    mes = int(mes_texto.split('-')[0])
                    ingresos_datos = obtener_ingresos_por_mes(año, mes)
                elif tipo_filtro == "rango":
                    fecha_inicio = fecha_inicio_entry.get()
                    fecha_fin = fecha_fin_entry.get()
                    ingresos_datos = obtener_ingresos_por_rango(fecha_inicio, fecha_fin)
                elif tipo_filtro == "profesor":
                    profesor = profesor_var.get()
                    fecha = fecha_dia_entry.get()
                    ingresos_datos = obtener_ingresos_por_profesor_y_dia(profesor, fecha)
                else:
                    ingresos_datos = obtener_todos_ingresos()
            except:
                ingresos_datos = []
                messagebox.showerror("Error", "Formato de fecha inválido. Use YYYY-MM-DD")
            
            if not ingresos_datos:
                tk.Label(
                    tabla_ingresos,
                    text="Sin registros para el filtro seleccionado",
                    font=("Arial", 11),
                    bg=COLORES['fondo'],
                    fg="#999"
                ).grid(row=1, column=0, columnspan=6, pady=20)
            else:
                for row_idx, ingr in enumerate(ingresos_datos, 1):
                    ing_id, prof, fecha, hora_ing, hora_sal, estado = ingr
                    
                    hora_salida = hora_sal if hora_sal else "---"
                    color_bg = "#E8F5E9" if estado == "activo" else "#FFEBEE"

                    tk.Label(tabla_ingresos, text=str(ing_id), padx=12, pady=10, bg=color_bg).grid(row=row_idx, column=0, sticky='w')
                    tk.Label(tabla_ingresos, text=prof, padx=12, pady=10, bg=color_bg).grid(row=row_idx, column=1, sticky='w')
                    tk.Label(tabla_ingresos, text=fecha, padx=12, pady=10, bg=color_bg).grid(row=row_idx, column=2, sticky='w')
                    tk.Label(tabla_ingresos, text=hora_ing, padx=12, pady=10, bg=color_bg, font=("Courier", 10, "bold")).grid(row=row_idx, column=3, sticky='w')
                    tk.Label(tabla_ingresos, text=hora_salida, padx=12, pady=10, bg=color_bg, font=("Courier", 10, "bold")).grid(row=row_idx, column=4, sticky='w')
                    
                    estado_text = "✅ ACTIVO" if estado == "activo" else "❌ CERRADO"
                    tk.Label(tabla_ingresos, text=estado_text, padx=12, pady=10, bg=color_bg, fg=COLORES['exito'] if estado == "activo" else COLORES['primario']).grid(row=row_idx, column=5, sticky='w')

            tabla_ingresos.update_idletasks()
            canvas_ingresos.configure(scrollregion=canvas_ingresos.bbox("all"))
        
        tipo_filtro_var.trace('w', actualizar_tabla_ingresos)
        actualizar_tabla_ingresos()


    def mostrar_resultados():
        """Muestra resultados de estudiantes CON SCROLL Y FILTROS"""
        tk.Label(
            rep_display,
            text="📊 RESULTADOS DE ESTUDIANTES",
            font=("Arial", 13, "bold"),
            bg=COLORES['fondo'],
            fg=COLORES['texto']
        ).pack(pady=(0, 15), anchor='w')

        # ============================================
        # SECCIÓN DE FILTROS
        # ============================================
        from db import obtener_estudiantes_para_reportes
        
        filtros_container = tk.Frame(rep_display, bg=COLORES['card_bg'], relief='solid', borderwidth=2, padx=15, pady=15)
        filtros_container.pack(fill='x', pady=(0, 15))
        
        # Selección de estudiante
        estudiante_frame = tk.Frame(filtros_container, bg=COLORES['card_bg'])
        estudiante_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(estudiante_frame, text="Estudiante:", font=("Arial", 11, "bold"), bg=COLORES['card_bg']).pack(side='left', padx=5)
        
        estudiante_var = tk.StringVar()
        estudiantes = obtener_estudiantes_para_reportes()
        estudiante_nombres = [e[1] for e in estudiantes]
        estudiante_ids = {e[1]: e[0] for e in estudiantes}
        
        if estudiantes:
            estudiante_combo = ttk.Combobox(estudiante_frame, textvariable=estudiante_var, values=estudiante_nombres, width=20, font=("Arial", 10), state='readonly')
            estudiante_combo.set(estudiante_nombres[0])
        else:
            estudiante_combo = ttk.Combobox(estudiante_frame, textvariable=estudiante_var, values=["Sin estudiantes"], width=20, font=("Arial", 10), state='readonly')
            estudiante_combo.set("Sin estudiantes")
        
        estudiante_combo.pack(side='left', padx=5)
        
        # Tipo de filtro
        filtro_tipo_frame = tk.Frame(filtros_container, bg=COLORES['card_bg'])
        filtro_tipo_frame.pack(fill='x', pady=(0, 10))
        
        tk.Label(filtro_tipo_frame, text="Filtrar por:", font=("Arial", 11, "bold"), bg=COLORES['card_bg']).pack(side='left', padx=5)
        
        tipo_filtro_var = tk.StringVar(value="todo")
        
        filtros_opciones = [
            ("Todo", "todo"),
            ("Por Día", "dia"),
            ("Por Mes", "mes"),
            ("Por Rango", "rango")
        ]
        
        for texto, valor in filtros_opciones:
            tk.Radiobutton(
                filtro_tipo_frame,
                text=texto,
                variable=tipo_filtro_var,
                value=valor,
                font=("Arial", 9),
                bg=COLORES['card_bg'],
                activebackground=COLORES['card_bg']
            ).pack(side='left', padx=5)
        
        # Controles de fecha
        fecha_controls_frame = tk.Frame(filtros_container, bg=COLORES['card_bg'])
        
        dia_controls = tk.Frame(fecha_controls_frame, bg=COLORES['card_bg'])
        tk.Label(dia_controls, text="Día:", font=("Arial", 10, "bold"), bg=COLORES['card_bg']).pack(side='left', padx=5)
        fecha_dia_entry = tk.Entry(dia_controls, font=("Arial", 10), width=12)
        fecha_dia_entry.pack(side='left', padx=5)
        fecha_dia_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        tk.Label(dia_controls, text="(YYYY-MM-DD)", font=("Arial", 8, "italic"), bg=COLORES['card_bg'], fg="#666").pack(side='left')
        
        mes_controls = tk.Frame(fecha_controls_frame, bg=COLORES['card_bg'])
        tk.Label(mes_controls, text="Año:", font=("Arial", 10, "bold"), bg=COLORES['card_bg']).pack(side='left', padx=5)
        año_var = tk.StringVar(value=str(datetime.now().year))
        año_spinbox = tk.Spinbox(mes_controls, from_=2020, to=2030, textvariable=año_var, width=6, font=("Arial", 10))
        año_spinbox.pack(side='left', padx=5)
        tk.Label(mes_controls, text="Mes:", font=("Arial", 10, "bold"), bg=COLORES['card_bg']).pack(side='left', padx=10)
        meses_nombres = ["1-Ene", "2-Feb", "3-Mar", "4-Abr", "5-May", "6-Jun", "7-Jul", "8-Ago", "9-Sep", "10-Oct", "11-Nov", "12-Dic"]
        mes_combo = ttk.Combobox(mes_controls, values=meses_nombres, width=8, font=("Arial", 10), state='readonly')
        mes_combo.set(f"{datetime.now().month}-{meses_nombres[datetime.now().month-1].split('-')[1]}")
        mes_combo.pack(side='left')
        
        rango_controls = tk.Frame(fecha_controls_frame, bg=COLORES['card_bg'])
        tk.Label(rango_controls, text="Desde:", font=("Arial", 10, "bold"), bg=COLORES['card_bg']).pack(side='left', padx=5)
        fecha_inicio_entry = tk.Entry(rango_controls, font=("Arial", 10), width=12)
        fecha_inicio_entry.pack(side='left', padx=5)
        fecha_inicio_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        tk.Label(rango_controls, text="Hasta:", font=("Arial", 10, "bold"), bg=COLORES['card_bg']).pack(side='left', padx=10)
        fecha_fin_entry = tk.Entry(rango_controls, font=("Arial", 10), width=12)
        fecha_fin_entry.pack(side='left', padx=5)
        fecha_fin_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        
        def actualizar_controles_filtro_est(*args):
            fecha_controls_frame.pack_forget()
            dia_controls.pack_forget()
            mes_controls.pack_forget()
            rango_controls.pack_forget()
            
            tipo = tipo_filtro_var.get()
            if tipo == "dia":
                fecha_controls_frame.pack(fill='x', pady=5)
                dia_controls.pack(fill='x', pady=5)
            elif tipo == "mes":
                fecha_controls_frame.pack(fill='x', pady=5)
                mes_controls.pack(fill='x', pady=5)
            elif tipo == "rango":
                fecha_controls_frame.pack(fill='x', pady=5)
                rango_controls.pack(fill='x', pady=5)
        
        tipo_filtro_var.trace('w', actualizar_controles_filtro_est)

        btn_frame = tk.Frame(rep_display, bg=COLORES['fondo'])
        btn_frame.pack(fill='x', pady=(0, 15))
        
        def aplicar_filtro_resultados():
            actualizar_tabla_resultados()
        
        tk.Button(
            btn_frame,
            text="🔍 APLICAR FILTRO",
            font=("Arial", 11, "bold"),
            bg="#9C27B0",
            fg="white",
            relief='flat',
            padx=20,
            pady=10,
            command=aplicar_filtro_resultados
        ).pack(side='left', padx=5)

        def exportar_resultados_pdf():
            est_nombre = estudiante_var.get()
            if not est_nombre or est_nombre == "Sin estudiantes":
                messagebox.showwarning("Advertencia", "Selecciona un estudiante")
                return
            
            est_id = estudiante_ids.get(est_nombre)
            if not est_id:
                messagebox.showerror("Error", "Estudiante no encontrado")
                return
            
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
                initialfile=f"Resultados_{est_nombre}_{datetime.now().strftime('%Y%m%d')}.pdf"
            )
            
            if not archivo:
                return
            
            try:
                doc = SimpleDocTemplate(archivo, pagesize=letter)
                story = []
                styles = getSampleStyleSheet()
                
                title_style = ParagraphStyle('CustomTitle', parent=styles['Heading1'], fontSize=16,
                                            textColor=colors.HexColor('#1976D2'), spaceAfter=30, alignment=1)
                
                story.append(Paragraph(f"REPORTE DE RESULTADOS - {est_nombre.upper()}", title_style))
                story.append(Paragraph(f"Filtro: {filtro_texto}", styles['Normal']))
                story.append(Paragraph(f"Generado: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}", styles['Normal']))
                story.append(Spacer(1, 0.3*inch))
                
                data = [['Actividad', 'Puntaje', 'Tiempo (s)', 'Errores', 'Fecha']]
                for r in reporte_datos:
                    data.append([r[0], f"{r[1]:.1f}", f"{r[2]:.1f}", str(r[3]), r[4]])
                
                table = Table(data, colWidths=[2.5*inch, 1*inch, 1*inch, 1*inch, 1.5*inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#FF9800')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 11),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
                ]))
                
                story.append(table)
                doc.build(story)
                messagebox.showinfo("Éxito", f"Reporte PDF exportado:\n{archivo}")
            except Exception as e:
                messagebox.showerror("Error", f"Error al exportar: {str(e)}")

        def exportar_resultados_excel():
            est_nombre = estudiante_var.get()
            if not est_nombre or est_nombre == "Sin estudiantes":
                messagebox.showwarning("Advertencia", "Selecciona un estudiante")
                return
            
            est_id = estudiante_ids.get(est_nombre)
            if not est_id:
                messagebox.showerror("Error", "Estudiante no encontrado")
                return
            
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
                initialfile=f"Resultados_{est_nombre}_{datetime.now().strftime('%Y%m%d')}.xlsx"
            )
            
            if not archivo:
                return
            
            try:
                wb = openpyxl.Workbook()
                ws = wb.active
                ws.title = "Resultados"
                
                ws['A1'] = f"RESULTADOS - {est_nombre.upper()}"
                ws['A1'].font = Font(size=14, bold=True, color="FFFFFF")
                ws['A1'].fill = PatternFill(start_color="FF9800", end_color="FF9800", fill_type="solid")
                
                ws['A2'] = f"Filtro: {filtro_texto}"
                ws['A2'].font = Font(size=10, italic=True)
                
                ws['A4'] = "Actividad"
                ws['B4'] = "Puntaje"
                ws['C4'] = "Tiempo (s)"
                ws['D4'] = "Errores"
                ws['E4'] = "Fecha"
                
                for col in ['A4', 'B4', 'C4', 'D4', 'E4']:
                    ws[col].font = Font(bold=True, color="FFFFFF")
                    ws[col].fill = PatternFill(start_color="1976D2", end_color="1976D2", fill_type="solid")
                
                for row_idx, r in enumerate(reporte_datos, 5):
                    ws[f'A{row_idx}'] = r[0]
                    ws[f'B{row_idx}'] = round(r[1], 2)
                    ws[f'C{row_idx}'] = round(r[2], 2)
                    ws[f'D{row_idx}'] = r[3]
                    ws[f'E{row_idx}'] = r[4]
                    
                    if r[1] >= 70:
                        ws[f'B{row_idx}'].fill = PatternFill(start_color="C8E6C9", end_color="C8E6C9", fill_type="solid")
                
                ws.column_dimensions['A'].width = 25
                ws.column_dimensions['B'].width = 12
                ws.column_dimensions['C'].width = 12
                ws.column_dimensions['D'].width = 10
                ws.column_dimensions['E'].width = 18
                
                wb.save(archivo)
                messagebox.showinfo("Éxito", f"Reporte Excel exportado:\n{archivo}")
            except Exception as e:
                messagebox.showerror("Error", f"Error al exportar: {str(e)}")

        tk.Button(
            btn_frame,
            text="📄 EXPORTAR PDF",
            font=("Arial", 10, "bold"),
            bg=COLORES['advertencia'],
            fg="white",
            relief='flat',
            padx=15,
            pady=8,
            command=exportar_resultados_pdf
        ).pack(side='left', padx=5)

        tk.Button(
            btn_frame,
            text="📊 EXPORTAR EXCEL",
            font=("Arial", 10, "bold"),
            bg=COLORES['exito'],
            fg="white",
            relief='flat',
            padx=15,
            pady=8,
            command=exportar_resultados_excel
        ).pack(side='left', padx=5)

        # Tabla con scroll
        tabla_container = tk.Frame(rep_display, bg=COLORES['fondo'])
        tabla_container.pack(fill='both', expand=True)
        
        canvas_resultados = tk.Canvas(tabla_container, bg=COLORES['card_bg'], highlightthickness=0)
        scrollbar_resultados = ttk.Scrollbar(tabla_container, orient="vertical", command=canvas_resultados.yview)
        tabla_resultados = tk.Frame(canvas_resultados, bg=COLORES['card_bg'], relief='solid', borderwidth=1)
        canvas_resultados.configure(yscrollcommand=scrollbar_resultados.set)
        scrollbar_resultados.pack(side="right", fill="y")
        canvas_resultados.pack(side="left", fill="both", expand=True)
        canvas_window_res = canvas_resultados.create_window((0, 0), window=tabla_resultados, anchor="nw")
        
        def configurar_scroll_res(event):
            canvas_resultados.configure(scrollregion=canvas_resultados.bbox("all"))
            canvas_resultados.itemconfig(canvas_window_res, width=event.width)
        
        tabla_resultados.bind("<Configure>", configurar_scroll_res)
        canvas_resultados.bind("<Configure>", configurar_scroll_res)
        
        def scroll_mouse_res(event):
            canvas_resultados.yview_scroll(int(-1*(event.delta/120)), "units")
        
        canvas_resultados.bind_all("<MouseWheel>", scroll_mouse_res)
        
        def actualizar_tabla_resultados(*args):
            for widget in tabla_resultados.winfo_children():
                widget.destroy()
            
            headers = ["Actividad", "Puntaje", "Tiempo (s)", "Errores", "Fecha"]
            for col, header in enumerate(headers):
                tk.Label(tabla_resultados, text=header, font=("Arial", 10, "bold"),
                        bg=COLORES['advertencia'], fg="white", padx=10, pady=10).grid(row=0, column=col, sticky='ew')
            
            est_nombre = estudiante_var.get()
            if est_nombre and est_nombre in estudiante_ids:
                est_id = estudiante_ids[est_nombre]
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
                    messagebox.showerror("Error", "Formato de fecha inválido")
                
                if reporte_datos:
                    for row_idx, r in enumerate(reporte_datos, 1):
                        color_bg = "#E8F5E9" if r[1] >= 70 else "#FFEBEE"
                        tk.Label(tabla_resultados, text=r[0], bg=color_bg, padx=10, pady=8).grid(row=row_idx, column=0, sticky='w')
                        tk.Label(tabla_resultados, text=f"{r[1]:.1f}", bg=color_bg, padx=10, pady=8).grid(row=row_idx, column=1)
                        tk.Label(tabla_resultados, text=f"{r[2]:.1f}", bg=color_bg, padx=10, pady=8).grid(row=row_idx, column=2)
                        tk.Label(tabla_resultados, text=str(r[3]), bg=color_bg, padx=10, pady=8).grid(row=row_idx, column=3)
                        tk.Label(tabla_resultados, text=r[4], bg=color_bg, padx=10, pady=8).grid(row=row_idx, column=4)
                else:
                    tk.Label(tabla_resultados, text="Sin actividades para el filtro seleccionado",
                            font=("Arial", 11), bg=COLORES['fondo'], fg="#999").grid(row=1, column=0, columnspan=5, pady=20)
            
            tabla_resultados.update_idletasks()
            canvas_resultados.configure(scrollregion=canvas_resultados.bbox("all"))
        
        estudiante_var.trace('w', actualizar_tabla_resultados)
        tipo_filtro_var.trace('w', actualizar_tabla_resultados)
        actualizar_tabla_resultados()

    mostrar_ingresos()

    # ============================================
    # FRAME: CONFIGURACIÓN
    # ============================================
    frames["configuracion"] = tk.Frame(ventana, bg=COLORES['fondo'])

    header_config = tk.Frame(frames["configuracion"], bg=COLORES['primario'], height=70)
    header_config.pack(fill='x')
    header_config.pack_propagate(False)

    tk.Label(
        header_config,
        text="⚙️ CONFIGURACIÓN DEL SISTEMA",
        font=("Comic Sans MS", 20, "bold"),
        bg=COLORES['primario'],
        fg="white"
    ).pack(expand=True)

    def recargar_configuracion():
        for widget in frames["configuracion"].winfo_children()[1:]:
            widget.destroy()

        config_frame = tk.Frame(frames["configuracion"], bg=COLORES['fondo'])
        config_frame.pack(padx=50, pady=40, fill='both', expand=True)

        tk.Label(
            config_frame,
            text="📋 INFORMACIÓN DEL SISTEMA (Editable)",
            font=("Arial", 14, "bold"),
            bg=COLORES['fondo'],
            fg=COLORES['primario']
        ).pack(pady=(0, 20), anchor='w')

        form_info = tk.LabelFrame(config_frame, text="", font=("Arial", 10), bg=COLORES['card_bg'], relief='solid', borderwidth=1, padx=20, pady=15)
        form_info.pack(fill='x', pady=(0, 30))

        config_actual = obtener_configuracion_sistema()

        tk.Label(form_info, text="Nombre de la Institución:", font=("Arial", 11), bg=COLORES['card_bg']).grid(row=0, column=0, sticky='w', padx=10, pady=8)
        entry_institucion = tk.Entry(form_info, font=("Arial", 11), width=35)
        entry_institucion.insert(0, config_actual['institucion'])
        entry_institucion.grid(row=0, column=1, sticky='ew', padx=10, pady=8)

        tk.Label(form_info, text="Nombre del Director:", font=("Arial", 11), bg=COLORES['card_bg']).grid(row=1, column=0, sticky='w', padx=10, pady=8)
        entry_director = tk.Entry(form_info, font=("Arial", 11), width=35)
        entry_director.insert(0, config_actual['director'])
        entry_director.grid(row=1, column=1, sticky='ew', padx=10, pady=8)

        tk.Label(form_info, text="Dirección:", font=("Arial", 11), bg=COLORES['card_bg']).grid(row=2, column=0, sticky='w', padx=10, pady=8)
        entry_direccion = tk.Entry(form_info, font=("Arial", 11), width=35)
        entry_direccion.insert(0, config_actual['direccion'])
        entry_direccion.grid(row=2, column=1, sticky='ew', padx=10, pady=8)

        tk.Label(form_info, text="Teléfono:", font=("Arial", 11), bg=COLORES['card_bg']).grid(row=3, column=0, sticky='w', padx=10, pady=8)
        entry_telefono = tk.Entry(form_info, font=("Arial", 11), width=35)
        entry_telefono.insert(0, config_actual['telefono'])
        entry_telefono.grid(row=3, column=1, sticky='ew', padx=10, pady=8)

        tk.Label(form_info, text="Email:", font=("Arial", 11), bg=COLORES['card_bg']).grid(row=4, column=0, sticky='w', padx=10, pady=8)
        entry_email = tk.Entry(form_info, font=("Arial", 11), width=35)
        entry_email.insert(0, config_actual['email'])
        entry_email.grid(row=4, column=1, sticky='ew', padx=10, pady=8)

        def guardar_info_sistema():
            institucion = entry_institucion.get().strip()
            director = entry_director.get().strip()
            direccion = entry_direccion.get().strip()
            telefono = entry_telefono.get().strip()
            email = entry_email.get().strip()

            if not all([institucion, director, direccion, telefono, email]):
                messagebox.showerror("Error", "Completa todos los campos")
                return

            actualizar_configuracion_sistema(institucion, director, direccion, telefono, email)
            messagebox.showinfo("Éxito", "Información del sistema actualizada correctamente.\n\nLos cambios se reflejarán en el Dashboard.")
            recargar_dashboard()

        tk.Button(
            form_info,
            text="💾 GUARDAR INFORMACIÓN",
            font=("Arial", 11, "bold"),
            bg=COLORES['exito'],
            fg="white",
            relief='flat',
            padx=20,
            pady=10,
            command=guardar_info_sistema
        ).grid(row=5, column=0, columnspan=2, pady=10)

        tk.Label(
            config_frame,
            text="🔐 CAMBIAR CONTRASEÑA DE ADMINISTRADOR",
            font=("Arial", 14, "bold"),
            bg=COLORES['fondo'],
            fg=COLORES['primario']
        ).pack(pady=(20, 10), anchor='w')

        form_pass = tk.LabelFrame(config_frame, text="", font=("Arial", 10), bg=COLORES['card_bg'], relief='solid', borderwidth=1, padx=20, pady=15)
        form_pass.pack(fill='x', pady=(0, 30))

        tk.Label(form_pass, text="Nueva Contraseña:", font=("Arial", 11), bg=COLORES['card_bg']).grid(row=0, column=0, sticky='w', padx=10, pady=10)
        entry_pass_nueva = tk.Entry(form_pass, font=("Arial", 11), show="*", width=35)
        entry_pass_nueva.grid(row=0, column=1, sticky='ew', padx=10, pady=10)

        tk.Label(form_pass, text="Confirmar Contraseña:", font=("Arial", 11), bg=COLORES['card_bg']).grid(row=1, column=0, sticky='w', padx=10, pady=10)
        entry_pass_confirmar = tk.Entry(form_pass, font=("Arial", 11), show="*", width=35)
        entry_pass_confirmar.grid(row=1, column=1, sticky='ew', padx=10, pady=10)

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

            actualizar_contrasena_usuario("admin", nueva)
            messagebox.showinfo("Éxito", "Contraseña del administrador actualizada correctamente")
            entry_pass_nueva.delete(0, tk.END)
            entry_pass_confirmar.delete(0, tk.END)

        tk.Button(
            form_pass,
            text="💾 GUARDAR CONTRASEÑA",
            font=("Arial", 11, "bold"),
            bg=COLORES['exito'],
            fg="white",
            relief='flat',
            padx=15,
            pady=10,
            command=guardar_contrasena
        ).grid(row=2, column=0, columnspan=2, pady=20)

        tk.Label(
            config_frame,
            text="ℹ️ INFORMACIÓN TÉCNICA DEL SISTEMA",
            font=("Arial", 14, "bold"),
            bg=COLORES['fondo'],
            fg=COLORES['primario']
        ).pack(pady=(30, 20), anchor='w')

        info_frame = tk.Frame(config_frame, bg=COLORES['card_bg'], relief='solid', borderwidth=1, padx=20, pady=20)
        info_frame.pack(fill='x')

        info_text = f"""
Sistema: Método Troncoso v1.0
Versión: 1.0.0
Base de Datos: SQLite3
Estado: ✅ Operativo
Panel Director: ✅ Activo
Exportación: ✅ PDF y Excel
Fecha de Instalación: {datetime.now().strftime("%d/%m/%Y")}
Hora Actual: {datetime.now().strftime("%H:%M:%S")}
Total de Usuarios: 6
Últimas Actividades: 7
        """

        tk.Label(
            info_frame,
            text=info_text,
            font=("Arial", 11),
            bg=COLORES['card_bg'],
            fg=COLORES['texto'],
            justify='left'
        ).pack(anchor='w', pady=5)

    mostrar_frame("dashboard")

    ventana.mainloop()