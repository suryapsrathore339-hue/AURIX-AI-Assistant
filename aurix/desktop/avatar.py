"""Lightweight original vector character and playback-timed captions."""
import math
from PySide6.QtCore import Qt, QTimer, QRectF, QElapsedTimer
from PySide6.QtGui import QPainter, QColor, QPen, QPainterPath, QLinearGradient, QRadialGradient
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QCheckBox

class Portrait(QWidget):
    def __init__(self):
        super().__init__(); self.setMinimumHeight(260); self.phase=0; self.speaking=False; self.mouth=0.0
    def paintEvent(self,event):
        p=QPainter(self); p.setRenderHint(QPainter.RenderHint.Antialiasing)
        def gradient(x,y,x2,y2,colors):
            g=QLinearGradient(x,y,x2,y2)
            for i,c in enumerate(colors): g.setColorAt(i/(len(colors)-1),QColor(c))
            return g
        def path(start, curves, brush, outline=None):
            q=QPainterPath(); q.moveTo(*start)
            for c in curves:
                if len(c)==6: q.cubicTo(*c)
                else: q.lineTo(*c)
            q.closeSubpath(); p.fillPath(q,brush if not isinstance(brush,str) else QColor(brush))
            if outline: p.strokePath(q,QPen(QColor(outline),.65))
        def ellipse(x,y,w,h,c):
            p.setPen(Qt.PenStyle.NoPen); p.setBrush(QColor(c) if isinstance(c,str) else c); p.drawEllipse(QRectF(x,y,w,h))
        def line(x,y,x2,y2,c,w=1):
            p.setPen(QPen(QColor(c),w)); p.drawLine(QRectF(x,y,x2-x,y2-y).topLeft(),QRectF(x,y,x2-x,y2-y).bottomRight())
        bg=QRadialGradient(self.width()/2,self.height()*.43,max(self.width()*.48,self.height()*.7)); bg.setColorAt(0,QColor('#28485b')); bg.setColorAt(1,QColor('#0a1421')); p.fillRect(self.rect(),bg)
        scale=min(self.width()/260,self.height()/260); p.translate(self.width()/2-130*scale,self.height()/2-130*scale); p.scale(scale,scale)
        p.setBrush(Qt.BrushStyle.NoBrush); p.setPen(QPen(QColor('#345969'),.7)); p.drawEllipse(QRectF(38,9,184,184)); p.drawEllipse(QRectF(31,2,198,198))
        p.translate(0,.7*math.sin(self.phase*.08))
        hair=gradient(65,20,195,210,['#303847','#111421','#272b3d','#101522'])
        skin=gradient(88,55,174,156,['#fce0c5','#e8b69e','#c88879'])
        path((75,95),[(62,36,91,13,130,13),(180,10,201,45,193,99),(184,147,211,193,187,238),(150,225),(75,238),(52,195,82,150,75,95)],hair)
        path((107,144),[(109,167,105,177,93,182),(130,210),(167,182),(153,173,151,158,153,144)],gradient(105,145,151,188,['#b97970','#edbba1','#d49a84']))
        path((23,260),[(29,218,44,196,91,181),(108,190,119,200,130,205),(143,198,154,189,169,181),(216,196,231,218,237,260)],gradient(40,188,212,260,['#3d526d','#17283f','#0e192b']))
        path((89,180),[(105,183),(130,205),(155,183),(171,180),(158,206),(130,223),(102,206)],gradient(90,180,170,220,['#f5d69a','#9e743e','#e8c583']))
        line(130,223,130,260,'#9b8056'); line(49,228,76,214,'#b59b6b'); line(184,214,211,228,'#b59b6b')
        path((84,70),[(85,37,111,29,130,29),(163,29,178,50,177,83),(177,110,169,132,153,147),(143,157,136,163,130,163),(119,163,107,151,99,142),(87,128,82,104,84,70)],skin)
        for x in (91,153):
            blush=QRadialGradient(x+8,119,13); blush.setColorAt(0,QColor(206,100,100,65)); blush.setColorAt(1,QColor(206,100,100,0)); ellipse(x-5,106,26,26,blush)
        path((78,94),[(65,53,89,20,127,20),(163,12,190,43,185,88),(171,75,157,53,153,42),(140,65,109,73,86,77),(85,94),(78,94)],hair)
        path((78,76),[(66,116,78,158,64,193),(87,180,98,159,92,139),(83,111,87,93,94,73)],hair)
        path((169,57),[(193,80,184,119,192,151),(196,173,202,188,190,206),(170,186,167,154,174,129),(180,102,173,80,169,57)],hair)
        for x in (91,99,108):
            q=QPainterPath(); q.moveTo(x,35); q.cubicTo(x-23,58,x-24,100,x-15,131); p.strokePath(q,QPen(QColor(108,125,150,75),.8))
        blink=self.phase%100 in (0,1,2)
        for x in (94,143):
            path((x,85),[(x+8,79,x+18,79,x+26,85),(x+17,83,x+9,83,x,85)],'#47313a')
            if blink:
                path((x,98),[(x+8,102,x+19,102,x+27,96),(x+19,104,x+8,104,x,98)],'#48333c')
            else:
                path((x,98),[(x+7,88,x+19,88,x+27,97),(x+20,105,x+8,106,x,98)],'#fff4eb','#59414a')
                ellipse(x+9,91,11,13,gradient(x+9,91,x+9,104,['#173b49','#438e91','#8cc6bd'])); ellipse(x+12,94,5,7,'#15252e'); ellipse(x+11,92,3,3,'#ffffff')
                path((x-1,98),[(x+7,87,x+19,87,x+28,97),(x+18,91,x+8,92,x-1,98)],'#382b38')
        path((130,103),[(128,111,125,119,126,122),(132,125,135,122,136,120),(130,121),(130,103)],'#cb9382')
        m=max(0,min(1,self.mouth)) if self.speaking else 0
        h=2+10*m
        path((118,137),[(123,134,127,133,130,135),(133,133,138,135,142,137),(136,139+h,124,139+h,118,137)],gradient(118,133,118,151,['#a65c64','#d68b8b','#a95d68']))
        path((120,137),[(126,136,134,136,140,137),(135,137+h,125,137+h,120,137)],'#542f3d')
        if m>.25: path((123,137),[(137,137),(135,139),(125,139)],'#f9e9df')
        ellipse(79,124,4,7,'#e5c18a'); ellipse(177,124,4,7,'#e5c18a')
        p.end()

