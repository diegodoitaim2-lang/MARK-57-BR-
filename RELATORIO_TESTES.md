# Relatório de testes

## Aprovados

- `python -m providers._tests`: 105 passed, 0 failed.
- Compilação de `gui`, `core`, `actions`, `plugins`, `providers`, `dashboard`, `main.py` e `ui.py`.
- Piper `pt_BR-faber-medium`: probe, carregamento do ONNX e síntese PCM local.

## Não realizados

- Conversa OpenRouter autenticada: bloqueada pelo erro SSL observado.
- Transcrição de fala humana pelo microfone: requer sessão física/interação.
- Medição real da RX 570: não há evidência suficiente no ambiente atual.
- Testes destrutivos de arquivos, envio de mensagens e controle remoto: exigem autorização explícita e ambiente de teste.
