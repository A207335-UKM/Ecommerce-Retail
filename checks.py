from core import *
import unittest
class Checks(unittest.TestCase):
    def setUp(self):
        self.w=sheets(Path('Shopee_MY_Data.xlsx').read_bytes())
        events=[dict(date=str(row.date.date()),name=row.name,state_codes=row.state_codes.split(',')) for row in self.w['Holidays'].itertuples()]
        self.h=json.dumps({'data':events}).encode()
    def test_counts(self):
        d=clean(self.w,self.h)
        self.assertEqual((len(d),sum(d.neg>0),d.holiday.notna().sum()),(94,20,3))
        self.assertFalse({'alias_key','masked_alias','view_locale'} & set(d.columns))
    def test_bad_vote(self):
        self.w['Users'].loc[0,'helpful_votes']=-1
        self.assertRaises(ValueError,clean,self.w,self.h)
    def test_duplicate(self):
        self.w['Apps'].loc[0,'alias_key']=self.w['Apps'].loc[1,'alias_key']
        self.assertRaises(ValueError,clean,self.w,self.h)
    def test_missing_event_data(self):
        self.assertRaises(ValueError,clean,self.w,b'{"data":[]}')
    def test_malformed(self):
        self.w['Products'].loc[0,'neg']=0
        self.assertRaises(ValueError,clean,self.w,self.h)
if __name__=='__main__': unittest.main()
