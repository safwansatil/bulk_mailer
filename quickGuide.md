# Quick Guide: Customizing & Using the Bulk Mailer (SMTP & Google App Passwords)

Welcome to the Quick Guide! This document is structured to get you up and running immediately with customizing the code, setting up Google credentials, and understanding how SMTP works under the hood.

---

## 1. How to Customize Email Content from CSV Data

The core feature of this bulk mailer is its ability to inject row-specific data from your CSV file (`data.csv`) into your Python script (`mailer.py`).

### Understanding the CSV Structure
Suppose your `data.csv` file looks like this:
```csv
Name,Email,Role,Organization
Alice Johnson,alice@example.com,Speaker,TechCorp
Bob Smith,bob@example.com,Attendee,UniColl
```

### Accessing CSV Fields in Python
When Python reads the CSV via `csv.DictReader`, it transforms each row into a dictionary where the keys are the column headers. You can access these values in the loop:
- `row['Name']` $\rightarrow$ `"Alice Johnson"`
- `row['Email']` $\rightarrow$ `"alice@example.com"`
- `row['Role']` $\rightarrow$ `"Speaker"`
- `row.get('Organization', 'N/A')` $\rightarrow$ `"TechCorp"` (using `.get()` is safer to avoid errors if a column is missing)

### Customizing the Script
To make editing as easy as possible, all customizable templates are grouped at the top of `mailer.py` under the **Customization Configuration** block. You can change the subject line and email body without touching the underlying SMTP delivery code.

Here is how you can write the functions:

```python
# 1. Modify the Subject dynamically
def get_email_subject(row):
    return f"Exclusive Invitation for {row['Name']} ({row.get('Organization', 'Guest')})"

# 2. Modify the Body dynamically
def get_email_body(row):
    # Use row.get() with a default value to prevent crashes if a column is missing
    role = row.get('Role', 'Participant')
    org = row.get('Organization', 'our event')
    
    return f"""Hi {row['Name']},

We are thrilled to contact you regarding your role as {role} at {org}.

Details:
- Name: {row['Name']}
- Registration Email: {row['Email']}

Please let us know if you have any questions!

Best regards,
Organizing Committee
"""
```

By referencing `row['ColumnName']` inside these functions, you can dynamically inject any data fields you add to your CSV directly into the body or subject line.

---

## 2. How to Get a Google Account App Password

To send emails using Google's SMTP servers (`smtp.gmail.com`), you cannot use your regular Gmail password if you have 2-Step Verification enabled (which is mandatory for modern security). You must generate a **16-character App Password**.

Here is the step-by-step guide to get one:

