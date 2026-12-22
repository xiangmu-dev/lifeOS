from lifeos import *

s=Store(':memory:')
today=date.today()
tomorrow=today+timedelta(days=1)
s.write('INSERT INTO diary VALUES (?,?)',(str(tomorrow),'原有记录'))
root=tk.Tk()
app=App(root,s)
root.update()
app.go(tomorrow)
app.body.insert('end','不能写入')
app.save()
assert app.body.get('1.0','end-1c')=='原有记录'
assert app.save_button['state']=='disabled'
app.go(today)
assert s.note(str(tomorrow))=='原有记录'
app.shop()
root.update()
root.grab_current().destroy()
cat=app.cat
cat.toggle(1,str(tomorrow),1)
assert cat.read()['coins']==8
for done in [1,0,1]:
    cat.toggle(1,str(today),done)
assert cat.read()['coins']==13 and cat.read()['xp']==3
cat.act('逗猫棒')
cat.act('陪玩')
cat.act('陪玩')
assert cat.read()['xp']==11 and cat.read()['coins']==7
cat.act('音效')
assert not Cat(s.db).read()['sound']
def elapsed(days):
    p=cat.read()
    p['fed']=p['day']=str(today-timedelta(days=days))
    with s.db:
        cat.save(p)
    return cat.advance(today)
p=elapsed(3)
assert p['sick'] and not p['dead']
cat.toggle(2,str(today),1)
cat.act('药品')
cat.act('喂饭')
cat.act('用药')
assert not cat.read()['sick'] and cat.read()['猫粮']==1
assert elapsed(7)['dead']
cat.act('重新领养')
assert not cat.read()['dead'] and cat.read()['xp']==0
p=elapsed(1)
assert p==cat.advance(today)
app.close()
s.db.close()
print('PASS V0.2')
