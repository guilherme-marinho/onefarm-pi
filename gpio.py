import threading

try:
    import RPi.GPIO as GPIO
    SIMULATION = False
except (ImportError, RuntimeError):
    SIMULATION = True

from config import PINO_RELAY, PINO_PULSO, PPL, PINO_VALVULA

# Os pinos (PINO_RELAY, PINO_PULSO, PINO_VALVULA) vêm do .env via config.py.
# Relé ATIVO-BAIXO: HIGH = desligado/repouso, LOW = acionado.
# Ao ligar: abre a eletroválvula e depois liga a bomba.
# Ao desligar: desliga a bomba e depois fecha a eletroválvula.
# Se PINO_VALVULA não estiver definido no .env, a válvula é ignorada.

_pulsos = 0
_lock = threading.Lock()
_bomba_ligada = False


def inicializar():
    if SIMULATION:
        return
    GPIO.setmode(GPIO.BCM)
    GPIO.setup(PINO_RELAY, GPIO.OUT)
    GPIO.output(PINO_RELAY, GPIO.HIGH)
    if PINO_VALVULA is not None:
        GPIO.setup(PINO_VALVULA, GPIO.OUT)
        GPIO.output(PINO_VALVULA, GPIO.HIGH)
    GPIO.setup(PINO_PULSO, GPIO.IN, pull_up_down=GPIO.PUD_UP)
    GPIO.add_event_detect(PINO_PULSO, GPIO.FALLING, callback=_ao_receber_pulso, bouncetime=2)


def _ao_receber_pulso(channel):
    global _pulsos
    with _lock:
        _pulsos += 1


def ligar(zerar_pulsos: bool = True):
    global _bomba_ligada, _pulsos
    if zerar_pulsos:
        with _lock:
            _pulsos = 0
    if not SIMULATION:
        if PINO_VALVULA is not None:
            GPIO.output(PINO_VALVULA, GPIO.LOW)
        GPIO.output(PINO_RELAY, GPIO.LOW)
    _bomba_ligada = True


def desligar():
    global _bomba_ligada
    if not SIMULATION:
        GPIO.output(PINO_RELAY, GPIO.HIGH)
        if PINO_VALVULA is not None:
            GPIO.output(PINO_VALVULA, GPIO.HIGH)
    _bomba_ligada = False


def litros_atuais() -> float:
    with _lock:
        return round(_pulsos / PPL, 4)


def pulsos_atuais() -> int:
    with _lock:
        return _pulsos


def resetar_pulsos():
    global _pulsos
    with _lock:
        _pulsos = 0


def esta_ligada() -> bool:
    return _bomba_ligada


def valvula_ativa() -> bool:
    return PINO_VALVULA is not None


def cleanup():
    if not SIMULATION:
        GPIO.output(PINO_RELAY, GPIO.HIGH)
        if PINO_VALVULA is not None:
            GPIO.output(PINO_VALVULA, GPIO.HIGH)
        GPIO.cleanup()
