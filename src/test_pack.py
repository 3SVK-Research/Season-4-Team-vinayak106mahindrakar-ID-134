import unittest
from pack_policy import decide,parse,combine
class TestPacks(unittest.TestCase):
    def setUp(self):
        self.labels={'A':'tea','B':'iced tea','C':'salt'}
        self.packs={'A':'250ml','B':'500ml','C':'100g'}
        self.cart={'A':4,'B':3,'C':2}
    def run_case(self,s):
        return decide(s,self.labels,self.packs,self.cart)[0]
    def test_exact(self):
        for q,cmd in [('Add 1.5 litres of iced tea',['add','B',3]),('set salt to 0.2 kg',['set','C',2]),('tea १ लीटर और चाहिए',['add','A',4]),('tea १ लिटर कमी करा',['add','A',-4]),('add 2 packs of tea, 250 ml each',['add','A',2])]:
            self.assertEqual(self.run_case(q),cmd,q)
    def test_abstain(self):
        for q in ['do not add 1 L of tea','add -2 packs of tea','add 1 kg tea','add 1.2 ml of tea','add 2 litres tea and salt','add 5 packs of black tea','add 2 packs of tea 500ml each','reduce tea by 2L','add 999 packs of tea','add 1/2 L tea','add 2 L tea or 3 L tea','add 1 litre of tea tomorrow','add 3.5 packs of tea','add 2.3.5kg salt','set tea to 1e3 ml','add 0 ml tea']:
            self.assertIsNone(self.run_case(q),q)
        self.packs['A']='?'
        self.assertIsNone(self.run_case('add 1 litre of tea'))
        self.assertEqual(self.run_case('add 1 pack of tea'),['add','A',1])
    def test_permutation(self):
        for v in range(1,100):
            self.packs['B']=str(v)+'ml'
            self.assertEqual(self.run_case(f'add {v*3}ml of iced tea'),['add','B',3])
            if v>1:self.assertIsNone(self.run_case(f'add {v*3+1}ml of iced tea'))
    def test_validation(self):
        for p in ['[]','null','[[["add","A",true]]]','[[["set","X",1]]]','[[["set","A",-1]]]','[[["add","A",4],["set","B",0]]]']:
            self.assertIsNone(parse(p,self.cart))
        self.assertIsNone(combine(['add','B',1],['add','B',-1]))
if __name__=='__main__':unittest.main()
