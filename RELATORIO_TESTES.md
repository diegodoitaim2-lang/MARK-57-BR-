# Relatório de testes

## Aprovados

- `python -m providers._tests`: 105 passed, 0 failed.
- Compilação de `gui`, `core`, `actions`, `plugins`, `providers`, `dashboard`, `main.py` e `ui.py`.
- Piper `pt_BR-faber-medium`: probe, carregamento do ONNX e síntese PCM local.
- OpenRouter `/models`: conexão real validada, 441 modelos retornados; modelo configurado encontrado; 12 modelos marcados como gratuitos.
- Hardware: WMI confirmou Radeon RX 570 Series, 4.095 MB e driver/status; telemetria de carga/temperatura não foi falsificada.
- Memória: teste isolado confirmou bloqueio de segredo, feedback incorreto e exclusão solicitada.
- Agentes: 9 perfis Markdown carregados pelo mesmo motor, todos com ferramentas válidas.
- Proatividade: horário silencioso configurável carregado e avaliado pelo gate de disparo.
- Segurança estrutural: perfis de tarefas carregados sem ferramentas fora da allowlist; compilação do carregador de ações aprovada.
- Tarefas: teste isolado confirmou pausa e retomada preservando o checkpoint/status.
- Atualizador: compilação aprovada; consulta remota não verificada neste ambiente e não alterou o worktree.
- Auditoria final: `BUILD_WINDOWS.ps1` retornou código 0; Piper pronto, 9 perfis carregados e `main.py` iniciou processo real.
- Pacote Windows: PyInstaller gerou `dist/JARVIS/JARVIS.exe`; o executável foi iniciado e encontrado como processo real.
- Áudio local: 8 dispositivos de entrada, 6 de saída e dispositivo padrão detectados; Whisper `tiny` carregado em CPU/int8 em 14,6 s.

## Não realizados

- Geração de conversa OpenRouter: ainda depende de executar uma solicitação de chat real, não apenas o catálogo.
- Transcrição de fala humana pelo microfone: requer sessão física/interação.
- Medição real da RX 570: não há evidência suficiente no ambiente atual.
- Testes destrutivos de arquivos, envio de mensagens e controle remoto: exigem autorização explícita e ambiente de teste.
