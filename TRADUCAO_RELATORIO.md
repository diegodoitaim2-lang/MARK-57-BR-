# Relatório de tradução pt-BR

## Inventário

Inventário inicial, feito antes das alterações. Os números de linha podem mudar
durante a tradução.

### Interface desktop e HUD

- `gui/window.py`: título/subtítulo da janela, dicas de SETUP e CONTROLS,
  relógio/data, painéis TASKS e ROUTINES, estados vazios, comandos de arquivo,
  botões de tela cheia, microfone, interrupção, wake word, push-to-talk, HUD,
  vídeo/imagem, questionário, upload, inicialização automática, briefing,
  conteúdo e mensagens de status.
- `gui/overlays.py`: primeira configuração, personalização do assistente,
  gerenciador de plugins, confirmações, dispositivos de áudio, memória,
  clipboard, controle remoto, QR code e mensagens de aplicação/teste.
- `gui/providers_panel.py`: ENGINE & PROVIDERS, escolha do motor, seções
  HEARING/THINKING/SPEAKING, formulários de provedores, TEST, SAVE & APPLY,
  mensagens de validação e requisições em segundo plano/codificação.
- `gui/widgets.py`: títulos e rótulos de entrada visual, arquivos e painéis.
- `gui/hud.py`, `gui/reactor.py`, `gui/theme.py`, `gui/style.py`: poucos textos
  diretos; maior parte é desenho/estilo, mas mensagens de HUD foram revisadas.
- `ui.py`: textos encaminhados para o log e conteúdo exibido pela interface.

### Provedores e áudio

- `providers/llm_openai.py`: rótulos, dicas, resultados do botão TEST e nomes
  apresentados nos formulários; nomes internos OpenRouter/modelos permanecem.
- `providers/stt_whisper.py`: rótulos e mensagens do provedor de reconhecimento.
- `providers/tts_system.py`, `providers/tts_piper.py`,
  `providers/tts_elevenlabs.py`: rótulos, dicas e mensagens visíveis.
- `providers/engine_pipeline.py`, `providers/registry.py`: erros e estados
  apresentados ao usuário; contratos e valores internos permanecem.

### Configuração e primeira execução

- `gui/overlays.py` e `main.py`: mensagens da configuração inicial, ausência de
  chave, falha de motor, reconexão e estados de sessão.
- `setup.py`: mensagens impressas diretamente para a pessoa durante a instalação.

### Painel do celular

- `dashboard/static/app.html`: título, conexão, envio, microfone, wake, anexos,
  downloads, erros, conexão segura e instruções de voz.
- `dashboard/static/login.html`: login, acesso remoto, reconexão, chave,
  conexão e instruções de voz.
- `dashboard/server.py`: páginas de link expirado, mensagens de conexão e
  avisos do servidor que podem ser vistos pelo usuário.

### Log, notificações e mensagens faladas

- `main.py`: linhas `SYS`, falhas de inicialização, reconexão, seleção de
  engine, mensagens de sessão e respostas fixas faladas.
- `core/`: mensagens de tarefa, pesquisa, rotina, memória, undo, confirmação,
  limitações da plataforma e estados de resultado que chegam à tela/voz.
- `actions/`: mensagens visíveis de busca, arquivos, monitoramento, lembretes,
  sistema, navegador, tela, clima, vídeo e tarefas.
- `plugins/`: mensagens visíveis dos plugins, mantendo intactos os dicionários
  `TOOL` e as respostas destinadas exclusivamente ao modelo.

### Textos padrão

- `core/routines/desktop.py` e arquivos de configuração de rotinas: Opening
  briefing, check-in, monitoramento e assuntos padrão de novas instalações.
  Configurações já salvas não devem ser reescritas.

## Critérios aplicados

- Nomes internos, chaves JSON, IDs de provedor/modelo, comandos, regex,
  dicionários `TOOL`, `core/prompt.txt`, `agents/*.md`, comentários, docstrings
  e documentação ficam fora da tradução.
- Textos ambíguos serão mantidos em inglês e listados na seção de dúvidas.
- A verificação incluirá compilação, testes disponíveis e inicialização
  offscreen, se suportada pelo ambiente.

## Dúvidas

Nenhuma registrada até o momento.

## Auditoria da primeira rodada

- Branch confirmada: `traducao-pt-br`.
- Foram comparados os quatro commits da branch com `main` e revisadas todas as
  65 alterações de texto da primeira rodada.
