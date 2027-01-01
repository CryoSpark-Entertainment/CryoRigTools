import bpy #type:ignore
from . import universal_modules
from mathutils import Vector #type:ignore

def CoreBonesGeneration(arm,rigbones,all_deform_bones):
    core_ctrl_bones = {}
    
    edit_bones = universal_modules.set_scene_mode(arm,'EDIT')
    core_ctrl_bones["Root"] = universal_modules.make_bone(edit_bones,"Root",""
                                                   ,head =(0,0,0),tail =(0,0,0.1),use_deform = False)
    core_ctrl_bones["MCH_Root"] = universal_modules.make_bone(edit_bones,"MCH_Root",core_ctrl_bones["Root"]
                                            ,head =(0,0,0),tail =(0,0,0.1),use_deform = False)
    
    core_ctrl_bones["Traj"] = universal_modules.make_bone(edit_bones,"Traj",core_ctrl_bones["Root"]
                                                ,head =(0,0,0),tail =(0,0,0.1),use_deform = False)
    core_ctrl_bones["Center_Of_Gravity"] = universal_modules.duplicate_bone(edit_bones,rigbones.Hips,"COG",parent =edit_bones[core_ctrl_bones["Traj"]])
    core_ctrl_bones["BodyBones"] = {}
    core_ctrl_bones["BodyBones"]["MCH"] = universal_modules.duplicate_bone_chain(edit_bones,all_deform_bones["BodyBones"],core_ctrl_bones["MCH_Root"],"","_MCH")
    
    core_ctrl_bones["BodyBones"]["Ctrl"] = universal_modules.duplicate_bone_chain(edit_bones,all_deform_bones["BodyBones"],None,"","_CTRL",False)

    pose_bones = universal_modules.set_scene_mode(arm,'POSE')
    mchcollection = universal_modules.assign_bones_to_collection(arm,"MCH",core_ctrl_bones["BodyBones"]["MCH"])
    
    ctrl_middle_collection = universal_modules.assign_bones_to_collection(arm,"CTRL Middle",core_ctrl_bones["BodyBones"]["Ctrl"])
    universal_modules.parent_collection(arm,ctrl_middle_collection.name,"CTRL")
    ctrl_middle_collection["generated"] = "main_generation"
    return core_ctrl_bones

