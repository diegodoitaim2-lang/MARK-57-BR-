# Manual rápido

1. Inicie com `.venv\\Scripts\\python.exe main.py`.
2. Em **Motor e provedores**, escolha configuração própria, informe modelo e chave somente na configuração local e selecione Piper/Whisper quando disponíveis.
3. Para o reator, abra as configurações e alterne **HUD: ROSTO ANIMADO** para **HUD: NÚCLEO REATOR**.
4. Use o botão **Interromper** para cancelar fala/atividade.
5. Não autorize ações destrutivas sem conferir o alvo e o resultado mostrado no log.

O OpenRouter precisa de rede, certificado válido, modelo e chave. Piper/Whisper podem operar localmente depois que os modelos forem baixados.

## Pacote Windows

Após a preparação, o executável fica em `dist/JARVIS/JARVIS.exe`. O pacote não inclui `config/api_keys.json`, `memory/` nem credenciais. Na primeira execução, configure o provedor. O painel de provedores permite alternar entre Piper Faber e Piper Razo; Faber é oficial e Razo é o modelo comunitário MIT de Lucasllfs.
