import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

class AutomatizadorSelenium:
    def __init__(self, url, texto_accion="cerrar registro", texto_confirmacion="sí"):
        self.url = url
        self.texto_accion = texto_accion.strip().lower()
        self.texto_confirmacion = texto_confirmacion.strip().lower()
        self.driver = None

    def _configurar_driver(self):
        opciones = Options()
        opciones.add_argument("--headless=new")
        opciones.add_argument("--no-sandbox")
        opciones.add_argument("--disable-dev-shm-usage")
        opciones.add_argument("--window-size=1920,1080")
        servicio = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=servicio, options=opciones)

    def _normalizar(self, texto):
        if not texto:
            return ""
        texto = texto.strip().lower()
        if texto == "si":
            return "sí"
        return texto

    def ejecutar_flujo(self):
        self._configurar_driver()
        print(f"[Selenium] Conectando a {self.url}...")
        self.driver.get(self.url)
        confirmacion_realizada = False
        try:
            while True:
                elementos_accion = self.driver.find_elements(By.XPATH, "//button | //a | //input[@type='button' or @type='submit']")
                for el in elementos_accion:
                    texto_el = self._normalizar(el.text or el.get_attribute("value"))
                    if texto_el == self.texto_accion:
                        if not el.get_attribute("data-auto-clicked"):
                            self.driver.execute_script("arguments[0].setAttribute('data-auto-clicked', '1')", el)
                            el.click()
                            print(f"[Selenium] Ejecutado: Clic en '{self.texto_accion}'")
                            time.sleep(1)
                if not confirmacion_realizada:
                    elementos_confirmar = self.driver.find_elements(By.XPATH, "//button | //input[@type='button' or @type='submit']")
                    for el in elementos_confirmar:
                        texto_el = self._normalizar(el.text or el.get_attribute("value"))
                        if texto_el == self.texto_confirmacion:
                            el.click()
                            print(f"[Selenium] Ejecutado: Confirmado con '{self.texto_confirmacion}'")
                            confirmacion_realizada = True
                            break
                time.sleep(1.5)
                confirmacion_realizada = False
        except KeyboardInterrupt:
            print("\n[Selenium] Automatizacion detenida por el usuario.")
        finally:
            if self.driver:
                self.driver.quit()
                print("[Selenium] Navegador cerrado correctamente.")

if __name__ == "__main__":
    bot_mina = AutomatizadorSelenium(
        url="https://tu-sistema-mina.internal/dashboard",
        texto_accion="cerrar registro",
        texto_confirmacion="si"
    )
    bot_mina.ejecutar_flujo()
