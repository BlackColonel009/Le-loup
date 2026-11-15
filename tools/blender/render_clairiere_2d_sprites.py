"""Derive fixed-camera 2D sprites from the supplied GLBs. Originals stay intact."""
import bpy
import math
import sys
from pathlib import Path
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
FOREST=Path(r'C:\Users\hp\Downloads\new perso\forets_callioux_lanterne\3D')
HOUSE=Path(r'C:\Users\hp\Downloads\new perso\maison')
OUT=ROOT/'unity/SoireeDeMereGrand/Assets/Refonte/ClairiereMap/2D/Sprites'
OUT.mkdir(parents=True,exist_ok=True)
ASSETS={
 'CheneNoueux':FOREST/'Grand Arbre Feuillu (Chêne Noueux).glb',
 'ArbreElance':FOREST/'Grand Arbre Feuillu (Majestueux Élancé).glb',
 'SapinDense':FOREST/'Sapin Sombre (Conifère Dense).glb',
 'SapinElance':FOREST/'Sapin Sombre (Élancé).glb',
 'BuissonDense':FOREST/'Buisson Dense (Rond et Touffu).glb',
 'BuissonSauvage':FOREST/'Buisson Sauvage (Irrégulier).glb',
 'RocherPlat':FOREST/'Petit Rocher (Plat).glb',
 'PierreVerticale':FOREST/'Pierre Allongée (Verticale).glb',
 'RocherArrondi':FOREST/'Rocher (Gros Arrondi).glb',
 'Souche':FOREST/"Souche d'Arbre (Détail Sol).glb",
 'TroncTombe':FOREST/'Tronc Tombé (Détail Sol).glb',
 'TroncCachette':FOREST/'tron cachette.glb',
 'TroncTeleportation':FOREST/'Tron de teleportation vers un autre tron.glb',
 'Lanterne':FOREST/'Lanterne sur Poteau (Signalétique).glb',
 'MaisonMereGrand':HOUSE/'Meshy_AI_house_of_mg_1115114656_texture.glb',
 'Balancoire':HOUSE/'que la balancoire.glb',
}
scene=bpy.context.scene
scene.render.engine='BLENDER_EEVEE'
scene.render.resolution_x=1024
scene.render.resolution_y=1024
scene.render.resolution_percentage=100
scene.render.film_transparent=True
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.world.color=(.18,.18,.18)
scene.view_settings.view_transform='Standard'

def reset_scene():
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete(use_global=False)
    for image in list(bpy.data.images):
        if image.users==0:bpy.data.images.remove(image,do_unlink=True)

def bounds(meshes):
    points=[]
    for obj in meshes:
        for corner in obj.bound_box:points.append(obj.matrix_world@Vector(corner))
    return Vector(tuple(min(p[i] for p in points) for i in range(3))),Vector(tuple(max(p[i] for p in points) for i in range(3)))

def area(name,loc,power,size,target):
    data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size
    obj=bpy.data.objects.new(name,data);scene.collection.objects.link(obj)
    obj.location=loc;obj.rotation_euler=(target-obj.location).to_track_quat('-Z','Y').to_euler()

requested=set(arg for arg in sys.argv[sys.argv.index('--')+1:] if arg in ASSETS) if '--' in sys.argv else set()
for key,source in ASSETS.items():
    if requested and key not in requested:continue
    if not source.exists():raise FileNotFoundError(source)
    reset_scene()
    bpy.ops.import_scene.gltf(filepath=str(source))
    meshes=[o for o in scene.objects if o.type=='MESH']
    bpy.context.view_layer.update()
    low,high=bounds(meshes)
    center=(low+high)/2
    height=max(.01,high.z-low.z)
    width=max(.01,high.x-low.x,high.y-low.y)
    radius=max(height,width)
    camera_data=bpy.data.cameras.new('Caméra 2D');camera=bpy.data.objects.new('Caméra 2D',camera_data)
    scene.collection.objects.link(camera);scene.camera=camera
    target=Vector((center.x,center.y,low.z+height*.5))
    camera.location=target+Vector((radius*1.4,-radius*2.0,radius*1.55))
    camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler()
    camera_data.type='ORTHO';camera_data.ortho_scale=radius*1.85
    area('Lumière principale',target+Vector((radius,-radius,radius*2)),350,max(radius*2,.1),target)
    area('Lumière douce',target+Vector((-radius,radius,radius)),180,max(radius*2,.1),target)
    scene.render.filepath=str(OUT/(key+'.png'))
    bpy.ops.render.render(write_still=True)
    print('SPRITE_2D_OK',key,scene.render.filepath,flush=True)
