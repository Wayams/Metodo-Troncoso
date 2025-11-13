# db.py - Versión actualizada con relación profesor-estudiante
import sqlite3
import hashlib
import os
from datetime import datetime

DB_NAME = "usuarios.db"

# ============================================
# FUNCIONES DE SEGURIDAD
# ============================================

def hash_password(password):
    """Genera un hash seguro de la contraseña usando SHA-256 con salt."""
    salt = os.urandom(32)
    pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 100000)
    return salt.hex() + pwd_hash.hex()

def verify_password(stored_password, provided_password):
    """Verifica si la contraseña proporcionada coincide con el hash almacenado."""
    try:
        salt = bytes.fromhex(stored_password[:64])
        stored_hash = stored_password[64:]
        pwd_hash = hashlib.pbkdf2_hmac('sha256', provided_password.encode('utf-8'), salt, 100000)
        return pwd_hash.hex() == stored_hash
    except:
        return False

def validar_usuario_input(usuario):
    """Valida que el nombre de usuario cumpla con requisitos básicos."""
    if not usuario or len(usuario) < 3:
        return False, "El usuario debe tener al menos 3 caracteres"
    if len(usuario) > 50:
        return False, "El usuario no puede exceder 50 caracteres"
    if not usuario.replace('_', '').isalnum():
        return False, "El usuario solo puede contener letras, números y guiones bajos"
    return True, ""

def validar_contrasena_input(contrasena):
    """Valida que la contraseña cumpla con requisitos de seguridad."""
    if not contrasena or len(contrasena) < 4:
        return False, "La contraseña debe tener al menos 4 caracteres"
    if len(contrasena) > 100:
        return False, "La contraseña no puede exceder 100 caracteres"
    return True, ""

# ============================================
# FUNCIONES DE BASE DE DATOS
# ============================================

def crear_tabla():
    """Crea todas las tablas necesarias del sistema"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Tabla de usuarios CON COLUMNA profesor_id Y numero
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT UNIQUE NOT NULL,
            contrasena TEXT NOT NULL,
            rol TEXT NOT NULL,
            activo INTEGER DEFAULT 1,
            fecha_creacion TEXT DEFAULT CURRENT_TIMESTAMP,
            profesor_id INTEGER DEFAULT NULL,
            numero INTEGER DEFAULT NULL,
            FOREIGN KEY (profesor_id) REFERENCES usuarios(id)
        )
    ''')
    
    # Tabla de actividades ACTUALIZADA
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS actividades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_actividad TEXT NOT NULL,
            descripcion TEXT,
            tipo TEXT NOT NULL,
            nivel INTEGER DEFAULT 1,
            fase_troncoso TEXT
        )
    ''')
    
    # Tabla de resultados
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS resultados (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            estudiante_id INTEGER NOT NULL,
            actividad_id INTEGER NOT NULL,
            puntaje REAL NOT NULL,
            tiempo REAL NOT NULL,
            errores INTEGER NOT NULL,
            fecha TEXT NOT NULL,
            FOREIGN KEY (estudiante_id) REFERENCES usuarios(id),
            FOREIGN KEY (actividad_id) REFERENCES actividades(id)
        )
    ''')
    
    # Tabla de ingresos de profesores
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
    
    # Tabla de configuración del sistema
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
    
    # Tabla de niveles de estudiantes
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS niveles_estudiantes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            estudiante_id INTEGER UNIQUE NOT NULL,
            nivel INTEGER NOT NULL DEFAULT 1,
            puntaje_examen INTEGER DEFAULT 0,
            fecha_evaluacion TEXT,
            FOREIGN KEY (estudiante_id) REFERENCES usuarios(id)
        )
    ''')
    
    conn.commit()
    conn.close()
    
    # Migrar datos existentes
    migrar_columna_profesor_id()
    
    # Inicializar datos
    insertar_actividades_iniciales()
    crear_usuarios_iniciales()
    crear_configuracion_inicial()
    
    print("✅ Base de datos inicializada correctamente")

def migrar_columna_profesor_id():
    """Migra la base de datos existente para agregar las columnas profesor_id y numero si no existen"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    try:
        # Verificar si la columna profesor_id ya existe
        cursor.execute("PRAGMA table_info(usuarios)")
        columnas = [columna[1] for columna in cursor.fetchall()]
        
        if 'profesor_id' not in columnas:
            print("⚙️ Migrando base de datos: agregando columna profesor_id...")
            cursor.execute("ALTER TABLE usuarios ADD COLUMN profesor_id INTEGER DEFAULT NULL")
            conn.commit()
            print("✅ Columna profesor_id agregada exitosamente")
        
        # Verificar si la columna numero ya existe
        cursor.execute("PRAGMA table_info(usuarios)")
        columnas = [columna[1] for columna in cursor.fetchall()]
        
        if 'numero' not in columnas:
            print("⚙️ Migrando base de datos: agregando columna numero...")
            cursor.execute("ALTER TABLE usuarios ADD COLUMN numero INTEGER DEFAULT NULL")
            conn.commit()
            print("✅ Columna numero agregada exitosamente")
            
            # Asignar números a usuarios existentes
            asignar_numeros_existentes()
            
    except Exception as e:
        print(f"⚠️ Error en migración: {e}")
    finally:
        conn.close()

