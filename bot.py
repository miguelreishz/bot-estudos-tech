import os
from datetime import datetime, timezone, timedelta
import feedparser
import requests

TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

# Cronograma por dia da semana (0 = Segunda, 6 = Domingo)
CRONOGRAMA = {
    0: "Lógica de Programação e Teoria da Faculdade",
    1: "Prática Pura: resolver 2 exercícios no Beecrowd ou HackerRank",
    2: "Sintaxe da Linguagem Principal (Python/JS/Java)",
    3: "Prática Pura: exercícios sem consultar código pronto",
    4: "Ferramentas: Git, GitHub e conceitos de SQL",
    5: "Mini-projeto prático (1h a 2h)",
    6: "Revisão leve da semana e descanso",
}


def buscar_noticias(limite=3):
    feed = feedparser.parse("https://www.tabnews.com.br/relevantes/rss")
    noticias = []
    for entry in feed.entries[:limite]:
        noticias.append(f"• <a href='{entry.link}'>{entry.title}</a>")
    return "\n".join(noticias)


def montar_mensagem():
    fuso_br = timezone(timedelta(hours=-3))
    hoje = datetime.now(fuso_br)
    tarefa = CRONOGRAMA[hoje.weekday()]
    noticias = buscar_noticias()

    return (
        f"☀️ <b>Bom dia! Resumo de {hoje.strftime('%d/%m/%Y')}</b>\n\n"
        f"📚 <b>Foco de estudos de hoje:</b>\n{tarefa}\n\n"
        f"📰 <b>Destaques Tech (TabNews):</b>\n{noticias}"
    )


def enviar_telegram(mensagem):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": mensagem,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    resposta = requests.post(url, data=payload, timeout=15)
    resposta.raise_for_status()


if __name__ == "__main__":
    texto = montar_mensagem()
    enviar_telegram(texto)
    print("Mensagem enviada com sucesso!")
