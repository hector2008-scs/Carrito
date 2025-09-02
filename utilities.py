import datetime
import os
import time
import requests
import subprocess
from cryptography.fernet import Fernet
import urllib3
import urllib.parse

# mails
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
import os
import utilities

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

now_date = datetime.datetime.now()
now_date = now_date.strftime("%Y_%m_%d")

def send_whatsapp(message, group = "MyRPApy", system = "SILENT"):
    
    # message = urllib.parse.quote(str(message), encoding="utf-8")
    # group = urllib.parse.quote(str(group), encoding="utf-8")
    # system = urllib.parse.quote(str(system), encoding="utf-8")
    
    try:
        url = f"https://doit-apis38.foxconn-na.com/RPA_Admin/?c=Whatsapp_Api&m=add&id=&texto={message}&grupo={group}&sistema={system}&action=save&_data=json"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            print("Mensaje enviado con éxito.")
            print("Respuesta de la API:", response.json())
        else:
            print(f"Error al enviar el mensaje. Código de estado: {response.status_code}")
    except requests.exceptions.RequestException as e:
        write_log("ERROR", f"Error de conexión: {e}")

def write_log(type = "OK", text = "", whatsapp=False, group="MyRPApy", system="SILENT", script_name=None):
    fecha_actual = datetime.datetime.now()
    marca_tiempo = fecha_actual.strftime('%H:%M:%S')
    carpeta_anio = fecha_actual.strftime('%Y')
    carpeta_mes = fecha_actual.strftime('%m')
    carpeta_dia = fecha_actual.strftime('%d')

    ruta_carpeta = os.path.join(carpeta_anio, carpeta_mes, carpeta_dia)
    
    # Armar nombre del archivo con prefijo de script
    if script_name:
        nombre_archivo = f"{script_name}_{fecha_actual.strftime('%Y-%m-%d')}.log"
    else:
        nombre_archivo = f"{fecha_actual.strftime('%Y-%m-%d')}.log"

    ruta_archivo = os.path.join(ruta_carpeta, nombre_archivo)
    
    print(type + " " + text + '\n')

    if not os.path.exists(ruta_carpeta):
        os.makedirs(ruta_carpeta)

    try:
        with open(ruta_archivo, 'a', encoding='utf-8') as archivo:
            archivo.write(f"{marca_tiempo} - {type} - {text}\n")
    except Exception as e:
        print(f"NO SE PUDO GUARDAR EL LOG: f{marca_tiempo} - {type} - {text}\n")
        
    if whatsapp:
        send_whatsapp(message=text, group=group, system=system)

                
def retry_process(func, max_attempts, *args, **kwargs):
    """
    Retry a given function up to max_attempts times.

    Parameters:
    - func: The function to be executed.
    - max_attempts: Maximum number of retry attempts.
    - *args: Positional arguments for the function.
    - **kwargs: Keyword arguments for the function.

    Returns:
    - The result of the function if successful.
    - False if all attempts fail.
    """
    attempt = 0
    while attempt < max_attempts:
        attempt += 1
        write_log("INFO", f"Attempt {attempt} for function {func.__name__}.")
        try:
            result = func(*args, **kwargs)
            if result:  # Assumes the function returns a truthy value on success
                write_log("OK", f"Function {func.__name__} succeeded on attempt {attempt}.")
                return result
            else:
                write_log("WARNING", f"Function {func.__name__} failed on attempt {attempt}.")
        except Exception as e:
            write_log("ERROR", f"Exception on attempt {attempt} for function {func.__name__}: {e}")
        
        time.sleep(1)

    write_log("ERROR", f"Function {func.__name__} failed after {max_attempts} attempts.")
    return False
    
def clean_clipboard():

    subprocess.run("echo off | clip", shell=True)
    
def cifrar(password):
    """
    Cifra una contraseña y genera una clave para cifrarla.

    :param password: La contraseña que deseas cifrar.
    :return: La contraseña cifrada y la clave utilizada para cifrarla.
    """
    # Generar la clave para cifrar
    clave_maestra = Fernet.generate_key()
    cipher_suite = Fernet(clave_maestra)
    
    # Cifrar la contraseña
    password_cifrada = cipher_suite.encrypt(password.encode())
    
    return password_cifrada, clave_maestra

