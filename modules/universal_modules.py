import bpy #type:ignore

def make_bone(edit_bones,name,parent ="",bone_tag = None,**bone_properties):
   
   
  bone = edit_bones.new(name)
  
  for key,value in bone_properties.items():
      setattr(bone,key,value)
  if parent != "":
    bone.parent = edit_bones[parent]
  if bone_tag:
     bone["generated"] = bone_tag

  return bone.name

def duplicate_bone(edit_bones,duplicated_bone,name,**bone_properties):
   bone = edit_bones.new(name)
   bone.head = edit_bones[duplicated_bone].head
   bone.tail = edit_bones[duplicated_bone].tail
   bone.parent = edit_bones[bone.name].parent
   bone.roll = edit_bones[duplicated_bone].roll
   

   for key,value in bone_properties.items():
      setattr(bone,key,value)
     
   return bone.name

def duplicate_bone_chain(edit_bones,bone_chain,parent = None,prefix = "",suffix = "",isdeform = False):
  new_bone_chain = []
  
  for bone in bone_chain:
        if bone != "":
            new_name = bone
            
            
            
            # This creates a list of only the parts that aren't empty, then joins them
            new_name = "".join([p for p in [prefix, new_name, suffix] if p != ""])
            
            newBone = duplicate_bone(edit_bones,bone,new_name)
            edit_bones[newBone].use_deform = isdeform

            
            new_bone_chain.append(newBone)

  
  parent_chain(edit_bones,new_bone_chain,parent)
  return new_bone_chain

def parent_bone(edit_bones,selectedbone,parent = None):
  
  bone = edit_bones[selectedbone]
  if parent:
    bone.parent = edit_bones[parent]
    

def parent_bones(edit_bones,bone_chain,parent =None):
   for bone in bone_chain:
      if parent:
        parent_bone(edit_bones,bone,parent)

def parent_chain(edit_bones,chainList,parent=None,start = None,end=None):
  start_bone_index = 0
  end_bone_index = len(chainList) +1
  if start:
    start_bone_index = find_bone_in_list_index(edit_bones,chainList,start)
  if end:
    end_bone_index =   find_bone_in_list_index(edit_bones,chainList,end) +1
  newchainList = chainList[start_bone_index:end_bone_index]
  previousbone = parent
  
  for bonename in newchainList:
    bone = edit_bones[bonename]
    if previousbone:
      bone.parent = edit_bones[previousbone]
    previousbone = bone.name
  return newchainList

def find_bone_in_list_index(edit_bones,bonechain,findbone):
  boneindex = bonechain.index(edit_bones[findbone].name)
  return boneindex

def find_bone(bonechain,findbone):
  boneindex = bonechain.index(findbone)
  return bonechain[boneindex]

def set_scene_mode(arm,newmode,return_previous_mode = False):

  previous_mode = arm.mode
  bones = arm.data
  bpy.ops.object.mode_set(mode=newmode)
  if newmode == 'EDIT':
    bones = arm.data.edit_bones
  elif newmode == 'POSE':
    bones = arm.pose.bones
  if return_previous_mode:
    return previous_mode, bones
  if bones:
    return bones
def hide_bone(arm,bone):
    return_mode,_ = set_scene_mode(arm,'POSE',True)
    pb = arm.data.bones[bone]
    pb.hide = True
    set_scene_mode(arm,return_mode)
    
def hide_bones(arm,bone_list):
  return_mode,_ = set_scene_mode(arm,'POSE',True)
  
  for bone in bone_list:
    pb = arm.data.bones[bone]
    pb.hide = True
  set_scene_mode(arm,return_mode)

def add_constraint(pose_bone,selected_bone,constraint_type,**kwargs):
  constraint = pose_bone[selected_bone].constraints.new(constraint_type)
  for key,value in kwargs.items():
    setattr(constraint,key,value)
  return constraint