class AvatarPanel(QWidget):
    def __init__(self):
        super().__init__(); layout=QVBoxLayout(self); layout.setContentsMargins(0,0,0,0)
        self.portrait=Portrait(); layout.addWidget(self.portrait)
        self.caption=QLabel('AURIX · Ready'); self.caption.setWordWrap(True); self.caption.setTextFormat(Qt.TextFormat.PlainText)
        self.caption.setAlignment(Qt.AlignmentFlag.AlignCenter); self.caption.setMinimumHeight(48)
        self.caption.setStyleSheet('background:#080d14;color:white;padding:8px;font-size:17px;'); layout.addWidget(self.caption)
        self.voice=QCheckBox('Speak replies aloud'); layout.addWidget(self.voice)
        self.clock=QElapsedTimer(); self.words=[]; self.duration=0; self.envelope=[]
        self.timer=QTimer(self); self.timer.timeout.connect(self.tick); self.timer.start(50)
    def set_envelope(self, values):
        self.envelope = list(values)
    def start(self,text,duration):
        self.words=text.split(); self.duration=max(.1,duration); self.clock.start(); self.portrait.speaking=True; self.tick()
    def stop(self):
        self.portrait.speaking=False; self.portrait.mouth=0; self.words=[]; self.envelope=[]; self.caption.setText('AURIX · Ready'); self.portrait.update()
    def tick(self):
        self.portrait.phase+=1; self.portrait.update()
        if self.words and self.portrait.speaking:
            i = int(self.clock.elapsed()/50)
            self.portrait.mouth = self.envelope[i] if i < len(self.envelope) else 0
            n=min(len(self.words),max(1,int(self.clock.elapsed()/1000/self.duration*len(self.words))+1))
            self.caption.setText(' '.join(self.words[max(0,n-16):n]))
