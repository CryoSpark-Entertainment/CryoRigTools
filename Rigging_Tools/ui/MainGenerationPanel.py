import bpy #type: ignore


class MainGenerationPanel(bpy.types.Panel):
    bl_label = "Main Rig Generation"
    bl_idname = "RIGTOOLS_PT_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Rig Tools"
    
    def draw(self,context):
        layout = self.layout
        props = context.scene.rigtools_bones
        boolprops = context.scene.bool_properties
        
        layout.operator("riggingtools.removerig", text="Remove Rig", icon='ARMATURE_DATA')
        layout.operator("riggingtools.generaterig", text="Build Rig", icon='ARMATURE_DATA')
        box=layout.box()
        box.prop(boolprops,"side_enum")
        box.operator("rigtools.limb_mirror", text="Mirror Limbs", icon='ARROW_LEFTRIGHT')
        box = layout.box()
        box.prop(boolprops, "show_Body", icon="TRIA_DOWN" if boolprops.show_Body else "TRIA_RIGHT", emboss=False)
        
        if boolprops.show_Body:
            box.prop_search(props,"Head",context.active_object.data,"bones",text="Head")
            box.prop_search(props,"Neck",context.active_object.data,"bones",text="Neck")
            box.prop_search(props,"Chest",context.active_object.data,"bones",text="Chest")
            box.prop_search(props,"UpperSpine",context.active_object.data,"bones",text="UpperSpine")
            box.prop_search(props,"Spine",context.active_object.data,"bones",text="Spine")
            box.prop_search(props,"Hips",context.active_object.data,"bones",text="Hips/Pelvis")
            
        box = layout.box()
        box.prop(boolprops, "show_Limbs", icon="TRIA_DOWN" if boolprops.show_Limbs else "TRIA_RIGHT", emboss=False)
        if boolprops.show_Limbs:
            
            
            split = box.split(factor=0.5)
            col = split.column()
            self.drawlimbs(col,context.active_object,props.RightLeg,"RightLeg")
            self.drawlimbs(col,context.active_object,props.RightArm,"RightArm",boolprops,props)
            
            col = split.column()
         
            self.drawlimbs(col,context.active_object,props.LeftLeg,"LeftLeg")
            self.drawlimbs(col,context.active_object,props.LeftArm,"LeftArm",boolprops,props)
            
            
        box = layout.box()
        
        
        box.prop(boolprops, "show_shoulders", icon="TRIA_DOWN" if boolprops.show_shoulders else "TRIA_RIGHT", emboss=False)
        if boolprops.show_shoulders:
            row = box.row()
            row.label(text="Left Shoulder")
            row.label(text="Right Shoulder")
            row = box.row()
            row.prop_search(props,"LeftShoulder",context.active_object.data,"bones",text= '')
            row.prop_search(props,"RightShoulder",context.active_object.data,"bones",text= '')
        
        box = layout.box()
        
        box.prop(boolprops, "show_eyes", icon="TRIA_DOWN" if boolprops.show_eyes else "TRIA_RIGHT", emboss=False)
        if boolprops.show_eyes:
            row = box.row()
            row.label(text="Left Eye")
            row.label(text="Right Eye")
            row = box.row()

            row.prop_search(props,"LeftEye",context.active_object.data,"bones",text="")
            row.prop_search(props,"RightEye",context.active_object.data,"bones",text="")
        
        
        
        
        

        
        
        

    
    
    def drawfingers(self,layout,armature,finger_props,label):
        box = layout.box()
        
        box.prop(finger_props, "show_panel",text=label, icon="TRIA_DOWN" if finger_props.show_panel else "TRIA_RIGHT", emboss=False)
        if finger_props.show_panel:
            box.prop_search(finger_props, "upper", armature.data, "bones",text = "")
            box.prop_search(finger_props, "lower", armature.data, "bones",text = "")
            box.prop_search(finger_props, "end", armature.data, "bones",text = "")


    def drawlimbs(self,layout,armature,limb_props,label,boolprops = None,props = None):
            box = layout.box()
            
            box.prop(limb_props, "show_panel",text=label, icon="TRIA_DOWN" if limb_props.show_panel else "TRIA_RIGHT", emboss=False)
    
    
            if limb_props.show_panel:
                
                box.prop_search(limb_props, "upper", armature.data, "bones", text="Upper")
                box.prop_search(limb_props, "lower", armature.data, "bones", text="Lower")
                box.prop_search(limb_props, "end", armature.data, "bones", text="End")
                row = box.row()
                row.prop(limb_props,"fk")
                row.prop(limb_props,"ik") 
                if label == "RightArm":
                    row = layout.row()
                    row.separator(factor=0.2)
                    col = row.column(align=True)
                    box = col.box()
                    box.prop(boolprops,"show_fingers_R",icon="TRIA_DOWN" if boolprops.show_fingers_R else "TRIA_RIGHT", emboss=False)
                    if boolprops.show_fingers_R:
                        
                        
                        
                        
                        self.drawfingers(col,armature,props.RightFingers.thumb,"Thumb")
                        self.drawfingers(col,armature,props.RightFingers.index,"Index")
                        self.drawfingers(col,armature,props.RightFingers.middle,"Middle")
                        self.drawfingers(col,armature,props.RightFingers.ring,"Ring")
                        self.drawfingers(col,armature,props.RightFingers.little,"Little") 
                elif label == "LeftArm":
                    row = layout.row()
                    
                    row.separator(factor=0.2)
                    col = row.column(align=True)
                    box = col.box()
                    box.prop(boolprops,"show_fingers_L",icon="TRIA_DOWN" if boolprops.show_fingers_L else "TRIA_RIGHT", emboss=False)
                    if boolprops.show_fingers_L:
                        self.drawfingers(col,armature,props.LeftFingers.thumb,"Thumb")
                        self.drawfingers(col,armature,props.LeftFingers.index,"Index")
                        self.drawfingers(col,armature,props.LeftFingers.middle,"Middle")
                        self.drawfingers(col,armature,props.LeftFingers.ring,"Ring")
                        self.drawfingers(col,armature,props.LeftFingers.little,"Little")  

