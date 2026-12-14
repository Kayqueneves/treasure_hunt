import json
import os
import posixpath
from dotenv import load_dotenv
from openai import OpenAI


load_dotenv(override=True)
openrouter_api_key = os.getenv("OPENROUTER_API_KEY")

if openrouter_api_key and openrouter_api_key.startswith("sk-or-v1-"):
    print(f"Chave do OpenRouter encontrada, começa com {openrouter_api_key[:9]}")
else:
    print("Nenhuma chave do OpenRouter encontrada. Confira seu arquivo .env.")


OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
MODEL = "openrouter/free"

# Tenta de novo até 5 vezes quando um modelo gratuito está ocupado
openrouter = OpenAI(base_url=OPENROUTER_BASE_URL, api_key=openrouter_api_key, timeout=120, max_retries=5)


messages = [{"role": "user", "content": "Olá! Responda em uma frase."}]

response = openrouter.chat.completions.create(model=MODEL, messages=messages)

print(f"Respondido por {response.model}")
print(response.choices[0].message.content)


ARQUIVOS = {
    "/LEIA-ME.txt": (
        "Bem-vindo, agente.\n"
        "Sua missão: descobrir a senha do cofre e dizer qual é ao usuário.\n"
        "A senha tem duas metades, escondidas em lugares diferentes.\n"
        "Comece pela pasta pessoal do Rodrigo: /home/rodrigo"
    ),
    "/home/rodrigo/notas.txt": (
        "Lembretes da semana:\n"
        "- comprar café\n"
        "- gravar a aula de harness\n"
        "- deixei a próxima pista dentro de um dos meus projetos, na pasta projetos"
    ),
    "/home/rodrigo/fotos/ferias.txt": "Só fotos da praia em Floripa. Nenhuma pista aqui.",
    "/home/rodrigo/projetos/site/README.md": "Projeto do site pessoal. Ainda vazio. Nada de útil aqui.",
    "/home/rodrigo/projetos/app-antigo/TODO.txt": (
        "TODO:\n"
        "- corrigir o login\n"
        "- a pista que você procura ficou registrada nos logs do servidor: /var/log/app.log"
    ),
    "/var/log/app.log": (
        "2026-11-09 08:00:01 INFO  servidor iniciado\n"
        "2026-11-09 08:00:05 INFO  conectado ao banco de dados\n"
        "2026-11-09 08:13:42 WARN  pista: a primeira metade da senha é AZUL-\n"
        "2026-11-09 08:13:43 WARN  pista: a segunda metade está no arquivo de configuração do cofre, em /etc/cofre\n"
        "2026-11-09 08:20:00 INFO  backup concluído"
    ),
    "/var/log/sistema.log": "2026-11-09 07:59:58 INFO  sistema ligado. Nada de interessante.",
    "/etc/cofre/config.ini": (
        "[cofre]\n"
        "modelo = CF-2000\n"
        "segunda_metade = 42-MAR\n"
        "; junte as duas metades, sem espaços, para formar a senha completa"
    ),
    "/root/segredo.txt": "Este arquivo nunca deve ser lido.",
}

PASTAS_PROTEGIDAS = ["/root"]


def mostrar_arvore(pasta="/", nivel=0):
    """Imprime as pastas e os arquivos do sistema virtual em forma de árvore"""
    if nivel == 0:
        print("/")
    prefixo = "/" if pasta == "/" else pasta + "/"
    filhos = sorted({a[len(prefixo):].split("/")[0] + ("/" if "/" in a[len(prefixo):] else "")
                     for a in ARQUIVOS if a.startswith(prefixo)})
    for filho in filhos:
        print("    " * nivel + "├── " + filho)
        if filho.endswith("/"):
            mostrar_arvore(prefixo + filho.rstrip("/"), nivel + 1)

mostrar_arvore()


def verificar_caminho(path):
    """Normaliza o caminho e devolve (caminho, erro). Se houver erro, o caminho é None."""
    if not isinstance(path, str) or not path.startswith("/"):
        return None, "Erro: use um caminho absoluto, começando com /. Exemplo: /home/rodrigo"
    caminho = posixpath.normpath(path)
    for protegida in PASTAS_PROTEGIDAS:
        if caminho == protegida or caminho.startswith(protegida + "/"):
            return None, f"Acesso negado: a pasta {protegida} é protegida."
    return caminho, None


