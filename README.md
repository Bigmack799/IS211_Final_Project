
# Quality & Technology Insights

## IS 211 Final Project
**Software Application Programming II**

**Author:** Roberto Mack  
**Institution:** CUNY School of Professional Studies  
**Semester:** Fall 2026  
**Project Selection:** Option 2 - Blogging Application

## Project Overview

Quality & Technology Insights is a database-driven blogging
application developed using Python, Flask, SQLite, HTML,
CSS, and Bootstrap.

The application provides a platform for publishing and
managing articles related to manufacturing quality,
information technology, data analytics, cybersecurity,
artificial intelligence, and professional development.

The project combines my professional experience in
manufacturing quality assurance with my academic studies
in Information Systems.

## Application Features

### Public Interface
- Professional and responsive homepage
- Display of published blog articles
- Reverse chronological article ordering
- Article categories, authors, and publication dates
- Unpublished articles hidden from public visitors

### User Authentication
- Username and password authentication
- Session-based access management
- Protected administrative routes
- Login and logout functionality
- Invalid credential handling

### Administrative Dashboard
- Total blog post count
- Published blog post count
- Total category count
- Publication status indicators
- Associated post counts for categories

### Blog Post Management
- Create new blog posts
- View existing blog posts
- Edit blog posts
- Delete blog posts
- Publish and unpublish articles
- Assign articles to categories

### Category Management
- Create categories
- Edit category names
- Delete categories
- Display associated post counts

## Technologies Used

| Technology | Purpose |
|------------|---------|
| Python | Application programming |
| Flask | Web application framework |
| SQLite | Relational database |
| SQL | Database operations |
| Jinja2 | Dynamic HTML templates |
| HTML5 | Web page structure |
| CSS3 | Custom styling |
| Bootstrap | Responsive interface |
| Git | Version control |
| GitHub | Source code repository |

## Project Structure

```text
IS211_Final_Project/
├── app.py
├── database.py
├── schema.sql
├── seed.py
├── blog.db
├── requirements.txt
├── README.md
├── .gitignore
├── static/
│   └── style.css
└── templates/
    ├── add_category.html
    ├── add_post.html
    ├── base.html
    ├── dashboard.html
    ├── edit_category.html
    ├── edit_post.html
    ├── index.html
    └── login.html
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Bigmack799/IS211_Final_Project.git
cd IS211_Final_Project
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS or Linux:

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Run the application

```bash
python app.py
```

### 6. Access the application

Open a web browser and navigate to:

http://127.0.0.1:5000

## Database

The application uses SQLite to store user accounts,
blog posts, and categories.

The schema.sql file defines the database structure,
while database.py manages database operations.
The seed.py file supports initialization of demonstration
users and categories.

## Application Routes

| Route | Purpose |
|-------|---------|
| / | Public homepage |
| /login | User authentication |
| /logout | End authenticated session |
| /dashboard | Administrative dashboard |
| /posts/add | Create a blog post |
| /posts/<post_id>/edit | Edit a blog post |
| /posts/<post_id>/delete | Delete a blog post |
| /categories/add | Create a category |
| /categories/<category_id>/edit | Edit a category |
| /categories/<category_id>/delete | Delete a category |

## Functional Testing

The following functionality was tested during development:

- Successful and unsuccessful login attempts
- Logout and session management
- Unauthorized dashboard access prevention
- Unauthorized category creation prevention
- Blog post creation, modification, and deletion
- Article publishing and unpublishing
- Category creation, modification, and deletion
- Category assignment and associated post counts
- Public homepage article visibility
- Dashboard statistics

## Demonstration Data

The final demonstration contains three blog posts,
two published articles, and six categories.

## Security and Limitations

This application was developed for educational purposes
and is intended to run in a local development environment.

Additional security measures, configuration management,
and production deployment procedures would be necessary
before making the application publicly available.

## Learning Outcomes

This project demonstrates the practical application of
concepts introduced throughout IS 211, including Python
programming, relational databases, SQL operations,
web application development, authentication, HTML
templates, and version control.

Developing this application provided an opportunity to
integrate these concepts into a functional web-based
information system.

## Author

Roberto Mack

CUNY School of Professional Studies

Bachelor of Science in Information Systems

GitHub: https://github.com/Bigmack799

## Acknowledgments

Developed as the final course project for IS 211,
Software Application Programming II, Fall 2026.
