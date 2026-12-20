from anchored import anchor,supported
from turn_guard import route
from variant_eval import questions,decode
m={'A':'Double Burger','B':'8 Hot Wings','C':'Grilled Chicken Breast','D':'Coffee'}
for s in ('two patty burger aka double burger','eight hot wings please','grilled chicken?',
          'no coffee','coffee and tea','coffee instead','if coffee','two coffees','coffee or tea'):
    assert anchor(s,m) is None,s
for source in [None,'restaurant_search','unknown','correction']:
    assert route('coffee',m,source)['base'] is None
assert anchor('I said coffee',m)==('D',1)
assert anchor('I said coffee',{**m,'E':'Coffee'}) is None
assert not supported('I said coffee',m,[('D',1)]*2+[('A',1)])
assert not supported('I said coffee',m,[('D',2)]*3)
assert supported('I said coffee',m,[('D',1)]*3)==('D',1)
for q,order in questions('coffee',['tea','coffee','mocha']):
    assert decode('ADD '+'ABC'[order.index(1)]+' 1',order)==(1,1)
print('Verified model rotation, source controls and independent evidence vetoes.')
