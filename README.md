# Atlanta Hospital Price Comparer

Compares what insurers pay for 50 common procedures at Atlanta's five major health systems: Emory, Grady, Northside, Piedmont and Wellstar.

Hospitals have to publish their prices, but the files are huge and each one is laid out differently. This project cleans over 3 million prices into one dashboard where you pick your insurance and compare hospitals.

**Example:** with Aetna, the same leg joint MRI ranges from $507.52 at Wellstar to $2,300 at Northside, over 4 times as much.


<img width="1465" height="746" alt="Screenshot 2026-12-26 at 8 40 38 PM" src="https://github.com/user-attachments/assets/0e12019d-290e-4750-9ba1-3c72223e002f" />


## How it works

S3 → Python → Postgres → dbt → Streamlit

- **S3** stores the original hospital files by hospital and date
- **Python** turns three file layouts (tall CSV, wide CSV and nested JSON) into one table
- **Postgres** holds the cleaned prices, running in Docker
- **dbt** filters, groups and tests the data so comparisons are fair
- **Streamlit** shows prices by hospital and ranks the biggest gaps

## Data problems I handled

- **Doctor fees mixed with hospital prices:** two hospitals don't label them, so I used billing codes to separate them
- **Vague "other" prices:** I read the notes in the file to tell set prices from percentages
- **$0.01 placeholders:** removed, since they created fake price gaps
- **Odd Medicare prices:** kept as published, but flagged by a dbt test and a warning on the dashboard

## Run it

You'll need Docker, Python and the hospital price files in `data/raw`. Copy `.env.example` to `.env` and fill it in.

```bash
docker compose up -d
pip install -r requirements.txt
python src/clean.py
python src/load.py
set -a; source .env; set +a
cd transform && dbt build && cd ..
streamlit run dashboard/app.py
```

## Limits

- Shows the hospital's price only, so doctors may bill separately
- Uses one hospital from each system
- Meant for planned care, not emergencies
- Your actual cost depends on your plan, so confirm with your insurer
