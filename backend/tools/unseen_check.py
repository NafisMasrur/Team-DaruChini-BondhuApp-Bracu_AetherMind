"""Run python -m tools.unseen_check in an isolated local test process."""
import os,tempfile
from pathlib import Path

cases=[
('A warehouse robot moving at 3 m/s accelerates at 1.8 m/s² for 7 s. Find its final velocity.', 'phy_motion','15.6 m/s'),
('একটি ১৭ ওহম রোধের দুই প্রান্তে ৫১ ভোল্ট বিভব পার্থক্য দিলে কত তড়িৎ প্রবাহ চলবে?', 'phy_ohm','3 A'),
('A 37 kg crate is pushed with a force of 151 N. Friction is 40 N. Find its acceleration.', 'phy_force','3 m/s²'),
('A drone travels 1470 m in 42 s. Find its average speed.', 'phy_speed','35 m/s'),
('A 7 ohm and a 14 ohm resistor are connected in parallel. Find the equivalent resistance.', 'phy_network','14/3 Ω'),
('১৩ ওহম ও ১৯ ওহম রোধ শ্রেণি সংযোগে তুল্যরোধ কত?', 'phy_network','32 Ω'),
('Solve 17x + 23 = 159','equation_one_var','x = 8'),
('সমাধান কর ১৩x + ১৭ = ৮২','equation_one_var','x = 5'),
('How many moles are in 57.2 g of CO2?', 'chem_mole','1.3 mol'),
('Differentiate 7x^3 + 11x','poly_derivative','21*x^2 + 11'),
('Integrate 6x^2 + 5','poly_integral','2*x^3 + 5*x + C'),
('অন্তরীকরণ কর ৯x^৪ - ৬x','poly_derivative','36*x^3 - 6')]
if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp:
        path=(Path(tmp)/'unseen.db').as_posix()
        os.environ.update(DATABASE_URL='sqlite:///'+path,LLM_PROVIDER='none',GEMINI_API_KEY='')
        from fastapi import FastAPI
        from fastapi.testclient import TestClient
        from app.db import Base,engine
        from app.routers import account,ask
        if engine.url.database!=path: raise RuntimeError('Test DB required')
        app=FastAPI()
        app.include_router(account.router)
        app.include_router(ask.router)
        Base.metadata.create_all(engine)
        failures=[]
        try:
            with TestClient(app) as c:
                token=c.post('/auth/register',json=dict(phone='01900000001',pin='4321',name='Test')).json()['token']
                for q,kind,expected in cases:
                    r=c.post('/ask',headers={'Authorization':'Bearer '+token},json={'text':q,'language':'en'}).json()
                    if r.get('problem_type')!=kind or not r.get('answer','').endswith(expected) or not r.get('steps'):
                        failures.append((kind,r.get('problem_type'),r.get('answer','')[:70]))
                    if kind.startswith('poly_') and r.get('source',{}).get('class')!='11-12': failures.append('wrong level')
                for lang, text in [
                    ('en', 'A car moves along a road. (a) Define acceleration. (b) Why is velocity a vector quantity? (c) Solve 17x + 23 = 159 (d) Solve 3x + 1 = 7'),
                    ('bn', 'একটি গাড়ি চলছে। (ক) ত্বরণ কী? (খ) বেগ কেন ভেক্টর রাশি? (গ) সমাধান কর ১৩x + ১৭ = ৮২ (ঘ) সমাধান কর ৩x + ১ = ৭')]:
                    parts=c.post('/ask',headers={'Authorization':'Bearer '+token},json={'text':text,'language':lang}).json()['parts']
                    assert len(parts)==4 and [p.get('lesson_chapter') for p in parts[:2]]==[2,2], parts
                    assert ('দিক' if lang=='bn' else 'direction') in parts[1]['answer']
                    assert all(p.get('steps') for p in parts[2:]), parts
            print(len(cases),'cases and 2 CQs, errors:',failures)
            assert not failures
        finally:
            engine.dispose()
