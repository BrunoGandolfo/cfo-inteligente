import os
import sys

import requests

from dotenv import load_dotenv

load_dotenv()

API = os.getenv("CFO_API_URL")
PASSWORD = os.getenv("CFO_API_PASSWORD")
if not API or not PASSWORD:
    sys.exit("CFO_API_URL / CFO_API_PASSWORD no configuradas (revisar .env)")

IUE = "381-199/2021"

# Probar ambos emails
emails = ["bgandolfo@grupoconexion.uy", "bgandolfo@cgmasociados.com"]
token = None

for email in emails:
    r = requests.post(f"{API}/api/auth/login", json={"email": email, "password": PASSWORD})
    if r.status_code == 200:
        token = r.json()["access_token"]
        print(f"✅ Login OK con {email}\n")
        break
    else:
        print(f"❌ {email} falló")

if not token:
    print("No se pudo autenticar con ningún email")
    exit(1)

headers = {"Authorization": f"Bearer {token}"}

# Buscar expediente
exp = requests.get(f"{API}/api/expedientes/iue/{IUE}", headers=headers)
if exp.status_code != 200:
    print(f"Expediente no encontrado: {exp.status_code}")
    exit(1)

data = exp.json()
exp_id = data["id"]
print(f"Expediente: {data.get('iue')} - {data.get('caratula')}")
print(f"Movimientos: {data.get('cantidad_movimientos')}")
print(f"Último movimiento: {data.get('ultimo_movimiento')}\n")

# Resumen IA
historia = requests.get(f"{API}/api/expedientes/{exp_id}/historia", headers=headers)
if historia.status_code == 200:
    h = historia.json()
    print("="*80)
    print("  RESUMEN GENERADO POR IA")
    print("="*80)
    print(h.get("resumen", "Sin resumen"))
    print("="*80)
else:
    print(f"Error historia: {historia.status_code} {historia.text}")
