"""Normalize spoken measures solely in the number slot before a known unit."""
import re
from quantities import WORDS
from pack_policy import norm,SCALE

FRACTIONS={
 '0.25':'quarter|a quarter|a quarter of a|पाव|paav',
 '0.5':'half|a half|half a|half an|आधा|आधी|अर्धा|अर्धे|aadha|adha|ardha',
 '0.75':'three quarters of a|पौना|पाऊण|pauna',
 '1.25':'one and a quarter|सवा|सव्वा|sava',
 '1.5':'one and a half|डेढ़|डेढ|दीड|dedh|deedh',
 '2.5':'two and a half|ढाई|अडीच|dhai'}
NUMBERS={**WORDS,'do':'2',**{norm(w):n for n,g in FRACTIONS.items() for w in g.split('|')}}
def alternatives(words):
    return '|'.join(map(re.escape,sorted(words,key=lambda w:(-len(w),w))))
EDGE=r'[\w\u0900-\u097f]'
MEASURE=re.compile(r'(?<!'+EDGE+r')('+alternatives(NUMBERS)+r')(?=\s+(?:'+alternatives(SCALE)+r')(?!'+EDGE+r'))')
def spoken(text,labels):
    if not isinstance(text,str) or len(text)>300 or not isinstance(labels,dict):return text
    t=norm(text)
    if not MEASURE.search(t):return text
    if any(not isinstance(label,str) or MEASURE.search(norm(label)) for label in labels.values()):
        return text
    return MEASURE.sub(lambda m:NUMBERS[m[1]],t)
