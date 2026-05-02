# 💧 Aqua — Drink Water Reminder
> CAD Subject Project | Python + IBM Cloudant + Browser UI

---

## Project Structure
```
water_reminder/
├── app.py                  ← Flask backend (Python)
├── requirements.txt        ← Python packages
├── .env                    ← Your IBM Cloudant credentials (create this)
├── templates/
│   └── index.html          ← Frontend UI (runs in browser)
└── README.md
```

---

## Setup Instructions

### Step 1 — Install Python packages
```bash
pip install -r requirements.txt
```

### Step 2 — Create IBM Cloudant instance
1. Go to https://cloud.ibm.com → Create a free account
2. Search for **Cloudant** → Create a free Lite plan instance
3. Open your Cloudant instance → **Service Credentials** → **New Credential**
4. Copy the `url` and `apikey` from the JSON

### Step 3 — Configure credentials
Create a `.env` file in the project root:
```
CLOUDANT_URL=https://your-account.cloudantnosqldb.appdomain.cloud
CLOUDANT_API_KEY=your_api_key_here
```

### Step 4 — Run the app
```bash
python app.py
```
Open your browser at: **http://localhost:5000**

---

## Features

| Feature | Description |
|---|---|
| Quick Log | Log 100ml, 250ml, 500ml, 750ml with one click |
| Custom Amount | Enter any amount in ml |
| Daily Progress Bar | Visual goal tracker (default 2000ml) |
| Reminder Timer | Interval-based reminders (30min to 2hr) |
| Browser Notifications | Native OS-level push notifications |
| IBM Cloudant Storage | All logs stored in NoSQL cloud database |
| 7-Day History | Visual history of daily intake |
| Adjustable Goal | Set your personal daily water goal |

---

## IBM Cloudant Data Structure
Each water log is stored as a JSON document:
```json
{
  "_id": "unique-uuid",
  "type": "water_log",
  "amount_ml": 250,
  "timestamp": "2025-10-15T09:30:00",
  "date": "2025-10-15"
}
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Serve the web UI |
| POST | `/api/log` | Log water intake |
| GET | `/api/stats` | Get today's stats |
| GET | `/api/history` | Get 7-day history |

---

## Tech Stack
- **Frontend**: HTML5, CSS3, Vanilla JavaScript (Browser Notifications API)
- **Backend**: Python 3, Flask
- **Database**: IBM Cloudant (NoSQL / CouchDB)
- **Hosting**: Runs locally on `localhost:5000`
