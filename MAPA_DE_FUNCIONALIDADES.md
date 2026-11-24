# Mapa de funcionalidades

Legenda: **F** funcional/validado; **P** parcial; **D** defeito conhecido; **N** não verificado; **A** ausente.

| Domínio | Estado |
|---|---|
| Conversa por pipeline | F |
| OpenRouter | D — SSL local/configuração |
| Piper Faber | F |
| Whisper pt-BR | P |
| Reator ARC | F |
| Memória e rotinas | P |
| Pesquisa e navegador | P |
| Visão e tela | P |
| Controle de arquivos/aplicativos | P |
| Tarefas em segundo plano | P — persistência, cancelamento, pausa e retomada validados; UI de ações ainda limitada |
| Subagentes | P — 9 perfis carregados pelo mesmo motor; coordenação uniforme ainda não comprovada |
| Proatividade | P |
| Horário silencioso proativo | F — padrão 23:00–07:00, configurável em `api_keys.json` |
| Hardware AMD avançado | N |
| Aprendizado de procedimentos | A/P — rotinas existem, gravação segura ainda não |
| Atualização com merge seguro | A |
| Segurança completa | P |
