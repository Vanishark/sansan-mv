"""Original ink plates for railway crossing, schoolroom, and a moving train."""
import cv2 as cv, numpy as np
def drawings():
    art=[]
    def line(a,b,w=3,v=255):cv.line(pic,a,b,v,w,cv.LINE_AA)
    def box(x,y,w,h,v=255):cv.rectangle(pic,(x,y),(x+w,y+h),v,-1)
    def poly(q,v=255):cv.fillPoly(pic,[np.array(q,dtype=np.int32)],v,cv.LINE_AA)
    def circle(x,y,r,v=255):cv.circle(pic,(x,y),r,v,-1,cv.LINE_AA)
    pic=np.zeros((1350,2400),'uint8')
    # Classroom glazing, perspective floor and long afternoon shadows.
    box(0,0,2400,178);box(0,885,2400,465,164)
    box(0,880,2400,34);box(0,909,2400,16,206)
    for x in range(70,2400,410):
        box(x,168,32,724);box(x+39,168,5,724)
        poly([(x,908),(x+32,908),(x-516,1350),(x-670,1350)],226)
    for x in range(160,2400,206):line((x,928),(int((x-1200)*2.6+810),1350),2,211)
    for y in [937,956,982,1016,1062,1133,1230]:line((0,y),(2400,y),3,203)
    for y,w in [(188,5),(349,18),(373,4),(814,6)]:box(0,y,2400,w)
    for x in range(268,2400,410):box(x,350,8,535);box(x+12,350,3,535)
    art.append(pic)
    pic=np.zeros_like(pic)
    # Desks in three rows with open frames and chair backs.
    for row in range(3):
        for col in range(-1,7):
            sc=[.57,.88,1.42][row]
            ox=round(1240+(col-2.7)*sc*523);oy=[916,1027,1262][row]
            def pt(x,y):return round(ox+x*sc),round(oy+y*sc)
            def stroke(a,b,w=11):line(pt(*a),pt(*b),round(w*sc))
            def quad(q):poly([pt(x,y) for x,y in q])
            for x in (-148,114):
                stroke((x,-105),(x-20,181));stroke((x+58,-137),(x+61,134))
                stroke((x-22,176),(x+66,131))
            quad([(-181,-116),(165,-116),(222,-158),(-120,-158)])
            quad([(-181,-118),(165,-118),(165,-64),(-181,-64)])
            stroke((-180,-111),(162,-111),19)
            for x in (-141,53):
                stroke((x,-232),(x+32,242));stroke((x+68,34),(x+89,182))
            quad([(-162,-238),(77,-238),(79,-161),(-158,-161)])
            quad([(-145,48),(102,48),(151,14),(-103,14)])
    art.append(pic)
    pic=np.zeros_like(pic)
    # Rail crossing with striped crossbuck and signal hoods.
    for x,y,k in [(535,446,1),(2025,765,.47)]:
        def pt(a,b):return round(x+a*k),round(y+b*k)
        def draw(a,b,w,v=255):line(pt(*a),pt(*b),max(1,round(w*k)),v)
        draw((0,-140),(0,1570),42)
        for d in (-1,1):
            draw((-138,d*114),(138,-d*114),42)
            for j in range(-2,3):
                draw((j*60-11,(j*60-11)*-d*114/138),(j*60+11,(j*60+11)*-d*114/138),32,149)
            draw((0,146),(103*d,146),29)
            circle(*pt(96*d,142),round(73*k))
            circle(*pt(96*d,142),round(50*k),82 if d<0 else 204)
            draw((94*d-30,82),(94*d+36,82),35)
        for j in range(6): draw((0,279+109*j),(0,333+109*j),39,150)
        draw((-60,556),(60,556),103)
        draw((0,537),(190,1410),24)
    for y in [1080,1154,1206]:line((0,y),(2399,y-48),12)
    for x in range(0,2400,189):line((x,1075-x//50),(x,1350),24)
    art.append(pic)
    pic=np.zeros_like(pic)
    # Elevated city line.
    for x in range(0,2400,600):
        box(x+3,648,594,328,218)
        box(x+98,620,153,27,202);box(x+324,618,160,30,202)
        box(x,788,601,31,87)
        for xx in (x+18,x+240,x+436):
            box(xx,683,123,96,43);box(xx+59,683,5,96)
            box(xx+2,684,117,9,147)
        box(x+154,676,73,274,245);box(x+164,696,53,99,60)
        box(x+377,676,48,274);box(x+383,696,36,97,60)
        box(x+7,930,591,61);box(x+84,973,167,38);box(x+425,974,138,36)
        for xx in (x+100,x+196,x+447,x+543):circle(xx,1000,30)
    art.append(pic)
    return np.dstack(art)