def MainLimbGeneration(arm,rigbones,all_deform_bones,core_ctrl_bones):
    all_generated_bones = {}
    edit_bones = universal_modules.set_scene_mode(arm,'EDIT')
    mch_root = core_ctrl_bones["MCH_Root"]
    traj = core_ctrl_bones["Traj"]
    center_of_gravity = core_ctrl_bones["Center_Of_Gravity"]
    CtrlBodyBones = core_ctrl_bones["BodyBones"]["Ctrl"]
    MCHBodyBones = core_ctrl_bones["BodyBones"]["MCH"]

    ctrlhips = f"{rigbones.Hips}_CTRL"
    ctrlSpine = f"{rigbones.Spine}_CTRL"
    ctrlChest = f"{rigbones.Chest}_CTRL"
    universal_modules.parent_bones(edit_bones,MCHBodyBones,mch_root)
    universal_modules.parent_bone(edit_bones,ctrlhips,center_of_gravity)
    
    universal_modules.parent_chain(edit_bones,CtrlBodyBones,center_of_gravity,ctrlSpine)

    

    
    pose_bones = universal_modules.set_scene_mode(arm,"POSE")
    universal_modules.add_constraints(pose_bones,all_deform_bones["BodyBones"],'COPY_TRANSFORMS',
                                            MCHBodyBones,target = arm,name = "Gen Copy Transform")
    universal_modules.add_constraints(pose_bones,MCHBodyBones,'COPY_TRANSFORMS',
                                            CtrlBodyBones,target = arm,name = "Gen Copy Transform")
    
    edit_bones = universal_modules.set_scene_mode(arm,"EDIT")
    
    
    
    
    

    for limb_name,limb_items in all_deform_bones["LimbBones"].items():
        all_generated_bones[limb_name] = {}
        limbprop = getattr(rigbones,limb_name)
        if "Arm" in limb_name:
            limbparent = ctrlChest
        elif "Leg" in limb_name:
            limbparent = ctrlhips

        all_generated_bones[limb_name]["mch"] = universal_modules.duplicate_bone_chain(edit_bones,limb_items,mch_root,"","_MCH")
        universal_modules.parent_bones(edit_bones,all_generated_bones[limb_name]["mch"],mch_root)
        
        if limbprop.ik:
            all_generated_bones[limb_name][f"ik"] = universal_modules.duplicate_bone_chain(edit_bones,limb_items
                                                                            ,limbparent,"","_IK")
            
        if limbprop.fk:                                                                    
            all_generated_bones[limb_name][f"fk"] = universal_modules.duplicate_bone_chain(edit_bones,limb_items
                                                                            ,center_of_gravity,"","_FK")
            all_generated_bones[limb_name][f"fk_ctrl"] = universal_modules.duplicate_bone_chain(edit_bones,limb_items
                                                                                            ,limbparent,"","_FK_CTRL")
    
    
        

    
    pose_bones = universal_modules.set_scene_mode(arm,'POSE')
    

            
    for limb_name,limb_items in all_deform_bones["LimbBones"].items():
        limbprop = getattr(rigbones,limb_name)
        collection_list = []
        
        if limbprop.ik:
            ik_collection = universal_modules.assign_bones_to_collection(arm,"IK",all_generated_bones[limb_name]["ik"])
            collection_list.append(ik_collection.name)
        mch_collection = universal_modules.assign_bones_to_collection(arm,"MCH",all_generated_bones[limb_name]["mch"])
        collection_list.append(mch_collection.name)

        if limbprop.fk: 
            fk_collection =universal_modules.assign_bones_to_collection(arm,"FK",all_generated_bones[limb_name]["fk"])
            fk_ctrl_collection =universal_modules.assign_bones_to_collection(arm,f"CTRL {limb_name}",all_generated_bones[limb_name]["fk_ctrl"])
            collection_list.append(fk_collection.name)
            fk_ctrl_collection["generated"] ="main_generation"
            
            

        universal_modules.parent_collections(arm,collection_list,"Hidden")
        
        universal_modules.hide_collection(arm,"Hidden")

        if fk_ctrl_collection:
            universal_modules.parent_collection(arm,fk_ctrl_collection.name,"CTRL")
            ctrl_collection = universal_modules.get_collection(arm,"CTRL")
            ctrl_collection["generated"] = "main_generation"

        for collection in collection_list:
            universal_modules.hide_collection(arm,collection)
            col = universal_modules.get_collection(arm,collection)
            
            col["generated"] = "main_generation"

        
        
        universal_modules.add_constraints(pose_bones,limb_items,'COPY_TRANSFORMS',all_generated_bones[limb_name]["mch"],target = arm,name ='Gen Copy Transform')
        
        if limbprop.ik:
            universal_modules.add_constraints(pose_bones,all_generated_bones[limb_name]["mch"],'COPY_TRANSFORMS'
                                                                ,all_generated_bones[limb_name]["ik"],target = arm,name ='Copy Transform IK')
            
            
        if limbprop.fk:
            con = universal_modules.add_constraints(pose_bones,all_generated_bones[limb_name]["mch"],'COPY_TRANSFORMS',
                                                all_generated_bones[limb_name]["fk"],target = arm,name ='Copy Transform FK')
            
            universal_modules.add_constraints(pose_bones,all_generated_bones[limb_name]["fk"],'COPY_TRANSFORMS',
                                                all_generated_bones[limb_name]["fk_ctrl"],target = arm)
        if limbprop.fk and limbprop.ik:
            if "Arm" in limb_name:
                defaultmode = 1.0
            elif "Leg" in limb_name:
                defaultmode = 0.0
            cp = universal_modules.add_custom_property(pose_bones,traj,f"IK/FK {limb_name} Switch",defaultmode,min = 0.0,max = 1.0)
            
            fkikswitchval = universal_modules.var_prop_source(arm,cp)
            universal_modules.add_drivers(con,"influence",fkikswitchval)
            for bone in all_generated_bones[limb_name]["fk_ctrl"]:
                universal_modules.add_driver(arm.data.bones[bone],"hide",fkikswitchval,"1-var")
            
                
    return all_generated_bones


