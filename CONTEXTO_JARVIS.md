# Contexto permanente — JARVIS Mark LVII

Última atualização: 2026-11-24

## Papel de trabalho

O assistente atua como parceiro, mentor e responsável técnico do projeto.
O usuário prefere explicações simples, em português do Brasil, sem termos
técnicos desnecessários. Mudanças devem ser explicadas pelo resultado e
validadas antes de serem apresentadas como concluídas.

## Visão do projeto

Evoluir o Mark LVII para um JARVIS pessoal em pt-BR, preservando as capacidades
originais e acrescentando Piper TTS, Whisper, OpenRouter, troca de vozes,
memória, reator visual e empacotamento Windows estável.

## Decisões e acordos

- A voz principal deve permanecer em português brasileiro.
- As vozes Piper disponíveis no pacote são Faber e Razo (`pt-BR-razo-medium`).
- O pipeline configurado usa Whisper local, OpenRouter para raciocínio e Piper
  para fala.
- Chaves e configurações pessoais ficam apenas em `config/api_keys.json` e não
  podem ser incluídas em commits ou exibidas em respostas.
- Nenhuma habilidade original deve ser removida para implementar as novas.
- A interface e as explicações devem priorizar pt-BR.

## Estado verificado

- 105 testes internos do pipeline/providers aprovados.
- Executável Windows abre e permanece responsivo.
- Piper inclui dados fonéticos `espeak-ng-data` e as vozes Faber/Razo.
- O pacote Windows inclui as 23 ações originais, incluindo YouTube, vídeo,
  navegador, web, arquivos, aplicativos e controle do computador.
- A correção do empacotamento das pastas `actions` e `plugins` está registrada
  no commit `f1d288d`.
- A correção de idioma pt-BR do Whisper e do prompt está no commit `2dc521d`.
- As mensagens automáticas também foram fixadas em pt-BR: briefing inicial,
  proatividade, alertas de CPU/RAM/temperatura, avisos de falha e resumos de
  sessão agora recebem uma instrução explícita de português do Brasil. A
  instalação não deve mais falar inglês ou espanhol por iniciativa própria.
- A interface visível foi revisada e os rótulos restantes em inglês foram
  traduzidos para pt-BR, incluindo Memória, Sistemas, Rede, Motor e Provedores,
  volume, acesso remoto, registro e solicitações em segundo plano.
- A correção dos dados fonéticos do Piper está no commit `49b1a3e`.

## Problemas conhecidos e próximos passos

- Fazer teste manual de cada habilidade no Windows, especialmente YouTube,
  vídeo, navegador, arquivos e controle do computador.
- Reconexão repetida diagnosticada e corrigida: o microfone salvo falhava no
  PortAudio e derrubava o TaskGroup. Agora a conversa permanece ativa por texto
  e informa como selecionar outro dispositivo. Logs idênticos também são
  agrupados para não poluir Comunicações.
- Validar respostas consecutivas por voz, incluindo segunda e terceira fala.
- Validar OpenRouter com modelo gratuito e fallback em rede real.
- Investigar telemetria da GPU AMD sem inventar valores.
- Criar instalador Windows somente se isso for solicitado e validado.

## Fonte de memória

Este arquivo e `AGENTS.md` são a memória persistente do projeto. A pasta
`memory/` contém dados operacionais do aplicativo e não deve ser usada para
guardar chaves ou substituir esta documentação. Em toda nova sessão, consultar
estes dois arquivos antes de agir.

## Correções do pacote .exe (08/12/2026, ramo `correcoes-exe`)

- Arquivos do programa ficam em `_internal/`; dados do usuário ao lado do `.exe` (`core/paths.py`).
- Pasta `agents/` incluída no pacote; bibliotecas usadas por `actions/` e `plugins/` agora são declaradas no spec.
- Chamadas com script ou `-m` não abrem mais uma segunda janela (`core/frozen_entry.py`).
- Modelo de voz da placa de vídeo é baixado no primeiro uso e conferido.
- UPX desligado. Autoteste: `JARVIS.exe --selftest relatorio.txt`.
- Pendente: teste real no PC (voz, microfone, placa de vídeo), instalador, resto da tradução,
  publicação do servidor na nuvem a partir do `.exe`, instalação de extras dentro do `.exe`.

- Teste 1 no PC (08/12): voz OK; falava asteriscos; modo dormindo não ligava; inglês no painel.
- Corrigido para o teste 2: palavra de ativação dependia do openwakeword (ausente no .exe); dois microfones
  misturavam o áudio do detector; modo dormindo agora vem ligado; Markdown removido da fala; mais textos traduzidos.
- Palavra de ativação ainda falha em teste com vozes sintéticas; openWakeWord foi pior. Medir com a voz do usuário.
