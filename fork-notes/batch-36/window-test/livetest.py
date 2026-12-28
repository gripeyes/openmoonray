"""Runs inside a real Houdini window. LIVETEST=edits|recovery"""
import hou,os,time,subprocess,signal,traceback,hashlib
import numpy as np
from PySide6 import QtCore,QtGui
D=os.environ['LIVETEST_DIR']; KIND=os.environ['LIVETEST']; TAG=os.environ.get('LIVETEST_TAG','run')
OUT=D+'/out/'+TAG; os.makedirs(OUT,exist_ok=True); LOG=open(OUT+'/result.txt','w',buffering=1)
T0=time.time(); beat=[time.time(),0.0]
def say(*a): LOG.write('%6.1f '%(time.time()-T0)+' '.join(map(str,a))+'\n')
def worker():
    o=subprocess.run(['pgrep','-P',str(os.getpid()),'-x','execComp'],capture_output=True,text=True).stdout.split()
    return [int(x) for x in o]
def winid():
    """CGWindowID of the window holding the viewer"""
    import ctypes; o=ctypes.CDLL('/usr/lib/libobjc.dylib'); o.sel_registerName.restype=ctypes.c_void_p; o.sel_registerName.argtypes=[ctypes.c_char_p]
    m=ctypes.cast(o.objc_msgSend,ctypes.c_void_p).value
    view=int(hou.qt.mainWindow().winId())
    w=ctypes.CFUNCTYPE(ctypes.c_void_p,ctypes.c_void_p,ctypes.c_void_p)(m)(view,o.sel_registerName(b'window'))
    return ctypes.CFUNCTYPE(ctypes.c_long,ctypes.c_void_p,ctypes.c_void_p)(m)(w,o.sel_registerName(b'windowNumber'))
COST=[0,0]
def shoot(small):
    """picture of the viewport part of the own window; small = a cheap patch over the sculpture"""
    mw=hou.qt.mainWindow(); t=time.time(); w,h=mw.width(),mw.height()
    r=(.24,.35,.2,.3) if small else (.045,.145,.595,.70)
    i=mw.screen().grabWindow(int(mw.winId()),int(w*r[0]),int(h*r[1]),int(w*r[2]),int(h*r[3])).toImage()
    COST[0]+=time.time()-t; COST[1]+=1; return i
def grab(name=None):
    if name: shoot(False).save(OUT+'/'+name+'.jpg')
    i=shoot(True).convertToFormat(QtGui.QImage.Format_RGB888).scaled(100,80)
    b=np.frombuffer(i.constBits(),np.uint8).reshape(i.height(),i.bytesPerLine())[:,:i.width()*3]
    return b.astype(np.int16)
V=[None]; BUF=[os.environ.get('LIVETEST_BUF','color')]; SV=[None]
def diff(a,b): return round(float(np.abs(a-b).mean()),3)
def settle(limit,quiet=2.0):
    """wait until the picture stops changing much"""
    t=time.time(); last=grab(); calm=t
    while time.time()-t<limit:
        yield .5
        n=grab()
        if diff(n,last)>0.25: calm=time.time()
        last=n
        if time.time()-calm>quiet: break
def change(node,parm,val,name,limit=20):
    hou.qt.mainWindow().raise_(); a=grab(); beat[1]=0; t=time.time(); node.parm(parm).set(val); set_ms=time.time()-t
    seen=None
    while time.time()-t<limit:
        yield .25
        if diff(grab(),a)>1.5: seen=time.time()-t; break
    yield from settle(4,.8)
    b=grab(name)
    say('EDIT',name,parm,val,'first change','%.2fs'%seen if seen else 'NONE','total diff',diff(b,a),'longest UI gap %.2fs'%beat[1],'worker',worker())
