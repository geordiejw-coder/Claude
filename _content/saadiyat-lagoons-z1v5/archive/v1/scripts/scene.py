"""Assemble the villa into Blender: python scene.py build  ->  WORK/villa.blend (no light solution yet)"""
import bpy, sys, os, math, time, numpy as np, mathutils
from plan import *
import build_materials, build_shell, build_garden, build_furniture, animate_camera
from lib import Model
BLEND=os.path.join(WORK,'villa.blend');FINAL=os.path.join(WORK,'villa_lit.blend')

def model():
    M=Model();build_shell.build(M);build_furniture.build(M);build_garden.build(M);build_garden.qa_no_pool(M);print('grounded items',build_furniture.qa_grounded());return M
def to_mesh(name,a):
    V=np.concatenate(a.V).astype(np.float32);N=np.concatenate(a.N).astype(np.float32);UV=np.concatenate(a.UV).astype(np.float32)
    Q=np.concatenate(a.Q).astype(np.int32) if a.Q else np.zeros((0,4),np.int32);T=np.concatenate(a.T).astype(np.int32) if a.T else np.zeros((0,3),np.int32)
    me=bpy.data.meshes.new(name);li=np.concatenate([Q.ravel(),T.ravel()]);ls=np.concatenate([np.arange(len(Q))*4,len(Q)*4+np.arange(len(T))*3]).astype(np.int32)
    me.vertices.add(len(V));me.vertices.foreach_set('co',V.ravel());me.loops.add(len(li));me.loops.foreach_set('vertex_index',li);me.polygons.add(len(ls));me.polygons.foreach_set('loop_start',ls)
    uv=me.uv_layers.new(name='UV');uv.data.foreach_set('uv',UV[li].ravel());me.update(calc_edges=True)
    me.polygons.foreach_set('use_smooth',np.ones(len(ls),bool))
    me.normals_split_custom_set_from_vertices(N)
    return me
def world_and_sun(s):
    w=bpy.data.worlds.new('sky');s.world=w;w.use_nodes=True;t=w.node_tree;t.nodes.clear();L=t.links.new
    o=t.nodes.new('ShaderNodeOutputWorld');b=t.nodes.new('ShaderNodeBackground');k=t.nodes.new('ShaderNodeTexSky');k.sky_type='MULTIPLE_SCATTERING';k.sun_disc=False;k.sun_elevation=math.radians(SUN_ELEV)
    # sky azimuth: Blender measures clockwise from +Y
    k.sun_rotation=math.radians(-(90-SUN_AZ_N_OF_W));k.air_density=1.;k.aerosol_density=1.6;k.ozone_density=1.2
    b.inputs['Strength'].default_value=.10;L(k.outputs[0],b.inputs[0]);L(b.outputs[0],o.inputs[0]);w.cycles.sampling_method='AUTOMATIC'
    a=math.radians(SUN_AZ_N_OF_W);e=math.radians(SUN_ELEV);d=mathutils.Vector((math.cos(a)*math.cos(e),-math.sin(a)*math.cos(e),-math.sin(e)))
    l=bpy.data.lights.new('sun','SUN');l.energy=5.;l.angle=math.radians(.9);l.color=(1.,.845,.68);ob=bpy.data.objects.new('sun',l);ob.rotation_euler=d.to_track_quat('-Z','Y').to_euler();s.collection.objects.link(ob)
def downlights(s):
    for i,(x,y,z,p) in enumerate(build_shell.LIGHTS):
        l=bpy.data.lights.new(f'down{i}','SPOT');l.energy=9.*p;l.color=(1.,.76,.52);l.spot_size=math.radians(84);l.spot_blend=.8;l.shadow_soft_size=.035;o=bpy.data.objects.new(l.name,l);o.location=(x,y,z);s.collection.objects.link(o)
def build():
    t=time.time();bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';M=model();print('model',time.time()-t)
    mats=build_materials.build(bpy);tot=0
    np.savez(os.path.join(WORK,'probes.npz'),P=np.concatenate(M.PP).astype(np.float32),N=np.concatenate(M.PN).astype(np.float32),names=np.array(list(M.m)),**{'a_'+k:np.concatenate(a.pid).astype(np.int32) for k,a in M.m.items()},**{'b_'+k:np.concatenate(a.pid2).astype(np.int32) for k,a in M.m.items()})
    for k,a in M.m.items():
        me=to_mesh(k,a);me.materials.append(mats[k]);o=bpy.data.objects.new(k,me);s.collection.objects.link(o);tot+=len(me.vertices)
    world_and_sun(s);downlights(s)
    c=bpy.data.cameras.new('cam');c.sensor_fit='VERTICAL';c.sensor_height=36;c.sensor_width=20.25;c.lens=24;c.clip_start=.03;c.clip_end=400;c.dof.use_dof=True;c.dof.aperture_fstop=4;c.dof.focus_distance=4.;o=bpy.data.objects.new('cam',c);s.collection.objects.link(o);s.camera=o
    bpy.ops.wm.save_as_mainfile(filepath=BLEND,compress=False);print('verts',tot,'probes',M.np,'objects',len(M.m),'t',time.time()-t)
if __name__=='__main__':build()
