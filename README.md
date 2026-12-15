# Odoo 19 – Contacts Management Module

A custom Odoo 19 module designed to enhance contact management through categorization, related contacts, PDF reporting, role-based access control, REST API integration, and an interactive Kanban dashboard.

Developed as part of an academic project using **Odoo 19**.

---

## Overview

The Contacts Management module extends Odoo's contact management capabilities by providing a dedicated application to organize, manage, and monitor contacts efficiently.

It includes advanced features such as contact relationships, category management, PDF report generation, user permissions, and REST API endpoints.

## Key Features

### 1. Contact Management
- Create, edit, delete, and view contacts.
- Manage contact information, including name, email, phone, and company.
- Associate contacts with categories.
- Establish relationships between contacts.
- Search and filter contacts.

### 2. Category Management
- Create and manage contact categories.
- Associate multiple contacts with categories.
- Display contacts belonging to each category.

### 3. PDF Reports
- Export selected contacts to PDF.
- Generate PDF reports by category.
- Print contact lists directly from Odoo.

### 4. Kanban Dashboard
- Interactive dashboard displaying contact categories.
- Display the number of contacts in each category.
- Navigate directly to contacts associated with a category.
- Export category reports.

### 5. Security and Access Control

The module implements role-based access control with three levels:

| Role | Permissions |
|---|---|
| Standard User | Read contacts and categories |
| Manager | Read, create, and update |
| Administrator | Full access, including deletion |

### 6. REST API

The module provides REST API endpoints for external applications.

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/contacts` | Retrieve contacts |
| GET | `/api/contacts/<id>` | Retrieve a specific contact |
| POST | `/api/contacts` | Create a new contact |

API features:
- Bearer token authentication using Odoo API keys.
- JSON request and response format.
- Search and pagination support.
- Category-based filtering.
- HTTP error handling and access control.

---

## Screenshots

### Contact Management

**Contacts List**

![Contacts List](screenshots/contacts.jpg)

**Add a New Contact**

![Add Contact](screenshots/ajouter_un_contact.jpg)

### Category Management

![Categories](screenshots/categories.jpg)

**Contacts by Category**

![Contacts by Category](screenshots/contact_par_categorie.jpg)

### Kanban Dashboard

![Kanban Dashboard](screenshots/tableau_de_bord.jpg)

### PDF Reports

**Contact List PDF**

![Contact PDF](screenshots/liste_contact_PDF.jpg)

**Contacts by Category PDF**

![Category PDF](screenshots/liste_categorie_par_client_PDF.jpg)

---

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend development |
| Odoo 19 | ERP framework |
| PostgreSQL | Database management |
| XML | Views and interface configuration |
| CSV | Access control configuration |
| REST API | External application integration |
| Postman | API testing |
| QWeb | PDF report generation |
| Git & GitHub | Version control |

---

## Project Structure

```text
mon_module/
│
├── controllers/
│   ├── __init__.py
│   └── contact_api.py
│
├── models/
│   ├── __init__.py
│   ├── contacts.py
│   └── category.py
│
├── reports/
│   └── contact_report.xml
│
├── security/
│   ├── contact_security.xml
│   └── ir.model.access.csv
│
├── views/
│   ├── contact_views.xml
│   ├── category_views.xml
│   └── dashboard_views.xml
│
├── tests/
│   ├── test_api.py
│   └── test_contact.py
│
├── docs/
│   └── mon_module_API.postman_collection.json
│
├── screenshots/
│
├── __init__.py
├── __manifest__.py
├── README_INSTALLATION.txt
└── README_TP4.md
```

---

## Installation

### Prerequisites

- Odoo 19
- Python environment compatible with Odoo 19
- PostgreSQL
- Postman (optional, for API testing)

### Steps

**1. Clone the repository**

```bash
git clone https://github.com/zouhourdaghrour/Odoo-19-Contacts-Management.git
```

**2. Copy the module**

Copy the `mon_module` directory into your Odoo custom addons directory.

**3. Configure the addons path**

Make sure the custom addons directory is included in your Odoo configuration.

**4. Restart Odoo**

Restart the Odoo server.

**5. Install the module**

- Open Odoo in your browser.
- Activate Developer Mode if necessary.
- Navigate to Apps.
- Update the Apps List.
- Search for "Gestion des contacts".
- Click Install.

**6. Access the application**

Open the Odoo home page and select **Gestion des contacts**.

---

## API Documentation

A Postman collection is available in:

`docs/mon_module_API.postman_collection.json`

### Authentication

API requests require an Odoo API key in the Authorization header:

```http
Authorization: Bearer YOUR_API_KEY
```

### Example: Retrieve Contacts

```http
GET http://localhost:8069/api/contacts
```

### Example: Create a Contact

```http
POST http://localhost:8069/api/contacts
Content-Type: application/json
Authorization: Bearer YOUR_API_KEY
```

Request body:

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

---

## Automated Tests

The module includes automated tests covering:

- Contact management.
- Category relationships.
- Role-based permissions.
- REST API functionality.

Run the tests on a dedicated test database:

```bash
./odoo-bin -d TEST_DATABASE -i mon_module --test-enable --test-tags /mon_module --stop-after-init
```

---

## Security

- Role-based access control.
- API key authentication.
- Permission checks on API operations.
- No unnecessary privilege escalation through `sudo()` in API requests.

Never publish real API keys, passwords, or sensitive configuration data.

---

## Author

**Zouhour Daghrour**

Software Engineering Student  
ISSAT Sousse – Tunisia

GitHub: [@zouhourdaghrour](https://github.com/zouhourdaghrour)

---

## License

This project is distributed under the LGPL-3 license, as specified in the Odoo module manifest.

Developed for educational purposes.
