import atexit
import hmac
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import gpio
from config import VERCEL_ORIGIN, PI_SECRET, FARM_ID, PI_DEBUG

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=[VERCEL_ORIGIN],
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type"],
)

gpio.inicializar()
atexit.register(gpio.cleanup)


def _verificar_token(req: Request):
    auth = req.headers.get("authorization", "")
    if not PI_SECRET or not hmac.compare_digest(auth, f"Bearer {PI_SECRET}"):
        raise HTTPException(status_code=401, detail="Não autorizado")


@app.post("/ligar")
def ligar(req: Request):
    _verificar_token(req)
    gpio.ligar()
    return {"ok": True, "ligada": True, "litros": gpio.litros_atuais()}


@app.post("/desligar")
def desligar(req: Request):
    _verificar_token(req)
    gpio.desligar()
    return {"ok": True, "ligada": False, "litros": gpio.litros_atuais()}


@app.get("/status")
def status(req: Request):
    _verificar_token(req)
    return {
        "ligada": gpio.esta_ligada(),
        "litros": gpio.litros_atuais(),
        "pulsos": gpio.pulsos_atuais(),
        "valvula": gpio.valvula_ativa(),
        "farm_id": FARM_ID,
    }


if PI_DEBUG:
    @app.post("/teste/resetar-pulsos")
    def resetar_pulsos(req: Request):
        _verificar_token(req)
        gpio.resetar_pulsos()
        return {"ok": True, "pulsos": 0, "litros": 0.0}
