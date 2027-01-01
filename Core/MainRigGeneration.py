import bpy #type:ignore
from ..modules import generate_modules,universal_modules
from .properties import rig_properties
from mathutils import Vector #type:ignore
import time
#4.5.4 LTS Compatible only
class RemoveRig(bpy.types.Operator):
    bl_idname = "riggingtools.removerig"
    bl_label = "Remove Rig"
   
    def execute(self, context):
        arm = context.active_object
        generate_modules.clean_up(arm,"main_generation")
        return {'FINISHED'}

class Generation(bpy.types.Operator):
    bl_idname = "riggingtools.generaterig"
    bl_label = "Generate Rig"
    def execute(self, context):
        
        
        arm = context.active_object
        pose_bones = universal_modules.set_scene_mode(arm,"POSE")
        pose_bones
        startingmode , edit_bones = universal_modules.set_scene_mode(arm,"EDIT",True)
        
        rigbones = context.scene.rigtools_bones
        start = time.perf_counter()
        generate_modules.clean_up(arm,"main_generation")
        
        
        all_deform_bones = {
            
            "BodyBones": [rigbones.Hips,rigbones.Spine,rigbones.UpperSpine,rigbones.Chest,
                            rigbones.Neck,rigbones.Head],
            "ShoulderBones":[rigbones.LeftShoulder,rigbones.RightShoulder],
            "LimbBones":{
                    "RightArm":rigbones.RightArm.limbchain(),
                    "LeftArm":rigbones.LeftArm.limbchain(),
                    "RightLeg":rigbones.RightLeg.limbchain(),
                    "LeftLeg":rigbones.LeftLeg.limbchain()
                    },
                    "Fingers":{
                        "RightFingerBones":{
                            "Right Thumb":rigbones.RightFingers.thumb.fingerchain(),
                            "Right Index":rigbones.RightFingers.index.fingerchain(),
                            "Right Middle":rigbones.RightFingers.middle.fingerchain(),
                            "Right Ring":rigbones.RightFingers.ring.fingerchain(),
                            "Right Little":rigbones.RightFingers.little.fingerchain()

                            },
                    "LeftFingerBones":{
                        "Left Thumb":rigbones.LeftFingers.thumb.fingerchain(),
                        "Left Index":rigbones.LeftFingers.index.fingerchain(),
                        "Left Middle":rigbones.LeftFingers.middle.fingerchain(),
                        "Left Ring":rigbones.LeftFingers.ring.fingerchain(),
                        "Left Little":rigbones.LeftFingers.little.fingerchain()

                        },
                    },
            
            "EyeBones":{
                "Right Eye":rigbones.RightEye,
                "Left Eye":rigbones.LeftEye,

            }
        }
        #checks the all_bones to make sure they are all there
        for group, bonegroup in all_deform_bones.items():
            if isinstance(bonegroup, dict):
                kept ={}
                for limb_name ,chain in bonegroup.items():
                    if all(chain):
                        kept[limb_name] = chain
                    elif any(chain):
                        self.report({'WARNING'},f"{limb_name} is missing parts and did not generate please fill and run again")
                all_deform_bones[group] = kept
            else:
                if group == "BodyBones":
                    for i,bone in enumerate(bonegroup):
                        if not any(bone) and i != 2:
                            print("MISSING", group, i)
                            self.report({'WARNING'},f"{group}is missing parts and did not generate please fill and run again")
                        else:
                            all_deform_bones[group] = [bone for bone in bonegroup if any(bone)]

            
                
        core_ctrl_bones = generate_modules.CoreBonesGeneration(arm,rigbones,all_deform_bones)

        
        
        all_generated_limb_bones = generate_modules.MainLimbGeneration(arm,rigbones,all_deform_bones,core_ctrl_bones)
        
        iklimbs = {}
        for limbname,chain in all_generated_limb_bones.items():
            if chain.get("ik"):
                iklimbs[limbname] = chain['ik']
        
            
        shoulder_bones = generate_modules.ShoulderGeneration(arm,rigbones,core_ctrl_bones,all_generated_limb_bones,all_deform_bones)
            
        ikbones = generate_modules.IKGeneration(arm,iklimbs,core_ctrl_bones['Root'],rigbones)

        fingers = generate_modules.FingerGeneration(arm,all_deform_bones)

        eye_bones = generate_modules.EyeGeneration(arm,rigbones,all_deform_bones["EyeBones"])


        all_rig_bone_lists = [core_ctrl_bones,all_generated_limb_bones,ikbones,fingers,eye_bones,shoulder_bones]
        all_generated_bones = universal_modules.flatten_bone_list(all_rig_bone_lists)
        
        
        universal_modules.tag_bones(arm,all_generated_bones,"main_generation")
        
        all_deform_bones_flat = universal_modules.flatten_bone_list(all_deform_bones)
        
        universal_modules.set_scene_mode(arm,'POSE')
        hiddencollection = universal_modules.create_collection(arm,"Hidden")
        deformcollection = universal_modules.assign_bones_to_collection(arm,"Deform",all_deform_bones_flat)
        universal_modules.hide_collection(arm,deformcollection.name)
        hiddencollection["generated"] = "main_generation"
        deformcollection["generated"] = "main_generation"
        universal_modules.parent_collection(arm,deformcollection.name,hiddencollection.name)

        
        
        return {'FINISHED'}
        
#add classes here
classes = (
   Generation,
   RemoveRig,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)