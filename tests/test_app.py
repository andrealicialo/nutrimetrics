import unittest
from calculator import assess
BASE=dict(age=32,sex='female',weight=75,height=165,waist=92,hip=105,previous=75,loss='no',acute='no',excluded='no',activity='1.2')
def row(result,name): return next(r for r in result['rows'] if r['name']==name)
class CalculatorTests(unittest.TestCase):
    def test_demo(self):
        r=assess(BASE); self.assertEqual(row(r,'Body mass index (BMI)')['value'],'27.55'); self.assertEqual(row(r,'Waist-to-height ratio (WHtR)')['value'],'0.558'); self.assertEqual(row(r,'MUST score')['value'],'0'); self.assertAlmostEqual(r['composition']['fat_percent'],40.13,places=2)
    def test_missing(self): self.assertEqual(row(assess(dict(BASE,loss='unknown')),'MUST score')['status'],'Incomplete')
    def test_high_must(self): self.assertEqual(row(assess(dict(BASE,previous=90,loss='yes')),'MUST score')['value'],'2')
    def test_acute(self): self.assertEqual(row(assess(dict(BASE,acute='yes')),'MUST score')['value'],'2')
    def test_nice_scope(self): self.assertEqual(row(assess(dict(BASE,weight=110)),'Waist-to-height ratio (WHtR)')['status'],'Not classified')
    def test_boundary(self): self.assertEqual(row(assess(dict(BASE,height=160,waist=80)),'Waist-to-height ratio (WHtR)')['status'],'Increased central adiposity')
    def test_invalid(self):
        for patch in [dict(weight=0),dict(age=12),dict(weight='nan'),dict(excluded='yes'),dict(loss='yes',previous=70)]:
            with self.subTest(patch=patch),self.assertRaises(ValueError): assess(dict(BASE,**patch))
class ApiTests(unittest.TestCase):
    def setUp(self):
        from app import app
        self.client=app.test_client()
    def test_index(self): self.assertEqual(self.client.get('/').status_code,200)
    def test_health(self): self.assertEqual(self.client.get('/health').json,{'status':'ok'})
    def test_assessment(self): self.assertEqual(self.client.post('/api/assessment',json=BASE).status_code,200)
    def test_pdf(self):
        r=self.client.post('/api/report',json=BASE); self.assertEqual(r.status_code,200);self.assertTrue(r.data.startswith(b'%PDF'));self.assertIn('attachment',r.headers['Content-Disposition'])
    def test_invalid(self): self.assertEqual(self.client.post('/api/report',json={}).status_code,400)
if __name__=='__main__': unittest.main()