# Cifrar la contraseña
# password = "mi_contraseña_segura"
# password_cifrada, clave_maestra = cifrar(password)

# print("Contraseña cifrada:", password_cifrada)
# print("Clave maestra:", clave_maestra)


def descifrar(password_cifrada, clave_maestra):
    """
    Descifra la contraseña utilizando la clave maestra.

    :param clave_maestra: La clave maestra para descifrar.
    :param password_cifrada: La contraseña cifrada que deseas descifrar.
    :return: La contraseña descifrada.
    """
    # Usar la clave maestra para descifrar la contraseña
    cipher_suite = Fernet(clave_maestra)
    password_descifrada = cipher_suite.decrypt(password_cifrada).decode()
    
    return password_descifrada

# contraseña = descifrar(b'gAAAAABnkAd3oVe7wBDjpXQnBPx9VazGXtjMCdILVhr128bnHpIM9a4u2dyfiT8CzWH17QxK5W66Kq6sYFYPXrryEbwFVy4jfmuyRoefmxPvRlIqOahkYng=', b'OiLlZz7JmA03w6py-AUiviyey6JMOt3A4b3ETZygLUA=')
# print(contraseña)

def get_users(robot_name):
    # OBTAIN RPA NAME
    # robot_name = os.path.splitext(os.path.basename(__file__))[0]
    
    s = requests.Session()

    payload = {
        'user': 'marioamador',
        'pwd': 'F0xconn35985',
        'login': 'Login'
    }

    headers = {
        'Content-Type': 'application/x-www-form-urlencoded'
    }

    login = s.post("https://rpa.foxconn-na.com/qjsd/?c=main&m=login&requested_c=rpas", 
                   headers=headers, 
                   data=payload, 
                   verify=False)

    if login.status_code == 200:
        pass
    else:
        write_log("ERROR", f"Error en el login: {login.status_code} - {login.text}")
        exit()
    
    try:
        # Primera API: Obtener el ID del robot
        url_robots = f"https://rpa.foxconn-na.com/qjsd/?c=rpas&rpa_name={robot_name}&_data=json"
        response_robots = requests.get(url_robots)
        response_robots.raise_for_status()  # Lanza un error si el estado no es 200

        robots = response_robots.json()
        if not robots or 'rpa_id' not in robots or not isinstance(robots['rpa_id'], list) or len(robots['rpa_id']) == 0:
            raise ValueError("Estructura inválida en la respuesta de la primera API.")

        robot_id = robots['rpa_id'][0].get('id')
        if not robot_id:
            raise ValueError("No se encontró un ID válido en la primera API.")

        # Segunda API: Obtener username y password
        url_users = f"https://rpa.foxconn-na.com/qjsd/?c=users&rpas_id={robot_id}&_data=json"
        response_users = requests.get(url_users)
        response_users.raise_for_status()

        users = response_users.json()
        if not users or 'user_pwd' not in users or not isinstance(users['user_pwd'], list) or len(users['user_pwd']) == 0:
            raise ValueError("Estructura inválida en la respuesta de la segunda API.")

        user_data = users['user_pwd']
                
        # Extraer los correos en un array
        result = [{"type": user.get("type"), "username": user.get("username"), "password": user.get("password")} for user in user_data]
        return result

    except requests.RequestException as e:
        print(f"Error de red: {e}")
    except ValueError as e:
        print(f"Error en los datos: {e}")
    except Exception as e:
        print(f"Error inesperado: {e}")
    return None

# result = get_users("palo_alto")

# for user in result:
#     if user['type'].lower() == 'sap':
#         SAP_USER = user['username']
#         SAP_PASSWORD = user['password']
#     elif user['type'].lower() == 'ftp':
#         FTP_USER = user['username']
#         FTP_PASSWORD = user['password']
#     elif user['type'].lower() == 'paloalto':
#         PALOALTO_USER = user['username']
#         PALOALTO_PASSWORD = user['password']


