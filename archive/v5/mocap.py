from bvh import Bvh
import numpy as np
from scipy.spatial.transform import Rotation
b=Bvh(open("walk1.bvh").read())
data=np.array(b.frames,float)
pos={};rot={}
for j in b.get_joints_names():
 p=b.joint_parent(j); idx=b.get_joint_channels_index(j)
 if p is None:pos[j]=data[:,:3];idx+=3
 else:
  p=p.name
  pos[j]=pos[p]+rot[p].apply(b.joint_offset(j))
 r=Rotation.from_euler('ZYX',data[:,idx:idx+3],degrees=True)
 rot[j]=rot[p]*r if j!='Hips' else r
for j in ['Hips','Head','Neck','RightArm','RightHand','LeftHand']:
 print(j,pos[j][60],pos[j][110])
np.savez('take.npz',**pos)
