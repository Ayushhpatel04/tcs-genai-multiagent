"""
setup_database.py
Creates a SQLite database with synthetic customer data and support tickets.
Run this once to initialize the database.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "customer_support.db")


def create_database():
    """Create SQLite database with customer profiles and support tickets."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # ── Create Tables ──────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            customer_id INTEGER PRIMARY KEY,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            plan_type TEXT NOT NULL,
            signup_date TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Active'
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS support_tickets (
            ticket_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            subject TEXT NOT NULL,
            description TEXT NOT NULL,
            priority TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Open',
            category TEXT NOT NULL,
            created_date TEXT NOT NULL,
            resolved_date TEXT,
            resolution_notes TEXT,
            FOREIGN KEY (customer_id) REFERENCES customers (customer_id)
        )
    """)

    # ── Insert Synthetic Customer Data ─────────────────────────────
    customers = [
        (1, "Ema", "Johnson", "ema.johnson@email.com", "+1-555-0101",
         "Premium", "2023-06-15", "Active"),
        (2, "Carlos", "Rivera", "carlos.rivera@email.com", "+1-555-0102",
         "Basic", "2023-09-22", "Active"),
        (3, "Sarah", "Chen", "sarah.chen@email.com", "+1-555-0103",
         "Enterprise", "2022-12-01", "Active"),
        (4, "James", "Thompson", "james.t@email.com", "+1-555-0104",
         "Premium", "2024-01-10", "Active"),
        (5, "Priya", "Sharma", "priya.sharma@email.com", "+1-555-0105",
         "Basic", "2024-03-05", "Inactive"),
        (6, "Michael", "O'Brien", "michael.obrien@email.com", "+1-555-0106",
         "Enterprise", "2023-02-18", "Active"),
        (7, "Aisha", "Patel", "aisha.patel@email.com", "+1-555-0107",
         "Premium", "2023-11-30", "Active"),
        (8, "David", "Kim", "david.kim@email.com", "+1-555-0108",
         "Basic", "2024-05-20", "Active"),
        (9, "Laura", "Martinez", "laura.m@email.com", "+1-555-0109",
         "Premium", "2023-08-12", "Active"),
        (10, "Robert", "Wilson", "robert.wilson@email.com", "+1-555-0110",
         "Enterprise", "2022-07-25", "Active"),
    ]

    cursor.executemany(
        "INSERT OR REPLACE INTO customers VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        customers,
    )

    # ── Insert Synthetic Support Tickets ───────────────────────────
    tickets = [
        (101, 1, "Login Issue", "Unable to login after password reset. Getting error code 403.",
         "High", "Resolved", "Account Access", "2024-11-01", "2024-11-02",
         "Password reset link re-sent. Customer confirmed access restored."),
        (102, 1, "Billing Discrepancy",
         "Charged $49.99 instead of $29.99 on Premium plan.",
         "Medium", "Resolved", "Billing", "2024-12-15", "2024-12-17",
         "Refund of $20 processed. Billing corrected for next cycle."),
        (103, 1, "Feature Request", "Would like dark mode support in the dashboard.",
         "Low", "Open", "Feature Request", "2025-01-20", None, None),
        (104, 2, "Slow Performance",
         "Dashboard takes over 30 seconds to load during peak hours.",
         "High", "Resolved", "Technical", "2024-10-10", "2024-10-12",
         "Server-side caching implemented. Load time reduced to 3 seconds."),
        (105, 2, "Data Export Failed",
         "CSV export returns empty file for last month's reports.",
         "Medium", "Open", "Technical", "2025-02-01", None, None),
        (106, 3, "API Rate Limiting",
         "Enterprise API hitting rate limits during batch processing.",
         "High", "Resolved", "Technical", "2024-09-05", "2024-09-06",
         "Rate limit increased to 10,000 requests/min for Enterprise tier."),
        (107, 3, "SSO Integration",
         "Need help configuring SAML SSO with Azure Active Directory.",
         "Medium", "Resolved", "Integration", "2024-11-20", "2024-11-25",
         "SSO configured and tested. Documentation shared with IT team."),
        (108, 4, "Refund Request",
         "Requesting refund for double charge in December.",
         "High", "Resolved", "Billing", "2025-01-05", "2025-01-07",
         "Double charge confirmed. Full refund of $29.99 processed."),
        (109, 5, "Account Cancellation",
         "Requesting account cancellation and data deletion.",
         "Medium", "Resolved", "Account Access", "2024-12-01", "2024-12-03",
         "Account cancelled. Data deletion scheduled per retention policy."),
        (110, 6, "Custom Report Builder",
         "Need a custom analytics dashboard for quarterly reporting.",
         "Low", "Open", "Feature Request", "2025-02-10", None, None),
        (111, 7, "Payment Method Update",
         "Unable to update credit card information in account settings.",
         "Medium", "Resolved", "Billing", "2025-01-15", "2025-01-16",
         "Browser cache issue identified. Payment updated after clearing cache."),
        (112, 8, "Onboarding Help",
         "New user needing assistance with initial platform setup.",
         "Low", "Resolved", "Onboarding", "2024-12-20", "2024-12-22",
         "Walkthrough session completed. User successfully onboarded."),
        (113, 9, "Email Notifications",
         "Not receiving email notifications for new support responses.",
         "Medium", "Open", "Technical", "2025-02-05", None, None),
        (114, 10, "Data Privacy Inquiry",
         "Requesting details on data handling and GDPR compliance.",
         "High", "Resolved", "Compliance", "2024-08-15", "2024-08-18",
         "Data processing agreement shared. GDPR compliance documentation provided."),
        (115, 10, "Bulk User Import",
         "Need to import 500+ user accounts via CSV upload.",
         "Medium", "Resolved", "Technical", "2025-01-25", "2025-01-28",
         "Bulk import tool configured. 523 users imported successfully."),
    ]

    cursor.executemany(
        "INSERT OR REPLACE INTO support_tickets VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        tickets,
    )

    conn.commit()
    conn.close()
    print(f"Database created successfully at: {DB_PATH}")
    print(f"  → 10 customers inserted")
    print(f"  → 15 support tickets inserted")


if __name__ == "__main__":
    create_database()
