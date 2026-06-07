from email_sender import executar_campanha

print("=" * 50)
print("      BOT DE AUTOMACAO DE E-MAILS")
print("=" * 50)

assunto = input("\nAssunto do e-mail: ").strip()
print("\nDigite a mensagem (texto simples, aparecera no corpo do e-mail):")
mensagem = input("> ").strip()

print("\nIniciando envio...\n")
executar_campanha(assunto, mensagem)