- As traduções em `gui/` são rótulos, dicas ou textos de estado exibidos; não
  são usadas como chaves de configuração, IDs de eventos ou comparações de
  lógica.
- Em `main.py`, as alterações são mensagens de log/erro. Os estados internos,
  tokens, IDs e nomes de ações não foram traduzidos.
- No painel web, os textos alterados são `textContent`, placeholders, títulos
  ou mensagens; os tipos de mensagem, IDs HTML e handlers JavaScript continuam
  iguais.
- Nenhuma chave JSON, dicionário `TOOL`, regex, valor salvo ou comparação
  interna foi alterado.
- Não foi necessário desfazer nenhuma tradução por risco lógico.

## Progresso e contagem

- Interface desktop/HUD: 38 substituições em `gui/window.py` e
  `gui/overlays.py`.
- Painel ENGINE & PROVIDERS: 5 substituições em `gui/providers_panel.py`.
- Painel móvel: 11 substituições em `dashboard/static/app.html` e
  `dashboard/static/login.html`.
- Mensagens de sessão/log: 11 substituições em `main.py`.

Total da primeira rodada: 65 textos visíveis traduzidos, em 7 arquivos de
código/interface. Nesta segunda rodada foram traduzidos mais 31 rótulos e
mensagens visíveis, principalmente no painel móvel, janela principal, plugins,
seleção de arquivos e instalador.

Total acumulado estimado: 150 textos visíveis traduzidos. O restante do código
contém muitos literais internos, textos para o modelo, comentários e nomes de
APIs; por isso uma contagem mecânica de strings não representa textos exibidos.

## Inglês mantido de propósito

JARVIS, Mark LVII, Gemini, OpenRouter, Whisper, Piper, ElevenLabs, nomes de
modelos, IDs de provedores, comandos, nomes de arquivos/pastas, valores de
configuração, dicionários `TOOL`, `core/prompt.txt`, `agents/*.md`, comentários,
docstrings e documentação permanecem em inglês por serem contratos internos,
nomes próprios ou texto destinado ao modelo.

## Verificação final

- `python -m compileall .`: passou.
- `python -m providers._tests`: 99 passaram, 0 falharam.
- O teste exibiu uma exceção de conexão simulada durante os casos de falha,
  esperada pelo próprio teste; o resumo final foi 99/0.
- A inicialização offscreen completa ainda não foi feita porque a interface
  desktop já estava aberta no ambiente de teste e depende de áudio/configuração
  interativa; a compilação e o conjunto de testes foram executados.
- Piper possui vozes brasileiras no catálogo remoto: `pt_BR-cadu-medium`,
  `pt_BR-edresson-low`, `pt_BR-faber-medium` e `pt_BR-jeff-medium`. Elas são
  baixadas sob demanda; não foi alterada a escolha automática de voz.

## Atualização desta rodada

- Traduzidas mensagens adicionais de `setup.py`, `dashboard/server.py`,
  `actions/code_helper.py`, `actions/youtube_video.py`,
  `actions/screen_processor.py`, `actions/computer_control.py`, `core/tts.py`
  e `core/stt.py`.
- Corrigidas duas indentações introduzidas durante a tradução do servidor do
  painel; a compilação voltou a passar.
- Verificação final atual: `compileall` passou e `providers._tests` resultou em
  99 aprovados e 0 falhos.
- Foram traduzidos também os catálogos e dicas dos provedores Whisper, OpenAI-
  compatível, Piper, voz do sistema, ElevenLabs e pipeline próprio, além de
  mensagens adicionais do Telegram, busca de voos e envio de mensagens.

## Estado da entrega

Esta rodada cobre a primeira tradução dos rótulos principais da interface,
provedores, painel móvel e mensagens centrais de sessão. Ainda há textos
visíveis em inglês em áreas secundárias de `gui/`, `providers/`, `main.py`,
`core/`, `actions/`, `plugins/`, `setup.py` e `dashboard/server.py`. A segunda
rodada avançou, mas ainda não cobre literalmente tudo o que o usuário vê.

## Capturas

- `C:\Users\DIEGO\AppData\Local\Temp\mark_lvii_translation_config\captures\main-window-after-events.png`
  — janela principal em offscreen.
- O layout não apresentou corte ou sobreposição. O backend offscreen exibiu
  quadrados no lugar da fonte HUD, então acentos e textos devem ser conferidos
  na janela normal. Recomenda-se conferir ENGINE & PROVIDERS, Configuração,
  Controles, Memória, Plugins e o painel do celular.
