import ctypes
from ctypes import wintypes
from types import SimpleNamespace
from unittest.mock import patch
from lifeos import App,Store,tk

root=tk.Tk()
store=Store(':memory:')
app=App(root,store)
pet=app.pet
studio=app.studio
root.update()
def command(name):
    with patch.object(pet.popup,'tk_popup'):
        pet.menu(SimpleNamespace(x_root=10,y_root=10))
    root.update()
    pet.popup.invoke(name)
    root.update()

command('原地休息')
assert not pet.roam
command('恢复散步')
assert pet.roam
command('专注计时')
root.after(180,root.quit)
root.mainloop()
assert studio.book.index('current')==2
studio.pause()
root.update()
assert pet.badge.winfo_ismapped() and pet.clock_text=='25:00'
user=ctypes.windll.user32
target=tk.Toplevel(root)
target.overrideredirect(True)
def verify():
    root.update()
    hwnd=user.GetAncestor(pet.badge.winfo_id(),2)
    style=user.GetWindowLongW(hwnd,-20)

    assert style & 0x08080020==0x08080020
    pt=wintypes.POINT(pet.badge.winfo_rootx()+10,pet.badge.winfo_rooty()+8)
    target.geometry(f"90x36+{pt.x-10}+{pt.y-8}")
    target.lift()
    pet.badge.lift()
    root.update()
    hit=user.WindowFromPoint(pt)
    assert hit and user.GetAncestor(hit,2)==user.GetAncestor(target.winfo_id(),2)
verify()
pet.move(80,150)
verify()
studio.pause()
root.update()
assert pet.clock_text.startswith('Ⅱ')
command('隐藏头顶计时')
assert not pet.badge.winfo_ismapped() and not app.cat.read()['show_clock']
studio.badge_switch.invoke()
verify()
command('隐藏桌宠')
assert not pet.badge.winfo_ismapped()
pet.toggle()
verify()
studio.stop()
root.update()
assert not pet.badge.winfo_ismapped()
app.close()
store.db.close()
print('PASS')



