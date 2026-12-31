from core import *
import unittest
class Checks(unittest.TestCase):
    def setUp(self):
        self.w=sheets(Path('Shopee_MY_Data.xlsx').read_bytes())
        events=[dict(date=str(row.date.date()),name=row.name,state_codes=row.state_codes.split(',')) for row in self.w['Holidays'].itertuples()]
        self.h=json.dumps({'data':events}).encode()
    def test_counts(self):
        d=clean(self.w,self.h)
        self.assertEqual((len(d),sum(d.neg>0),d.holiday.notna().sum()),(1068,255,3))
        self.assertFalse({'reviewer_ref','masked_alias','view_locale'} & set(d.columns))
    def test_sources(self):
        d=context(self.w)
        self.assertEqual((d.category=='Unknown').sum(),915)
        self.assertTrue(d[d.review_id.str.startswith('P')].reviewer_code.isna().all())
        self.assertEqual(len(self.w['Products']),1060)
    def test_duplicate_text(self):
        self.w['Products'].loc[0,'text_sha256']=self.w['Products'].loc[1,'text_sha256']
        self.assertRaises(ValueError,clean,self.w,self.h)
    def test_missing_source(self):
        self.w['Products'].loc[0,'source_line']=0
        self.assertRaises(ValueError,clean,self.w,self.h)
    def test_wrong_category(self):
        self.w['Products'].loc[0,'category']='Clothing'
        self.assertRaises(ValueError,clean,self.w,self.h)
    def test_bad_vote(self):
        self.w['Users'].loc[0,'helpful_votes']=-1
        self.assertRaises(ValueError,clean,self.w,self.h)
    def test_duplicate(self):
        self.w['Apps'].loc[0,'reviewer_ref']=self.w['Apps'].loc[1,'reviewer_ref']
        self.assertRaises(ValueError,clean,self.w,self.h)
    def test_missing_event_data(self):
        self.assertRaises(ValueError,clean,self.w,b'{"data":[]}')
    def test_malformed(self):
        self.w['Products'].loc[0,'neg']=0
        self.assertRaises(ValueError,clean,self.w,self.h)
if __name__=='__main__': unittest.main()