def ShoulderGeneration(arm,rigbones,core_ctrl_bones,all_generated_limb_bones,all_deform_bones):
    generated_bones = {}
    for bones in all_deform_bones["ShoulderBones"]:
        if bones:
            edit_bones = universal_modules.set_scene_mode(arm,'EDIT')
            mch_root = edit_bones[core_ctrl_bones['MCH_Root']]
            ctrl_chest = edit_bones[f"{rigbones.Chest}_CTRL"]
            fk_upper_arm = None
            name = bones.lower()
            is_right = "right" in name or name.endswith((".r","_r"))
            arm_key = "RightArm" if is_right else "LeftArm"
            fk_list = all_generated_limb_bones.get(arm_key, {}).get("fk_ctrl")
            fk_upper_arm = fk_list[0] if fk_list else None
            
            mch_shoulder = universal_modules.duplicate_bone(edit_bones,bones,bones+"_MCH"
                                                                            ,parent = mch_root ,use_deform= False)
            
            shoulder_auto_up = universal_modules.duplicate_bone(edit_bones,bones,bones+"_MCH_AUTO"
                                                                        ,parent = ctrl_chest,use_deform= False) 
            
            ctrl_shoulder = universal_modules.duplicate_bone(edit_bones,bones,bones+"_CTRL"
                                                            ,parent = edit_bones[shoulder_auto_up],use_deform= False)    
            if fk_upper_arm:
                mch_shoulder_socket_head = edit_bones[fk_upper_arm].head.copy()
                mch_shoulder_socket_tail = mch_shoulder_socket_head +Vector((0,0,0.1))
                mch_shoulder_socket = universal_modules.make_bone(edit_bones,bones+"_MCH_Socket",ctrl_shoulder,
                                                                    head = mch_shoulder_socket_head,tail = mch_shoulder_socket_tail)
                generated_bones[bones] = [mch_shoulder,ctrl_shoulder,shoulder_auto_up,mch_shoulder_socket]
            else:
                generated_bones[bones] = [mch_shoulder,ctrl_shoulder] 
            pose_bones = universal_modules.set_scene_mode(arm,'POSE')
            pose_bones[shoulder_auto_up].rotation_mode = "XYZ"
            universal_modules.add_constraint(pose_bones,bones,'COPY_TRANSFORMS',target = arm,subtarget = mch_shoulder,name = "Gen Copy Transform")
            universal_modules.add_constraint(pose_bones,mch_shoulder,'COPY_TRANSFORMS',target = arm,subtarget = ctrl_shoulder)
            
            if fk_upper_arm:
                arm.data.bones[mch_shoulder_socket].use_inherit_rotation = False
                shoulder_socket = f"{bones}_MCH_Socket"
                universal_modules.add_constraint(pose_bones,fk_upper_arm,'COPY_LOCATION',target = arm,subtarget = shoulder_socket)
                shoulder_auto_up_prop = universal_modules.var_prop_source(arm,f'pose.bones["{fk_upper_arm}"].rotation_euler[0]')
            
                universal_modules.add_driver(pose_bones[shoulder_auto_up],"rotation_euler",shoulder_auto_up_prop,"smoothstep(radians(20),radians(100),var)*radians(50)",0)
                pose_bones[fk_upper_arm].rotation_mode = "ZYX"
            
            universal_modules.assign_bones_to_collection(arm,"MCH",[mch_shoulder,shoulder_auto_up,shoulder_socket])
            
            shoulder_ctrl_collection = universal_modules.assign_bone_to_collection(arm,f"CTRL {bones}",ctrl_shoulder)
            shoulder_ctrl_collection["generated"] = "main_generation"
            
            universal_modules.parent_collection(arm,f"CTRL {bones}","CTRL")
        
    return generated_bones