def asignar_numeros_existentes():
    """Asigna números a usuarios que no lo tienen"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    try:
        # Asignar números a administradores
        cursor.execute("SELECT id FROM usuarios WHERE rol='admin' AND numero IS NULL ORDER BY id")
        admins = cursor.fetchall()
        for idx, (admin_id,) in enumerate(admins, 1):
            cursor.execute("UPDATE usuarios SET numero = ? WHERE id = ?", (idx, admin_id))
        
        # Asignar números a profesores
        cursor.execute("SELECT id FROM usuarios WHERE rol='profesor' AND numero IS NULL ORDER BY id")
        profesores = cursor.fetchall()
        for idx, (prof_id,) in enumerate(profesores, 1):
            cursor.execute("UPDATE usuarios SET numero = ? WHERE id = ?", (idx, prof_id))
        
        # Asignar números a estudiantes por profesor
        cursor.execute("SELECT DISTINCT profesor_id FROM usuarios WHERE rol='estudiante'")
        profesores_ids = cursor.fetchall()
        
        for (profesor_id,) in profesores_ids:
            if profesor_id is None:
                # Estudiantes sin profesor asignado
                cursor.execute("SELECT id FROM usuarios WHERE rol='estudiante' AND profesor_id IS NULL AND numero IS NULL ORDER BY id")
            else:
                cursor.execute("SELECT id FROM usuarios WHERE rol='estudiante' AND profesor_id = ? AND numero IS NULL ORDER BY id", (profesor_id,))
            
            estudiantes = cursor.fetchall()
            for idx, (est_id,) in enumerate(estudiantes, 1):
                cursor.execute("UPDATE usuarios SET numero = ? WHERE id = ?", (idx, est_id))
        
        conn.commit()
        print("✅ Números asignados a usuarios existentes")
    except Exception as e:
        print(f"⚠️ Error asignando números: {e}")
    finally:
        conn.close()

def crear_configuracion_inicial():
    """Crea configuración inicial del sistema"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM configuracion_sistema")
    if cursor.fetchone()[0] == 0:
        cursor.execute("""
            INSERT INTO configuracion_sistema (id, institucion, director, direccion, telefono, email, fecha_actualizacion)
            VALUES (1, 'Centro Educativo Especial', 'Usuario Administrador', 'Calle Principal #123', 
                    '+34 555-1234', 'director@institucion.edu', ?)
        """, (datetime.now().strftime("%d/%m/%Y %H:%M:%S"),))
    
    conn.commit()
    conn.close()

