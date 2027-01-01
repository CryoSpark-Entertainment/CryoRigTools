import bpy #type: ignore
from bpy.props import BoolProperty, PointerProperty,EnumProperty#type:ignore


class LimbProperties(bpy.types.PropertyGroup):
    show_panel: bpy.props.BoolProperty(name="show_panel")#type:ignore
    upper: bpy.props.StringProperty(name="Upper") #type:ignore
    lower: bpy.props.StringProperty(name="Lower") #type:ignore
    end: bpy.props.StringProperty(name="End") #type:ignore
    fk: bpy.props.BoolProperty(name="fk",default=True)#type:ignore
    ik: bpy.props.BoolProperty(name="ik",default = True)#type:ignore
    def limbchain(self):
        
        return [self.upper,self.lower,self.end]
class FingerChainProperties(bpy.types.PropertyGroup):
    
    show_panel: bpy.props.BoolProperty(name="show_panel")#type:ignore

    upper: bpy.props.StringProperty(name="Upper") #type:ignore
    lower: bpy.props.StringProperty(name="Lower") #type:ignore
    end: bpy.props.StringProperty(name="End") #type:ignore
    fk: bpy.props.BoolProperty(name="fk",default=True)#type:ignore
    ik: bpy.props.BoolProperty(name="ik",default = False)#type:ignore
    influence: bpy.props.FloatProperty(name="influence")#type:ignore
    def fingerchain(self):
        
        return [self.upper,self.lower,self.end]
class FingerProperties(bpy.types.PropertyGroup):
    show_fingers: bpy.props.BoolProperty(name="show_fingers")#type:ignore

    thumb: bpy.props.PointerProperty(type=FingerChainProperties) #type:ignore

    index: bpy.props.PointerProperty(type=FingerChainProperties) #type:ignore
    middle: bpy.props.PointerProperty(type=FingerChainProperties) #type:ignore
    ring: bpy.props.PointerProperty(type=FingerChainProperties) #type:ignore
    little: bpy.props.PointerProperty(type=FingerChainProperties) #type:ignore

class rig_properties(bpy.types.PropertyGroup):
    Hips: bpy.props.StringProperty(name="Hip/Pelvis") #type:ignore
    Spine: bpy.props.StringProperty(name="Spine") #type:ignore
    UpperSpine: bpy.props.StringProperty(name="UpperSpine",description="Optional Bone Leave Blank if not needed") #type:ignore
    Chest: bpy.props.StringProperty(name="Chest") #type:ignore
    Neck: bpy.props.StringProperty(name="Neck") #type:ignore
    Head: bpy.props.StringProperty(name="Head") #type:ignore
    RightShoulder: bpy.props.StringProperty(name="RightShoulder") #type:ignore
    LeftShoulder: bpy.props.StringProperty(name="LeftShoulder") #type:ignore

    RightArm: bpy.props.PointerProperty(type=LimbProperties)#type:ignore
    LeftArm: bpy.props.PointerProperty(type=LimbProperties) #type:ignore
    RightLeg: bpy.props.PointerProperty(type=LimbProperties) #type:ignore
    LeftLeg: bpy.props.PointerProperty(type=LimbProperties) #type:ignore

    RightFingers: bpy.props.PointerProperty(type=FingerProperties) #type:ignore
    LeftFingers: bpy.props.PointerProperty(type=FingerProperties) #type:ignore

    RightEye: bpy.props.StringProperty(name = "RightEye") #type:ignore
    LeftEye: bpy.props.StringProperty(name = "LeftEye") #type:ignore

    
class panel_properties(bpy.types.PropertyGroup):
    show_Body: BoolProperty(name="Body Bones", default=True) # type: ignore
    show_Limbs: BoolProperty(name="Limb Bones", default=True) # type: ignore
    show_fingers_R: BoolProperty(name="Finger Bones Right") # type: ignore
    show_fingers_L: BoolProperty(name="Finger Bones Left") # type: ignore
    show_shoulders: BoolProperty(name="Shoulders") # type: ignore
    show_eyes: BoolProperty(name="Eyes") # type: ignore
    side_enum: EnumProperty(name="Limb Mirror",items=[("R_TO_L", "R To L", "Copy right limbs to left limbs"),
                                                             ("L_TO_R", "L To R", "Copy left limbs to right limbs")]) # type: ignore
    


#add classes here
classes = (
    LimbProperties,
    FingerChainProperties,
    FingerProperties,
    rig_properties,
    panel_properties,
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.rigtools_bones = PointerProperty(type=rig_properties)
    bpy.types.Scene.bool_properties = PointerProperty(type=panel_properties)

def unregister():
    del bpy.types.Scene.rigtools_bones
    del bpy.types.Scene.bool_properties
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)