from lifeos import *
from studio import BREEDS, GEAR
import time
from desktop_pet import frame

root=tk.Tk()
store=Store(':memory:')
app=App(root,store)
errors=[]
root.report_callback_exception=lambda *e:errors.append(e)
u=app.studio
u.open()
root.update()
p=app.cat.read()
p.update(coins=800,xp=45)
with store.db:
    app.cat.save(p)
for breed in BREEDS:
    u.buttons[breed].invoke()
    root.update()
    assert app.pet.p['breed']==breed and app.cat.read()['xp']==45
    for pose in ('carry','stretch','peek','lick','yawn','sleep','dead','sick'):
        frame(4,pose,1,1,False,breed)
for k in GEAR:
    u.change(k)
    assert app.cat.read()['gear']==k
    u.change(k)
assert app.cat.read()['coins']==800-sum(GEAR.values())
for i in range(14):
    u.change('摸头')
assert app.cat.read()['bond']==10
u.open(1)
u.change('拆开')
p=app.cat.read()
u.change('收起来')
assert app.cat.read()==p
u.open(2)
u.pause()
assert u.left==1500
u.pause()
assert not u.deadline
u.pause()
u.panel.destroy()
u.deadline=time.monotonic()-1
root.after(800,root.quit)
root.mainloop()
assert app.cat.read()['coins']==p['coins']+3
assert not errors,errors
app.close()
store.db.close()
print('PASS V0.4')

