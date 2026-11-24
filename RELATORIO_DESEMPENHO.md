# Relatório de desempenho

O reator usa QPainter e não exige GPU. Piper e Whisper são carregados sob demanda; o modelo Whisper deve começar com `tiny` ou `base` em CPU antiga. O monitoramento de CPU/RAM usa `psutil`. Não há medição confiável ainda de consumo prolongado, vazamento, temperatura AMD ou aceleração ROCm; esses itens permanecem pendentes.