def crear_usuarios_iniciales():
    """Crea usuarios iniciales solo si no existen."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute("SELECT COUNT(*) FROM usuarios")
    if cursor.fetchone()[0] > 0:
        conn.close()
        return
    
    conn.close()
    
    # ORDEN MODIFICADO: Primero estudiantes, luego profesores, al final admin
    # Usando insertar_usuario para que calcule automáticamente los números
    usuarios_iniciales = [
        ("estudiante1", "estudiante123", "estudiante", None),
        ("estudiante2", "estudiante123", "estudiante", None),
        ("profesor", "profesor123", "profesor", None),
        ("admin", "admin123", "admin", None),
    ]
    
    for usuario, contrasena, rol, profesor_id in usuarios_iniciales:
        insertar_usuario(usuario, contrasena, rol, 1, profesor_id)
    
    print("✅ Usuarios iniciales creados con éxito")

def insertar_actividades_iniciales():
    """Inserta las actividades del Método Troncoso ACTUALIZADAS"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # ACTIVIDADES ACTUALIZADAS según el Método Troncoso
    actividades = [
        # FASE 1: ASOCIACIÓN
        ('Lotería de Palabras', 'Asocia la palabra escrita con la imagen correcta', 'Juego', 1, 'Fase 1: Asociación'),
        
        # FASE 2: SELECCIÓN
        ('Libro de Leo Leo', 'Lee frases y selecciona la imagen correcta', 'Juego', 2, 'Fase 2: Selección'),
        
        # FASE 3: CLASIFICACIÓN
        ('Carrera de Palabras', 'Discrimina palabras similares con velocidad', 'Juego', 2, 'Fase 3: Clasificación'),
        
        # FASE 4: CONSTRUCCIÓN
        ('Ordenar la Palabra', 'Forma palabras ordenando sílabas', 'Juego', 1, 'Fase 4: Construcción'),
    ]
    
    for nombre, descripcion, tipo, nivel, fase in actividades:
        cursor.execute("SELECT COUNT(*) FROM actividades WHERE nombre_actividad=?", (nombre,))
        if cursor.fetchone()[0] == 0:
            cursor.execute(
                "INSERT INTO actividades (nombre_actividad, descripcion, tipo, nivel, fase_troncoso) VALUES (?, ?, ?, ?, ?)", 
                (nombre, descripcion, tipo, nivel, fase)
            )
    
    # ELIMINAR el juego de memoria si existe
    cursor.execute("DELETE FROM actividades WHERE nombre_actividad='Juego de Memoria'")
    
    conn.commit()
    conn.close()
    print("✅ Actividades del Método Troncoso actualizadas")

def insertar_usuario(usuario, contrasena, rol, activo=1, profesor_id=None):
    """
    Inserta un nuevo usuario con numeración automática.
    Si el rol es 'estudiante', se debe proporcionar profesor_id.
    El número se asigna automáticamente según el rol:
    - Admin: 1, 2, 3...
    - Profesor: 1, 2, 3...
    - Estudiante: 1, 2, 3... (por cada profesor)
    """
    valido, mensaje = validar_usuario_input(usuario)
    if not valido:
        return False, mensaje
    
    valido, mensaje = validar_contrasena_input(contrasena)
    if not valido:
        return False, mensaje
    
    contrasena_hash = hash_password(contrasena)
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    try:
        # Calcular el siguiente número según el rol
        if rol == 'admin':
            cursor.execute("SELECT COALESCE(MAX(numero), 0) FROM usuarios WHERE rol='admin'")
            siguiente_numero = cursor.fetchone()[0] + 1
        elif rol == 'profesor':
            cursor.execute("SELECT COALESCE(MAX(numero), 0) FROM usuarios WHERE rol='profesor'")
            siguiente_numero = cursor.fetchone()[0] + 1
        elif rol == 'estudiante':
            # Número por profesor
            if profesor_id:
                cursor.execute("SELECT COALESCE(MAX(numero), 0) FROM usuarios WHERE rol='estudiante' AND profesor_id=?", (profesor_id,))
            else:
                cursor.execute("SELECT COALESCE(MAX(numero), 0) FROM usuarios WHERE rol='estudiante' AND profesor_id IS NULL")
            siguiente_numero = cursor.fetchone()[0] + 1
        else:
            siguiente_numero = None
        
        cursor.execute(
            "INSERT INTO usuarios (usuario, contrasena, rol, activo, profesor_id, numero) VALUES (?, ?, ?, ?, ?, ?)", 
            (usuario, contrasena_hash, rol, activo, profesor_id, siguiente_numero)
        )
        conn.commit()
        conn.close()
        return True, "Usuario insertado con éxito"
    except sqlite3.IntegrityError:
        conn.close()
        return False, "El nombre de usuario ya existe"
    except Exception as e:
        conn.close()
        return False, f"Error: {str(e)}"

def agregar_usuario(usuario, contrasena, rol, activo=1, profesor_id=None):
    """Función auxiliar para mantener compatibilidad - agrega usuario"""
    return insertar_usuario(usuario, contrasena, rol, activo, profesor_id)

