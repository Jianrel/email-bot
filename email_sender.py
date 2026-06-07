import smtplib
import logging
import csv
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from datetime import datetime
from pathlib import Path
from config import EMAIL_REMETENTE, SENHA_APP, NOME_REMETENTE, SMTP_HOST, SMTP_PORT

LOG_FILE = Path("logs") / f"envios_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler()
    ]
)


def carregar_template(caminho: str) -> str:
    with open(caminho, "r", encoding="utf-8") as f:
        return f.read()


def preencher_template(template: str, dados: dict) -> str:
    for chave, valor in dados.items():
        template = template.replace(f"{{{{{chave}}}}}", valor)
    return template


def carregar_contatos(caminho: str) -> list[dict]:
    contatos = []
    with open(caminho, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for linha in reader:
            contatos.append(linha)
    return contatos


def enviar_email(smtp: smtplib.SMTP, destinatario: dict, assunto: str, mensagem: str, template_html: str) -> bool:
    try:
        html = preencher_template(template_html, {
            "nome": destinatario["nome"],
            "email": destinatario["email"],
            "empresa": destinatario.get("empresa", ""),
            "mensagem": mensagem,
            "nome_remetente": NOME_REMETENTE,
        })

        msg = MIMEMultipart("alternative")
        msg["Subject"] = assunto
        msg["From"] = f"{NOME_REMETENTE} <{EMAIL_REMETENTE}>"
        msg["To"] = destinatario["email"]
        msg.attach(MIMEText(mensagem, "plain", "utf-8"))
        msg.attach(MIMEText(html, "html", "utf-8"))

        smtp.sendmail(EMAIL_REMETENTE, destinatario["email"], msg.as_string())
        logging.info(f"ENVIADO -> {destinatario['nome']} <{destinatario['email']}>")
        return True

    except Exception as e:
        logging.error(f"FALHA -> {destinatario['email']} | Erro: {e}")
        return False


def executar_campanha(assunto: str, mensagem: str):
    contatos = carregar_contatos("data/contatos.csv")
    template = carregar_template("templates/template.html")

    enviados = 0
    falhas = 0

    logging.info(f"Iniciando campanha: '{assunto}' para {len(contatos)} contato(s)")

    try:
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as smtp:
            smtp.ehlo()
            smtp.starttls()
            smtp.login(EMAIL_REMETENTE, SENHA_APP)
            logging.info("Conectado ao Gmail com sucesso")

            for contato in contatos:
                sucesso = enviar_email(smtp, contato, assunto, mensagem, template)
                if sucesso:
                    enviados += 1
                else:
                    falhas += 1

    except smtplib.SMTPAuthenticationError:
        logging.error("Erro de autenticação. Verifique o e-mail e a Senha de App no arquivo .env")
        return

    logging.info(f"Campanha finalizada | Enviados: {enviados} | Falhas: {falhas}")
    logging.info(f"Log salvo em: {LOG_FILE}")
