# -*- mode: python ; coding: utf-8 -*-
#
# Recette de compilation unique, partagee par Compiler.bat et par le
# workflow GitHub : les deux produisent exactement le meme exe.
#
#     pyinstaller --noconfirm --clean MachiTool.spec
#
# Les chemins sont relatifs a ce fichier (SPECPATH), jamais absolus :
# un chemin en dur ne compilerait que sur la machine qui l'a ecrit.

import os

from PyInstaller.utils.hooks import collect_all

RACINE = os.path.abspath(SPECPATH)

datas = []
binaries = []
hiddenimports = ['win32gui', 'win32process', 'win32api', 'win32event',
                 'winerror', 'pystray._win32', 'PIL._tkinter_finder']

# winrt n'existe que sur Windows et son nom de paquet a bouge selon les
# versions de bleak : son absence ne doit pas casser la compilation.
# cffi et son extension C portent la capture audio de soundcard ; sans
# elles, l'import echoue dans l'exe alors qu'il passe en mode script.
hiddenimports += ['cffi', '_cffi_backend']

# Jarvis : son module, le son de Windows (le carillon), et SAPI pour la voix de
# secours. Importes dans des fonctions -- on les nomme pour ne rien laisser au
# hasard de l'analyse. Piper, lui, n'est PAS dans l'exe : c'est un programme a
# part, telecharge a la demande (et espeak-ng, qu'il appelle, est sous GPL).
hiddenimports += ['jarvis', 'winsound', 'pythoncom', 'win32com.client']

# La dictee : onnxruntime porte ses DLL, et onnx_asr ses pretraitements
# (preprocessors/data/nemo128.onnx pour Parakeet) — des DONNEES, que
# PyInstaller ne voit pas seul. Sans elles, l'exe compile et la dictee plante
# a la premiere phrase.
# Le son de chaque appli (« baisse Discord ») : pycaw, sur comtypes. Et
# win32con pour les fenetres de Jarvis.
hiddenimports += ['win32con']
# Le presse-papiers (copier_presse_papiers), importe dans une fonction : sans
# lui, la copie retombait sur clip.exe et sa marque d'encodage invisible.
hiddenimports += ['win32clipboard']
# Le panneau LED : pyserial, importe dans des fonctions (trouver_panneau).
hiddenimports += ['serial', 'serial.tools.list_ports',
                  'serial.tools.list_ports_windows']
# certifi : son cacert.pem est une DONNEE ; sans lui, l'import passe et le
# magasin de secours est vide (voir _nouveau_contexte_ssl).
for paquet in ('bleak', 'winrt', 'mss', 'soundcard', 'cffi', 'numpy',
               'onnxruntime', 'onnx_asr', 'pycaw', 'comtypes', 'certifi'):
    try:
        d, b, h = collect_all(paquet)
    except Exception as e:
        print("spec : %s ignore (%s)" % (paquet, e))
        continue
    datas += d
    binaries += b
    hiddenimports += h

# Ce que Jarvis lit a cote de lui (voir jarvis.fichier_livre) : le detecteur de
# « Jarvis » dit en francais, et les invites de ses voix francaises.
for f in ('jarvis_fr.npz', 'voix_fr.npz'):
    datas.append((os.path.join(RACINE, f), '.'))

icone = os.path.join(RACINE, 'icone.ico')

# L'icone sert deux fois : gravee dans le .exe par le parametre icon
# ci-dessous, et embarquee comme donnee pour que la fenetre puisse la
# poser a l'execution. Sans cette seconde copie, Tk affiche sa plume.
if os.path.exists(icone):
    datas += [(icone, '.')]

a = Analysis(
    [os.path.join(RACINE, 'machi_tool.py')],
    pathex=[RACINE],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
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
    a.binaries,
    a.datas,
    [],
    name='MachiTool',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=([icone] if os.path.exists(icone) else None),
)
