# Gestion des contacts — TP4 (Odoo 19)

Module `mon_module` (nom technique inchangé). Il contient tout le TP3 (contacts, catégories, contacts liés, rapport PDF)
et ajoute le TP4 : sécurité par groupes, API REST, filtres et tableau de bord Kanban.

## 1. Installation / mise à niveau

**Important : sauvegarde l'ancien dossier `mon_module` avant de le remplacer. Ne désinstalle pas le module et ne supprime pas ta base.**

1. Arrête Odoo.
2. Remplace le dossier `mon_module` de ton dossier d'addons par celui de ce ZIP.
3. Redémarre Odoo en mettant le module à jour :
   `./odoo-bin -d TA_BASE -u mon_module` (ou : Applications → Mettre à jour la liste des applications → ouvrir « Gestion des contacts » → Mettre à niveau).
4. Recharge la page (Ctrl+F5). Le menu **Gestion des contacts** est dans le Home (identifiant XML `menu_contact_root` inchangé, `application: True`).

Aucune donnée existante n'est modifiée (contacts et catégories conservés). Les champs ajoutés sont calculés, sans nouvelle colonne en base.

## 2. Menus

- **Gestion des contacts** → **Contacts** (liste/formulaire, filtres, panneau de catégories)
- **Gestion des contacts** → **Catégories** (liste/formulaire, avec bouton « Contacts »)
- **Gestion des contacts** → **Tableau de bord** (Kanban : une carte par catégorie)

## 3. Groupes et permissions

| Rôle | Groupe | Contacts | Catégories |
|---|---|---|---|
| Utilisateur standard | `base.group_user` | lecture | lecture |
| Gestionnaire | `Gestion des contacts / Gestionnaire` | lecture, création, modification | lecture, création, modification |
| Administrateur | `Gestion des contacts / Administrateur` | tous les droits (dont suppression) | tous les droits |

- Le groupe Administrateur implique Gestionnaire, qui implique Utilisateur.
- L'administrateur Odoo (groupe Paramètres) reçoit automatiquement le groupe Administrateur du module.
- Pour donner un rôle : Paramètres → Utilisateurs → ouvrir l'utilisateur → section « Gestion des contacts ».
- Les menus restent visibles pour tous les utilisateurs internes (lecture seule par défaut). Un utilisateur sans droit d'écriture verra une erreur d'accès s'il essaie de modifier.
- Fichier : `security/ir.model.access.csv` (+ `security/contact_security.xml` pour les groupes).

## 4. Rapport PDF

- Dans **Contacts** (vue liste), coche un ou plusieurs contacts (case de gauche, ou la case en-tête pour tout sélectionner), puis clique sur **Exporter PDF**.
- Autre accès : même sélection → menu **Imprimer** → « Liste des contacts ».
- Le rapport est déclaré dans `reports/contact_report.xml`, listé dans le manifest.
- **PDF par catégorie** : dans **Catégories** (liste ou formulaire), le bouton **Exporter PDF** génère le PDF des contacts de la catégorie (sur la liste : coche une ou plusieurs catégories ; une section par catégorie). Il existe aussi sur chaque carte du **Tableau de bord** et dans le menu **Imprimer** (« Contacts par catégorie »).
- Si Odoo affiche d'abord la fenêtre « Configurer la mise en page du document », valide-la une fois, puis recommence.
- Nécessite `wkhtmltopdf` installé sur le serveur Odoo (comme tout rapport PDF Odoo).

## 5. Tableau de bord Kanban

Menu **Gestion des contacts → Tableau de bord** : une carte par catégorie avec le nom, la description et le nombre de contacts (pastille). Le bouton **Voir les contacts** ouvre la liste des contacts de cette catégorie.

## 6. Filtres (liste des contacts)

Panneau latéral **Catégories** (avec compteurs, sélection multiple), filtres « Avec catégorie », « Sans catégorie », « Avec contacts liés », regroupement par Catégorie ou Société, recherche sur nom/email/téléphone/société.

