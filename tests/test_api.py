import json

from odoo.tests import HttpCase, tagged


@tagged('post_install', '-at_install')
class TestContactAPI(HttpCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        Users = cls.env['res.users'].with_context(no_reset_password=True)
        cls.manager = Users.create({
            'name': 'M', 'login': 'api_manager',
            'group_ids': [(6, 0, cls.env.ref('mon_module.group_contact_manager').ids)]})
        cls.reader = Users.create({
            'name': 'R', 'login': 'api_reader',
            'group_ids': [(6, 0, cls.env.ref('base.group_user').ids)]})
        cls.manager_key = cls._key(cls.manager)
        cls.reader_key = cls._key(cls.reader)
        cls.category = cls.env['mon_module.category'].create({'name': 'Collègues'})
        cls.contact = cls.env['mon_module.contact'].create(
            {'name': 'Alice', 'email': 'a@x.tn', 'category_id': cls.category.id})

    @classmethod
    def _key(cls, user):
        return cls.env['res.users.apikeys'].with_user(user).sudo()._generate(None, 'tp4-test', None)

    def _call(self, method, url, key=None, body=None):
        headers = {'Content-Type': 'application/json'}
        if key:
            headers['Authorization'] = 'Bearer %s' % key
        return self.url_open(url, data=body if body is None else json.dumps(body),
                             headers=headers, method=method)

    def test_unauthenticated(self):
        self.assertEqual(self._call('GET', '/api/contacts').status_code, 401)
        self.assertEqual(self._call('GET', '/api/contacts', key='bad').status_code, 401)

    def test_list_and_get(self):
        resp = self._call('GET', '/api/contacts?category_id=%s' % self.category.id, self.reader_key)
        self.assertEqual(resp.status_code, 200)
        data = resp.json()
        self.assertEqual(data['total'], 1)
        self.assertEqual(data['data'][0]['category']['name'], 'Collègues')
        resp = self._call('GET', '/api/contacts/%s' % self.contact.id, self.reader_key)
        self.assertEqual(resp.json()['data']['email'], 'a@x.tn')
        self.assertEqual(self._call('GET', '/api/contacts/999999', self.reader_key).status_code, 404)
        self.assertEqual(self._call('GET', '/api/contacts?limit=abc', self.reader_key).status_code, 400)

    def test_create(self):
        body = {'name': 'Bob', 'email': 'b@x.tn', 'category_id': self.category.id,
                'related_contact_ids': [self.contact.id]}
        resp = self._call('POST', '/api/contacts', self.manager_key, body)
        self.assertEqual(resp.status_code, 201, resp.text)
        created = resp.json()['data']
        self.assertEqual(created['related_contacts'][0]['id'], self.contact.id)
        self.assertTrue(self.env['mon_module.contact'].browse(created['id']).exists())

    def test_create_validation_and_rights(self):
        r = self._call('POST', '/api/contacts', self.manager_key, {'phone': '1'})
        self.assertEqual(r.status_code, 400)
        self.assertIn('name', r.json()['details'])
        r = self._call('POST', '/api/contacts', self.manager_key, {'name': 'X', 'email': 'nope'})
        self.assertEqual(r.status_code, 400)
        r = self._call('POST', '/api/contacts', self.manager_key, {'name': 'X', 'category_id': 99999})
        self.assertEqual(r.status_code, 400)
        r = self.url_open('/api/contacts', data='{bad', headers={
            'Content-Type': 'application/json', 'Authorization': 'Bearer %s' % self.manager_key})
        self.assertEqual(r.status_code, 400)
        r = self._call('POST', '/api/contacts', self.reader_key, {'name': 'X'})
        self.assertEqual(r.status_code, 403)
