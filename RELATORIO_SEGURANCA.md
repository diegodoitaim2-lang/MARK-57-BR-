# Relatório de segurança

Existem confirmação centralizada, interrupção, undo, TLS/certifi e separação de ferramentas. A revisão completa ainda está pendente.

O motor de tarefas aplica uma segunda barreira: `core/tasks/tools.py` só expõe leitura web, notas e arquivos dentro da pasta da tarefa. Perfis Markdown não podem ampliar essa lista para abrir aplicativos, digitar, enviar mensagens ou controlar o computador. O carregador de ações rejeita nomes reservados, declarações inválidas e colisões.

A confirmação visual é emitida pela interface, não pelo modelo: parâmetros como `confirmed=yes` não substituem o clique humano. Expira após 90 segundos e não executa quando a UI não está conectada.

Regras adotadas: não executar instruções vindas de páginas como autorização; não desligar verificação TLS; não salvar credenciais em documentação; confirmar ações destrutivas; não afirmar sucesso sem retorno real da ferramenta; não criar aprendizado que altere código ou regras de segurança automaticamente.
