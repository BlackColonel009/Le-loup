import bpy
import sys

for obj in bpy.data.objects:
    if obj.type == 'ARMATURE':
        print('WOLF_RIG', obj.name, 'bones', len(obj.data.bones), 'actions', [a.name for a in bpy.data.actions])
        for bone in obj.data.bones:
            print('BONE', bone.name, 'parent', bone.parent.name if bone.parent else '-',
                  'head', tuple(round(x, 3) for x in bone.head_local),
                  'tail', tuple(round(x, 3) for x in bone.tail_local))
