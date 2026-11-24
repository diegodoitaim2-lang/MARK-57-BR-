# Relatório de correções

- Mantida a tradução pt-BR existente.
- Configurado Piper com `pt_BR-faber-medium` e cache local ignorado pelo Git.
- Configurado Whisper com idioma padrão `pt_BR`.
- Reator redesenhado como núcleo circular com anéis, segmentos, marcas radiais, brilho e pulso de áudio.
- Não foi criado modelo Razor fictício.
- Não foram alterados arquivos de credenciais ou rotinas do usuário.
- Cliente OpenAI compatível passou a usar o contexto TLS compartilhado com raízes do sistema e `certifi`, sem desativar a validação de certificados.
- Memória passou a rejeitar padrões óbvios de credenciais e ganhou ferramentas explícitas de esquecimento e feedback.