def add_constraints(pose_bones,bone_list,constraint_type,subtarget_list,**kwargs):
   constraint_bones = []
   for bones,subtargets in zip(bone_list,subtarget_list):
        constraint_bones.append(add_constraint(pose_bones,bones,constraint_type,subtarget = subtargets,**kwargs))

   return constraint_bones
def add_drivers(driven_objects,propertyname,varible,expression= "var",index=-1):
   for driven_object in driven_objects:
      add_driver(driven_object,propertyname,varible,expression,index)

def add_driver(driven_object,propertyname,varible,expression = "var",index = -1):
  driver = driven_object.driver_add(propertyname,index).driver
  var = driver.variables.new()
  var.type = varible["type"]

  for i,settings in enumerate(varible["targets"]):
    for key,value in settings.items():
        setattr(var.targets[i],key,value)

  driver.expression = expression
      
def var_prop_source(obj,watched_object_path):
   return {"type":'SINGLE_PROP',
           "targets":[{"id":obj,"data_path":watched_object_path}]}

def add_custom_property(pose_bones,target_bone,prop_name,value=0.0,is_library_overridable = True,**ui_settings):
   prop_bone = pose_bones[target_bone]
   prop_bone[prop_name] = value

   ui = prop_bone.id_properties_ui(prop_name)
   ui.update(**ui_settings)
   prop_bone.property_overridable_library_set(f'["{prop_name}"]',is_library_overridable)
   return prop_bone.path_from_id(f'["{prop_name}"]')
def get_custom_property_path(pose_bones,target_bone,prop_name):
   return pose_bones[target_bone].path_from_id(f'["{prop_name}"]',)
   
def apply_prop_settings(target_obj,settings):
    for key,value in settings.items():
      
      setattr(target_obj,key,value)

def tag_bones(arm,bone_list,tag):
  edit_bones = set_scene_mode(arm,'EDIT')
  flattened_list = flatten_bone_list(bone_list)
  for bone in flattened_list:
    
    edit_bones[bone]["generated"] = tag

def flatten_bone_list(bone_list):
    new_bone_list = []
    if isinstance(bone_list,dict):
        for value in bone_list.values():
            new_bone_list.extend(flatten_bone_list(value))

    elif isinstance(bone_list,(list,tuple)):
        for value in bone_list:
            new_bone_list.extend(flatten_bone_list(value))

    else:
        new_bone_list.append(bone_list)
    
    return new_bone_list

def get_collection(arm,collection_name):
  collection = arm.data.collections_all.get(collection_name)
  return collection
def hide_collection(arm,collection_name):
  collection = arm.data.collections_all[collection_name]
  collection.is_visible = False
  
  
   
def create_collection(arm,collection_name,parent_collection = None):
  collection = get_collection(arm,collection_name)
  if not collection:
    collection = arm.data.collections.new(collection_name)
    collection.parent = parent_collection
  return collection

def assign_bone_to_collection(arm,collection_name,bone_name):
  set_scene_mode(arm,'POSE')
  bone = arm.data.bones.get(bone_name)
  if bone:
    collection = create_collection(arm,collection_name)
    collection.assign(bone)
    return collection

def parent_collection(arm,collection_name,parent_collection):
  collection = get_collection(arm,collection_name)
  collection_parent = get_collection(arm,parent_collection)
  if not collection:
     collection = create_collection(arm,collection_name)
  if not collection_parent:
     collection_parent = create_collection(arm,parent_collection)
     
  collection.parent = collection_parent

def parent_collections(arm,collection_list,collection_parent):
  for collection_name in collection_list:
    parent_collection(arm,collection_name,collection_parent)

def assign_bones_to_collection(arm,collection_name,bone_list):
  collection = get_collection(arm,collection_name)
  
  if not collection:
     collection = create_collection(arm,collection_name)
  for bone_name in bone_list:
    
    bone = arm.data.bones.get(bone_name)
    
    collection.assign(bone)
  return collection
      
   