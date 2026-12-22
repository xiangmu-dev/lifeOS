from lifeos import *
from desktop_pet import frame, DesktopPet
from types import SimpleNamespace

root=tk.Tk()
store=Store(':memory:')
app=App(root,store)
pet=app.pet
root.update()
assert pet.win.winfo_ismapped()
root.iconify()
root.update()
print('minimized',root.state(),pet.win.winfo_ismapped())
assert pet.win.winfo_ismapped()
pet.focus()
root.update()
pet.press(SimpleNamespace(x_root=100,y_root=100))
pet.motion(SimpleNamespace(x_root=50,y_root=50))
pet.release(None)
assert pet.anchor==pet.x
pet.rest()
assert not pet.roam
pet.toggle()
assert not pet.visible
other=DesktopPet(app)
assert not other.visible and not other.roam and other.x==pet.anchor
other.toggle()
root.update()
assert other.win.winfo_ismapped()
app.show_cat('任务完成！')
assert pet.pose=='jump'
for scale in (4,5,6):
    for i,pose in enumerate(('idle','walk','sleep','love','eat','jump','sick','dead')):
        for step in range(4):
            img=frame(scale,pose,step,-1 if step%2 else 1,False)
            assert img.width()==30*scale and img.transparency_get(0,0)
app.close()
store.db.close()
print('PASS V0.3')
