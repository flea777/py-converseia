# Esse arquivo nao roda, foram apenas exemplos de codigo
# Para a primeira pergunta, depende do que está acontecendo com o dropdown, e vejo 3 opções de solução:

# 1. Clicar via javascript
element = driver.find_element(By.ID, "option")
driver.execute_script("arguments[0].click();", element)

# 2. Abrir o dropdown antes e clicar na opção
from selenium.webdriver.common.by import By

menu = driver.find_element(By.ID, "menu")
menu.click()

option   = driver.find_element(By.ID, "option")
option.click()

# 3. Scrollar até a opção e clicar
element = driver.find_element(By.ID, "option")
driver.execute_script("arguments[0].scrollIntoView(true);", element)
element.click()

# Para a segunda pergunta: basta fazer um try except para procurar o elemento, caso ele não exista, apenas passa

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

def fechar_popup_se_existir(driver):
    try:
        wait = WebDriverWait(driver, 3)
        button = wait.until(
            EC.element_to_be_clickable((By.ID, "okButton"))
        )
        button.click()
    except:
        pass