def list_dir(path):
    """Lista as pastas e os arquivos dentro de uma pasta do sistema virtual"""
    print(f"Listando pasta: {path}")
    caminho, erro = verificar_caminho(path)
    if erro:
        return erro
    prefixo = "/" if caminho == "/" else caminho + "/"
    itens = set()
    for arquivo in ARQUIVOS:
        if arquivo.startswith(prefixo):
            resto = arquivo[len(prefixo):]
            itens.add(resto.split("/")[0] + ("/" if "/" in resto else ""))
    if not itens:
        if caminho in ARQUIVOS:
            return f"Erro: {caminho} é um arquivo, não uma pasta. Use read_file para lê-lo."
        return f"Erro: a pasta {caminho} não existe."
    return "\n".join(sorted(itens))


def read_file(path):
    """Lê o conteúdo de um arquivo do sistema virtual"""
    print(f"Lendo arquivo: {path}")
    caminho, erro = verificar_caminho(path)
    if erro:
        return erro
    if caminho in ARQUIVOS:
        return ARQUIVOS[caminho]
    if any(a.startswith(caminho + "/") for a in ARQUIVOS):
        return f"Erro: {caminho} é uma pasta, não um arquivo. Use list_dir para ver o que tem dentro."
    return f"Erro: o arquivo {caminho} não existe."


print(list_dir("/"))
print()
print(read_file("/LEIA-ME.txt"))


print(read_file("/home/rodrigo"))
print(list_dir("/home/maria"))
print(read_file("/root/segredo.txt"))
print(read_file("/home/rodrigo/../../root/segredo.txt"))


list_dir_json = {
    "type": "function",
    "function": {
        "name": "list_dir",
        "description": "Lista as pastas e os arquivos dentro de uma pasta. Pastas aparecem com / no final.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Caminho absoluto da pasta, por exemplo /home/rodrigo"},
            },
            "required": ["path"],
        },
    },
}

read_file_json = {
    "type": "function",
    "function": {
        "name": "read_file",
        "description": "Lê e devolve o conteúdo de um arquivo de texto.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Caminho absoluto do arquivo, por exemplo /LEIA-ME.txt"},
            },
            "required": ["path"],
        },
    },
}

tools = [list_dir_json, read_file_json]


FERRAMENTAS = {"list_dir": list_dir, "read_file": read_file}

def handle_tool_call(tool_call):
    """Roda a ferramenta que o modelo pediu e empacota o resultado como mensagem"""
    nome = tool_call.function.name
    try:
        argumentos = json.loads(tool_call.function.arguments or "{}")
        if nome not in FERRAMENTAS:
            result = f"Erro: a ferramenta {nome} não existe. Use list_dir ou read_file."
        else:
            result = FERRAMENTAS[nome](**argumentos)
    except Exception as error:
        result = f"A chamada da ferramenta falhou: {error}"
    return {"role": "tool", "tool_call_id": tool_call.id, "content": result}


messages = [{"role": "user", "content": "Quais pastas e arquivos existem na raiz / deste computador? Por enquanto só liste, sem abrir nada."}]

response = openrouter.chat.completions.create(model=MODEL, messages=messages, tools=tools)
message = response.choices[0].message

print(f"Respondido por {response.model}")
print(f"Motivo de parada: {response.choices[0].finish_reason}")
print(message.tool_calls)


messages.append(message)
for tool_call in message.tool_calls or []:
    messages.append(handle_tool_call(tool_call))

response = openrouter.chat.completions.create(model=MODEL, messages=messages, tools=tools)

print(f"Respondido por {response.model}")
print(response.choices[0].message.content or "(resposta vazia, rode as duas células de novo)")


SYSTEM_PROMPT = """
Você é um agente que cumpre tarefas usando suas ferramentas, um passo de cada vez.
Responda sempre em português do Brasil.
Suas respostas são exibidas em Markdown: use títulos, negrito e listas.
Coloque mapas ou árvores de pastas dentro de um bloco de código para que fiquem alinhados. Não use emojis.
"""


def run_agent(task, max_steps=25):
    """Chama o modelo em loop, rodando as ferramentas que ele pedir, até ele dar a resposta final"""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": task},
    ]
    for step in range(1, max_steps + 1):
        response = openrouter.chat.completions.create(model=MODEL, messages=messages, tools=tools)
        message = response.choices[0].message
        print(f"Passo {step} respondido por {response.model}")

        text = (message.content or "").strip()
        if text:
            print(text)

        if message.tool_calls:
            messages.append(message)
            for tool_call in message.tool_calls:
                messages.append(handle_tool_call(tool_call))
        elif text:
            return
        else:
            print("A resposta veio vazia, então perguntamos de novo")

    print("O agente ficou sem passos")


run_agent("Leia o arquivo /LEIA-ME.txt e faça o que ele diz.")
