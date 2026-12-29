from job import *
# Boundaries describe memory-efficient render passes on one unbroken trajectory
PARTS_TIMES=[0,12.1,22.63,35.47,47+1/3,60+1/60,69.98,74.14,92.49,100.39,108.3,116.]
NAMES=['春明午门','金水晴虹','太和丹陛','金殿仰观','三殿秋声','凌空入苑','长街银杏','霞染金阙','庭院初雪','灯照西苑','万家灯火']
def bounds(j):
    if j<0:return 1,6960
    return round(PARTS_TIMES[j]*60)+1,round(PARTS_TIMES[j+1]*60)
def valid(j,k):
    if j<0:return k[0]!='D' or not k.startswith(('DT','DE','DB','DW','DG','DS'))
    a=k[0];b=k[1:]
    if a=='G':
        return j in (0,1)or(j==2 and b in ['03','04'])
    if a=='T':
        return j in (2,3,4)or j==1 and b in ('13','14') or j in (1,10)and b in ['01','02','03','04','05','06','15','16','17','18','19','20','22']
    if a=='B':
        return j in (4,5,10)and b not in ['08','09','23','13']
    if a=='Z':return j in (1,2,3,4,5,10)
    if a=='E':
        return j in (5,6) or j==7 and b in ('02','03','05','06','07')
    if a=='W':return j in (7,8,9,10)
    if a=='A':
        if j==0:return b in ('11','19','01','02')
        if j in (1,2,3):return b in ('11','12','14','15','16','18','19','01','02')
        if j==4:return b in ('11','12','13','14','15','16','18','19')
        if j==5:return True
        if j==6:return b in ('12','13','14','15','18','01')
        if j==7:return True
        if j==8:return b in ('12','14','13','16','17','01')
        return True
    if a=='D':
        if b.startswith('T'):return j==0
        if b.startswith('B'):return j in (2,3)
        if b.startswith('E'):return j in (2,4,8,9,10)
        if b.startswith('W'):return j in (2,4,5,6)
        if b.startswith('G'):return False
        if b.startswith('S'):return j in (0,1,2,4,5,6,7,9,10)
        if b in ('01','02','03','04','05','06'):
            if j in (0,1,3):return b in ('01','02','06')
            if j==2:return b in ('01','02','03','04')
            if j in (4,5,6,7):return b!='06'
            if j==8:return b in ('01','02','04')
            return b!='06'
        return True
    if a=='L':
        if b=='M1':return j in (1,2)
        if b=='X1':return j in (7,8,9,10)
        if b=='Y2':return j in (4,5,6,7)
        if b=='11':return j in (7,8,9,10)
        if b=='12':return j in (1,2,3,4,5,10)
        if b=='13':return j in (1,2,3,4,5,6,7,8,9,10)
        if b=='14':return j in (0,1,2)
        if b=='15':return j in (7,8,9,10)
        if b.startswith('P'):return j==0
        if b.startswith('Y'):return j in (4,5,6,7,9,10)
        if b.startswith('X'):return j in (7,8,9,10)
        return True
    if a!='S':return False
    if b in ('01','06','21','30','31','05'):return True
    if b in ('02','35','37'):return j not in (1,3,8)
    if b in ('03','22','34'):return j<=2
    if b=='10':return j in (1,2,3,4,5,10)
    if b=='36B':return j in (1,2,3,4,5,10)
    if b in ('36DS','36CS','36AS'):return j in (1,2,10)and (j!=10 or b!='36CS')
    if b in ('36DM','36CM'):return j in (1,2,3,4,10)and(j!=10 or b!='36CM')
    if b in ('36AN','36DN','36CN'):return j in (4,5,10)and(j!=10 or b!='36CN')
    if b in ('32S','33S'):return j in (0,1,2,3,4,5,9,10)
    if b in ('32N','33N'):return j>=4
    if b in ('39','38'):return j>=4
    if b in ('11','12','13','14','15','16','17','18','19'):return valid(j,'A'+b)
    if b.startswith('4'):
        if j==0:return ('南苑' in b and (b[:2] in ('41','42')or b[:2]=='43' and b[-1]!='花'))
        if j in (4,5):return ('中段'in b or '东路'in b)and b[:2]in ('40','42')
        if j==6:return '东路' in b and b[:2] in ('40','42')
        if j==7:return ('御苑'in b or '西路' in b)and b[:2] in ('40','42')
        if j in (9,10):return (b[:2]=='40'and '南苑' not in b) or (b[:2]=='42' and '枝' in b)
    return False