class limb_mirror(bpy.types.Operator):
    bl_idname = "rigtools.limb_mirror"
    bl_label = "Limb Mirror"
   
    def execute(self, context):
        arm = context.active_object
        props = context.scene.rigtools_bones
        prop = props.bl_rna.properties
        boolprops = context.scene.bool_properties
        side_enum = boolprops.side_enum
        
        destination_side = "Left"
        source_side = "Right"
        
        if side_enum == "L_TO_R":
            destination_side = "Right"
            source_side = "Left"
        
         
        for limb in ("Arm","Leg","Fingers"):
            source = getattr(props, source_side + limb)
            destination = getattr(props, destination_side + limb)  
            self.walk_pointer(source,destination,arm,side_enum)

        for limb in("Shoulder","Eye"):
            current = getattr(props,source_side+limb)
            result = self.swap(current,arm,side_enum)
            if result:
                
                setattr(props,destination_side+limb,result)
            
                
        
        return{'FINISHED'}
    def walk_pointer(self,source,destination,arm,side):
        rigproperties = source.bl_rna.properties
        for rigproperty in rigproperties:
            key = rigproperty.identifier
            if key in ("rna_type","name"):
                continue
            if rigproperty.type == "POINTER":
                self.walk_pointer(getattr(source,key),getattr(destination,key),arm,side)
            if rigproperty.type == "STRING":
                current = getattr(source,key)
                result = self.swap(current,arm,side)
                
                if result:
                    setattr(destination,key,result)
                    
        
            
    def swap(self, name,arm,side):
            bones = arm.data.bones
            if side == "R_TO_L" and not self.is_right(name):
                return ""
            if side == "L_TO_R" and not self.is_left(name):
                return ""

            new_name = bpy.utils.flip_name(name)
            return new_name if new_name in bones else ""
    def is_right(self,name):
        n = name.lower()
        starts = ("right",)
        ends = ("_r",".r",)

        at_start = n.startswith(starts)
        at_end = n.endswith(ends)
        return at_start or at_end
    def is_left(self,name):
            n = name.lower()
            starts = ("left",)
            ends = ("_l",".l",)
    
            at_start = n.startswith(starts)
            at_end = n.endswith(ends)
            return at_start or at_end
#add classes here
classes = (
    limb_mirror,
    MainGenerationPanel,
    
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
