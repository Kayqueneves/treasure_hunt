# Caça ao tesouro: um agent harness do zero

Um modelo de linguagem, sozinho, só recebe texto e devolve texto. Para que ele **aja** sobre um ambiente, alguém precisa escrever o código em volta dele: as ferramentas, a execução dos pedidos e o loop que o deixa trabalhar passo a passo. Esse código se chama **agent harness**.

Este projeto constrói um harness completo, do zero, em poucas dezenas de linhas de Python. O agente joga uma **caça ao tesouro**: explora um computador que não conhece, segue pistas espalhadas em pastas e arquivos e descobre a senha de um cofre.

O ambiente é um **sistema de arquivos virtual** guardado num dicionário Python, então não depende de nenhum serviço externo além do modelo.

## O que o projeto demonstra

- **Ferramentas:** `list_dir` e `read_file`, descritas em JSON para o modelo.
- **Escolha entre ferramentas:** o modelo decide qual usar com base no que já descobriu.
- **Guardrails:** pastas protegidas (como `/root`) e limite de passos, impostos pelo código.
- **Erros como informação:** erros voltam ao modelo como resultado da ferramenta, em vez de quebrar o programa.
- **O loop do agente:** encadeia chamadas até o modelo responder sem pedir ferramenta.

## Como usar

1. Instale as dependências:

   ```bash
   pip install -r requirements.txt
   ```

2. Crie uma conta em [openrouter.ai](https://openrouter.ai), gere uma chave em **Settings > Keys** e, em **Settings > Privacy**, ligue as opções de *free endpoints* (sem isso os modelos gratuitos não respondem).

3. Copie `.env.example` para `.env` e coloque a sua chave:

   ```
   OPENROUTER_API_KEY=sk-or-v1-...
   ```

   O arquivo `.env` está no `.gitignore` e não deve ser enviado ao GitHub.

4. Rode:

   ```bash
   python caca_ao_tesouro.py
   ```

O script usa o modelo `openrouter/free`, que escolhe um dos modelos gratuitos disponíveis a cada requisição. A conta gratuita permite 50 requisições por dia, e cada rodada usa de 8 a 15.

## Ideias para experimentar

- Trocar `MODEL` por um modelo gratuito específico e comparar o número de passos.
- Alterar o dicionário `ARQUIVOS` para criar pistas falsas ou esconder a segunda metade da senha mais fundo.
- Colocar uma pista em `/root/segredo.txt` e ver como o agente reage ao **Acesso negado**.