def obtener_usuarios(profesor_id=None):
    """
    Obtiene usuarios filtrados opcionalmente por profesor.
    Si profesor_id es None, devuelve todos los usuarios (para admin).
    Si profesor_id tiene valor, devuelve solo los estudiantes de ese profesor.
    Retorna: (id, usuario, rol, activo, numero)
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    if profesor_id is None:
        # Admin ve todos
        cursor.execute("SELECT id, usuario, rol, activo, numero FROM usuarios ORDER BY numero, id")
    else:
        # Profesor ve solo sus estudiantes
        cursor.execute(
            "SELECT id, usuario, rol, activo, numero FROM usuarios WHERE profesor_id = ? ORDER BY numero",
            (profesor_id,)
        )
    
    usuarios = cursor.fetchall()
    conn.close()
    return usuarios

def obtener_estudiantes_para_reportes(profesor_id=None):
    """
    Obtiene estudiantes para reportes filtrados por profesor.
    Si profesor_id es None, devuelve todos (admin).
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    if profesor_id is None:
        cursor.execute("SELECT id, usuario FROM usuarios WHERE rol='estudiante' AND activo=1 ORDER BY usuario")
    else:
        cursor.execute(
            "SELECT id, usuario FROM usuarios WHERE rol='estudiante' AND activo=1 AND profesor_id=? ORDER BY usuario",
            (profesor_id,)
        )
    
    estudiantes = cursor.fetchall()
    conn.close()
    return estudiantes

def actualizar_usuario(usuario_id, nuevo_usuario, nueva_contrasena, nuevo_rol, nuevo_activo):
    """Actualiza un usuario. Si se proporciona nueva contraseña, se hashea."""
    valido, mensaje = validar_usuario_input(nuevo_usuario)
    if not valido:
        return False, mensaje
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    try:
        if nueva_contrasena:
            # Si hay nueva contraseña, validarla y actualizarla
            valido, mensaje = validar_contrasena_input(nueva_contrasena)
            if not valido:
                conn.close()
                return False, mensaje
            
            nueva_contrasena_hash = hash_password(nueva_contrasena)
            cursor.execute(
                "UPDATE usuarios SET usuario=?, contrasena=?, rol=?, activo=? WHERE id=?",
                (nuevo_usuario, nueva_contrasena_hash, nuevo_rol, nuevo_activo, usuario_id)
            )
        else:
            # Solo actualizar usuario, rol y activo (mantener contraseña)
            cursor.execute(
                "UPDATE usuarios SET usuario=?, rol=?, activo=? WHERE id=?",
                (nuevo_usuario, nuevo_rol, nuevo_activo, usuario_id)
            )
        
        conn.commit()
        conn.close()
        return True, "Usuario actualizado exitosamente"
    except sqlite3.IntegrityError:
        conn.close()
        return False, "El nombre de usuario ya existe"
    except Exception as e:
        conn.close()
        return False, f"Error: {str(e)}"

def eliminar_usuario(usuario_id):
    """Elimina un usuario"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM usuarios WHERE id=?", (usuario_id,))
    conn.commit()
    conn.close()

def autenticar_usuario(usuario, contrasena):
    """Autentica usuario con hash seguro."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, usuario, contrasena, rol, activo FROM usuarios WHERE usuario=?", (usuario,))
    user_data = cursor.fetchone()
    conn.close()
    
    if not user_data:
        return None
    
    user_id, nombre, stored_password, rol, activo = user_data
    
    if activo != 1:
        return None
    
    if verify_password(stored_password, contrasena):
        return (user_id, nombre, rol)
    
    return None