def test():
    st=hou.node('/stage'); hou.setFrame(32)
    u=st.createNode('sublayer'); u.parm('filepath1').set(D+'/veiled.usdc')
    c=st.createNode('pythonscript','edit'); c.setInput(0,u)
    for k,v in (('gain',1.0),('tint',1.0),('metal',0),('height',0.0),('light',14.0),('other',0)):
        c.addSpareParmTuple(hou.FloatParmTemplate(k,k,1,(v,)))
    c.parm('python').set(open(D+'/edit_lop.py').read()); c.setDisplayFlag(True)
    if c.errors(): say('LOP errors',c.errors())
    sv=hou.ui.paneTabOfType(hou.paneTabType.SceneViewer); sv.setPwd(st); SV[0]=sv; V[0]=sv.curViewport()
    yield 2
    from PySide6 import QtWidgets
    for q in QtWidgets.QApplication.topLevelWidgets():
        if q.isVisible() and 'Start Here' in q.windowTitle(): q.close()
    V[0].setCamera('/shotcam'); names=sv.hydraRenderers(); say('renderers',names)
    pick=[n for n in names if 'moonray' in n.lower() and 'debug' not in n.lower()][0]
    if KIND=='compare': yield from compare(sv,pick); return
    t=time.time(); sv.setHydraRenderer(pick); say('chose',pick,'call took %.2fs'%(time.time()-t))
    while not worker() and time.time()-t<30: yield .1
    say('worker started after %.1fs'%(time.time()-t),worker()); yield 3
    yield from settle(12,2); grab('start'); say('start picture mean',round(float(grab().mean()),2),'renderer',sv.currentHydraRenderer())
    yield from {'edits':edits,'recovery':recovery,'switch':switch,'drag':drag}[KIND](c,sv)
    say('screenshots',COST[1],'taking %.3fs each'%(COST[0]/max(1,COST[1]))); say('worker at end',worker()); say('FINISHED')
def compare(sv,moonray):
    import threading
    n={'qt':0,'loop':0}; what=['VK']
    def loop(): n['loop']+=1
    def watch():
        last=dict(n)
        while True:
            time.sleep(2); now=dict(n); say(what[0],'per second: timers',(now['qt']-last['qt'])/2,'event loop',(now['loop']-last['loop'])/2); last=now
    hou.ui.addEventLoopCallback(loop); q=QtCore.QTimer(); q.timeout.connect(lambda: n.__setitem__('qt',n['qt']+1)); q.start(15); COMPARE.append(q)
    threading.Thread(target=watch,daemon=True).start()
    yield 4
    for r in ('Karma CPU',moonray):
        sv.setHydraRenderer(r); what[0]=r; yield 14
    say('FINISHED')
COMPARE=[]
def probe(sv):
    for i in range(16): yield .25
    r=subprocess.run(['/usr/sbin/screencapture','-x','-o','-l',str(winid()),OUT+'/a.png'],timeout=5,capture_output=True,text=True); say('screencapture',r.returncode,r.stderr.strip()[:200])
    from PySide6 import QtWidgets,QtOpenGLWidgets
    mw=hou.qt.mainWindow()
    for q in mw.findChildren(QtWidgets.QWidget):
        if q.isVisible() and q.width()>500 and q.height()>300: say(q.metaObject().className(),type(q).__name__,q.width(),q.height(),hasattr(q,'grabFramebuffer'))
    t=time.time(); g=mw.grab(); g.save(OUT+'/b.png'); say('widget grab %.2fs'%(time.time()-t)); yield .1
    t=time.time(); sc=mw.screen().grabWindow(int(mw.winId())); say('screen grab',sc.isNull(),'%.2fs'%(time.time()-t)); sc.save(OUT+'/c.png'); yield .1
    t=time.time(); f=sv.flipbookSettings().stash(); f.output(OUT+'/d.png'); f.frameRange((32,32)); f.outputToMPlay(False); f.useResolution(True); f.resolution((320,256))
    try: sv.flipbook(V[0],f); say('flipbook %.2fs'%(time.time()-t))
    except Exception as e: say('flipbook',repr(e)[:200])
    say('FINISHED')
def edits(c,sv):
    say('window',top())
    yield from change(c,'light',40.0,'1_light')
    yield from change(c,'gain',2.5,'2_color_gain')
    yield from change(c,'tint',0.25,'3_red_tint')
    yield from change(c,'metal',1,'4_metal')
    yield from change(c,'other',1,'5_other_material')
    yield from change(c,'other',0,'6_back')
    yield from change(c,'height',0.02,'7_displacement',30)
    c.parm('height').set(0); yield from settle(5,1)
    sv.setRendererPaused(True); yield 1; a=grab(); c.parm('light').set(4.0); yield 2; p=diff(grab(),a)
    sv.setRendererPaused(False); yield from settle(8,2); say('PAUSE change while paused',p,'after resume',diff(grab('resumed'),a))