## 7. API REST

Authentification : **clé API Odoo** envoyée dans l'en-tête `Authorization: Bearer <clé>` (`auth='bearer'`). Les requêtes s'exécutent avec les droits de l'utilisateur propriétaire de la clé (pas de `sudo`).
Sans clé valide, Odoo répond **401** (corps HTML standard d'Odoo, pas du JSON).

**Créer une clé** : avatar (en haut à droite) → Mon profil → onglet Sécurité du compte → Nouvelle clé API. Copie-la immédiatement (elle n'est affichée qu'une fois).

### GET /api/contacts
Paramètres optionnels : `limit` (défaut 80, max 200), `offset`, `category_id`, `search` (nom, email, téléphone, société).
```json
{
  "status": "success", "total": 2, "count": 2, "limit": 80, "offset": 0,
  "data": [
    {"id": 1, "name": "Ali", "phone": "123", "email": "ali@x.tn", "company": "ACME",
     "category": {"id": 1, "name": "Amis"}, "related_contacts": []},
    {"id": 2, "name": "Sara", "phone": null, "email": null, "company": null,
     "category": null, "related_contacts": [{"id": 1, "name": "Ali"}]}
  ]
}
```

### GET /api/contacts/<id>
Réponse 200 : `{"status": "success", "data": { ...contact... }}`
Réponse 404 : `{"status": "error", "code": 404, "message": "Contact introuvable (id=9999)."}`

### POST /api/contacts
En-tête `Content-Type: application/json`. Corps :
```json
{
  "name": "Nour Ben Ali",
  "phone": "+216 20 000 000",
  "email": "nour@example.com",
  "company": "ISSAT",
  "category_id": 1,
  "related_contact_ids": [1]
}
```
Seul `name` est obligatoire. Réponse **201** : `{"status": "success", "data": { ...contact créé... }}`

Erreur **400** (exemple) :
```json
{"status": "error", "code": 400, "message": "Données invalides.",
 "details": {"name": "Champ obligatoire (texte non vide).", "email": "Adresse email invalide."}}
```

### Codes HTTP
200 OK · 201 créé · 400 données/paramètres invalides ou JSON invalide · 401 clé absente/invalide · 403 droits insuffisants (ex. utilisateur standard sur POST) · 404 contact introuvable.

## 8. Tests avec Postman

1. Importe `docs/mon_module_API.postman_collection.json` (Import → fichier).
2. Dans la collection → onglet Variables : renseigne `base_url` (ex. `http://localhost:8069`) et `api_key`.
3. Lance, dans l'ordre : **GET /api/contacts**, **GET /api/contacts/1**, **POST /api/contacts**.

Sans Postman (curl) :
```bash
curl -H "Authorization: Bearer VOTRE_CLE" http://localhost:8069/api/contacts
curl -H "Authorization: Bearer VOTRE_CLE" http://localhost:8069/api/contacts/1
curl -X POST -H "Authorization: Bearer VOTRE_CLE" -H "Content-Type: application/json" \
     -d '{"name":"Nour Ben Ali","category_id":1}' http://localhost:8069/api/contacts
```

## 9. Tests automatiques du module

`./odoo-bin -d BASE_DE_TEST -i mon_module --test-enable --test-tags /mon_module --stop-after-init`
(fichiers `tests/test_contact.py` et `tests/test_api.py` : droits par rôle, compteur de catégorie, routes API).
À lancer sur une base de test, pas sur ta base de travail.

## 10. Structure

```
mon_module/
├── __init__.py, __manifest__.py, README_TP4.md, README_INSTALLATION.txt
├── models/ (contacts.py, category.py)
├── controllers/ (contact_api.py)
├── security/ (contact_security.xml, ir.model.access.csv)
├── reports/contact_report.xml
├── views/ (contact_views.xml, category_views.xml, dashboard_views.xml)
├── tests/ (test_contact.py, test_api.py)
└── docs/mon_module_API.postman_collection.json
```
