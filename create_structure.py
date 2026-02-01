import os

structure = {
    'archery_3d': [
        'main.py',
        'create_structure.py',
        'requirements.txt'
    ],
    'archery_3d/engine': [
        '__init__.py',
        'vector3.py',
        'camera.py'
    ],
    'archery_3d/objects': [
        '__init__.py',
        'object3d.py',
        'sphere.py',
        'human.py',
        'target.py'
    ],
    'archery_3d/physics': [
        '__init__.py',
        'projectile.py',
        'collision.py'
    ],
    'archery_3d/render': [
        '__init__.py',
        'renderer.py',
        'shaders.py'
    ]
}

for folder, files in structure.items():
    os.makedirs(folder, exist_ok=True)
    for file in files:
        with open(os.path.join(folder, file), 'w') as f:
            pass

print("Estrutura de pastas criada com sucesso!")