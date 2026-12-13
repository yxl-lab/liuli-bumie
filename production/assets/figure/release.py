"""Restrict wrist swing as the two palms retreat. The opening fingers
inherit the corrected hand transforms. No changes to the brick or sleeves.
"""
def release(sc,i):
    if i!=3:return
    from math import degrees,tanh
    from mathutils import Matrix,Quaternion
    rig=next(o for o in sc.objects if o.type=='ARMATURE' and o.name.startswith('琉璃工匠'))
    if rig.get('release4'):return
    old=sc.frame_current
    def smooth(z):
        z=max(0.,min(1.,z))
        return z*z*(3.-2.*z)
    samples=[]
    for f in range(915,1034,2):
        sc.frame_set(f)
        for k in 'LR':
            h=rig.pose.bones['hand.'+k]
            fore=rig.pose.bones['fore.'+k]
            angle=degrees(h.vector.angle(fore.vector))
            p=smooth((f-915.)/19.)*smooth((1033.-f)/33.)
            a=max(0.,angle-18.)
            loss=(a-16.*tanh(a/16.))*p
            q=Quaternion().slerp(h.vector.rotation_difference(fore.vector),loss/angle)
            M=q.to_matrix().to_4x4() @ h.matrix
            M.translation=h.head
            b=h.bone
            basis=b.convert_local_to_pose(M,b.matrix_local,parent_matrix=fore.matrix,parent_matrix_local=fore.bone.matrix_local,invert=True)
            corrected=basis.to_quaternion()
            if h.rotation_quaternion.dot(corrected)<0:corrected.negate()
            samples.append((f,h.name,corrected))
    for f,k,q in samples:
        h=rig.pose.bones[k]
        h.rotation_quaternion=q
        h.keyframe_insert(data_path='rotation_quaternion',frame=f,group=k)
    rig['release4']=True
    sc.frame_set(old)
