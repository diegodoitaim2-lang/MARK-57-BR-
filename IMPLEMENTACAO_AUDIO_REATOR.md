# Áudio local e reator

## Auditoria

O projeto já tinha um pipeline local integrado: STT, LLM e TTS são escolhidos
no painel `MOTOR E PROVEDORES`, e o `PipelineEngine` mantém filas, interrupção,
volume, velocidade e estados do HUD. O reator 3D também já existia em
`gui/reactor.py` e é programático, sem sprites ou GPU obrigatória.

## Piper

- `pt_BR-faber-medium` é a voz brasileira padrão quando nenhuma voz é salva.
- O download usa o catálogo oficial do Piper, arquivos ONNX e JSON legítimos,
  cache local e carregamento fora da thread da interface.
- A voz pode ser trocada no painel e a velocidade continua configurável.
- O modelo foi baixado e testado localmente, sintetizando uma frase em pt-BR.

O catálogo oficial consultado contém Faber, Cadu, Edresson e Jeff para pt-BR.
Não contém uma voz chamada Razor em pt-BR. Razor não foi inventada nem incluída
como arquivo falso; será necessário fornecer uma fonte oficial compatível caso
essa voz seja realmente necessária.

## Whisper

- `faster-whisper` continua sendo a implementação local, sem GPU obrigatória.
- O idioma padrão do formulário passou a ser `pt_BR`.
- O modelo padrão continua `base`, uma escolha equilibrada para o i5-2400;
  `tiny` pode ser escolhido se a latência for mais importante que a precisão.
- O áudio entra pelo `sounddevice` existente e a transcrição segue pelo mesmo
  pipeline de comandos.

## Reator

O reator existente já fornece núcleo ciano, anéis orbitais, plataforma,
profundidade, partículas e animação programática. Ele reage aos estados internos
`LISTENING`, `THINKING`, `PROCESSING`, `SPEAKING`, `MUTED` e `SLEEPING`; os nomes
mostrados ao usuário são traduzidos por um mapa, sem alterar os estados usados
pela lógica.

## Validação executada

- Importação de `piper` e `faster_whisper`: passou.
- Download do modelo `pt_BR-faber-medium`: passou.
- Síntese real de frase em pt-BR com Piper: passou.
- `compileall` do projeto: passou.
- `python -m providers._tests`: 99 passaram, 0 falharam.

Ainda não foi possível validar uma transcrição real de fala pelo microfone nem
uma resposta completa OpenRouter → Piper sem uma chave/modelo configurados e
sem uma fala humana fornecida durante o teste.
