# Read-only preparation helper for a Windows package.
# It does not touch user configuration and does not update the worktree.
$ErrorActionPreference = "Stop"
$project = Split-Path -Parent $MyInvocation.MyCommand.Path
$python = Join-Path $project ".venv\Scripts\python.exe"
if (-not (Test-Path -LiteralPath $python)) {
    throw "Ambiente virtual não encontrado: $python"
}
Push-Location $project
try {
    & $python -m compileall -q gui core actions plugins providers dashboard main.py ui.py setup.py
    if ($LASTEXITCODE -ne 0) { throw "Falha na compilação" }
    & $python -c "from core.tasks.agents import load; print('Perfis:', ', '.join(sorted(load(['agents']))))"
    & $python -c "from providers.tts_piper import PiperTTS; print(PiperTTS({'voice':'pt_BR-faber-medium'}).probe())"
Write-Host "Validação de release concluída. O pacote PyInstaller validado fica em dist/JARVIS/JARVIS.exe; este script não altera configurações nem credenciais."
}
finally { Pop-Location }
