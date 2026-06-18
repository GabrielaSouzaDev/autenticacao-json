from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

import requests
import json

# ========================== CONFIGURAÇÕES  ==========================
# Abre o arquivo JSON
with open("credenciais.json", encoding="utf-8") as arquivo:
    config = json.load(arquivo)

# ========================== DADOS ==========================
# dados do arquivo JSON
CPF = config["cpf"]
SENHA = config["senha"]

TOKEN = config["telegram_token"]
CHAT_ID = config["telegram_chat_id"]

# ========================== NAVEGADOR ==========================
# Manipular dados da pagina
driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install())
)

# Esperar as informações aparecer
wait = WebDriverWait(driver, 20)

# Atalhos para carregar e esperar
id = By.ID
esperar = wait.until

# ========================== LOGIN ==========================
# Mostra a página
driver.get("https://ead.sp.senai.br/")

# Esperar a página localizar se existe o id e insere as credenciais de CPF gravadas no JSON
esperar(
    EC.presence_of_element_located(
        (id, "txtUsuario")
    )
).send_keys(CPF)

# Procura o elemento no id e clica para avançar
driver.find_element(id, "btnAvancar").click()

# Esperar até o campo estar visivel para ser inserida a credencial de senha
esperar(
    EC.visibility_of_element_located(
        (id, "password")
    )
).send_keys(SENHA)

# Procura o elemento pelo span e quando achar clica
driver.find_element(
    By.XPATH,
    "//button[contains(.,'Acessar')]"
).click()

# Esperar o carregamento da página
esperar(
    EC.url_contains("/Home/Index")
)

# ========================== FECHAR MODAL ==========================
# Esperar o botao estar na página para fechar
esperar(
    EC.element_to_be_clickable(
        (id, "fecharFirstAccessModelButton")
    )
).click()

# ========================== CURSOS ==========================
# Espera que o valor seja diferente de zero para que seja lido e enviado pelo telegram
esperar(
    lambda d: d.find_element(
        id,
        "contador-cursos"
    ).text != "(0)"
)

cursos = driver.find_element(
    id,
    "contador-cursos"
).text

mensagem = f"📚 SENAI EAD\n\nCursos matriculados: {cursos}"

print(mensagem)

# ========================== TELEGRAM ==========================

requests.post(
    f"https://api.telegram.org/bot{TOKEN}/sendMessage",
    data={
        "chat_id": CHAT_ID,
        "text": mensagem
    }
)

driver.quit()