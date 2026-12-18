import bpy
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
def box(name,x,y,z,w,d,h,c):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x,y,z+h/2))
    o=bpy.context.object;o.name=name;o.dimensions=(w,d,h)
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);o.data.materials.append(m)
    bevel=o.modifiers.new('Edges','BEVEL');bevel.width=.006;bevel.segments=3
oak=(.38,.19,.09);stone=(.85,.81,.72);dark=(.04,.065,.065)
box('Plinth',0,0,0,3.8,.72,.10,dark)
box('G02 · Reception desk',0,0,.1,3.94,.76,.92,oak)
box('Counter',0,0,1.02,4,.85,.055,stone)
box('Worktop',0,.57,.72,3.8,.5,.04,stone)
for i in range(72):box('Oak slat',-1.94+i*.0546,-.4,.11,.033,.05,.89,(.55,.31,.16))
for x in [-1,1]:
    box('Display',x,.45,1.00,.55,.045,.32,dark)
    box('Stand',x,.45,.76,.05,.05,.25,dark)
    box('Keyboard',x,.71,.76,.43,.14,.02,dark)
bpy.ops.export_scene.gltf(filepath=str(Path(__file__).parent/'Reception.glb'),export_format='GLB')
