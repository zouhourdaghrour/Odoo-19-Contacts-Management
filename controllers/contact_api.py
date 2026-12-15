import json
import re

from odoo import http
from odoo.exceptions import AccessError, UserError, ValidationError
from odoo.http import request

CONTACT_MODEL = 'mon_module.contact'
CATEGORY_MODEL = 'mon_module.category'
EMAIL_RE = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')
MAX_LIMIT = 200
DEFAULT_LIMIT = 80
TEXT_FIELDS = ('phone', 'email', 'company')


class ContactAPIError(Exception):
    def __init__(self, status, message, details=None):
        super().__init__(message)
        self.status = status
        self.message = message
        self.details = details


class ContactAPI(http.Controller):
    """API REST des contacts.

    Authentification : clé API Odoo dans l'en-tête
    ``Authorization: Bearer <clé>`` (auth='bearer'). Les requêtes sont exécutées
    avec les droits de l'utilisateur propriétaire de la clé (pas de sudo).
    """

    # ------------------------------------------------------------------ helpers
    @staticmethod
    def _error(status, message, details=None):
        body = {'status': 'error', 'code': status, 'message': message}
        if details:
            body['details'] = details
        return _json_response(body, status)

    @staticmethod
    def _serialize(contact):
        return {
            'id': contact.id,
            'name': contact.name or None,
            'phone': contact.phone or None,
            'email': contact.email or None,
            'company': contact.company or None,
            'category': {
                'id': contact.category_id.id,
                'name': contact.category_id.name,
            } if contact.category_id else None,
            'related_contacts': [
                {'id': c.id, 'name': c.name} for c in contact.related_contact_ids
            ],
        }

    @staticmethod
    def _check_access(operation):
        try:
            request.env[CONTACT_MODEL].check_access(operation)
        except AccessError:
            raise ContactAPIError(
                403, "Accès refusé : droits insuffisants sur les contacts.")

    @staticmethod
    def _parse_json_body():
        raw = request.httprequest.get_data(as_text=True)
        if not raw.strip():
            raise ContactAPIError(400, "Corps de requête JSON manquant.")
        try:
            data = json.loads(raw)
        except ValueError:
            raise ContactAPIError(400, "JSON invalide.")
        if not isinstance(data, dict):
            raise ContactAPIError(400, "Le corps JSON doit être un objet.")
        return data

    @staticmethod
    def _to_int(value, label, minimum=0):
        if isinstance(value, bool):
            raise ContactAPIError(400, "Paramètre invalide : %s." % label)
        try:
            number = int(value)
        except (TypeError, ValueError):
            raise ContactAPIError(400, "Paramètre invalide : %s." % label)
        if number < minimum:
            raise ContactAPIError(400, "Paramètre invalide : %s." % label)
        return number

    def _validate_payload(self, data):
        """Valide le JSON de création et retourne les valeurs ORM."""
        errors = {}
        allowed = {'name', 'phone', 'email', 'company',
                   'category_id', 'related_contact_ids'}
        unknown = sorted(set(data) - allowed)
        if unknown:
            errors['unknown_fields'] = unknown

        vals = {}
        name = data.get('name')
        if not isinstance(name, str) or not name.strip():
            errors['name'] = "Champ obligatoire (texte non vide)."
        else:
            vals['name'] = name.strip()

        for field in TEXT_FIELDS:
            if field in data and data[field] is not None:
                if not isinstance(data[field], str):
                    errors[field] = "Doit être du texte."
                else:
                    vals[field] = data[field].strip() or False
        if vals.get('email') and not EMAIL_RE.match(vals['email']):
            errors['email'] = "Adresse email invalide."

        env = request.env
        if data.get('category_id') is not None:
            cid = data['category_id']
            if isinstance(cid, bool) or not isinstance(cid, int):
                errors['category_id'] = "Doit être un entier."
            elif not env[CATEGORY_MODEL].browse(cid).exists():
                errors['category_id'] = "Catégorie introuvable (id=%s)." % cid
            else:
                vals['category_id'] = cid

        if data.get('related_contact_ids') is not None:
            ids = data['related_contact_ids']
            if not isinstance(ids, list) or any(
                    isinstance(i, bool) or not isinstance(i, int) for i in ids):
                errors['related_contact_ids'] = "Doit être une liste d'entiers."
            else:
                existing = env[CONTACT_MODEL].browse(ids).exists()
                missing = sorted(set(ids) - set(existing.ids))
                if missing:
                    errors['related_contact_ids'] = "Contacts introuvables : %s." % missing
                else:
                    vals['related_contact_ids'] = [(6, 0, existing.ids)]

        if errors:
            raise ContactAPIError(400, "Données invalides.", errors)
        return vals

    # ------------------------------------------------------------------- routes
    @http.route('/api/contacts', type='http', auth='bearer',
                methods=['GET'], csrf=False)
    def list_contacts(self, **params):
        try:
            self._check_access('read')
            limit = self._to_int(params.get('limit', DEFAULT_LIMIT), 'limit', 1)
            limit = min(limit, MAX_LIMIT)
            offset = self._to_int(params.get('offset', 0), 'offset', 0)
            domain = []
            if params.get('category_id'):
                domain.append(('category_id', '=',
                               self._to_int(params['category_id'], 'category_id', 1)))
            if params.get('search'):
                term = params['search']
                domain += ['|', '|', '|',
                           ('name', 'ilike', term), ('email', 'ilike', term),
                           ('phone', 'ilike', term), ('company', 'ilike', term)]
            model = request.env[CONTACT_MODEL]
            total = model.search_count(domain)
            contacts = model.search(domain, limit=limit, offset=offset, order='id')
            return _json_response({
                'status': 'success',
                'total': total,
                'count': len(contacts),
                'limit': limit,
                'offset': offset,
                'data': [self._serialize(c) for c in contacts],
            })
        except ContactAPIError as e:
            return self._error(e.status, e.message, e.details)
        except AccessError:
            return self._error(403, "Accès refusé.")

    @http.route('/api/contacts/<int:contact_id>', type='http', auth='bearer',
                methods=['GET'], csrf=False)
    def get_contact(self, contact_id, **params):
        try:
            self._check_access('read')
            contact = request.env[CONTACT_MODEL].browse(contact_id).exists()
            if not contact:
                raise ContactAPIError(404, "Contact introuvable (id=%s)." % contact_id)
            contact.check_access('read')
            return _json_response({'status': 'success', 'data': self._serialize(contact)})
        except ContactAPIError as e:
            return self._error(e.status, e.message, e.details)
        except AccessError:
            return self._error(403, "Accès refusé.")

    @http.route('/api/contacts', type='http', auth='bearer',
                methods=['POST'], csrf=False)
    def create_contact(self, **params):
        try:
            self._check_access('create')
            vals = self._validate_payload(self._parse_json_body())
            contact = request.env[CONTACT_MODEL].create(vals)
            return _json_response(
                {'status': 'success', 'data': self._serialize(contact)}, 201)
        except ContactAPIError as e:
            return self._error(e.status, e.message, e.details)
        except AccessError:
            return self._error(403, "Accès refusé.")
        except (ValidationError, UserError) as e:
            return self._error(400, str(e))


def _json_response(payload, status=200):
    return request.make_response(
        json.dumps(payload, ensure_ascii=False),
        headers=[('Content-Type', 'application/json; charset=utf-8')],
        status=status,
    )
