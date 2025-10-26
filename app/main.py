# app/main.py
from __future__ import annotations
import math
from datetime import datetime
from typing import Optional, List, Dict, Any, Tuple# topo do arquivo
import os
from dotenv import load_dotenv
load_dotenv()
DB_PATH = os.getenv("DATABASE_URL", "sqlite:///./data/patos.db")  # DB_PATH definition
BASE_LOCATION = (float(os.getenv("BASE_LAT", "-23.0")), float(os.getenv("BASE_LON","-46.0")))  # BASE_LOCATION definition

from .logging_setup import configure_logging, request_id_middleware
from .auth import require_token
from .config import get_cfg
configure_logging()

from fastapi import FastAPI, HTTPException, Query, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, validator
from sqlalchemy import (
    create_engine, Column, Integer, String, Float, Text, ForeignKey, DateTime, func
)
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

# ------------------------
# Config
# ------------------------
DB_PATH = os.getenv("DATABASE_URL", "sqlite:///./data/patos.db")  # DB_PATH definition
BASE_LOCATION = (float(os.getenv("BASE_LAT", "-23.0")), float(os.getenv("BASE_LON","-46.0")))  # BASE_LOCATION definition

if DB_PATH.startswith("sqlite"):
    engine = create_engine(DB_PATH, connect_args={"check_same_thread": False})
else:
    engine = create_engine(DB_PATH)

SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
Base = declarative_base()

app = FastAPI(title="Pato Primordial API", version="1.0")

# Allow the frontend (dev and container) to call the API from the browser
origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    # Vite dev server (local preview) commonly runs on 5173
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    # Sometimes tools use the host:8000 during local testing
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    # allow Authorization header for token-protected endpoints
    allow_headers=["*"],
)

# ------------------------
# Banco de dados
# ------------------------
class Drone(Base):
    __tablename__ = "drone"
    id = Column(Integer, primary_key=True, autoincrement=True)
    serial = Column(String, unique=True, index=True)
    brand = Column(String)
    manufacturer = Column(String)
    country = Column(String(2))
    patos = relationship("Pato", back_populates="drone")

class Pato(Base):
    __tablename__ = "pato"
    id = Column(String, primary_key=True)
    drone_id = Column(Integer, ForeignKey("drone.id"))
    altura_cm = Column(Float)
    peso_g = Column(Float)
    city = Column(String)
    country = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)
    precision_m = Column(Float)
    reference_point = Column(String)
    status = Column(String)
    batimentos_bpm = Column(Integer)
    mutacoes = Column(Integer)
    power_name = Column(String)
    power_desc = Column(Text)
    power_class = Column(String)
    timestamp = Column(DateTime)

    # métricas
    dist_m = Column(Float)
    tamanho_score = Column(Float)
    distancia_score = Column(Float)
    risco_total = Column(Float)
    valor_cientifico = Column(Float)
    prioridade = Column(Float)

    drone = relationship("Drone", back_populates="patos")

Base.metadata.create_all(engine)

# ------------------------
# Utilidades
# ------------------------
def ft_to_cm(v: float) -> float: return v * 30.48
def lb_to_g(v: float) -> float: return v * 453.59237
def yd_to_m(v: float) -> float: return v * 0.9144

def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6_371_000.0
    φ1, φ2 = math.radians(lat1), math.radians(lat2)
    dφ = math.radians(lat2 - lat1)
    dλ = math.radians(lon2 - lon1)
    a = math.sin(dφ/2)**2 + math.cos(φ1)*math.cos(φ2)*math.sin(dλ/2)**2
    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1-a))

