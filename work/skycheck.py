import cv2,numpy as np,glob,os,json
out={}
sheets=[]
for n in glob.glob('sky/*.hdr'):
    a=cv2.imread(n,-1)[:,:,::-1];h,w=a.shape[:2]; l=a.mean(2); y,x=np.unravel_index(l.argmax(),l.shape)
    nm=os.path.basename(n).replace('_puresky','').split('_4k')[0]
    az=(.5-x/w)*360; el=(.5-y/h)*180
    v=[float(u) for u in np.quantile(l[:h//2:6,::6],[.02,.25,.5,.75,.95,.99,.999])]
    print(nm,'az,el',round(az,2),round(el,2),'Y',round(l.max()), np.round(v,3))
    out[nm]=dict(az=az,el=el,quant=v,pk=float(l.max()),rgb=[float(q)for q in a[y,x]])
    b=cv2.resize(a,(1024,512),interpolation=cv2.INTER_AREA)[:256,:,::-1]*(.37/v[2]);b=(np.minimum(1,(b/(1+b))**.5)*255).astype('uint8')
    cv2.putText(b,nm,(15,20),cv2.FONT_HERSHEY_PLAIN,1.2,(255,255,255),1,cv2.LINE_AA)
    sheets.append(b)
json.dump(out,open('sky.json','w'))
cv2.imwrite('skyref.jpg',cv2.resize(np.vstack(sheets),(760,190*len(sheets)),interpolation=3))
