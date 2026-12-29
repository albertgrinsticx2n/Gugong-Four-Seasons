import os,sys,wave,math
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
from scipy.signal import butter,sosfilt,resample_poly
from scipy.io.wavfile import read,write
from pathlib import Path
src=Path(__file__).resolve().parent/'sound'
fs=48000
def src_audio(s):
    file=next(src.glob('music-%ds*.wav'%s))
    rate,a=read(file)
    assert rate==fs and len(a)==int(fs*s)
    return a.astype('f')*(1./32768.)
def gain(db):return 10.**(db/20.)
def db(a):return 20*np.log10(np.maximum(1.e-8,a))
def taper(a,l,r):
    l=max(1,min(len(a),round(l*fs)))
    r=max(1,min(len(a),round(r*fs)))
    a[:l]*=np.sin(np.linspace(0,np.pi/2,l))[:,None]**2
    a[-r:]*=np.cos(np.linspace(0,np.pi/2,r))[:,None]**2
    return a
def filter_sound(a,lo,hi):
    if lo:a=sosfilt(butter(2,lo,btype='highpass',fs=fs,output='sos'),a,axis=0)
    if hi:a=sosfilt(butter(2,hi,btype='lowpass',fs=fs,output='sos'),a,axis=0)
    return a.astype('f')
score=src_audio(116)
score[round(fs*115.36):]=0.
taper(score[:round(fs*115.36)],.06,2.63)
# Preserve the accent of the cymbal at sunset, raise the low opening and the quieter throne-room colour.
for a,b,u,v in [(0,6.,3.75,2.84),(6.,12.,2.84,0),(33.,38.,0,1.9),(38.,42.,1.9,.96),(42.,49.,.96,.0)]:
    x=score[round(a*fs):round(b*fs)];x*=gain(np.linspace(u,v,len(x),dtype='f'))[:,None]
fx=src_audio(38);leaf=src_audio(13)
out=np.zeros_like(score,dtype='f')
def cue(dest,srcp,a,b,peak,fadein=.36,fadeout=.57,pan=(0.,0.),speed=100,lo=85,hi=11800,verb=0):
    clip=srcp[round(a*fs):round(b*fs)]
    if speed!=100:clip=resample_poly(clip,100,speed,axis=0)
    clip=filter_sound(clip,lo,hi)
    aft=round(dest*fs)
    clip=taper(clip[:len(out)-aft],fadein,fadeout)
    pan=np.linspace(*pan,len(clip),dtype='f')
    clip[:,0]*=np.sqrt(1.-pan)
    clip[:,1]*=np.sqrt(1.+pan)
    # Normalise to the strongest 75 millisecond slice. Restrain incidental close-mic peaks.
    h=3600
    lev=db(np.sqrt((clip[:len(clip)//h*h].reshape(-1,h*2)**2).mean(1).max()))
    base=gain(peak-lev)
    clip*=min(base,gain(peak+13.7)/max(1.e-7,abs(clip).max()))
    out[aft:aft+len(clip)]+=clip
    if verb:
        for j,(gap,level) in enumerate([(.031,.19),(.048,.176),(.094,.163),(.136,.091),(.175,.076),(.254,.051),(.343,.033),(.435,.02)]):
            start=aft+round(gap*fs)
            c=filter_sound(clip[:,::-1]if j%2 else clip,None,4900/(1+j*.29))
            out[start:start+len(c)]+=c[:len(out)-start]*(level*verb*(-1. if j%3==0 else 1.))
def slip(t,side,level,v=100,strong=False,echo=.25,hi=7410):
    a,b,center=(17.42,19.18,18.28)if strong else (15.06,17.39,16.50)
    cue(t-(center-a)*100/v,fx,a,b,level-(6.8 if t>85 or t<8 else 5.1),.28,.36,(side,-side),v,92,min(hi,4680),echo)
def wind(t,lvl,v,p=(0.,0.),hi=5800):
    cue(t,fx,30.21,37.93,lvl,.82,1.42,p,v,96,hi)
cue(0.,fx,.08,7.61,-42.1,.19,1.12,(-.26,.32),104,420,11700)
cue(.0,leaf,.03,4.87,-45.3,.08,1.95,(.05,.44),96)
wind(1.39,-49.3,87,(-.21,.29))
slip(3.68,.58,-43.,119)
wind(6.69,-43.6,105,(.21,-.1))
slip(11.56,-.49,-35.6,78,True,1.55,4448)
slip(12.55,.44,-43.6,134,False,.46)
cue(13.38,fx,22.82,29.93,-37.9,1.1,1.43,(.43,-.58),107,120,12000,.39)
cue(14.81,fx,4.54,7.52,-39.,.53,.62,(-.54,.63),123,880)
slip(16.47,.67,-38.3,146)
slip(21.95,-.28,-37.2,84,True,1.1,5308)
wind(22.58,-42.3,86,(-.33,.45))
slip(31.74,-.42,-41.,94,False,.26)
slip(35.92,-.42,-38.4,70,True,1.08,3938)
slip(43.14,.28,-50.8,67,False,1.19,2664)
slip(49.74,.61,-40.8,92,False,1.2)
cue(50.55,leaf,0.,7.54,-41.8,.33,2.,(-.47,.21),88,141,10013)
wind(53.6,-43.2,99,(.41,-.39))
slip(59.93,.36,-37.,91,True,.52,5393)
wind(61.1,-44.1,94)
cue(66.4,leaf,0.,5.6,-37.,.17,.68,(.7,-.13),90,163)
slip(69.82,.36,-36.3,147,True,.72)
cue(69.72,leaf,1.93,8.3,-39.7,.38,1.74,(.2,-.35),115)
slip(73.18,-.59,-41.1,128,False,.33)
cue(75.87,leaf,0.,7.4,-32.2,.24,2.01,(-.21,.41),80,193,10930)
wind(76.57,-41.5,86,(.51,-.43))
wind(83.65,-43.8,78,(-.36,.21))
slip(91.66,.21,-43.8,85,False,.92,3920)
wind(92.36,-51.3,90,(.17,-.16),3421)
slip(101.05,-.42,-43.,77,False,.36,4367)
wind(101.06,-40.,108,(-.27,.16))
wind(106.11,-45.7,76,(.24,-.16),3938)
taper(out,.17,2.41)
final=(score+out)*gain(4.08)
print('sample peak / RMS / FX peak',float(db(abs(final).max())),float(db(np.sqrt(np.mean(final**2)))),float(db(abs(out).max())))
if abs(final).max()>.872:final*=.87/abs(final).max()
assert len(final)==116*48000 and np.all(np.isfinite(final))
write(src/'mixfilm.wav',fs,final.astype('float32'))
