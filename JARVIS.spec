# -*- mode: python ; coding: utf-8 -*-

from pathlib import Path
from PyInstaller.utils.hooks import collect_all

_qt_datas, _qt_binaries, _qt_hiddenimports = collect_all('PyQt6')
_piper_datas, _piper_binaries, _piper_hiddenimports = collect_all('piper')
_whisper_datas, _whisper_binaries, _whisper_hiddenimports = collect_all('faster_whisper')
_piper_espeak = Path('.venv/Lib/site-packages/piper/espeak-ng-data')
_vulkan_runtime = Path('runtime/whisper-vulkan')
_provider_hiddenimports = [
    'providers.llm_openai',
    'providers.stt_whisper',
    'providers.tts_piper',
    'providers.tts_system',
    'providers.tts_elevenlabs',
    'providers.engine_pipeline',
    'piper',
    'faster_whisper',
]


a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=_qt_binaries + _piper_binaries + _whisper_binaries,
    datas=_qt_datas + _piper_datas + _whisper_datas + [('actions', 'actions'), ('plugins', 'plugins'), ('core/face_model.obj', 'core'), ('core/prompt.txt', 'core'), ('config/jarvis.ico', 'config'), ('dashboard/static', 'dashboard/static'), ('providers/voices', 'providers/voices'), (str(_piper_espeak), 'piper/espeak-ng-data'), (str(_vulkan_runtime / 'whisper-server.exe'), 'runtime/whisper-vulkan'), (str(_vulkan_runtime / 'whisper-server-cpu.exe'), 'runtime/whisper-vulkan'), (str(_vulkan_runtime / 'vcomp140.dll'), 'runtime/whisper-vulkan')],
    hiddenimports=_qt_hiddenimports + _piper_hiddenimports + _whisper_hiddenimports + _provider_hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='JARVIS',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['config/jarvis.ico'],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='JARVIS',
)
