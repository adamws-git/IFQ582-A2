import base64
import io
import re
import tempfile
import unittest
from pathlib import Path
from .db_adapter import install, Connection, populate
install()
from project import create_app, models
ROOT=Path(__file__).resolve().parents[1]
PNG=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+j4WQAAAAASUVORK5CYII=')

class Workflows(unittest.TestCase):
    def setUp(self):
        self.con=Connection();populate(self.con,ROOT)
        models.mysql.test_connection=self.con
        self.app=create_app({'TESTING':True,'SECRET_KEY':'only-a-test-secret','WTF_CSRF_ENABLED':True})
        self.temp=tempfile.TemporaryDirectory();self.app.instance_path=self.temp.name
        self.client=self.app.test_client()
    def tearDown(self):
        self.con.raw.close();self.temp.cleanup()
    def signin(self,uid):
        with self.client.session_transaction() as s:
            s.clear();s['userID']=uid
    def token(self,path,prefix=''):
        res=self.client.get(path);self.assertEqual(res.status_code,200)
        m=re.search(('name="'+prefix+'csrf_token"[^>]*value="([^"]+)"').encode(),res.data)
        self.assertIsNotNone(m);return m.group(1).decode()
    def post(self,path,data,get_path=None,prefix=''):
        return self.client.post(path,data={prefix+'csrf_token':self.token(get_path or path,prefix),**data})
    def count(self,table):
        return self.con.raw.execute('SELECT COUNT(*) FROM '+table).fetchone()[0]
    def item(self,id):
        with self.app.app_context():return models.get_item(id)
    def test_seed_data_and_status_integrity(self):
        self.assertGreaterEqual(self.count('Item'),15);self.assertGreaterEqual(self.count('AccessRequest'),3)
        self.assertFalse(self.con.raw.execute('PRAGMA foreign_key_check').fetchall())
        for id in range(1,16):self.assertEqual(self.item(id)['statusID'],self.item(id)['effectiveStatus'])
        self.assertFalse(self.con.raw.execute('SELECT d.requestDecisionID FROM RequestDecision d JOIN User u ON d.userID=u.userID WHERE u.roleID NOT IN (1,2)').fetchall())
    def test_catalogue_search_filter_and_private_data(self):
        res=self.client.get('/');self.assertEqual(res.status_code,200)
        self.assertIn(b'Woven fibre basket',res.data)
        self.assertNotIn(b'History transcript',res.data)
        self.assertNotIn(b'Do not publish this internal description',res.data)
        self.assertIn(b'No items found',self.client.get('/?search=nonexistent-word').data)
        res=self.client.get('/?collection=10&community=3&access=2')
        self.assertIn(b'Workshop programme',res.data);self.assertNotIn(b'Woven fibre basket',res.data)
        self.assertEqual(self.client.get('/items/15').status_code,404)
        self.assertNotIn(b'Do not publish this internal description',self.client.get('/items/13').data)
        self.assertEqual(self.client.get('/items/13/image').status_code,403)
        with self.client.get('/items/12/image') as response:
            self.assertEqual(response.status_code,200)
        self.assertEqual(self.client.get('/static/img/sample-checklist.png').status_code,404)
    def test_registration_login_logout(self):
        res=self.post('/register',{'firstName':'Sam','lastName':'Learner','email':'sam.learner@example.com','password':'Example2026!','confirm':'Example2026!','roleID':'1'})
        self.assertEqual(res.status_code,302)
        with self.app.app_context():account=models.get_user_by_email('sam.learner@example.com')
        self.assertEqual(account['roleID'],4);self.assertNotEqual(account['password_hash'],'Example2026!')
        res=self.post('/login?next=//evil.example',{'email':'sam.learner@example.com','password':'Example2026!'})
        self.assertEqual(res.status_code,302);self.assertEqual(res.location,'/')
        with self.client.session_transaction() as s:self.assertEqual(s['userID'],account['userID'])
        self.assertEqual(self.client.post('/logout',data={'csrf_token':self.token('/')}).status_code,302)
        with self.client.session_transaction() as s:self.assertNotIn('userID',s)
    def test_registration_and_login_validation(self):
        n=self.count('User')
        res=self.post('/register',{'firstName':'   ','lastName':'Learner','email':'not-email','password':'short','confirm':'different'})
        self.assertEqual(res.status_code,200);self.assertEqual(n,self.count('User'))
        res=self.post('/register',{'firstName':'A'*101,'lastName':'Learner','email':'grace.turner@example.com','password':'Example2026!','confirm':'Example2026!'})
        self.assertIn(b'already registered',res.data);self.assertIn(b'100',res.data);self.assertEqual(n,self.count('User'))
        res=self.post('/login',{'email':'grace.turner@example.com','password':'wrong'})
        self.assertIn(b'Invalid email or password',res.data)
    def test_csrf_and_role_scope(self):
        self.signin(14);n=self.count('AccessRequest')
        res=self.client.post('/items/13/requests',data={'statement':'Study'})
        self.assertEqual(res.status_code,400);self.assertIn(b'could not be verified',res.data)
        self.assertEqual(n,self.count('AccessRequest'))
        for uid in (14,2):
            self.signin(uid)
            for path in ('/assessments','/items/1/assessment','/admin/users'):
                self.assertEqual(self.client.get(path).status_code,403,(uid,path))
        self.signin(7)
        self.assertEqual(self.client.get('/items/1/assessment').status_code,403)
        self.assertEqual(self.client.get('/items/3/assessment').status_code,200)
        self.signin(4);self.assertEqual(self.client.get('/items/11').status_code,200)
    def test_request_validation_duplicate_and_privacy(self):
        self.signin(15);n=self.count('AccessRequest')
        for statement in ('   ','x'*256):
            self.assertEqual(self.post('/items/13/requests',{'statement':statement},'/items/13').status_code,422)
            self.assertEqual(n,self.count('AccessRequest'))
        self.assertEqual(self.post('/items/13/requests',{'statement':'Study the material for research.'},'/items/13').status_code,302)
        self.assertEqual(n+1,self.count('AccessRequest'))
        res=self.post('/items/13/requests',{'statement':'Duplicate'},'/items/13')
        self.assertEqual(res.status_code,422);self.assertIn(b'already have a pending',res.data)
        self.assertEqual(n+1,self.count('AccessRequest'))
        self.assertEqual(self.client.post('/items/12/requests',data={'csrf_token':self.token('/items/12'),'statement':'Not restricted'}).status_code,403)
        self.signin(14);self.assertNotIn(b'This request was not approved',self.client.get('/requests').data)
        self.assertEqual(self.client.get('/requests/2/assessment').status_code,403)
        self.signin(2);self.assertEqual(self.client.get('/requests').status_code,200)
        self.assertEqual(self.client.get('/requests/3/assessment').status_code,403)
    def test_request_decision_saves_audit_and_status(self):
        self.signin(5);n=self.count('AccessDecision')
        res=self.post('/requests/3/assessment',{'communityID':'2','outcome':'2','notes':'Approved for the recorded research purpose.','confirm':'y'})
        self.assertEqual(res.status_code,302);self.assertEqual(n+1,self.count('AccessDecision'))
        self.assertEqual(self.item(13)['effectiveStatus'],2)
        with self.app.app_context():self.assertEqual(models.get_request(3)['state'],'Approved')
        self.signin(14);self.assertIn(b'Approved for the recorded research purpose',self.client.get('/requests').data)
    def test_forged_community_and_most_restrictive_outcome(self):
        self.signin(4);n=self.count('AccessDecision')
        res=self.post('/items/1/assessment',{'action':'decision','decision-communityID':'2','decision-outcome':'2','decision-notes':'Forged','decision-confirm':'y'},prefix='decision-')
        self.assertEqual(res.status_code,422);self.assertEqual(n,self.count('AccessDecision'))
        self.signin(1)
        for community,expected in ((5,3),(6,2)):
            res=self.post('/items/5/assessment',{'action':'decision','decision-communityID':str(community),'decision-outcome':'2','decision-notes':'Consultation completed.','decision-confirm':'y'},prefix='decision-')
            self.assertEqual(res.status_code,302)
            self.assertEqual(self.item(5)['statusID'],expected);self.assertEqual(self.item(5)['effectiveStatus'],expected)
        self.assertEqual(n+2,self.count('AccessDecision'))
    def test_comment_escaping_and_cultural_update(self):
        self.signin(4)
        res=self.post('/items/1/assessment',{'action':'comment','comment-body':'<script>bad()</script>'},prefix='comment-')
        self.assertEqual(res.status_code,302)
        page=self.client.get('/items/1/assessment').data
        self.assertIn(b'&lt;script&gt;bad()',page);self.assertNotIn(b'<script>bad()',page)
        res=self.post('/items/1/assessment',{'action':'culture','culture-communityID':'1','culture-traditionalName':'Revised name','culture-communityDescription':'Revised community guidance.'},prefix='culture-')
        self.assertEqual(res.status_code,302);self.assertEqual(self.item(1)['statusID'],1)
        self.assertEqual(self.item(1)['latest_decisions'][1]['outcomeStatusID'],1)
    def item_data(self):
        return {'title':'New teaching item','description':'A fictional test record.','collectionID':'10','format':'Document','creator':'Test team','year':'2024','communities':['1'],'protocols':['7']}
    def test_create_edit_delete_images_and_fk_cascade(self):
        self.signin(2);data=self.item_data();data['image']=(io.BytesIO(PNG),'tiny.png')
        res=self.post('/items/new',data);self.assertEqual(res.status_code,302)
        self.assertEqual(self.count('Item'),16);id=int(res.location.split('/')[2])
        with self.client.get(f'/items/{id}/image') as response:
            self.assertEqual(response.status_code,200)
        self.signin(14)
        self.assertEqual(self.client.get(f'/items/{id}').status_code,404)
        self.assertEqual(self.client.get(f'/items/{id}/image').status_code,404)
        self.signin(2)
        self.assertEqual(self.post(f'/items/{id}/edit',dict(self.item_data(),title='Edited item')).status_code,302)
        self.assertEqual(self.client.get(f'/items/{id}/delete').status_code,403)
        self.signin(1);self.assertEqual(self.post(f'/items/{id}/delete',{'confirm':'y'}).status_code,302)
        self.assertEqual(self.count('Item'),15)
        self.assertEqual(self.con.raw.execute('SELECT COUNT(*) FROM AccessDecision WHERE itemID=?',(id,)).fetchone()[0],0)
    def test_invalid_upload_and_invalid_association(self):
        self.signin(2);data=self.item_data();data['image']=(io.BytesIO(b'<svg>bad</svg>'),'fake.png')
        self.assertEqual(self.post('/items/new',data).status_code,422);self.assertEqual(self.count('Item'),15)
        data=self.item_data();data['communities']=['999']
        self.assertEqual(self.post('/items/new',data).status_code,422);self.assertEqual(self.count('Item'),15)
    def test_user_role_updates_are_enforced_next_request(self):
        self.signin(1)
        self.assertEqual(self.post('/admin/users/4/role',{'roleID':'4'},'/admin/users').status_code,302)
        self.signin(4);self.assertEqual(self.client.get('/assessments').status_code,403)
        self.signin(1);self.post('/admin/users/1/role',{'roleID':'4'},'/admin/users')
        self.assertEqual(self.client.get('/admin/users').status_code,200)
    def test_all_templates_assets_and_custom_errors(self):
        for uid,paths in {1:['/','/items/1','/assessments','/items/1/assessment','/requests','/requests/3/assessment','/items/new','/items/1/edit','/items/1/delete','/admin/users'],2:['/items/new','/items/1/edit','/requests'],14:['/','/items/13','/requests']}.items():
            self.signin(uid)
            for path in paths:
                with self.subTest(user=uid,path=path):self.assertEqual(self.client.get(path).status_code,200)
        res=self.client.get('/missing-route');self.assertEqual(res.status_code,404);self.assertIn(b'We couldn',res.data)
        for file in ('css/styles.css','vendor/bootstrap/bootstrap.min.css','fonts/dm-sans.woff2'):
            with self.client.get('/static/'+file) as response:
                self.assertEqual(response.status_code,200)

    def test_transaction_rolls_back_history_and_status_together(self):
        from unittest.mock import patch
        original=models.execute
        before=self.count('AccessDecision')
        def fail_status(sql, params=()):
            if sql.startswith('UPDATE Item SET statusID'):
                raise RuntimeError('Simulated write failure')
            return original(sql,params)
        with self.app.app_context(),patch.object(models,'execute',side_effect=fail_status):
            with self.assertRaises(RuntimeError):
                models.record_item_decision(13,5,2,2,'Would approve, but the transaction fails.')
        self.assertEqual(self.count('AccessDecision'),before)
        self.assertEqual(self.item(13)['statusID'],3)

    def test_custom_500_handler(self):
        from unittest.mock import patch
        self.app.config['TESTING']=False
        with patch.object(models,'list_items',side_effect=RuntimeError('Test database unavailable')):
            with self.assertLogs(self.app.logger.name, level='ERROR'):
                result=self.client.get('/')
        self.assertEqual(result.status_code,500)
        self.assertIn(b'Please try again later',result.data)
        self.assertNotIn(b'Test database unavailable',result.data)

if __name__=='__main__':unittest.main()