def get_mails(robot_name):
    
    s = requests.Session()

    payload = {
        'user': 'marioamador',
        'pwd': 'F0xconn35985',
        'login': 'Login'
    }

    headers = {
        'Content-Type': 'application/x-www-form-urlencoded'
    }

    login = s.post("https://rpa.foxconn-na.com/qjsd/?c=main&m=login&requested_c=emails", 
                   headers=headers, 
                   data=payload, 
                   verify=False)

    if login.status_code == 200:
        pass
    else:
        write_log("ERROR", f"Error en el login: {login.status_code} - {login.text}")
        exit()
    
    try:
        url_robots = f"https://rpa.foxconn-na.com/qjsd/?c=rpas&rpa_name={robot_name}&_data=json"
        response_robots = s.get(url_robots)
        response_robots.raise_for_status()

        robots = response_robots.json()
        if not robots or 'rpas' not in robots or not isinstance(robots['rpas'], list) or len(robots['rpas']) == 0:
            raise ValueError("Estructura inválida en la respuesta de la primera API.")

        # Obtener el ID del robot
        robot_id = next((robot.get('id') for robot in robots['rpas'] if robot.get('name') == robot_name), None)
        if not robot_id:
            raise ValueError(f"No se encontró un ID válido para el robot '{robot_name}' en la primera API.")

        # Segunda API: Obtener los correos
        url_users = f"https://rpa.foxconn-na.com/qjsd/?c=emails&rpas_id={robot_id}&_data=json"
        response_users = s.get(url_users)
        response_users.raise_for_status()

        emails = response_users.json()
        if not emails or 'email' not in emails or not isinstance(emails['email'], list) or len(emails['email']) == 0:
            raise ValueError("Estructura inválida en la respuesta de la segunda API.")

        # Extraer los correos en un array
        result = [email.get('name') for email in emails['email'] if 'name' in email]
        return result

    except requests.RequestException as e:
        write_log("ERROR", f"Error de red: {e}")
    except ValueError as e:
        write_log("ERROR", f"Error en los datos: {e}")
    except Exception as e:
        write_log("ERROR", f"Error inesperado: {e}")
        return []

def smtp_email(subject, body, to_addresses, attachment_path=None, attachment_name=None):
    flag = True
    # Variables
    smtp_server = "10.13.7.144"
    from_name = "JSD RPA"
    from_address = "jsd_rpa_automation@foxconn.com"
    
    port = 25
    use_ssl = False
    
    # Validar direcciones de correo
    to_addresses = [addr.strip() for addr in to_addresses if "@" in addr]
    if not to_addresses:
        utilities.write_log("ERROR", "No valid email addresses provided")
        return False
    
    # Crear el mensaje
    msg = MIMEMultipart()
    msg['From'] = f"{from_name} <{from_address}>"
    msg['To'] = ", ".join(to_addresses)
    #TODO: ADD CC
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'html'))
    
    # Adjuntar el archivo si se proporciona una ruta
    if attachment_path:
        try:
            if os.path.isfile(attachment_path):
                with open(attachment_path, "rb") as attachment:
                    part = MIMEBase("application", "octet-stream")
                    part.set_payload(attachment.read())
                encoders.encode_base64(part)
                
                # Si se proporciona un nombre alternativo para el archivo adjunto, usarlo
                file_name = attachment_name if attachment_name else os.path.basename(attachment_path)
                
                part.add_header(
                    "Content-Disposition",
                    f"attachment; filename={file_name}",
                )
                msg.attach(part)
            else:
                utilities.write_log("ERROR", f"Attachment file not found: {attachment_path}")
                return False
        except Exception as e:
            utilities.write_log("ERROR", f"Error attaching file: {attachment_path}; {e}")
            return False
    
    # Conectar al servidor SMTP
    try:
        if use_ssl:
            server = smtplib.SMTP_SSL(smtp_server, port)
        else:
            server = smtplib.SMTP(smtp_server, port)
        
        server.sendmail(from_address, to_addresses, msg.as_string())
        server.quit()
        utilities.write_log("OK", "Email sent successfully")
        
    except Exception as e:
        utilities.write_log("ERROR", f"There was an error sending email, please review SMTP server: {smtp_server}; {e}")
        flag = False
    
    return flag