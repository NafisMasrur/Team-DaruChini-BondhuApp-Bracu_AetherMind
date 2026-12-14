"""Standalone offline integration check. Run from backend with python -m tools.report_demo."""
import os, sys, tempfile, time, csv
from pathlib import Path

def offline(event, args):
    if event in ('socket.connect', 'socket.getaddrinfo') and (args[1][0] if event=='socket.connect' else args[0]) not in ('127.0.0.1','::1'):
        raise RuntimeError('Offline test only')

def run():
    sys.addaudithook(offline)
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp)/'demo.db'
        os.environ.update(DATABASE_URL='sqlite:///'+path.as_posix(), LLM_PROVIDER='none', GEMINI_API_KEY='')
        from fastapi import FastAPI
        from fastapi.testclient import TestClient
        from app.db import Base, engine
        from app.routers import account, campus
        if engine.url.database != path.as_posix() or not __debug__:
            raise RuntimeError('Requires isolated database and assertions')
        app = FastAPI()
        app.include_router(account.router)
        app.include_router(campus.router)
        Base.metadata.create_all(engine)
        try:
            with TestClient(app) as client:
                check(client)
        finally:
            engine.dispose()

def check(client):
    from tests.test_campus import account, enroll
    names = """Ayesha Rahman|Tahmid Hasan|Nusrat Jahan|Samiul Islam|Farhana Akter|Rafi Ahmed|Nabila Chowdhury|Arif Hossain|Tasnim Sultana|Mehedi Karim|Anika Das|Nafisa Khan|Rohan Saha|Maliha Kabir|Shahriar Alam|Ishrat Zaman|Rakib Uddin|Sumaiya Haque|Zubair Mahmud|Sadia Afrin|Sakib Rahman|Fariha Noor|Tanvir Hasan|Jannatul Ferdous|Raisa Islam|Adnan Hossain|Mehjabin Akter|Shuvo Roy|Sanjana Paul|Asif Iqbal|Nadia Ahmed|Imran Chowdhury|Nusaira Tasnim|Fahim Karim|Moumita Sen|Yasin Ali|Rumana Khan|Arafat Hossain|Sabrina Sultana|Rayhan Kabir""".split('|')
    admin,_ = account(client,'01900000101','Demo Principal')
    teacher,_ = account(client,'01900000102','Demo Teacher')
    def req(method,url,who,data=None,status=200):
        r=client.request(method,'/campus'+url,headers=who,json=data)
        assert r.status_code==status,(url,r.status_code,r.text[:200])
        return r.json()
    root='/'+str(req('POST','',admin,{'name':'Bondhu Demo School'},201)['id'])
    expected={}
    accounts=[]
    today=time.strftime('%Y-%m-%d')
    questions=[]
    for sub,topic,unit in [('math','Squares',''),('physics','Speed',' m/s'),('chemistry','Molar mass',' g/mol')]:
        for j in range(1,6):
            text,answer={'math':(f'{j} squared?',j*j),'physics':(f'{10*j} m in 5 s. Average speed?',2*j),'chemistry':(f'Molar mass of C{j}H{2*j+2} (C=12, H=1)?',14*j+2)}[sub]
            questions.append(dict(text=text,subject=sub,topic=topic,question_type='Calculation',
                options=[str(answer+k-j%4)+unit for k in range(4)],correct=j%4))
    for group in range(2):
        section=req('POST',root+'/sections',admin,dict(klass='10',group='Science',section='AB'[group]),201)
        if not group:
            req('POST',root+f"/sections/{section['id']}/teachers",admin,dict(phone='01900000102',subject='Science'),201)
        exam=req('POST',root+'/exams',admin,dict(title='Science and maths',section_id=section['id'],duration_minutes=30,opens_at=time.time()-60,closes_at=time.time()+3600,questions=questions),201)
        for roll in range(1,21):
            i=20*group+roll-1
            user,uid=account(client,f'01900000{i+1:03}',names[i])
            accounts.append(user)
            enroll(client,admin,root[1:],user,section['code'],str(roll))
            req('PUT',root+f'/attendance/{today}/{uid}',admin,{'status':'present'})
            assert req('GET',root+'/my-attendance',user)['present']==1
            sid=req('POST',f"/exams/{exam['id']}/start",user)['sitting_id']
            answers={}
            for k,q in enumerate(questions):
                n=(i+2*(k//5))%6
                blank=int(n<5 and i%2==0)
                expected[uid,q['topic']]=(names[i],n,5-n-blank,blank,'needs_support' if n<3 else 'on_track')
                if k%5<5-blank:
                    answers[str(k)]=(q['correct']+int(k%5>=n))%4
            req('PUT',f'/sittings/{sid}/answers',user,{'answers':answers})
            req('POST',f'/sittings/{sid}/submit',user)
            mine=req('GET',root+'/my-report',user)
            assert len(mine['students'])==3 and all(x['user_id']==uid for x in mine['students'])
            assert len(mine['mistakes'])==sum(5-v[1] for (u,t),v in expected.items() if u==uid)
    rows=req('GET',root+'/report',admin)['students']
    assert len(rows)==len(expected)==120
    assert {(r['user_id'],r['topic']):tuple(r[k] for k in ('name','correct','incorrect','unanswered','signal')) for r in rows}==expected
    assert {r['name'] for r in req('GET',root+'/report',teacher)['students']}==set(names[:20])
    for route in ['/report','/attendance-report']:
        req('GET',root+route,accounts[0],status=403)
    req('GET',root+f"/report?section_id={section['id']}",teacher,status=403)
    attendance=req('GET',root+'/attendance-report',admin)
    assert len(attendance)==40 and all(a['present']==1 for a in attendance)
    target=rows[0]
    req('PUT',root+'/support',admin,dict(user_id=target['user_id'],topic=target['topic'],question_type='Calculation',status='scheduled',scheduled_at=time.time()+3600,student_message='Meet after class',note='Private note'))
    support=req('GET',root+'/my-support',accounts[names.index(target['name'])])
    assert support[0]['message']=='Meet after class' and 'note' not in support[0]
    fields='classroom roll name subject topic correct incorrect unanswered accuracy signal'.split()
    with open('demo-report-40.csv','w',newline='',encoding='utf-8-sig') as out:
        writer=csv.DictWriter(out,fields,extrasaction='ignore')
        writer.writeheader()
        writer.writerows(rows)
    print('PASS',len(accounts),len(rows),*[sum(r[k] for r in rows) for k in ('correct','incorrect','unanswered')],sum(r['signal']=='needs_support' for r in rows))

if __name__=='__main__':
    run()


