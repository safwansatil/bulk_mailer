import os
import csv
import time
import smtplib
from email.message import EmailMessage

# =====================================================================
# CUSTOMIZATION CONFIGURATION
# Modify these values to customize the email subject, body, and CSV headers.
# =====================================================================

# 1. The default CSV file name containing your contacts
DEFAULT_CSV_FILE = "data.csv"

# 2. Required columns in your CSV file
REQUIRED_CSV_HEADERS = {"Name", "Email"}

# 3. Custom function to build the subject line dynamically
def get_email_subject(row):
    """
    Constructs the email subject line using data from the CSV row.
    'row' is a dictionary mapping CSV headers to their values for the current row.
    """
    return f"Update for {row['Name']}"

# 4. Custom function to build the email body dynamically
def get_email_body(row):
    """
    Constructs the email message body using data from the CSV row.
    Use row.get('HeaderName', 'DefaultValue') to avoid crashes on missing columns.
    """
    role = row.get('Role', 'Participant')
    
    return f"""Hi {row['Name']},
                    
Just a quick reminder regarding your role as {role} for the upcoming event.

Best regards,
Joseph Joestar
"""

# =====================================================================
#  SMTP ENGINE LOGIC
# (You usually do not need to modify anything below this line)
# =====================================================================

# Try to load environment variables from .env file if python-dotenv is installed
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # Fallback: manually parse .env file if it exists and dotenv is not installed
    if os.path.exists(".env"):
        with open(".env", "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, val = line.split("=", 1)
                    os.environ[key.strip()] = val.strip().strip('"').strip("'")

# Load configuration from environment variables
EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD")
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")

try:
    SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
except ValueError:
    SMTP_PORT = 587

CSV_FILE_PATH = os.getenv("CSV_FILE_PATH", DEFAULT_CSV_FILE)


def send_bulk_emails():
    # Validate credentials
    if not EMAIL_ADDRESS or not EMAIL_PASSWORD:
        print("Error: EMAIL_ADDRESS or EMAIL_PASSWORD environment variables are not set.")
        print("Please configure them in your '.env' file. See '.env.example' for guidance.")
        return

    # Validate contacts file existence
    if not os.path.exists(CSV_FILE_PATH):
        print(f"Error: Contacts CSV file not found at '{CSV_FILE_PATH}'.")
        print("Please ensure the CSV file exists or adjust 'CSV_FILE_PATH' in your '.env' file.")
        return

    print(f"Connecting to SMTP server at {SMTP_SERVER}:{SMTP_PORT}...")
    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()  # Upgrade connection to secure, encrypted TLS
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            print("Successfully authenticated!\n")
            
            # --- READ THE CSV AND SEND EMAILS ---
            with open(CSV_FILE_PATH, "r", encoding="utf-8") as file:
                reader = csv.DictReader(file)
                
                # Check if CSV has data and necessary headers
                if not reader.fieldnames:
                    print("Error: The CSV file is empty or missing headers.")
                    return
                
                missing_headers = REQUIRED_CSV_HEADERS - set(reader.fieldnames)
                if missing_headers:
                    print(f"Error: CSV file is missing required columns: {', '.join(missing_headers)}")
                    return
                
                count = 0
                for row in reader:
                    # Dynamically construct email message
                    msg = EmailMessage()
                    msg['From'] = f"<{EMAIL_ADDRESS}>"
                    msg['To'] = row['Email']
                    msg['Subject'] = get_email_subject(row)
                    
                    # Generate dynamic body
                    body = get_email_body(row)
                    msg.set_content(body)
                    
                    # Send email
                    server.send_message(msg)
                    print(f"Sent email to {row['Name']} ({row['Email']})")
                    count += 1
                    
                    # Pause for 1 second to avoid hitting spam filters or rate limits
                    time.sleep(1)
                    
        print(f"\nSuccess: All {count} emails sent successfully!")

    except Exception as e:
        print(f"\nAn error occurred: {e}")


# Run the function
if __name__ == "__main__":
    send_bulk_emails()