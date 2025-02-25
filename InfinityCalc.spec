from kivy_deps import sdl2, glew

# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['main.py'],
    pathex=['.'],
    binaries=[],
    datas=[
        ('ui/main.kv', 'ui'),  # Include KV files
        ('assets/', 'assets'),  # Include assets (icons, images)
    ],
    hiddenimports=[
        'kivy.garden.matplotlib.backend_kivyagg',
        'kivy_garden.matplotlib'
    ],
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    noarchive=False
)

datas=[
    ('ui/main.kv', 'ui'),  # Include KV file
    ('assets/', 'assets')  # Include assets (icons, images)
]

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    *[Tree(p) for p in (sdl2.dep_bins + glew.dep_bins)],  # Ensures SDL2 and GLEW are included
    name='InfinityCalc',
    debug=False,
    console=False,  # Hide console window
    icon="assets/icon.ico"  # Set custom app icon
)