def FingerGeneration(arm,deform_bones):
    cleaned_finger_deform = {}
    generated_bones ={}
    edit_bones = universal_modules.set_scene_mode(arm,'EDIT')
    
    for side,chains in deform_bones["Fingers"].items():
        kept = {}
        for chain,bones in chains.items():
            if bones and all(bones):
                
                kept[chain] = bones
        if any(kept):
            cleaned_finger_deform[side] = kept

    fingercurlinfluence = {"Index":0.2,"Middle":0.5,"Ring":0.8,"Little":1}
    fingerspreadinfluence = {"Index":-0.5,"Ring":0.4,"Little":0.7}
    for side,chains in cleaned_finger_deform.items():
        
        
        armside = "RightArm" if 'Right' in side else "LeftArm"
        fingerside = "R" if 'Right' in side else "L"
        ctrlhand = deform_bones['LimbBones'][armside][2]
        fk_ctrl_fingers = {}
        if ctrlhand:
            edit_bones = universal_modules.set_scene_mode(arm,'EDIT')
            ctrlfinger_offset = Vector((-0.01,0.02,-0.01))
            ctrlfinger_head = edit_bones[ctrlhand].head.copy() +ctrlfinger_offset
            ctrlfinger_tail = (edit_bones[ctrlhand].tail.copy() +Vector((0.01,0.007,0.01)))+ ctrlfinger_offset
            ctrlfinger_roll = edit_bones[ctrlhand].roll
            ctrlfinger = universal_modules.make_bone(edit_bones,f"Finger_CTRL_{fingerside}",ctrlhand,False,head =ctrlfinger_head,tail = ctrlfinger_tail,roll = ctrlfinger_roll)
            generated_bones.setdefault("CTRL", []).append(ctrlfinger)
            for chain,bones in chains.items():
                fk_ctrl_fingers[chain] = universal_modules.duplicate_bone_chain(edit_bones,bones,ctrlhand,"","_FK_CTRL")
                generated_bones[chain] = fk_ctrl_fingers[chain]
                
                
            pose_bones = universal_modules.set_scene_mode(arm,'POSE')
            for chain,bones in chains.items():
                upper,lower,end = fk_ctrl_fingers[chain]
                chainsplit = chain.split()
                finger = chainsplit[1]
                curlinfluence = fingercurlinfluence.get(finger)
                spreadinfluence = fingerspreadinfluence.get(finger)
                universal_modules.add_constraints(pose_bones,bones,'COPY_TRANSFORMS',fk_ctrl_fingers[chain],target = arm,name = "Gen Copy Transform")

                universal_modules.add_constraint(pose_bones,lower,'COPY_ROTATION',target = arm,subtarget = upper,
                                                 use_y = False,use_z = False,target_space = 'LOCAL',owner_space = 'LOCAL',mix_mode = 'BEFORE')
                universal_modules.add_constraint(pose_bones,end,'COPY_ROTATION',target = arm,subtarget = upper,use_y = False,use_z = False,target_space = 'LOCAL',owner_space = 'LOCAL')
                if curlinfluence:
                    universal_modules.add_constraint(pose_bones,upper,'COPY_ROTATION',target = arm,subtarget = ctrlfinger
                                                     ,use_y = False,use_z = False,influence = curlinfluence
                                                     ,target_space = 'LOCAL',owner_space = 'LOCAL',mix_mode = 'BEFORE')
                if spreadinfluence:
                    invert = abs(spreadinfluence<0)
                    spreadinfluence = abs(spreadinfluence)
                    universal_modules.add_constraint(pose_bones,upper,'COPY_ROTATION',target = arm,subtarget = ctrlfinger
                                                        ,use_y = False,use_x = False,invert_z = invert,influence = spreadinfluence
                                                        ,target_space = 'LOCAL',owner_space = 'LOCAL',mix_mode = 'BEFORE')
        
    
    return generated_bones

    
                 
    
        
    