def verificar_usuario(usuario, contrasena):
    """Verifica las credenciales del usuario usando hash. Retorna el rol si es válido."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT contrasena, rol, activo FROM usuarios WHERE usuario=?",
        (usuario,)
    )
    fila = cursor.fetchone()
    conn.close()
    
    if fila:
        contrasena_hash, rol, activo = fila
        if activo == 1 and verify_password(contrasena_hash, contrasena):
            return rol
    return None

def obtener_metricas_profesor(profesor_id=None):
    """
    Obtiene métricas del profesor.
    Si profesor_id es None, obtiene métricas generales (admin).
    Si tiene valor, filtra por estudiantes de ese profesor.
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Estudiantes activos
    if profesor_id is None:
        cursor.execute("SELECT COUNT(*) FROM usuarios WHERE rol='estudiante' AND activo=1")
    else:
        cursor.execute(
            "SELECT COUNT(*) FROM usuarios WHERE rol='estudiante' AND activo=1 AND profesor_id=?",
            (profesor_id,)
        )
    estudiantes_activos = cursor.fetchone()[0]
    
    # CORREGIDO: Actividades disponibles (total de juegos)
    # En lugar de contar cuántas veces se jugó, contamos cuántas actividades hay
    cursor.execute("SELECT COUNT(*) FROM actividades")
    actividades_completadas = cursor.fetchone()[0]
    
    # Promedio de aciertos
    if profesor_id is None:
        cursor.execute("SELECT AVG(puntaje) FROM resultados")
    else:
        cursor.execute("""
            SELECT AVG(r.puntaje) FROM resultados r
            INNER JOIN usuarios u ON r.estudiante_id = u.id
            WHERE u.profesor_id = ?
        """, (profesor_id,))
    promedio = cursor.fetchone()[0]
    promedio_aciertos = promedio if promedio else 0
    
    # Horas de uso hoy (siempre general)
    hoy = datetime.now().strftime("%Y-%m-%d")
    cursor.execute("SELECT COUNT(*) FROM ingresos_profesores WHERE fecha_ingreso=?", (hoy,))
    horas_uso = cursor.fetchone()[0]
    
    conn.close()
    return estudiantes_activos, actividades_completadas, promedio_aciertos, horas_uso
    return estudiantes_activos, actividades_completadas, promedio_aciertos, horas_uso

