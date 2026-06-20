# 📧 Bulk Mailer via SMTP

A lightweight, secure, and production-ready Python tool designed to send personalized bulk emails from a CSV file using SMTP (Simple Mail Transfer Protocol). Perfect for sending event updates, newsletters, invitations, or reminders.


---

## ⚙️ Setup & Installation

### Step 1: Clone the Repository
Clone this repository to your local machine:
```bash
git clone https://github.com/safwansatil/bulk_mailer.git
cd bulk_mailer
```

### Step 2: Install Dependencies (Optional)
The script contains a fallback loader to read configuration variables from `.env` natively, but using `python-dotenv` is recommended:
```bash
pip install -r requirements.txt
```

### Step 3: Configure Environment Variables
1. Copy the template `.env` file:
   ```bash
   cp .env.example .env
   ```
2. Open `.env` and fill in your details:
   ```env
   EMAIL_ADDRESS="your_email@gmail.com"
   EMAIL_PASSWORD="your_google_app_password"  # MUST be a 16-character App Password from google accounts
   SMTP_SERVER=smtp.gmail.com
   SMTP_PORT=587
   CSV_FILE_PATH=data.csv
   ```
   > [!IMPORTANT]
   > Do **NOT** use your main email account password. Refer to [quickGuide.md](quickGuide.md) for step-by-step instructions on generating a **Google App Password**.

### Step 4: Add Your Contact List
1. Copy the example contacts CSV:
   ```bash
   cp data.csv.example data.csv
   ```
2. Open `data.csv` and add your recipients. Ensure you keep the column headers `Name`, `Email`, and `Role` (or add new columns as needed).

---

## 📧 How to Use

### 1. Run the Mailer
To send the emails, execute the script:
```bash
python mailer.py
```

### 2. Customizing Your Email Template
All customizable variables are grouped at the very top of `mailer.py` under the `📋 CUSTOMIZATION CONFIGURATION` header. 
You can customize:
* **The input file** (`DEFAULT_CSV_FILE = "data.csv"`)
* **Required CSV columns** (`REQUIRED_CSV_HEADERS`)
* **The Email Subject** by modifying `get_email_subject(row)`
* **The Email Body** by modifying `get_email_body(row)`

For example:
```python
def get_email_body(row):
    role = row.get('Role', 'Participant')
    return f"""Hi {row['Name']},

This is a customized email for your role as {role}.

Best regards,
Your Name
"""
```
For more customization details, refer to the **Personalization section** of [quickGuide.md](quickGuide.md).

---


## 📖 Deep Dive
For a detailed explanation of:
1. Writing advanced email templates matching CSV data
2. How to obtain a Google App Password
3. How SMTP works step-by-step under the hood

Please read the [quickGuide.md](quickGuide.md).