def compute_scores(pato: Dict[str, Any], base_location: Tuple[float,float]=BASE_LOCATION) -> Dict[str, float]:
    # Unidades
    h = pato["altura"]
    if h["unit"].lower() in {"m","meter","meters","metro","metros"}:
        altura_cm = h["value"] * 100
    elif h["unit"].lower() in {"ft","feet"}:
        altura_cm = ft_to_cm(h["value"])
    elif h["unit"].lower() in {"cm"}:
        altura_cm = h["value"]
    else:
        raise ValueError(f"Unidade de altura não suportada: {h['unit']}")

    p = pato["peso"]
    if p["unit"].lower() in {"g","gram","grams"}:
        peso_g = p["value"]
    elif p["unit"].lower() in {"lb","lbs","pound","pounds"}:
        peso_g = lb_to_g(p["value"])
    elif p["unit"].lower() in {"kg"}:
        peso_g = p["value"] * 1000
    else:
        raise ValueError(f"Unidade de peso não suportada: {p['unit']}")

    prec = pato["local"].get("precision", {"value": 0, "unit": "m"})
    if prec["unit"].lower() in {"m","meter","meters"}:
        precision_m = float(prec["value"])
    elif prec["unit"].lower() in {"cm"}:
        precision_m = float(prec["value"]) / 100.0
    elif prec["unit"].lower() in {"yd","yard","yards"}:
        precision_m = yd_to_m(float(prec["value"]))
    else:
        precision_m = float(prec["value"])

    # Distância
    dist_m = haversine(base_location[0], base_location[1],
                       pato["local"]["latitude"], pato["local"]["longitude"])

    # Métricas básicas (ajuste livre)
    tamanho = min(1.0, (altura_cm/300.0)*0.6 + (peso_g/100_000.0)*0.4)
    distancia_score = min(1.0, dist_m / 20_000.0)

    status = pato.get("status", "hibernacao_profunda")
    status_map = {"desperto": 1.5, "transe": 1.0, "hibernacao_profunda": 0.5}
    status_risk = status_map.get(status, 1.0)

    bpm = pato.get("batimentos_bpm") or 0
    bat_risk = 0.0
    if status == "transe" and bpm > 90:
        bat_risk = min(1.0, (bpm - 90) / 60.0)

    pwr = pato.get("superpoder") or {}
    pclass = (pwr.get("classificacao") or "").lower()
    if pclass in {"bélico","belico","alto risco","alto_risco"}:
        power_risk, power_value = 0.8, 0.8
    elif pclass in {"raro","rare"}:
        power_risk, power_value = 0.4, 1.0
    elif pclass:
        power_risk, power_value = 0.2, 0.3
    else:
        power_risk, power_value = 0.0, 0.0

    mut = int(pato.get("mutações") or pato.get("mutacoes") or 0)
    mut_val = min(1.0, mut / 100.0)

    # Pesos
    w1,w2,w3,w4,w5 = 0.25,0.20,0.30,0.15,0.10
    risco_total = w1*tamanho + w2*distancia_score + w3*status_risk + w4*bat_risk + w5*power_risk
    valor_cientifico = 10 + 40*mut_val + 30*power_value
    prioridade = 100 * (valor_cientifico / (1 + risco_total))

    return {
        "altura_cm": round(altura_cm,3),
        "peso_g": round(peso_g,3),
        "precision_m": round(precision_m,3),
        "dist_m": round(dist_m,3),
        "tamanho_score": round(tamanho,3),
        "distancia_score": round(distancia_score,3),
        "risco_total": round(risco_total,3),
        "valor_cientifico": round(valor_cientifico,3),
        "prioridade": round(prioridade,3)
    }

def plan_steps(p: Pato) -> List[str]:
    steps = []
    # Regras A–D
    if (p.altura_cm or 0) > 100:
        steps.append("Inserir drone pesado; abordagem por cima; delimitar perímetro de segurança.")
    if (p.status or "").lower() == "desperto" and (p.power_class or "").lower() in {"bélico","belico","alto risco","alto_risco"}:
        steps.append("Abortar aproximação sem reforço; requisitar equipe tática.")
    if (p.batimentos_bpm or 0) >= 110:
        steps.append("Reduzir estímulos; iniciar sedação à distância.")
    if (p.mutacoes or 0) >= 50 and (p.power_class or "").lower() in {"raro","rare"}:
        steps.append("Prioridade máxima de captura para ganho científico.")
    if not steps:
        steps.append("Proceder com captura padrão; malha de contenção e transporte refrigerado.")
    return steps

# ------------------------
# Schemas (entrada/saída)
# ------------------------
class Measure(BaseModel):
    value: float
    unit: str

class Local(BaseModel):
    city: Optional[str] = None
    country: Optional[str] = None
    latitude: float
    longitude: float
    precision: Optional[Measure] = None
    reference_point: Optional[str] = None

class Power(BaseModel):
    nome: Optional[str] = None
    descricao: Optional[str] = None
    classificacao: Optional[str] = None

class PatoIn(BaseModel):
    id: str
    altura: Measure
    peso: Measure
    local: Local
    status: str
    batimentos_bpm: Optional[int] = 0
    mutações: Optional[int] = Field(default=0, alias="mutacoes")
    superpoder: Optional[Power] = None

    class Config:
        allow_population_by_field_name = True

class DroneIn(BaseModel):
    drone_serial: str
    drone_brand: Optional[str] = None
    drone_manufacturer: Optional[str] = None
    drone_country: Optional[str] = None
    pato: PatoIn
    timestamp: datetime

class PatoOut(BaseModel):
    id: str
    drone_serial: str
    altura_cm: float
    peso_g: float
    city: Optional[str]
    country: Optional[str]
    latitude: float
    longitude: float
    precision_m: float
    reference_point: Optional[str]
    status: str
    batimentos_bpm: int
    mutacoes: int
    power_name: Optional[str]
    power_desc: Optional[str]
    power_class: Optional[str]
    timestamp: datetime
    dist_m: float
    tamanho_score: float
    distancia_score: float
    risco_total: float
    valor_cientifico: float
    prioridade: float

