$ErrorActionPreference = "Stop"
$project = Split-Path -Parent $PSScriptRoot
$python = Join-Path $project ".venv\Scripts\python.exe"
$pyinstaller = Join-Path $project ".venv\Scripts\pyinstaller.exe"
if (-not (Test-Path $python)) { throw "Ambiente virtual não encontrado: $python" }
if (-not (Test-Path $pyinstaller)) { throw "PyInstaller não encontrado. Instale-o no ambiente do projeto." }

Push-Location $project
try {
    & $python -m compileall -q gui core actions plugins providers dashboard main.py ui.py
    if ($LASTEXITCODE -ne 0) { throw "Falha na validação do código." }
    & $pyinstaller --noconfirm --clean JARVIS.spec
    if ($LASTEXITCODE -ne 0) { throw "Falha ao gerar o pacote Windows." }

    $out = Join-Path $project "dist\JARVIS"
    $runtime = Join-Path $out "runtime\whisper-vulkan"
    New-Item -ItemType Directory -Force -Path $runtime | Out-Null
    $source = Join-Path $project "runtime\whisper-vulkan"
    foreach ($name in @("whisper-server.exe", "whisper-server-cpu.exe", "vcomp140.dll")) {
        $file = Join-Path $source $name
        if (Test-Path $file) { Copy-Item $file $runtime -Force }
    }

    $readme = Join-Path $out "COMO_INSTALAR.txt"
    @"
JARVIS — instalação para usuário comum

1. Execute JARVIS.exe.
2. Na primeira abertura, informe sua chave de API.
3. O aplicativo baixa automaticamente os modelos de voz necessários.
4. Para usar a GPU, selecione GPU Vulkan em Motor e Provedores.

Nenhuma instalação separada de Python, Piper ou Whisper é necessária.
"@ | Set-Content -LiteralPath $readme -Encoding UTF8
    Write-Host "Pacote criado em: $out"
}
finally { Pop-Location }
