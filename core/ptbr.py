"""Tradução de mensagens da interface e dos registros para pt-BR."""
from __future__ import annotations

_PHRASES = {
    "Connection failed": "Falha na conexão", "Connection refused": "Conexão recusada",
    "Could not connect": "Não foi possível conectar", "Could not read file": "Não foi possível ler o arquivo",
    "Could not write file": "Não foi possível gravar o arquivo", "Could not create file": "Não foi possível criar o arquivo",
    "Could not create folder": "Não foi possível criar a pasta", "Could not delete": "Não foi possível excluir",
    "Could not move": "Não foi possível mover", "Could not copy": "Não foi possível copiar",
    "Could not rename": "Não foi possível renomear", "Could not find": "Não foi possível encontrar",
    "Could not open": "Não foi possível abrir", "Could not save": "Não foi possível salvar",
    "Could not start": "Não foi possível iniciar", "Could not get": "Não foi possível obter",
    "Could not retrieve": "Não foi possível obter", "Could not fetch": "Não foi possível buscar",
    "Could not generate": "Não foi possível gerar", "Could not fix": "Não foi possível corrigir",
    "Could not launch": "Não foi possível iniciar", "No active browser sessions.": "Não há sessões de navegador ativas.",
    "No active tab to close.": "Não há aba ativa para fechar.", "No files found.": "Nenhum arquivo encontrado.",
    "No file path provided.": "Nenhum caminho de arquivo foi informado.", "No destination specified.": "Nenhum destino foi informado.",
    "No new name provided.": "Nenhum nome novo foi informado.", "No URL provided": "Nenhuma URL foi informada",
    "Please provide": "Informe", "Please specify": "Especifique", "Please describe": "Descreva",
    "Unknown action": "Ação desconhecida", "Unknown browser action": "Ação de navegador desconhecida",
    "Testing unavailable": "Teste indisponível", "Test failed": "O teste falhou", "Run error": "Erro ao executar",
    "Install error": "Erro na instalação", "Planning failed": "O planejamento falhou",
    "Rate limit reached": "Limite de requisições atingido", "Retrying": "Tentando novamente",
    "No results found for": "Nenhum resultado encontrado para", "No news found for": "Nenhuma notícia encontrada para",
    "No background tasks yet.": "Ainda não há tarefas em segundo plano.",
    "there is no task to act on": "não há tarefa para executar", "no such task": "essa tarefa não existe",
    "that task is not running": "essa tarefa não está em execução", "that task cannot be paused": "essa tarefa não pode ser pausada",
    "that task is not paused": "essa tarefa não está pausada", "needs a running task and a note": "é necessária uma tarefa em execução e uma observação",
    "every model on the ladder failed": "todos os modelos disponíveis falharam",
    "every Gemini model on the ladder failed": "todos os modelos Gemini disponíveis falharam",
}

def traduzir(texto: str) -> str:
    resultado = str(texto or "")
    for original, traducao in sorted(_PHRASES.items(), key=lambda item: -len(item[0])):
        resultado = resultado.replace(original, traducao)
    return resultado