def IKGeneration(arm,ikboneChain,root,rigbones):
    ikdata = {}
    ikbones = {}
    edit_bones = universal_modules.set_scene_mode(arm,'EDIT')
    
    for limb in ikboneChain:
        
        ikupper,iklower,ikend= ikboneChain[limb]
        poleoffset = 0.7
        if "Arm" in limb:
            ypole = poleoffset
            limbparent = f"{rigbones.Chest}_CTRL" 
            arm_z = edit_bones[ikupper].z_axis.copy()
        else:
            ypole = -poleoffset
            limbparent = f"{rigbones.Hips}_CTRL"
            arm_z = edit_bones[ikupper].z_axis.copy()

       
        
        ikCtrlHead = edit_bones[ikend].head.copy()
        ikCtrltail = ikCtrlHead + Vector((0,0.04,0))

        pole_vector_head = edit_bones[iklower].head + Vector((0,ypole,0))
        pole_vector_tail = pole_vector_head + Vector((0,0,0.07))
        
        ikCtrl = universal_modules.make_bone(edit_bones,f"{ikend}_CTRL",root,head = ikCtrlHead,tail = ikCtrltail )
        if "Arm" in limb:
            edit_bones[ikCtrl].align_roll(arm_z)
        
        pole_vector = universal_modules.make_bone(edit_bones,f"{iklower}_PoleVector_Ctrl",root
                                                    ,head = pole_vector_head,tail = pole_vector_tail )
        ik_soften = universal_modules.make_bone(edit_bones,f"{limb}Soften_ik",root
                                                ,head = edit_bones[ikupper].head,tail = edit_bones[ikend].head,roll = edit_bones[ikupper].roll )
        universal_modules.parent_bone(edit_bones,ik_soften,limbparent)
        universal_modules.parent_bone(edit_bones,ikend,ikCtrl)
        
        iksoften_target = universal_modules.make_bone(edit_bones,f"{limb}Soften_ik_target",root
                                                            ,head = edit_bones[ikend].head,tail = edit_bones[ikend].tail,roll = edit_bones[ikend].roll )
        
        Pole_angle = Calculate_Pole_Angle(edit_bones,ikupper,iklower,pole_vector)
        
        


        ikdata[limb] = (ikupper,iklower,ikend,ikCtrl,Pole_angle,pole_vector,ik_soften,iksoften_target)
        ikbones[limb] = (ikupper,iklower,ikend,ikCtrl,pole_vector,ik_soften,iksoften_target)
        
    pose_bones = universal_modules.set_scene_mode(arm,'POSE')
    for limb in ikdata:
        
        ikupper,iklower,ikend,ikCtrl,Pole_angle,pole_vector,ik_soften,iksoften_target = ikdata[limb]
        
        universal_modules.add_constraint(pose_bones,iklower,'IK',target = arm,subtarget = iksoften_target, chain_count = 2
                                            ,pole_target = arm,pole_subtarget = pole_vector,pole_angle = Pole_angle) 
        universal_modules.add_constraint(pose_bones,ik_soften,'STRETCH_TO',target = arm,subtarget = ikCtrl)
        universal_modules.add_constraint(pose_bones,ik_soften,'LIMIT_SCALE',
                                            use_min_x =True,min_x = 0,use_max_x =True,max_x = 1,
                                            use_min_y =True,min_y = 0,use_max_y =True,max_y = 1,
                                            use_min_z =True,min_z = 0,use_max_z =True,max_z = 1)
        universal_modules.add_constraint(pose_bones,iksoften_target,'COPY_LOCATION',target = arm,subtarget = ik_soften,head_tail = 1)
        universal_modules.add_constraint(pose_bones,iksoften_target,'COPY_ROTATION',target = arm,subtarget = ikend)
        universal_modules.add_constraint(pose_bones,ikend,'COPY_LOCATION',target = arm,subtarget = ik_soften,head_tail = 1)
        if "Leg" in limb:
            universal_modules.add_constraint(pose_bones,pole_vector,'CHILD_OF',target = arm,subtarget = ikCtrl,set_inverse_pending = True)
        
        universal_modules.assign_bones_to_collection(arm,"IK",[ik_soften,iksoften_target])
        universal_modules.assign_bone_to_collection(arm,f"CTRL {limb}",ikCtrl)

        cp = universal_modules.get_custom_property_path(pose_bones,"Traj",f"IK/FK {limb} Switch")
        fk_ik_switch_var = universal_modules.var_prop_source(arm,cp)
        universal_modules.add_driver(arm.data.bones[ikCtrl],"hide",fk_ik_switch_var)
        universal_modules.add_driver(arm.data.bones[pole_vector],"hide",fk_ik_switch_var)
        
        pose_bones[iklower].ik_stretch = 0.05
    
    
    return ikbones

