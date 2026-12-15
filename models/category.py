from odoo import api, fields, models


class Category(models.Model):
    _name = 'mon_module.category'
    _description = 'Catégorie de contact'
    _rec_name = 'name'

    name = fields.Char(string="Nom de la catégorie", required=True)
    description = fields.Text(string="Description")
    contact_ids = fields.One2many(
        'mon_module.contact', 'category_id', string="Contacts")
    contact_count = fields.Integer(
        string="Nombre de contacts", compute='_compute_contact_count')

    @api.depends('contact_ids')
    def _compute_contact_count(self):
        groups = self.env['mon_module.contact']._read_group(
            [('category_id', 'in', self.ids)],
            ['category_id'], ['__count'])
        counts = {category.id: count for category, count in groups}
        for record in self:
            record.contact_count = counts.get(record.id, 0)

    def action_view_contacts(self):
        """Ouvre la liste des contacts de la catégorie."""
        self.ensure_one()
        return {
            'type': 'ir.actions.act_window',
            'name': self.env._("Contacts : %s", self.name),
            'res_model': 'mon_module.contact',
            'view_mode': 'list,form',
            'domain': [('category_id', '=', self.id)],
            'context': {'default_category_id': self.id},
        }

    def action_export_pdf(self):
        """Génère le PDF des contacts de la ou des catégories."""
        return self.env.ref('mon_module.action_report_categories').report_action(self)