def top():
    """keep the test window visible; say if something covers it"""
    mw=hou.qt.mainWindow(); mw.raise_(); w=mw.windowHandle()
    return 'exposed' if w and w.isExposed() else 'COVERED'
def syncs():
    try: t=open(os.environ['HDM_LOG_FILE']).read(); return t.count('Arras sendUpdate')
    except Exception: return -1
def drag(c,sv):
    names=sv.hydraRenderers(); moon=sv.currentHydraRenderer()
    for r in (moon,'Karma CPU'):
        if r!=moon: sv.setHydraRenderer(r); yield 4
        for step in (.04,.15):
            c.parm('light').set(40.0); yield from settle(4,1); ref=grab(); beat[1]=0; cov=[top()]
            t=time.time(); n=seen=0; last=ref; u=syncs(); shot=t
            while time.time()-t<5:
                c.parm('light').set(5+45*(.5+.5*np.sin(n*.35))); n+=1; yield step
                if time.time()-shot>.3:
                    shot=time.time(); g=grab(); seen+=diff(g,last)>1; last=g; cov.append('exposed' if hou.qt.mainWindow().windowHandle().isExposed() else 'COVERED')
            c.parm('light').set(40.0); t=time.time(); yield .2
            while diff(grab(),ref)>2 and time.time()-t<6: yield .05
            say(r,'step',step,'edits',n,'pictures changed',seen,'of about 16, updates sent',syncs()-u,'back to right picture after %.1fs'%(time.time()-t),'rest',diff(grab(),ref),'gap %.2fs'%beat[1],'covered',cov.count('COVERED'),'of',len(cov)); grab('drag_%s_%s'%(r.replace(' ','_'),step))
def recovery(c,sv):
    ref=grab(); old=worker(); say('killing own worker',old)
    beat[1]=0; os.kill(old[0],signal.SIGKILL); t=time.time()
    while time.time()-t<30 and (not worker() or worker()==old): yield .1
    say('CRASH new worker after %.1fs'%(time.time()-t),worker(),'old picture kept, diff',diff(grab('just_after_crash'),ref),'UI gap %.2fs'%beat[1])
    yield 3; yield from settle(8,2); say('CRASH picture back, diff to before',diff(grab('recovered'),ref))
    yield from change(c,'light',40.0,'edit_after_crash')
    ref=grab(); old=worker(); beat[1]=0; t=time.time(); sv.restartRenderer(); say('RESTART call took %.2fs'%(time.time()-t))
    while time.time()-t<30 and (not worker() or worker()==old): yield .1
    say('RESTART new worker after %.1fs'%(time.time()-t),worker(),'UI gap %.2fs'%beat[1]); yield 3; yield from settle(8,2); say('RESTART diff to before',diff(grab('restarted'),ref))
    yield from switch(c,sv)
def switch(c,sv):
    ref=grab()
    names=sv.hydraRenderers(); mine=sv.currentHydraRenderer(); other=[n for n in names if 'VK' in n or 'GL' in n]
    if other:
        sv.setHydraRenderer(other[0]); yield 4; say('SWITCH to',other[0],'workers left',worker())
        sv.setHydraRenderer(mine); yield 5; top(); yield .5; yield from settle(8,2); say('SWITCH back, diff',diff(grab('switched_back'),ref),worker())
G=[None]; NEXT=[0]
def tick():
    now=time.time(); beat[1]=max(beat[1],now-beat[0]); beat[0]=now
    if G[0] is None or now<NEXT[0]: return
    if now-T0>float(os.environ.get('LIVETEST_MAX','150')): say('TIME LIMIT'); return done()
    try: NEXT[0]=time.time()+next(G[0]); beat[0]=time.time() if False else beat[0]
    except StopIteration: done()
    except Exception: say(traceback.format_exc()); done()
def done():
    G[0]=None; TM.stop(); say('closing Houdini'); QtCore.QTimer.singleShot(0,lambda: hou.hscript('quit -f'))
TM=QtCore.QTimer()
def start(): 
    G[0]=test(); TM.timeout.connect(tick); TM.start(15)