def obtener_actividad_reciente(profesor_id=None, limite=5):
    """
    Obtiene actividad reciente filtrada por profesor.
    Si profesor_id es None, obtiene todo (admin).
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    if profesor_id is None:
        cursor.execute("""
            SELECT u.usuario, a.nombre_actividad, r.puntaje, r.fecha
            FROM resultados r
            INNER JOIN usuarios u ON r.estudiante_id = u.id
            INNER JOIN actividades a ON r.actividad_id = a.id
            ORDER BY r.fecha DESC
            LIMIT ?
        """, (limite,))
    else:
        cursor.execute("""
            SELECT u.usuario, a.nombre_actividad, r.puntaje, r.fecha
            FROM resultados r
            INNER JOIN usuarios u ON r.estudiante_id = u.id
            INNER JOIN actividades a ON r.actividad_id = a.id
            WHERE u.profesor_id = ?
            ORDER BY r.fecha DESC
            LIMIT ?
        """, (profesor_id, limite))
    
    actividad = cursor.fetchall()
    conn.close()
    return actividad

def obtener_reporte_estudiante(estudiante_id):
    """Obtiene el reporte completo de un estudiante"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT 
            CASE 
                WHEN a.fase_troncoso IS NOT NULL AND a.fase_troncoso != '' 
                THEN a.fase_troncoso || ' - ' || COALESCE(a.descripcion, SUBSTR(a.nombre_actividad, 1, 30))
                ELSE a.nombre_actividad
            END as actividad_display,
            r.puntaje, r.tiempo, r.errores, r.fecha
        FROM resultados r
        INNER JOIN actividades a ON r.actividad_id = a.id
        WHERE r.estudiante_id = ?
        ORDER BY r.fecha DESC
    """, (estudiante_id,))
    reporte = cursor.fetchall()
    conn.close()
    return reporte

def obtener_reporte_estudiante_por_dia(estudiante_id, fecha):
    """Obtiene actividades de un estudiante en una fecha específica"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT 
            CASE 
                WHEN a.fase_troncoso IS NOT NULL AND a.fase_troncoso != '' 
                THEN a.fase_troncoso || ' - ' || COALESCE(a.descripcion, SUBSTR(a.nombre_actividad, 1, 30))
                ELSE a.nombre_actividad
            END as actividad_display,
            r.puntaje, r.tiempo, r.errores, r.fecha
        FROM resultados r
        INNER JOIN actividades a ON r.actividad_id = a.id
        WHERE r.estudiante_id = ? AND DATE(r.fecha) = ?
        ORDER BY r.fecha DESC
    """, (estudiante_id, fecha))
    reporte = cursor.fetchall()
    conn.close()
    return reporte

def obtener_reporte_estudiante_por_mes(estudiante_id, ano, mes):
    """Obtiene actividades de un estudiante en un mes específico"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT 
            CASE 
                WHEN a.fase_troncoso IS NOT NULL AND a.fase_troncoso != '' 
                THEN a.fase_troncoso || ' - ' || COALESCE(a.descripcion, SUBSTR(a.nombre_actividad, 1, 30))
                ELSE a.nombre_actividad
            END as actividad_display,
            r.puntaje, r.tiempo, r.errores, r.fecha
        FROM resultados r
        INNER JOIN actividades a ON r.actividad_id = a.id
        WHERE r.estudiante_id = ? AND strftime('%Y', r.fecha) = ? AND strftime('%m', r.fecha) = ?
        ORDER BY r.fecha DESC
    """, (estudiante_id, str(ano), str(mes).zfill(2)))
    reporte = cursor.fetchall()
    conn.close()
    return reporte

def obtener_reporte_estudiante_por_rango(estudiante_id, fecha_inicio, fecha_fin):
    """Obtiene actividades de un estudiante en un rango de fechas"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT 
            CASE 
                WHEN a.fase_troncoso IS NOT NULL AND a.fase_troncoso != '' 
                THEN a.fase_troncoso || ' - ' || COALESCE(a.descripcion, SUBSTR(a.nombre_actividad, 1, 30))
                ELSE a.nombre_actividad
            END as actividad_display,
            r.puntaje, r.tiempo, r.errores, r.fecha
        FROM resultados r
        INNER JOIN actividades a ON r.actividad_id = a.id
        WHERE r.estudiante_id = ? AND DATE(r.fecha) BETWEEN ? AND ?
        ORDER BY r.fecha DESC
    """, (estudiante_id, fecha_inicio, fecha_fin))
    reporte = cursor.fetchall()
    conn.close()
    return reporte

def insertar_actividad(nombre, descripcion, tipo, nivel=1):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO actividades (nombre_actividad, descripcion, tipo, nivel) VALUES (?, ?, ?, ?)", 
        (nombre, descripcion, tipo, nivel)
    )
    conn.commit()
    conn.close()

def insertar_resultado(estudiante_id, actividad_id, puntaje, tiempo, errores, fecha):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO resultados (estudiante_id, actividad_id, puntaje, tiempo, errores, fecha) VALUES (?, ?, ?, ?, ?, ?)", 
        (estudiante_id, actividad_id, puntaje, tiempo, errores, fecha)
    )
    conn.commit()
    conn.close()

def obtener_actividades():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, nombre_actividad, descripcion, tipo FROM actividades ORDER BY id")
    actividades = cursor.fetchall()
    conn.close()
    return actividades

def obtener_usuario_id_por_nombre(nombre_usuario):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM usuarios WHERE usuario=?", (nombre_usuario,))
    usuario_id = cursor.fetchone()
    conn.close()
    return usuario_id[0] if usuario_id else None

def obtener_datos_usuario(usuario):
    """Obtiene datos básicos del usuario"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT usuario, rol FROM usuarios WHERE usuario=?", (usuario,))
    datos = cursor.fetchone()
    conn.close()
    return datos

def obtener_datos_usuario_completo(usuario):
    """Obtiene todos los datos de un usuario por su nombre de usuario."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, usuario, contrasena, rol, activo 
        FROM usuarios 
        WHERE usuario = ?
    ''', (usuario,))
    
    resultado = cursor.fetchone()
    conn.close()
    
    return resultado

def validar_usuario(usuario):
    """Alias para compatibilidad - obtiene datos completos del usuario"""
    return obtener_datos_usuario_completo(usuario)

def actualizar_contrasena_usuario(usuario, nueva_contrasena):
    """Actualiza la contraseña de un usuario con validación y hash."""
    valido, mensaje = validar_contrasena_input(nueva_contrasena)
    if not valido:
        return False, mensaje
    
    contrasena_hash = hash_password(nueva_contrasena)
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE usuarios SET contrasena=? WHERE usuario=?", (contrasena_hash, usuario))
    conn.commit()
    conn.close()
    return True, "Contraseña actualizada exitosamente"

def obtener_contrasena_usuario(usuario_id):
    """Obtiene la contraseña actual de un usuario por su ID"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute("SELECT contrasena FROM usuarios WHERE id = ?", (usuario_id,))
    resultado = cursor.fetchone()
    
    conn.close()
    
    if resultado:
        return resultado[0]
    return None

