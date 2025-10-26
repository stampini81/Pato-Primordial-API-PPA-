import os, random, json, httpx, argparse
from faker import Faker
fake = Faker()
API = os.getenv("API_URL","http://127.0.0.1:8000")
TOKEN = os.getenv("API_TOKEN","devtoken123")

def rand_unit_height(v):
    return {"value": v, "unit": random.choice(["m","ft","cm"])}

def rand_unit_weight(v):
    return {"value": v, "unit": random.choice(["g","lb","kg"])}

def one(idx):
    lat, lon = float(fake.latitude()), float(fake.longitude())
    h = random.uniform(0.5, 3.5)
    w = random.uniform(500, 120000)
    status = random.choice(["desperto","transe","hibernacao_profunda"])
    bpm = random.randint(40,160)
    mut = random.randint(0,120)
    pwr = random.choice([None, {"nome":"Eco-Rugido","descricao":"onda sônica","classificacao":random.choice(["comum","raro","bélico"])}])
    return {
      "drone_serial": f"DR-{2025}-{idx:04d}",
      "drone_brand": "AeroScan",
      "drone_manufacturer": "AeroWorks Inc.",
      "drone_country": fake.country_code(),
      "pato":{
        "id": f"PATO-{idx:05d}",
        "altura": rand_unit_height(round(h,2)),
        "peso": rand_unit_weight(round(w,1)),
        "local":{"city":fake.city(),"country":fake.country_code(),
                 "latitude":lat,"longitude":lon,
                 "precision":{"value": random.choice([3,5,10]), "unit": random.choice(["m","cm","yd"])}}
        ,
        "status": status,
        "batimentos_bpm": bpm,
        "mutacoes": mut,
        "superpoder": pwr
      },
      "timestamp": fake.iso8601()
    }

def load(n):
    with httpx.Client(timeout=15) as cli:
        for i in range(1, n+1):
            payload = one(i)
            r = cli.post(f"{API}/ingest", json=payload, headers={"Authorization": f"Bearer {TOKEN}"})
            r.raise_for_status()
            print(i, r.json()["prioridade"])

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("-n","--num", type=int, default=50)
    args = ap.parse_args()
    load(args.num)
