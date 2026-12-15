from odoo import models, fields

class Contact(models.Model):
    _name = 'mon_module.contact'
    _description = 'Gestion des contacts'
    _rec_name = 'name'

    name = fields.Char(string="Nom", required=True)
    phone = fields.Char(string="Téléphone")
    email = fields.Char(string="Email")
    company = fields.Char(string="Société")
    category_id = fields.Many2one('mon_module.category', string="Catégorie")
    related_contact_ids = fields.Many2many(
        'mon_module.contact', 'contact_relation_rel',
        'contact_id', 'related_contact_id', string="Contacts liés"
    )