1. **Go to your Google Account Settings**:
   - Open your browser and log in to [Google Account Console](https://myaccount.google.com/).
2. **Enable 2-Step Verification**:
   - On the left navigation panel, click **Security**.
   - Under the *"How you sign in to Google"* section, make sure **2-Step Verification** is turned **ON**. (If it is off, click it, follow the prompts to set it up, and then return to the Security tab).
3. **Access App Passwords**:
   - Go to the top search bar in your Google Account page and type **"App passwords"**, then click the result.
   - *Alternative*: If the search bar is not visible, scroll down to the bottom of the **2-Step Verification** settings page, where you will find the **App passwords** section. Click on the arrow next to it.
   - You may be prompted to enter your Google Account password again to verify your identity.
4. **Generate the Password**:
   - In the *"App name"* text box, enter a recognizable name (e.g., `Python Bulk Mailer`).
   - Click **Create**.
5. **Copy and Save**:
   - A modal will pop up showing a yellow/grey box containing a **16-character password** (e.g., `abcd efgh ijkl mnop`).
   - Copy this password immediately (make sure there are no spaces when pasting it into your `.env` file, i.e., `abcdefghijklmnop`).
   - *Note*: Google only displays this password once. If you close the box or lose it, you will have to generate a new one.

---

## 3. What is SMTP and How Does It Work?

### What is SMTP?
**SMTP** stands for **Simple Mail Transfer Protocol**. It is the standard TCP/IP protocol used for sending and routing email messages across the internet between servers. 

Think of SMTP as a **digital postman**. When you write an email and press send, your email client (or script) hands the email to an SMTP server. The SMTP server then locates the recipient's mail server and delivers the mail to it.

```mermaid
sequenceDiagram
    participant Client as Python Script (Client)
    participant SMTP as SMTP Server (e.g., Gmail)
    participant Receiver as Recipient's Mail Server

    Client->>SMTP: Connects & Authenticates
    Client->>SMTP: Hands over email
    SMTP->>Receiver: Routes & delivers email
```

---

### How SMTP Works Under the Hood (Step-by-Step)

An SMTP session consists of a sequence of commands sent by the client (your Python script) and responses from the SMTP server. Below is a detailed breakdown of what happens when `mailer.py` runs:

```mermaid
stateDiagram-v2
    [*] --> Connection : Initiate connection on Port 587
    Connection --> Handshake : EHLO / HELO
    Handshake --> Security : STARTTLS (Upgrade to Encrypted Connection)
    Security --> Handshake2 : Re-EHLO
    Handshake2 --> Authentication : AUTH LOGIN / AUTH PLAIN
    Authentication --> MailTransfer : MAIL FROM & RCPT TO
    MailTransfer --> DataTransfer : DATA (Email Headers & Body)
    DataTransfer --> Closure : QUIT
    Closure --> [*]
```

#### Step 1: Establishing Connection
The client initiates a TCP connection to the SMTP server's domain name on a specific port:
* **Port 587**: Default port for secure mail submission using **explicit TLS** (STARTTLS).
* **Port 465**: Port used for secure mail submission using **implicit SSL/TLS**.
* **Port 25**: Port used for server-to-server relaying (often blocked by ISPs for home connections to prevent spam).

#### Step 2: The Handshake (EHLO)
Once connected, the client greets the server using the `EHLO` (Extended HELLO) command:
* **Client sends**: `EHLO client.example.com`
* **Server responds**: A list of supported features and capabilities (e.g., encryption types, size limits).

#### Step 3: Upgrading Security (STARTTLS)
Since the session starts unencrypted, the client requests to encrypt the connection to protect credentials:
* **Client sends**: `STARTTLS`
* **Server responds**: `220 Ready to start TLS`
* **Handshake**: The client and server perform a TLS handshake, establishing a secure tunnel. All subsequent communication is encrypted.
* **Re-EHLO**: The client sends `EHLO` again through the encrypted tunnel to get the updated list of capabilities (like authentication options).

#### Step 4: Authentication (AUTH)
The client provides credentials to authenticate:
* **Client sends**: `AUTH LOGIN` (or other mechanisms) followed by base64-encoded username and password (in this case, your Gmail address and the 16-character App Password).
* **Server responds**: `235 Authentication successful`

#### Step 5: Mail Transfer
The client indicates who is sending the mail and who should receive it:
1. **Sender Identification**:
   * **Client sends**: `MAIL FROM:<safwanhasan@iut-dhaka.edu>`
   * **Server responds**: `250 OK`
2. **Recipient Identification**:
   * **Client sends**: `RCPT TO:<recipient@example.com>`
   * **Server responds**: `250 OK`

#### Step 6: Sending the Content (DATA)
The client prepares to send the actual email content (headers like Subject, Date, To, From, and the message body):
* **Client sends**: `DATA`
* **Server responds**: `354 Start mail input; end with <CR><LF>.<CR><LF>` (tells the client to start sending text and end with a single dot on a line).
* **Client sends**: The headers, followed by a blank line, followed by the message body, ending with `.` on its own line.
* **Server responds**: `250 OK` (acknowledging message queued for delivery).

#### Step 7: Closing the Connection
Once all emails are sent, the client cleanly closes the connection:
* **Client sends**: `QUIT`
* **Server responds**: `221 Bye`
