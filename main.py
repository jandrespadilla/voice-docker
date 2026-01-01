import speech_recognition as sr
import mariadb
import time
import sys

# --- CONFIGURACIÓN ---
DB_CONFIG = {
    'user': 'root',          # Usaremos root para simplificar el ejemplo docker
    'password': '', 
    'host': '127.0.0.1',            # <--- IMPORTANTE: Nombre del servicio en docker-compose
    'port': 3306,
    'database': 'voice_notes_db'
}

TRIGGER_PHRASE = "arch"

def init_db():
    # Esperar unos segundos a que MariaDB arranque completamente
    time.sleep(10) 
    try:
        conn = mariadb.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute('''CREATE TABLE IF NOT EXISTS notas (
                            id INT AUTO_INCREMENT PRIMARY KEY,
                            fecha DATETIME DEFAULT CURRENT_TIMESTAMP,
                            contenido TEXT NOT NULL
                          )''')
        conn.commit()
        conn.close()
        print("✅ Base de datos inicializada.")
    except mariadb.Error as e:
        print(f"❌ Error DB Init: {e}")

def guardar_nota(texto):
    try:
        conn = mariadb.connect(**DB_CONFIG)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO notas (contenido) VALUES (?)", (texto,))
        conn.commit()
        conn.close()
        print(f"✅ Nota guardada: {texto}")
    except mariadb.Error as e:
        print(f"❌ Error Guardado: {e}")

def escuchar():
    recognizer = sr.Recognizer()
    recognizer.energy_threshold = 3000
    
    # Intentar detectar micrófono por defecto
    with sr.Microphone() as source:
        print(f"🎤 Escuchando... Di '{TRIGGER_PHRASE}'")
        recognizer.adjust_for_ambient_noise(source, duration=1)
        
        while True:
            try:
                audio = recognizer.listen(source, phrase_time_limit=10)
                texto = recognizer.recognize_google(audio, language="es-ES").lower()
                print(f"Detectado: {texto}")

                if TRIGGER_PHRASE in texto:
                    parts = texto.split(TRIGGER_PHRASE, 1)
                    if len(parts) > 1 and parts[1].strip():
                        guardar_nota(parts[1].strip())
            
            except sr.UnknownValueError:
                pass
            except sr.RequestError as e:
                print(f"Error API: {e}")
            except Exception as e:
                print(f"Error General: {e}")

if __name__ == "__main__":
    init_db()
    escuchar()
