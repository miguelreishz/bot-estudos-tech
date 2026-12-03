import os
import json
import html
from datetime import datetime, timezone, timedelta
import requests
import feedparser

TOKEN = os.environ["TELEGRAM_TOKEN"].strip()
CHAT_ID = os.environ["CHAT_ID"].strip()

MATERIAS_PADRAO = [
    {"nome": "Fundamentos de Redes de Computadores", "progresso": 100, "status": "concluida", "nota": "100% finalizada"},
    {"nome": "Introdução à Segurança da Informação", "progresso": 67, "status": "em_andamento", "nota": "Continuar em 8. Prepare"},
    {"nome": "Matemática e Lógica", "progresso": 0, "status": "pendente", "nota": "Não iniciada"},
    {"nome": "Introdução à Programação de Computadores", "progresso": 0, "status": "pendente", "nota": "Não iniciada"},
    {"nome": "Computação em Nuvem", "progresso": 0, "status": "pendente", "nota": "Não iniciada"},
    {"nome": "Labvida em Engenharia de Software 1", "progresso": 0, "status": "pendente", "nota": "Não iniciada"},
]

def carregar_materias():
    if os.path.exists("materias.json"):
        with open("materias.json", "r", encoding="utf-8") as f:
            return json.load(f)
    return MATERIAS_PADRAO

def montar_mensagem():
    fuso_br = timezone(timedelta(hours=-3))
    agora = datetime.now(fuso_br)
    dia_semana = agora.weekday()  # 0=Seg ... 6=Dom

    materias = carregar_materias()
    concluidas = [m for m in materias if m["status"] == "concluida"]
    em_andamento = [m for m in materias if m["status"] == "em_andamento"]
    pendentes = [m for m in materias if m["status"] == "pendente"]

    rotina = {
        0: ("Segunda-feira", "Fechar exercícios e avaliações de <b>Introdução à Segurança da Informação</b> (etapa 8. Prepare)."),
        1: ("Terça-feira", "Iniciar <b>Introdução à Programação de Computadores</b> (conteúdos 1 e 2 + prática de código)."),
        2: ("Quarta-feira", "Avançar em <b>Matemática e Lógica</b> (base de raciocínio lógico e tabelas-verdade)."),
        3: ("Quinta-feira", "Prática em <b>Introdução à Programação de Computadores</b> + resolver exercícios no portal."),
        4: ("Sexta-feira", "Iniciar <b>Computação em Nuvem</b> (conceitos fundamentais e arquitetura cloud)."),
        5: ("Sábado", "Dedicar 1h30 para <b>Labvida em Engenharia de Software 1</b> e simulados pendentes."),
        6: ("Domingo", "Revisão leve da semana e organização dos prazos no SAVA."),
    }

    nome_dia, foco_hoje = rotina[dia_semana]

    linhas = [
        f"☀️ <b>Bom dia! Painel Estácio ({nome_dia} - {agora.strftime('%d/%m')})</b>",
        f"\n📊 <b>Progresso do Semestre:</b> {len(concluidas)}/{len(materias)} disciplinas concluídas",
    ]

    if em_andamento:
        atual = em_andamento[0]
        linhas.append(f"▶️ <b>Em andamento:</b> {html.escape(atual['nome'])} ({atual['progresso']}%) — <i>{html.escape(atual['nota'])}</i>")

    if pendentes:
        nomes_pendentes = ", ".join(html.escape(m["nome"]) for m in pendentes)
        linhas.append(f"⏳ <b>Na fila ({len(pendentes)}):</b> {nomes_pendentes}")

    linhas.append(f"\n🎯 <b>Missão de Hoje:</b>\n{foco_hoje}")

    feed = feedparser.parse("https://www.tabnews.com.br/recentes/rss")
    linhas.append("\n📰 <b>Destaques Tech (TabNews):</b>")
    for entry in feed.entries[:3]:
        titulo = html.escape(entry.title)
        link = html.escape(entry.link)
        linhas.append(f"• <a href='{link}'>{titulo}</a>")

    return "\n".join(linhas)

def enviar_telegram(texto):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": texto,
        "parse_mode": "HTML",
        "disable_web_page_preview": True,
    }
    resposta = requests.post(url, json=payload, timeout=15)
    resposta.raise_for_status()

if __name__ == "__main__":
    mensagem = montar_mensagem()
    enviar_telegram(mensagem)