def obtener_configuracion_sistema():
    """Obtiene la configuración actual del sistema"""
    conn = sqlite3.connect(DB_NAME)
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
        return {
            'institucion': 'Centro Educativo Especial',
            'director': 'Usuario Administrador',
            'direccion': 'Calle Principal #123',
            'telefono': '+34 555-1234',
            'email': 'director@institucion.edu'
        }

def actualizar_configuracion_sistema(institucion, director, direccion, telefono, email):
    """Actualiza la configuración del sistema"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    fecha_actual = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    
    cursor.execute("""
        UPDATE configuracion_sistema 
        SET institucion = ?, director = ?, direccion = ?, telefono = ?, email = ?, fecha_actualizacion = ?
        WHERE id = 1
    """, (institucion, director, direccion, telefono, email, fecha_actual))
    
    conn.commit()
    conn.close()

def registrar_ingreso_profesor(profesor_id, profesor_nombre):
    """Registra el ingreso de un profesor"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    ahora = datetime.now()
    fecha = ahora.strftime("%Y-%m-%d")
    hora = ahora.strftime("%H:%M:%S")
    
    cursor.execute(
        """INSERT INTO ingresos_profesores (profesor_id, profesor_nombre, fecha_ingreso, hora_ingreso, estado) 
           VALUES (?, ?, ?, ?, 'activo')""",
        (profesor_id, profesor_nombre, fecha, hora)
    )
    
    conn.commit()
    conn.close()

def cerrar_sesion_profesor(profesor_id):
    """Registra el cierre de sesión del profesor"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    ahora = datetime.now().strftime("%H:%M:%S")
    hoy = datetime.now().strftime("%Y-%m-%d")
    
    cursor.execute(
        """UPDATE ingresos_profesores 
           SET hora_salida = ?, estado = 'cerrado' 
           WHERE profesor_id = ? AND fecha_ingreso = ? AND estado = 'activo'""",
        (ahora, profesor_id, hoy)
    )
    
    conn.commit()
    conn.close()

def obtener_todos_ingresos():
    """Obtiene todos los ingresos registrados"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute("""SELECT id, profesor_nombre, fecha_ingreso, hora_ingreso, hora_salida, estado 
                      FROM ingresos_profesores ORDER BY fecha_ingreso DESC, hora_ingreso DESC""")
    ingresos = cursor.fetchall()
    conn.close()
    return ingresos

# ============================================
# FUNCIONES DE FILTRADO PARA INGRESOS DE PROFESORES
# ============================================

def obtener_ingresos_por_dia(fecha):
    """Obtiene ingresos de profesores para un día específico"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, profesor_nombre, fecha_ingreso, hora_ingreso, hora_salida, estado
        FROM ingresos_profesores
        WHERE DATE(fecha_ingreso) = DATE(?)
        ORDER BY fecha_ingreso DESC, hora_ingreso DESC
    """, (fecha,))
    ingresos = cursor.fetchall()
    conn.close()
    return ingresos

def obtener_ingresos_por_mes(año, mes):
    """Obtiene ingresos de profesores para un mes específico"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    patron_fecha = f"{año:04d}-{mes:02d}-%"
    cursor.execute("""
        SELECT id, profesor_nombre, fecha_ingreso, hora_ingreso, hora_salida, estado
        FROM ingresos_profesores
        WHERE fecha_ingreso LIKE ?
        ORDER BY fecha_ingreso DESC, hora_ingreso DESC
    """, (patron_fecha,))
    ingresos = cursor.fetchall()
    conn.close()
    return ingresos

def obtener_ingresos_por_rango(fecha_inicio, fecha_fin):
    """Obtiene ingresos de profesores para un rango de fechas"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, profesor_nombre, fecha_ingreso, hora_ingreso, hora_salida, estado
        FROM ingresos_profesores
        WHERE DATE(fecha_ingreso) BETWEEN DATE(?) AND DATE(?)
        ORDER BY fecha_ingreso DESC, hora_ingreso DESC
    """, (fecha_inicio, fecha_fin))
    ingresos = cursor.fetchall()
    conn.close()
    return ingresos

