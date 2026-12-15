{
    'name': 'Gestion des contacts',
    'version': '1.1.0',
    'category': 'Contacts',
    'summary': 'Gestion des contacts, catégories, relations, rapports PDF, sécurité, API REST et tableau de bord',
    'author': 'Zouhour Daghrour',
    'license': 'LGPL-3',
    'depends': ['base', 'web'],
    'data': [
        'security/contact_security.xml',
        'security/ir.model.access.csv',
        'reports/contact_report.xml',
        'views/contact_views.xml',
        'views/category_views.xml',
        'views/dashboard_views.xml',
    ],
    'application': True,
    'installable': True,
}
