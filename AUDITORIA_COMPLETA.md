# Auditoria inicial — JARVIS MASTER

Data: 23/11/2026. Branch: `traducao-pt-br`. Ponto de recuperação: tag `auditoria-inicial-master`.

## Resultado

O Mark LVII não é um chatbot vazio: possui UI PyQt6, pipeline de voz/LLM, ferramentas de computador e arquivos, pesquisa web, visão, memória, rotinas, tarefas em segundo plano, dashboard remoto, confirmação e undo. A tradução pt-BR e o reator circular foram preservados.

## Matriz de capacidades

| Área | Situação | Evidência / observação |
|---|---|---|
| Motor principal e UI | 1 — funcional | `main.py`, `gui/`, `ui.py` |
| OpenRouter/OpenAI compatível | 1 — validado após correção | cliente usa contexto sistema + certifi; catálogo retornou 441 modelos, incluindo o escolhido |
| Catálogo/troca de modelos | 2 — incompleta | painel e presets existem; fallback por capacidade/limite precisa auditoria adicional |
| Piper TTS Faber | 1 — validado | modelo oficial `pt_BR-faber-medium`, síntese local validada |
| Voz Razor | 4 — ausente/não oficial | não consta no catálogo oficial do Piper; não será inventada |
| Whisper pt-BR | 2 — instalado/configurado | `faster-whisper`, idioma padrão `pt_BR`; microfone real ainda não validado nesta auditoria |
| Reator ARC | 1 — funcional | `gui/reactor.py`, animação e estados reais |
| Memória persistente | 2 — existente | `memory/memory_manager.py`; avaliação/expiração precisam ampliação |
| Rotinas | 2 — existente | `core/routines/`, `actions/routines.py` |
| Tarefas em segundo plano | 2 — existente | `actions/background_tasks.py`, `core/tasks/` |
| Ferramentas de computador/arquivos | 2 — existente | módulos em `actions/`; autorização e cobertura devem ser auditadas |
| Visão/captura de tela | 2 — existente | `actions/screen_processor.py`, `core/screenview.py`, `core/screenact.py` |
| Pesquisa web | 2 — existente | `actions/web_search.py`, `core/tasks/research.py` |
| Subagentes especializados | 2 — parcial | agentes e prompts existem, coordenação uniforme ainda não comprovada |
| Monitoramento CPU/RAM | 1 — existente | `psutil`/`gui/metrics.py` |
| Identificação AMD GPU | 1 — validado | WMI confirmou Radeon RX 570 Series, 4.095 MB, driver e status |
| Monitoramento AMD GPU/temperatura | 5 — não disponível | NVML é NVIDIA; não há fonte AMD confiável instalada para carga/temperatura |
| Palavra de ativação | 2 — opcional | `core/wake_word.py`; download pode falhar sem rede |
| Segurança/confirmações | 2 — existente | `core/confirm.py`, `core/undo.py`, `core/tls.py`; revisão completa pendente |
| Atualização segura | 4 — ausente como fluxo completo | precisa ser projetada antes de implementar |

## Testes da auditoria

`python -m providers._tests`: 105 aprovados, 0 reprovados. `compileall` do projeto: aprovado. Piper: `probe()` e síntese Faber local aprovados. OpenRouter: conexão real ao catálogo validada com 441 modelos e 12 gratuitos. Teste de fala humana, GPU AMD e automação visual real não são afirmados sem seus pré-requisitos.
