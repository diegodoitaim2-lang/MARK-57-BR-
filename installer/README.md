# Instalador Windows do JARVIS

O script `BUILD_WINDOWS_INSTALLER.ps1` cria o pacote `dist/JARVIS` com o
Python embutido pelo PyInstaller, a interface, Piper, Whisper, vozes PT-BR e
os executáveis Vulkan.

O usuário final executa `JARVIS.exe`. A chave de API é solicitada na primeira
execução; modelos que não estiverem incluídos são baixados pelo próprio
aplicativo.

O pacote não inclui chaves, configurações pessoais ou modelos grandes.
