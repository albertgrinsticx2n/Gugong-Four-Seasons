from filmlight import *
from mathutils import Quaternion
CUES=[(0,'春 · 花朝'),(4.38,'五凤楼'),(11.57,'时渡 · 午门券洞'),(13.19,'夏 · 雨霁'),(17.19,'内金水桥'),(21.94,'太和门'),(26.26,'大朝'),(31.5,'丹陛'),(36.66,'金殿 · 明间'),(41.1,'宝座与地屏'),(44.51,'蟠龙藻井'),(49.8,'东次间'),(51.5,'秋 · 露华'),(54.4,'中和殿'),(58.66,'保和殿'),(62.4,'乾清门外'),(69.86,'麟趾门'),(73.55,'东二长街'),(77.,'承乾宫'),(81.42,'霞映金瓦'),(87.88,'暮雪'),(92.15,'冬 · 体和殿'),(95.67,'储秀宫'),(99.55,'窗前'),(102.32,'万灯初上'),(110.94,'归于中轴')]
def camera(s,f1=1,f2=6960):
    a=np.load(ROOT/'flight.npy')
    a=a[(a[:,0]*60+1>=f1-3.01)&(a[:,0]*60+1<=f2+3.01)]
    o=s.camera;o.name='宫阙四时 · 飞行轨迹'
    qx=Quaternion
    rots=[]
    for t,x,y,z,hd,el,roll,lens in a:
        rot=qx((0,0,1),-radians(hd))@qx((1,0,0),pi*.5+radians(el))@qx((0,0,1),radians(roll))
        if rots and np.dot(rots[-1],rot)<0:rot.negate()
        rots.append(tuple(rot))
    frames=np.rint(a[:,0]*60)+1
    def setdata(id,data,name):
        for path in data:id.keyframe_insert(data_path=path,frame=frames[0])
        action=id.animation_data.action;slot=id.animation_data.action_slot
        action.name=name
        curves=action.layers[0].strips[0].channelbag(slot).fcurves
        for c in curves:
            v=data[c.data_path][:,c.array_index]
            pt=c.keyframe_points
            pt.add(len(v)-1)
            pt.foreach_set('co',np.c_[frames,v].astype(np.float32).ravel())
            pt.foreach_set('interpolation',np.ones(len(v),dtype=np.int32))
            c.update()
    setdata(o,{'location':a[:,1:4],'rotation_quaternion':np.array(rots)},'飞行轨迹 · 60 Hz')
    setdata(o.data,{'lens':a[:,7:8]},'呼吸变焦 · 60 Hz')
    cam=o.data
    cam.dof.use_dof=True
    cam.dof.aperture_blades=9;cam.dof.aperture_rotation=.19
    envelope(cam.dof,'aperture_fstop',[(0,1.8),(.69,2.2),(2.6,3.2),(6.,5.6),(33,5.6),(40,3.6),(48,4.0),(52,5.6),(86.5,5.6),(92.5,3.4),(102,3.95),(106,6.8)])
    envelope(cam.dof,'focus_distance',[(0,3.58),(.84,4.5),(1.5,7.95),(2.7,38.),(7,49.),(10.5,16.),(12.5,14.),(14.2,50.),(18,25.),(20.,29.),(22.,12.),(24.,45.),(27,76.),(30.,27.),(35.,17.),(37.,14.),(41.8,8.29),(42.9,7.98),(44.6,7.1),(46,7.11),(49,6.95),(51,11.),(53,22.),(55,10.54),(56,10.),(58,21.),(61,15.),(64,45.),(68,24.),(69.79,7.87),(73,15.9),(77.44,10.),(81.2,70.),(84.5,91.),(89,30.),(92,9.93),(95,12.04),(99.7,5.11),(101.4,6.64),(105,50.),(113,183.)])
    for t,nm in CUES:
        if f1<=frame(t)<=f2:s.timeline_markers.new(nm,frame=frame(t))
    s.frame_start=f1;s.frame_end=f2
    s.frame_set(f1)
    return o
def route_obj(s):
    a=np.load(ROOT/'flight.npy')[10:-11:3,1:4]
    cu=bpy.data.curves.new('飞行中心线 · 线路参考','CURVE')
    cu.dimensions='3D'
    sp=cu.splines.new('POLY')
    sp.points.add(len(a)-1);sp.points.foreach_set('co',np.c_[a,np.ones(len(a))].astype(np.float32).ravel())
    o=bpy.data.objects.new('飞行线路 · 仅供参考',cu)
    c=newcol('00 · 动线参考',s.collection);c.objects.link(o)
    o.hide_render=True;o.show_in_front=True
    o.color=(1.,.35,.04,1.)
    return o
