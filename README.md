# 📚 GyanPustak

GyanPustak is a database-driven online book platform designed primarily for college students to browse, buy, rent, and access textbooks in multiple formats.

The project integrates students, books, courses, universities, orders, carts, reviews, and administrative workflows into a structured relational database.

---

## ✨ Features

- 📖 Browse and search books
- 🛒 Add books to cart
- 🛍️ Buy or rent books
- 📚 Support for new, used, and electronic books
- 🎓 Course and university integration
- ⭐ Book reviews and ratings
- 🎫 Trouble ticket management
- 👥 Role-based access control
- 🔐 Password hashing using Bcrypt
- 📊 MySQL relational database
- 📦 Order and inventory management
- 🔄 Order and ticket lifecycle management
- 👨‍🏫 Course-required and recommended books

---

## 🎯 Project Objectives

- Design an Entity-Relationship (ER) model for the system
- Convert the ER model into a normalized relational schema
- Implement the database using MySQL
- Develop Python-based interfaces for database interaction
- Simulate real-world operations of an online book platform
- Test the system using sample data and database constraints

---

## 🛠️ Technology Stack

| Technology | Purpose |
|------------|---------|
| 🐍 Python | Application logic |
| 🗄️ MySQL | Relational database |
| 🎨 Streamlit | User interface |
| 🔐 Bcrypt | Password hashing |

---

## 🏗️ System Overview

```text
                    ┌─────────────────────┐
                    │      Streamlit      │
                    │    User Interface   │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │       Python        │
                    │   Application Logic │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │        MySQL        │
                    │   Relational DB     │
                    └─────────────────────┘