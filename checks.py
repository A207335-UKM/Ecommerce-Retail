from core import *
import unittest
class Checks(unittest.TestCase):
    def setUp(self):
        self.w=sheets(Path('Shopee_MY_Data.xlsx').read_bytes())
        events=[dict(date=str(row.date.date()),name=row.name,state_codes=row.state_codes.split(',')) for row in self.w['Holidays'].itertuples()]
        self.h=json.dumps({'data':events}).encode()
    def test_counts(self):
        d=clean(self.w,self.h)
        self.assertEqual((len(d[d.channel!="Demo"]),sum(d.neg>0),d.holiday.notna().sum()),(94,20,3))
        self.assertFalse({'reviewer_ref','masked_alias','view_locale'} & set(d.columns))
    def test_simulation(self):
        self.assertEqual(len(clean(self.w,self.h)),2094)
        extra=self.w['DemoReviews'].iloc[1200:]
        self.assertEqual(extra.review_text.nunique(),800)
        self.assertTrue(extra.review_text.str.len().min()>40)
        d=context(self.w)
        self.assertEqual(d[d.origin=='Simulated'].reviewer_code.nunique(),400)
        self.assertEqual((d.category=='Unknown').sum(),64)
        self.assertTrue(d[d.review_id.str.startswith('P')].reviewer_code.isna().all())
    def test_wrong_origin(self):
        self.w['DemoReviews'].loc[0,'origin']='Original'
        self.assertRaises(ValueError,clean,self.w,self.h)
    def test_wrong_user(self):
        self.w['DemoReviews'].loc[0,'user_id']='APP001'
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
