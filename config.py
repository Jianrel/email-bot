import os
from dotenv import load_dotenv

load_dotenv()

EMAIL_REMETENTE = os.getenv("EMAIL_REMETENTE")
SENHA_APP = os.getenv("SENHA_APP")
NOME_REMETENTE = os.getenv("NOME_REMETENTE", "Bot de E-mail")

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = 587
