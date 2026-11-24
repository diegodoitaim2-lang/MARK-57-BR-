# Pendências finais

- Validar uma geração de conversa OpenRouter com o modelo gratuito selecionado em ambiente de usuário.
- Validar modelo OpenRouter gratuito, fallback e limites sem selecionar modelo pago em ambiente de usuário.
- Fazer teste físico de microfone, Whisper, Piper e interrupção.
- Investigar API de sensores da AMD RX 570 sem inventar valores.
- Auditar permissões de cada ação e cobertura de cancelamento.
- Persistência/retomada de tarefas foi implementada; aprendizado de procedimentos com aprovação continua fora do escopo validado.
- Atualização permanece somente leitura, com comparação; atualização automática segura com backup ainda não foi implementada.
- Verificar a consulta do atualizador contra o GitHub em uma rede que permita a API; o módulo já falha explicitamente sem modificar arquivos.
- Pacote Windows PyInstaller foi criado e validado abrindo o executável; instalador MSI/Setup ainda não foi criado.
- Fazer transcrição com fala humana ainda requer interação diante do microfone; o modelo local já foi carregado com sucesso.

## Entregas verificadas nesta fase

- `dist/JARVIS/JARVIS.exe` abre em processo real.
- As vozes `pt_BR-faber-medium` e `pt-BR-razo-medium` estão incluídas no pacote PyInstaller após a reconstrução desta fase.
- A coleta completa do PyQt6 foi adicionada ao spec após a falha de `QtWidgets` no executável; a nova compilação iniciou em processo real sem esse erro.
- Whisper, Piper e seus módulos carregados dinamicamente foram adicionados explicitamente ao spec; a nova compilação iniciou com o pacote de vozes presente.
- O pacote não inclui `config/api_keys.json`, `memory/routines.json` nem credenciais.