def obtener_ingresos_por_profesor(profesor_nombre):
    """Obtiene todos los ingresos de un profesor específico"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, profesor_nombre, fecha_ingreso, hora_ingreso, hora_salida, estado
        FROM ingresos_profesores
        WHERE profesor_nombre = ?
        ORDER BY fecha_ingreso DESC, hora_ingreso DESC
    """, (profesor_nombre,))
    ingresos = cursor.fetchall()
    conn.close()
    return ingresos

def obtener_ingresos_por_profesor_y_dia(profesor_nombre, fecha):
    """Obtiene ingresos de un profesor para un día específico"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, profesor_nombre, fecha_ingreso, hora_ingreso, hora_salida, estado
        FROM ingresos_profesores
        WHERE profesor_nombre = ? AND DATE(fecha_ingreso) = DATE(?)
        ORDER BY fecha_ingreso DESC, hora_ingreso DESC
    """, (profesor_nombre, fecha))
    ingresos = cursor.fetchall()
    conn.close()
    return ingresos

def obtener_ingresos_por_profesor_y_mes(profesor_nombre, año, mes):
    """Obtiene ingresos de un profesor para un mes específico"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    patron_fecha = f"{año:04d}-{mes:02d}-%"
    cursor.execute("""
        SELECT id, profesor_nombre, fecha_ingreso, hora_ingreso, hora_salida, estado
        FROM ingresos_profesores
        WHERE profesor_nombre = ? AND fecha_ingreso LIKE ?
        ORDER BY fecha_ingreso DESC, hora_ingreso DESC
    """, (profesor_nombre, patron_fecha))
    ingresos = cursor.fetchall()
    conn.close()
    return ingresos

def obtener_ingresos_por_profesor_y_rango(profesor_nombre, fecha_inicio, fecha_fin):
    """Obtiene ingresos de un profesor para un rango de fechas"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, profesor_nombre, fecha_ingreso, hora_ingreso, hora_salida, estado
        FROM ingresos_profesores
        WHERE profesor_nombre = ? AND DATE(fecha_ingreso) BETWEEN DATE(?) AND DATE(?)
        ORDER BY fecha_ingreso DESC, hora_ingreso DESC
    """, (profesor_nombre, fecha_inicio, fecha_fin))
    ingresos = cursor.fetchall()
    conn.close()
    return ingresos

def obtener_nombres_profesores():
    """Obtiene una lista de todos los nombres de profesores"""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT DISTINCT profesor_nombre
        FROM ingresos_profesores
        ORDER BY profesor_nombre
    """)
    profesores = [row[0] for row in cursor.fetchall()]
    conn.close()
    return profesores

def obtener_nivel_estudiante(estudiante_id):
    """Obtiene el nivel actual de un estudiante."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute(
        "SELECT nivel FROM niveles_estudiantes WHERE estudiante_id = ?",
        (estudiante_id,)
    )
    
    resultado = cursor.fetchone()
    conn.close()
    
    if resultado:
        return resultado[0]
    else:
        return None

def guardar_nivel_estudiante(estudiante_id, nivel, puntaje_examen=0):
    """Guarda o actualiza el nivel de un estudiante después del examen."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    fecha_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    cursor.execute(
        "SELECT id FROM niveles_estudiantes WHERE estudiante_id = ?",
        (estudiante_id,)
    )
    
    existe = cursor.fetchone()
    
    if existe:
        cursor.execute(
            """UPDATE niveles_estudiantes 
               SET nivel = ?, puntaje_examen = ?, fecha_evaluacion = ?
               WHERE estudiante_id = ?""",
            (nivel, puntaje_examen, fecha_actual, estudiante_id)
        )
    else:
        cursor.execute(
            """INSERT INTO niveles_estudiantes (estudiante_id, nivel, puntaje_examen, fecha_evaluacion)
               VALUES (?, ?, ?, ?)""",
            (estudiante_id, nivel, puntaje_examen, fecha_actual)
        )
    
    conn.commit()
    conn.close()

def resetear_nivel_estudiante(estudiante_id):
    """Elimina el nivel de un estudiante para que vuelva a hacer el examen."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    cursor.execute(
        "DELETE FROM niveles_estudiantes WHERE estudiante_id = ?",
        (estudiante_id,)
    )
    
    conn.commit()
    conn.close()