# main.py - Versión mejorada con login inteligente (con y sin contraseña)
import tkinter as tk
from tkinter import messagebox
from db import crear_tabla, obtener_datos_usuario_completo, obtener_usuario_id_por_nombre, verify_password
from modules import admin_panel, profesor_panel, estudiante_panel

# ============================================
# INICIALIZACIÓN DE LA BASE DE DATOS
# ============================================
print("=" * 50)
print("🎓 MÉTODO TRONCOSO - Sistema Educativo")
print("=" * 50)
print("\n📚 Inicializando base de datos...")
crear_tabla()
print("✅ Base de datos lista\n")

# ============================================
# VENTANA DE LOGIN CON VALIDACIÓN INTELIGENTE
# ============================================

def ejecutar_login():
    """Función principal para ejecutar la ventana de login"""
    global root, entry_user, entry_pass, btn_login
    
    def login():
        """
        Función de login inteligente:
        - Usuarios SIN contraseña (contraseña = usuario): acceso directo
        - Usuarios CON contraseña: requiere contraseña obligatoria
        """
        usuario = entry_user.get().strip()
        password = entry_pass.get()
    
        # Validación básica
        if not usuario:
            messagebox.showerror("Error", "Por favor ingresa tu usuario")
            return
    
        # Deshabilitar botón durante verificación
        btn_login.config(state='disabled', text="Verificando...")
        root.update()
    
        # Obtener datos del usuario
        datos = obtener_datos_usuario_completo(usuario)
    
        if not datos:
            messagebox.showerror("Error", "❌ Usuario no encontrado")
            btn_login.config(state='normal', text="ENTRAR")
            return
    
        usuario_id, usuario_db, password_db, rol, activo = datos
    
        # Verificar si está activo
        if activo != 1:
            messagebox.showerror("Error", "❌ Usuario inactivo\nContacta al administrador")
            btn_login.config(state='normal', text="ENTRAR")
            return
    
        # ============================================
        # LÓGICA INTELIGENTE DE CONTRASEÑA
        # ============================================
    
        # Detectar si es una cuenta SIN contraseña
        # (Las cuentas sin contraseña tienen: password_db = hash(usuario))
        try:
            es_sin_contrasena = verify_password(password_db, usuario_db)
        except:
            es_sin_contrasena = False
    
        if es_sin_contrasena:
            # 🔓 CUENTA SIN CONTRASEÑA - Acceso flexible
            if not password:
                # Puede entrar sin contraseña
                login_exitoso(usuario_db, usuario_id, rol)
            else:
                # Si ingresa contraseña, debe ser correcta (usuario o la contraseña real)
                if verify_password(password_db, password):
                    login_exitoso(usuario_db, usuario_id, rol)
                else:
                    messagebox.showerror("Error", "❌ Contraseña incorrecta")
                    btn_login.config(state='normal', text="ENTRAR")
                    entry_pass.delete(0, tk.END)
        else:
            # 🔐 CUENTA CON CONTRASEÑA - Requiere contraseña
            if not password:
                messagebox.showerror("Error", "🔐 Este usuario requiere contraseña")
                btn_login.config(state='normal', text="ENTRAR")
                return
        
            # Verificar contraseña
            if verify_password(password_db, password):
                login_exitoso(usuario_db, usuario_id, rol)
            else:
                messagebox.showerror("Error", "❌ Contraseña incorrecta")
                btn_login.config(state='normal', text="ENTRAR")
                entry_pass.delete(0, tk.END)

    def login_exitoso(usuario, usuario_id, rol):
        """Abre el panel correspondiente según el rol"""
        root.destroy()
    
        if rol == "admin":
            admin_panel.abrir_admin()
        elif rol == "profesor":
            profesor_panel.abrir_profesor(usuario, usuario_id)
        elif rol == "estudiante":
            estudiante_panel.abrir_estudiante(usuario, usuario_id)
        else:
            messagebox.showerror("Error", "Rol desconocido")

    def on_enter_pressed(event):
        """Permite hacer login con la tecla Enter."""
        login()

    def mostrar_info():
        """Muestra información sobre los usuarios de prueba."""
        info_texto = """
        USUARIOS DE PRUEBA:
    
        👨‍💼 Administrador:
           Usuario: admin
           Contraseña: admin123
    
        👩‍🏫 Profesor:
           Usuario: profesor
           Contraseña: profesor123
    
        👦 Estudiante:
           Usuario: estudiante1
           Contraseña: estudiante123
    
        💡 NUEVAS FUNCIONES:
    
        ✅ Puedes crear estudiantes SIN contraseña
           (acceso directo solo con usuario)
    
        ✅ O crear estudiantes CON contraseña
           (mayor seguridad)
    
        El profesor decide en cada caso.
        """
        messagebox.showinfo("Información del Sistema", info_texto)

    # ============================================
    # INTERFAZ GRÁFICA MEJORADA
    # ============================================

    root = tk.Tk()
    root.title("Método Troncoso - Login")
    root.geometry("450x550")
    root.resizable(False, False)

    # Configurar colores
    COLOR_FONDO = "#F5F5F5"
    COLOR_PRIMARIO = "#2FBDD3"
    COLOR_SECUNDARIO = "#1976D2"
    COLOR_EXITO = "#4CAF50"

    root.configure(bg=COLOR_FONDO)

    # Frame principal con padding
    main_frame = tk.Frame(root, bg=COLOR_FONDO)
    main_frame.pack(expand=True, fill='both', padx=20, pady=20)

    # Logo/Título
    tk.Label(
        main_frame, 
        text="🎓", 
        font=("Arial", 48),
        bg=COLOR_FONDO
    ).pack(pady=(0, 10))

    tk.Label(
        main_frame, 
        text="MÉTODO TRONCOSO", 
        font=("Comic Sans MS", 22, "bold"),
        bg=COLOR_FONDO,
        fg=COLOR_PRIMARIO
    ).pack()

    tk.Label(
        main_frame, 
        text="Sistema Educativo Especial", 
        font=("Arial", 12),
        bg=COLOR_FONDO,
        fg="#666"
    ).pack(pady=(0, 30))

    # Frame del formulario con borde
    form_frame = tk.Frame(main_frame, bg="white", relief='solid', borderwidth=2, padx=30, pady=25)
    form_frame.pack(pady=10)

    # Campo Usuario
    tk.Label(
        form_frame, 
        text="👤 Usuario:", 
        font=("Arial", 11, "bold"),
        bg="white",
        fg="#333"
    ).pack(anchor='w', pady=(0, 5))

    entry_user = tk.Entry(
        form_frame, 
        font=("Arial", 13),
        width=25,
        relief='solid',
        borderwidth=2
    )
    entry_user.pack(pady=(0, 20), ipady=8)
    entry_user.focus()

    # Campo Contraseña
    tk.Label(
        form_frame, 
        text="🔐 Contraseña (opcional):", 
        font=("Arial", 11, "bold"),
        bg="white",
        fg="#333"
    ).pack(anchor='w', pady=(0, 5))

    entry_pass = tk.Entry(
        form_frame, 
        show="●", 
        font=("Arial", 13),
        width=25,
        relief='solid',
        borderwidth=2
    )
    entry_pass.pack(pady=(0, 15), ipady=8)

    # Mensaje informativo
    info_label = tk.Label(
        form_frame,
        text="💡 Algunos usuarios no necesitan contraseña",
        font=("Arial", 9, "italic"),
        bg="white",
        fg="#666"
    )
    info_label.pack(pady=(0, 20))

    # Bind Enter key
    entry_user.bind('<Return>', on_enter_pressed)
    entry_pass.bind('<Return>', on_enter_pressed)

    # Botón de Login
    btn_login = tk.Button(
        form_frame,
        text="ENTRAR",
        command=login,
        font=("Arial", 13, "bold"),
        bg=COLOR_PRIMARIO,
        fg="white",
        width=22,
        height=2,
        relief='raised',
        borderwidth=3,
        cursor='hand2',
        activebackground="#1CADB7"
    )
    btn_login.pack(pady=6)

    # Efectos hover en botón
    def btn_enter(e):
        btn_login.config(bg="#1C98B7")

    def btn_leave(e):
        btn_login.config(bg=COLOR_PRIMARIO)

    btn_login.bind('<Enter>', btn_enter)
    btn_login.bind('<Leave>', btn_leave)

    # Botón de información
    btn_info = tk.Button(
        main_frame,
        text="ℹ️ Ver usuarios de prueba",
        command=mostrar_info,
        font=("Arial", 10),
        bg=COLOR_FONDO,
        fg=COLOR_SECUNDARIO,
        relief='flat',
        cursor='hand2',
        borderwidth=0,
        activeforeground=COLOR_EXITO
    )
    btn_info.pack(pady=(15, 0))

    # Footer
    footer_frame = tk.Frame(main_frame, bg=COLOR_FONDO)
    footer_frame.pack(side='bottom', pady=(20, 0))

    tk.Label(
        footer_frame,
        text="© 2025 - Método Troncoso",
        font=("Arial", 9),
        bg=COLOR_FONDO,
        fg="#999"
    ).pack()

    tk.Label(
        footer_frame,
        text="Sistema de Aprendizaje para Educación Especial",
        font=("Arial", 8),
        bg=COLOR_FONDO,
        fg="#BBB"
    ).pack()

    # ============================================
    # EJECUTAR APLICACIÓN
    # ============================================

    print("✅ Aplicación lista. Abriendo ventana de login...")
    print("\n🔐 SISTEMA DE LOGIN INTELIGENTE ACTIVADO:")
    print("   • Usuarios SIN contraseña: acceso directo")
    print("   • Usuarios CON contraseña: requiere contraseña")
    print("=" * 50 + "\n")

    root.mainloop()

# Ejecutar el login si este archivo se ejecuta directamente
if __name__ == "__main__":
    ejecutar_login()