# ------------------------
# Endpoints
# ------------------------
@app.post("/ingest", response_model=PatoOut)
def ingest(payload: DroneIn, dependencies=[Depends(require_token)]):
    with SessionLocal() as db:
        # Drone upsert
        drone = db.query(Drone).filter_by(serial=payload.drone_serial).one_or_none()
        if not drone:
            drone = Drone(
                serial=payload.drone_serial,
                brand=payload.drone_brand,
                manufacturer=payload.drone_manufacturer,
                country=(payload.drone_country or "")[:2]
            )
            db.add(drone)
            db.flush()
        # Métricas
        pato_in = payload.pato.dict(by_alias=True)
        metrics = compute_scores(pato_in)

        # Pato upsert
        p = db.query(Pato).filter_by(id=payload.pato.id).one_or_none()
        if not p:
            p = Pato(id=payload.pato.id, drone_id=drone.id)
            db.add(p)

        p.drone_id = drone.id
        p.altura_cm = metrics["altura_cm"]
        p.peso_g = metrics["peso_g"]
        p.city = payload.pato.local.city
        p.country = payload.pato.local.country
        p.latitude = payload.pato.local.latitude
        p.longitude = payload.pato.local.longitude
        p.precision_m = metrics["precision_m"]
        p.reference_point = payload.pato.local.reference_point
        p.status = payload.pato.status
        p.batimentos_bpm = payload.pato.batimentos_bpm or 0
        p.mutacoes = int(payload.pato.mutações or 0)
        p.power_name = payload.pato.superpoder.nome if payload.pato.superpoder else None
        p.power_desc = payload.pato.superpoder.descricao if payload.pato.superpoder else None
        p.power_class = payload.pato.superpoder.classificacao if payload.pato.superpoder else None
        p.timestamp = payload.timestamp

        p.dist_m = metrics["dist_m"]
        p.tamanho_score = metrics["tamanho_score"]
        p.distancia_score = metrics["distancia_score"]
        p.risco_total = metrics["risco_total"]
        p.valor_cientifico = metrics["valor_cientifico"]
        p.prioridade = metrics["prioridade"]

        db.commit()
        db.refresh(p)

        return _to_out(db, p)

def _to_out(db, p: Pato) -> PatoOut:
    serial = db.query(Drone.serial).filter(Drone.id == p.drone_id).scalar()
    return PatoOut(
        id=p.id, drone_serial=serial or "",
        altura_cm=p.altura_cm, peso_g=p.peso_g,
        city=p.city, country=p.country,
        latitude=p.latitude, longitude=p.longitude,
        precision_m=p.precision_m, reference_point=p.reference_point,
        status=p.status, batimentos_bpm=p.batimentos_bpm, mutacoes=p.mutacoes,
        power_name=p.power_name, power_desc=p.power_desc, power_class=p.power_class,
        timestamp=p.timestamp, dist_m=p.dist_m,
        tamanho_score=p.tamanho_score, distancia_score=p.distancia_score,
        risco_total=p.risco_total, valor_cientifico=p.valor_cientifico,
        prioridade=p.prioridade
    )

@app.get("/pato/{pato_id}", response_model=PatoOut)
def get_pato(pato_id: str):
    with SessionLocal() as db:
        p = db.query(Pato).filter_by(id=pato_id).one_or_none()
        if not p:
            raise HTTPException(404, "Pato não encontrado")
        return _to_out(db, p)

@app.get("/pato", response_model=List[PatoOut])
def list_patos(
    status: Optional[str] = None,
    country: Optional[str] = None,
    sort: str = Query("prioridade", pattern="^(prioridade|risco_total|valor_cientifico|timestamp)$"),
    limit: int = 20
):
    with SessionLocal() as db:
        q = db.query(Pato)
        if status:
            q = q.filter(Pato.status == status)
        if country:
            q = q.filter(Pato.country == country)
        if sort == "prioridade":
            q = q.order_by(Pato.prioridade.desc())
        elif sort == "risco_total":
            q = q.order_by(Pato.risco_total.desc())
        elif sort == "valor_cientifico":
            q = q.order_by(Pato.valor_cientifico.desc())
        elif sort == "timestamp":
            q = q.order_by(Pato.timestamp.desc())
        items = q.limit(limit).all()
        return [_to_out(db, p) for p in items]

@app.post("/pato/{pato_id}/plan")
def plan(pato_id: str, dependencies=[Depends(require_token)]):
    with SessionLocal() as db:
        p = db.query(Pato).filter_by(id=pato_id).one_or_none()
        if not p:
            raise HTTPException(404, "Pato não encontrado")
        return {
            "id": p.id,
            "prioridade": p.prioridade,
            "passos": plan_steps(p)
        }

@app.get("/analytics/summary")
def analytics_summary():
    with SessionLocal() as db:
        total = db.query(func.count(Pato.id)).scalar() or 0
        by_country = [
            {"country": c or "NA", "count": n}
            for c, n in db.query(Pato.country, func.count(Pato.id)).group_by(Pato.country).all()
        ]
        avg_mut = db.query(func.avg(Pato.mutacoes)).scalar()
        top = [
            {"id": p.id, "prioridade": p.prioridade, "status": p.status, "country": p.country}
            for p in db.query(Pato).order_by(Pato.prioridade.desc()).limit(10).all()
        ]
    return {
        "total": total,
        "media_mutacoes": round(avg_mut or 0, 2),
        "por_pais": by_country,
        "top_prioridades": top
    }
