"""Template rendering checks, not SQL or authorisation integration tests."""
import unittest
from copy import deepcopy
from flask import render_template
from preview import create_preview_app
from preview_data import SAMPLE_ITEMS

class Templates(unittest.TestCase):
    def setUp(self):
        self.app=create_preview_app();self.app.config['TESTING']=True
        self.client=self.app.test_client()
    def test_three_main_screens_render(self):
        for path in ('/','/items/14','/items/3','/items/5/assessment'):
            with self.subTest(path=path):
                response=self.client.get(path)
                self.assertEqual(response.status_code,200)
                self.assertIn(b'Design preview',response.data)
                self.assertIn(b'/static/css/styles.css',response.data)
                self.assertNotIn(b'href="index.html"',response.data)
    def test_filters_and_empty_result(self):
        res=self.client.get('/?access=2&community=3')
        self.assertIn(b'Workshop programme',res.data)
        self.assertNotIn(b'Ceremony recording',res.data)
        self.assertIn(b'No items found',self.client.get('/?search=not-a-match').data)
    def test_restricted_response_has_no_internal_content(self):
        for path in ('/','/items/3'):
            res=self.client.get(path)
            self.assertNotIn(b'INTERNAL_ONLY_SENTINEL',res.data)
        self.assertEqual(self.client.get('/items/5').status_code,404)
    def test_preview_writes_are_unavailable(self):
        for path in ('/items/3','/items/5/assessment'):
            res=self.client.get(path)
            self.assertIn(b'disabled',res.data)
            self.assertEqual(self.client.post(path,data={'statement':'Test'}).status_code,405)
    def test_community_selector_loads_existing_text(self):
        res=self.client.get('/items/5/assessment?community_id=6')
        self.assertIn(b'Further consultation is required before public release.',res.data)
        self.assertIn(b'value="6"',res.data)
        self.assertEqual(self.client.get('/items/5/assessment?community_id=999').status_code,404)
    def test_public_object_visual_is_bundled(self):
        res=self.client.get('/items/14')
        self.assertIn(b'/static/img/sample-programme.png',res.data)
        with self.client.get('/static/img/sample-programme.png') as image:
            self.assertEqual(image.status_code,200)
    def test_template_guard_hides_assessment_data(self):
        with self.app.test_request_context('/'):
            page=render_template('item-assessment.html',item=deepcopy(SAMPLE_ITEMS[5]),permissions={})
        self.assertIn('Restricted assessment',page)
        self.assertNotIn('Fictional teaching record awaiting',page)
        self.assertNotIn('communityDescription',page)
    def test_backend_values_and_errors_are_displayed_safely(self):
        item=deepcopy(SAMPLE_ITEMS[3])
        with self.app.test_request_context('/'):
            page=render_template('item-details.html',item=item,permissions={'can_request':True},
                values={'statement':'<script>example</script>'},
                errors={'access_request':{'statement':['Enter a meaningful purpose.']}})
        self.assertIn('Enter a meaningful purpose.',page)
        self.assertIn('&lt;script&gt;example',page)
        self.assertNotIn('<script>example',page)
    def test_comment_markup_is_escaped(self):
        with self.app.test_request_context('/'):
            page=render_template('item-assessment.html',item=deepcopy(SAMPLE_ITEMS[5]),
                permissions={'can_assess':True},comments=[{'body':'<script>bad()</script>'}])
        self.assertIn('&lt;script&gt;bad()',page)
        self.assertNotIn('<script>bad()',page)
    def test_home_can_render_before_data_is_supplied(self):
        with self.app.test_request_context('/'):
            page=render_template('index.html')
        self.assertIn('No items found',page)

    def test_real_action_can_be_enabled_when_backend_supplies_csrf(self):
        self.app.jinja_env.globals['csrf_token']=lambda:'test-token-only'
        with self.app.test_request_context('/'):
            page=render_template('item-details.html',item=deepcopy(SAMPLE_ITEMS[3]),
                permissions={'can_request':True},actions={'access_request':'/example-request-handler'},
                preview_mode=False)
        self.assertIn('action="/example-request-handler"',page)
        self.assertIn('name="csrf_token" value="test-token-only"',page)
        self.assertNotIn(' disabled',page)

if __name__=='__main__':unittest.main()
