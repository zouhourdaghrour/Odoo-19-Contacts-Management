from odoo.exceptions import AccessError
from odoo.tests import TransactionCase, tagged


@tagged('post_install', '-at_install')
class TestContactSecurityAndCount(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        group_user = cls.env.ref('base.group_user')
        manager_group = cls.env.ref('mon_module.group_contact_manager')
        admin_group = cls.env.ref('mon_module.group_contact_admin')
        Users = cls.env['res.users'].with_context(no_reset_password=True)
        cls.user = Users.create({'name': 'U', 'login': 'tp4_user', 'group_ids': [(6, 0, group_user.ids)]})
        cls.manager = Users.create({'name': 'M', 'login': 'tp4_manager', 'group_ids': [(6, 0, manager_group.ids)]})
        cls.admin = Users.create({'name': 'A', 'login': 'tp4_admin', 'group_ids': [(6, 0, admin_group.ids)]})
        cls.category = cls.env['mon_module.category'].create({'name': 'Amis', 'description': 'x'})
        cls.c1 = cls.env['mon_module.contact'].create({'name': 'C1', 'category_id': cls.category.id})
        cls.c2 = cls.env['mon_module.contact'].create({
            'name': 'C2', 'category_id': cls.category.id, 'related_contact_ids': [(6, 0, cls.c1.ids)]})

    def test_contact_count(self):
        self.assertEqual(self.category.contact_count, 2)
        self.assertEqual(self.env['mon_module.category'].create({'name': 'Vide'}).contact_count, 0)
        action = self.category.action_view_contacts()
        self.assertEqual(self.env['mon_module.contact'].search(action['domain']), self.c1 + self.c2)

    def test_standard_user_read_only(self):
        contact = self.c1.with_user(self.user)
        self.assertEqual(contact.name, 'C1')
        with self.assertRaises(AccessError):
            contact.write({'name': 'X'})
        with self.assertRaises(AccessError):
            self.env['mon_module.contact'].with_user(self.user).create({'name': 'N'})
        with self.assertRaises(AccessError):
            self.category.with_user(self.user).write({'name': 'X'})

    def test_manager_can_create_write_not_delete(self):
        contact = self.env['mon_module.contact'].with_user(self.manager).create({'name': 'N'})
        contact.write({'name': 'N2'})
        with self.assertRaises(AccessError):
            contact.unlink()

    def test_admin_full_rights(self):
        contact = self.env['mon_module.contact'].with_user(self.admin).create({'name': 'N'})
        contact.unlink()
        self.category.with_user(self.admin).copy().unlink()

    def test_odoo_admin_is_module_admin(self):
        self.assertTrue(self.env.ref('base.user_admin').has_group('mon_module.group_contact_admin'))

    def test_category_pdf_report(self):
        action = self.category.action_export_pdf()
        # Odoo peut d'abord proposer la configuration de la mise en page des documents
        report_action = action.get('context', {}).get('report_action') or action
        self.assertEqual(report_action['report_name'], 'mon_module.report_categories_document')
        report = self.env.ref('mon_module.action_report_categories')
        html, _ = report._render_qweb_html(report.report_name, (self.category + self.category.copy()).ids)
        text = html.decode()
        self.assertIn('Amis', text)
        self.assertIn('C1', text)
        self.assertIn('Aucun contact', text)
