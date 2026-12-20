from proof import compile_edit
from witness import recover
def test():
    count=0
    for size in [100,125,200,250,500,1000]:
        n=1000//size
        for initial in [0,n-1,n,n+1,999]:
            for verb in ['reduce','increase','lower','raise','decrease','cut']:
                up=verb in ['increase','raise']
                for prep in ['to','by']:
                    q=f'{verb} tea {prep} 1 L'
                    args=(q,{'A':'tea','B':'iced tea','C':'coffee'},dict.fromkeys('ABC',str(size)+'ml'),dict.fromkeys('ABC',initial))
                    target=n if prep=='to' else initial+(n if up else -n)
                    expected=['set','A',n] if prep=='to' else ['add','A',n if up else -n]
                    if not 0<=target<=999 or (up and target<initial) or (not up and target>initial):expected=None
                    cmd=compile_edit(*args)[0]
                    assert cmd==expected,(args,cmd,expected)
                    count+=1
    for q in ['tea 1 L kam na karo','set tea by 2 L','please increase tea to 1 L','remove tea to 1 L','tea 1 L nahi badhao']:
        for op in ['SUB','ADD','SET']:
            assert not recover((q,*args[1:]),[op+' A']*6)[0],q
    print(count,'direction and target combinations passed')
if __name__=='__main__':test()
