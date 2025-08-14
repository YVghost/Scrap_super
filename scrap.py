import os
import time
import glob
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from PIL import Image
import pytesseract

INPUT_DIR = r"C:\Users\dddma\Desktop\trabajo\scrap\archivos"
INPUT_TIME = 2020  # año de ejemplo

#ruta donde se tiene descargado tesseract

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def descargar_estados_financieros(ruta_salida, anio):
    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--disable-popup-blocking")
    chrome_options.add_experimental_option("prefs", {
        "download.default_directory": os.path.abspath(ruta_salida),
        "download.prompt_for_download": False,
        "download.directory_upgrade": True
    })

    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)

    try:
        driver.get("https://appscvsgen.supercias.gob.ec/consultaCompanias/societario/estadosFinancierosPorRamo.jsf")
        wait = WebDriverWait(driver, 30)

        menu_div = wait.until(EC.element_to_be_clickable((By.ID, "frmEstadosFinancierosPorRamo:j_idt21")))
        menu_div.click()
        time.sleep(1)

        anio_li = wait.until(EC.element_to_be_clickable((By.XPATH, f"//li[text()='{anio}']")))
        anio_li.click()
        time.sleep(0.5)

        captcha_img = wait.until(EC.presence_of_element_located((By.ID, "frmEstadosFinancierosPorRamo:captchaImage")))
        captcha_path = os.path.join(ruta_salida, "captcha.png")
        captcha_img.screenshot(captcha_path)

        captcha_text = pytesseract.image_to_string(
            Image.open(captcha_path),
            config='--psm 8 -c tessedit_char_whitelist=0123456789'
        ).strip()
        print(f"Captcha detectado: {captcha_text}")

        captcha_input = driver.find_element(By.ID, "frmEstadosFinancierosPorRamo:captcha")
        captcha_input.clear()
        captcha_input.send_keys(captcha_text)

        boton_descargar = wait.until(EC.element_to_be_clickable((By.ID, "frmEstadosFinancierosPorRamo:btnDescargar")))
        boton_descargar.click()

        archivo_descargado = None
        timeout = 60  # segundos cambiar dependiendo el internet y el tamaño del archivo
        for _ in range(timeout):
            archivos = glob.glob(os.path.join(ruta_salida, "*.crdownload")) + glob.glob(os.path.join(ruta_salida, "*.zip"))
            if archivos:
                archivo_descargado = archivos[0]
                if archivo_descargado.endswith(".crdownload"):
                    time.sleep(1)  # esperar a que termine la descarga
                    continue
                break
            time.sleep(1)

        if archivo_descargado:
            print(f"Archivo descargado en: {archivo_descargado}")
        else:
            print("No se detectó descarga después de 30 segundos")

    finally:
        driver.quit()


# Ejemplo de uso
descargar_estados_financieros(INPUT_DIR, INPUT_TIME)
