import bpy
s=bpy.context.scene
nt=bpy.data.node_groups.new('空','CompositorNodeTree')
s.compositing_node_group=nt
s.view_layers[0].use_pass_z=True;s.view_layers[0].use_pass_mist=True
for name in ['CompositorNodeRLayers','ShaderNodeMix','CompositorNodeGlare','ShaderNodeMath','CompositorNodeLensdist','CompositorNodeEllipseMask','CompositorNodeBlur','CompositorNodeMapRange','ShaderNodeMapRange']:
    try:
        a=nt.nodes.new(name)
        if name=='ShaderNodeMix':a.data_type='RGBA'
        if name=='CompositorNodeGlare':
            print('G',[(x.name,str(x.default_value)) for x in a.inputs])
            a.inputs['Type'].default_value='FOG_GLOW'
        print(name,[x.name for x in a.inputs if x.enabled],[x.name for x in a.outputs if x.enabled])
        if name=='CompositorNodeGlare':print([(x.name,str(x.default_value))for x in a.inputs if x.enabled])
    except Exception as e:print('ERROR',str(e))
print('L',[(i.name,i.type,round(i.energy),[round(c,2)for c in i.color])for i in bpy.data.lights][:2])
