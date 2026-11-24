# Arquitetura JARVIS MASTER

`main.py` coordena o ciclo de sessão e liga áudio, UI e pipeline. `providers/` contém STT, TTS e LLM; `core/` contém confirmação, memória de sessão, visão, wake word e tarefas; `actions/` contém ferramentas reais; `gui/` contém a interface e o reator; `memory/` persiste configuração e rotinas.

Fluxo principal: entrada de microfone/texto → STT ou texto → LLM compatível → ferramentas autorizadas → validação/resultado → TTS ou texto → UI/log. O pipeline suporta streaming, interrupção e tratamento separado de falha de modelo/voz.

Regra arquitetural: novos recursos devem reutilizar `providers/engine_pipeline.py`, `core/confirm.py`, `actions/` e `memory/`, sem criar um segundo motor paralelo.
