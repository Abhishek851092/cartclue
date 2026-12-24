import warp as wp,numpy as np
wp.init()
@wp.kernel
def solve(q:wp.array(dtype=float),v:wp.array(dtype=float),out:wp.array(dtype=float),drive:float):
 i=wp.tid()
 h=i//48
 j=i%48
 if h>0 and h<44:
  s=float(h)/44.
  angle=float(j)*0.1308997
  force=drive*wp.sin(s*13.+angle*3.)*wp.sin(s*3.14159)
  lap=q[i-48]+q[i+48]+q[h*48+(j+1)%48]+q[h*48+(j+47)%48]-4.*q[i]
  v[i]=v[i]*0.945+(force-390.*q[i]+720.*lap)/192.
  out[i]=wp.clamp(q[i]+v[i]/192.,-0.009,0.009)
q,v,u=[wp.zeros(2160,dtype=float,device='cpu') for i in range(3)]
frames=[]
for j in range(156*8):
 t=8.5+j/192
 f=sum(5*np.exp(-((t-x)/.063)**2) for x in [9.43,9.91,10.25,10.53,11.53,12.88,13.34])+1.2*np.sin(t*10)
 wp.launch(solve,2160,[q,v,u,float(f)],device='cpu')
 u,q=q,u
 if j%8==0:frames.append(q.numpy().copy().reshape(45,48))
print(np.std(frames));np.save('cloth6',frames)
