import os
from flask import Flask, request, Response
from twilio.rest import Client
from chatbot_bom_preco import carregar_base_conhecimento, buscar_resposta

app = Flask(__name__)

# Credenciais configuradas via variáveis de ambiente (boas práticas de segurança)
ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "SEU_ACCOUNT_SID_AQUI")
AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "SEU_AUTH_TOKEN_AQUI")
NUMERO_TWILIO = os.getenv("TWILIO_WHATSAPP_NUMBER", "whatsapp:+17372508034")
CONTENT_SID = os.getenv("TWILIO_CONTENT_SID", "SEU_CONTENT_SID_AQUI")

client = Client(ACCOUNT_SID, AUTH_TOKEN)

ARQUIVOS_BASE = [
    "encarte_ofertas_semana.txt",
    "info_lojas_horarios.txt",
    "politica_trocas_faq.txt"
]

base_conhecimento = carregar_base_conhecimento(ARQUIVOS_BASE)
print(f"Base carregada para o WhatsApp ({len(base_conhecimento)} registros).")

@app.route("/whatsapp", methods=["POST"])
def responder_whatsapp():
    mensagem_cliente = request.values.get("Body", "").strip()
    remetente = request.values.get("From", "")
    print(f"Pergunta de {remetente}: {mensagem_cliente}")
    
    resposta_bot = buscar_resposta(mensagem_cliente, base_conhecimento)
    print(f"Resposta gerada pelo bot:\n{resposta_bot}\n")
    
    # Disparo via API da Twilio utilizando template aprovado (ContentSid)
    msg = client.messages.create(
        to=remetente,
        from_=NUMERO_TWILIO,
        content_sid=CONTENT_SID
    )
    print(f"Disparo confirmado pela Twilio! SID: {msg.sid}")
    
    return Response("<Response></Response>", mimetype="application/xml")

if __name__ == "__main__":
    app.run(port=5000)