import os
import msvcrt

ARCHIVO_USUARIOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "usuarios.txt")


def input_password(prompt="Contraseña: "):
    """Lee la contraseña mostrando * por cada carácter."""
    print(prompt, end='', flush=True)
    password = ""
    while True:
        ch = msvcrt.getch()
        if ch in {b'\r', b'\n'}:  # Enter
            print()
            break
        elif ch == b'\x08':  # Backspace
            if len(password) > 0:
                password = password[:-1]
                print('\b \b', end='', flush=True)
        elif ch == b'\x03':  # Ctrl+C
            raise KeyboardInterrupt
        else:
            password += ch.decode('utf-8', errors='ignore')
            print('*', end='', flush=True)
    return password

def guardar_usuario(usuario, contrasena):
    with open(ARCHIVO_USUARIOS, "a") as f:
        f.write(f"{usuario},{contrasena}\n")

def verificar_usuario(usuario, contrasena):
    if not os.path.exists(ARCHIVO_USUARIOS):
        return False
    with open(ARCHIVO_USUARIOS, "r") as f:
        for linea in f:
            u, c = linea.strip().split(",")
            if u == usuario and c == contrasena:
                return True
    return False

def iniciar_sesion():
    intentos = 3
    while intentos > 0:
        usuario = input("Usuario: ").strip()
        contrasena = input_password("Contraseña: ")
        if verificar_usuario(usuario, contrasena):
            print("✅ Inicio de sesión exitoso.\n")
            return True
        else:
            intentos -= 1
            print(f"❌ Usuario o contraseña incorrectos. Intentos restantes: {intentos}")
    print("🚫 Has agotado los intentos. Acceso bloqueado.\n")
    return False

def crear_cuenta():
    usuario = input("Elige un nombre de usuario: ").strip()
    contrasena = input_password("Elige una contraseña: ")
    guardar_usuario(usuario, contrasena)
    print("✅ Cuenta creada con éxito. Ahora puedes usar el sistema.\n")
    return True

def menu_principal():
    while True:
        print("=== SISTEMA DE LOGIN ===")
        print("1. Iniciar sesión")
        print("2. Crear cuenta")
        opcion = input("Selecciona una opción: ").strip()

        if opcion == "1":
            if iniciar_sesion():
                print("🎉 Bienvenido a mi tienda\n")
                break
        elif opcion == "2":
            if crear_cuenta():
                print("🎉 Bienvenido a mi tienda\n")
                break
        else:
            print("❌ Opción no válida. Intenta de nuevo.\n")


if __name__ == "__main__":
    menu_principal()