def Calculate_Pole_Angle(edit_bones,ikupper,iklower,pole_vector):
    to_end = edit_bones[iklower].tail - edit_bones[ikupper].head
    to_pole = edit_bones[pole_vector].head - edit_bones[ikupper].head
    normal = to_end.cross(to_pole)
    wantedx = normal.cross(edit_bones[ikupper].vector)
    Pole_angle = edit_bones[ikupper].x_axis.angle(wantedx)
    if edit_bones[ikupper].x_axis.cross(wantedx).angle(edit_bones[ikupper].vector) < 1:
        Pole_angle = -Pole_angle
   
    return Pole_angle

def EyeGeneration(arm,rigbones,eyelist):
    eyebones = {}
    edit_bones = universal_modules.set_scene_mode(arm,'EDIT')
    head_ctrl = f"{rigbones.Head}_CTRL"
    
    zaxis = [edit_bones[bone].head.z for bone in eyelist.values() if bone]
    if zaxis:
        height = sum(zaxis)/len(zaxis) 
        eye_root_offset = Vector((edit_bones[head_ctrl].head.x,-0.5,height))
        eye_root_head = eye_root_offset
        eye_root_tail = eye_root_offset+Vector((0,0,0.05))
        eye_root = universal_modules.make_bone(edit_bones,"EyeRoot",f"{rigbones.Head}_CTRL",head=eye_root_head,tail = eye_root_tail)
        eyebones["Root"] = eye_root
        universal_modules.assign_bone_to_collection(arm,"CTRL Middle",eye_root)
    for eye,bone in eyelist.items():
        
        if bone:
            edit_bones = universal_modules.set_scene_mode(arm,'EDIT')
            eyectrloffset = Vector((edit_bones[bone].head.x,eye_root_offset.y,edit_bones[bone].head.z))
                    
            eye_ctrl_head = eyectrloffset
            eye_ctrl_tail = eye_ctrl_head +Vector((0,0,0.05))
            
            
            eyectrl = universal_modules.make_bone(edit_bones,f"{bone}_CTRL",eye_root,head = eye_ctrl_head,tail = eye_ctrl_tail)
            fixedy = edit_bones[bone].head.y-edit_bones[bone].length
            alingedtail = Vector((edit_bones[bone].head.x,fixedy,edit_bones[bone].head.z))
            mch_point = universal_modules.duplicate_bone(edit_bones,bone,f"{bone}_MCH_Point",tail = alingedtail,parent = edit_bones[head_ctrl],use_deform = False)
        
            pose_bones = universal_modules.set_scene_mode(arm,'POSE')
            
            universal_modules.add_constraint(pose_bones,bone,'COPY_ROTATION',target = arm,subtarget =mch_point,name = "Gen Copy Rotation",target_space = 'LOCAL_OWNER_ORIENT',owner_space = 'LOCAL' )
        
            universal_modules.add_constraint(pose_bones,mch_point,'DAMPED_TRACK',target = arm,subtarget =eyectrl )
            eyebones[eye] = [eyectrl,mch_point]
            universal_modules.assign_bone_to_collection(arm,"MCH",mch_point)
            
            eyectrl_collection = universal_modules.assign_bone_to_collection(arm,f"CTRL {eye}",eyectrl)
            universal_modules.parent_collection(arm,eyectrl_collection.name,"CTRL")
            eyectrl_collection["generated"] = "main_generation"

    
        
    
    return eyebones
def clean_up(arm,tag):
    edit_bones = universal_modules.set_scene_mode(arm,'EDIT')
    for bone in edit_bones:
                if bone.get("generated") == tag:
                    arm.data.edit_bones.remove(bone)
    pose_bones = universal_modules.set_scene_mode(arm,'POSE')
    cols = arm.data.collections_all
    for bone in pose_bones:
        for con in list(bone.constraints):
            if con.name.startswith("Gen"):
                bone.constraints.remove(con)
        arm.data.bones[bone.name].hide = False
    names = [c.name for c in cols if c.get("generated")]
    for name in names:
        arm.data.collections.remove(cols[name])
    universal_modules.set_scene_mode(arm,'OBJECT')

