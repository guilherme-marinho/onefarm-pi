import os

# ---------------------------------------------------------------------------
# Configuração lida do arquivo .env (/home/pi/onefarm-pi/.env).
# Os valores entre aspas abaixo são apenas o PADRÃO usado quando a variável
# não existe no .env. O que vale na prática é sempre o que está no .env.
# ---------------------------------------------------------------------------

# URL do OneFarm (nuvem). Usada para liberar o CORS das chamadas da nuvem.
VERCEL_ORIGIN = os.environ.get("VERCEL_ORIGIN", "https://one-farm-wheat.vercel.app")

# Chave que a nuvem envia (Authorization: Bearer ...) para acionar este Pi.
PI_SECRET     = os.environ.get("PI_SECRET", "")

# ID da fazenda a que este dispositivo pertence.
FARM_ID       = os.environ.get("FARM_ID", "")

# Modo depuração. Quando ligado (PI_DEBUG=1 no .env), expõe endpoints de teste
# como /teste/resetar-pulsos. Em produção DEVE ficar desligado (padrão) para não
# permitir zerar o contador de litros — ver regra S-6.
PI_DEBUG      = os.environ.get("PI_DEBUG", "").strip().lower() in ("1", "true", "yes")

# ===========================================================================
# MAPEAMENTO DOS PINOS GPIO  ->  qual pino físico controla cada dispositivo
# ---------------------------------------------------------------------------
# Os números são na numeração BCM (GPIO), NÃO o número físico do conector.
# Para trocar o pino de um dispositivo, NÃO edite os números abaixo:
# altere a variável correspondente no arquivo .env e reinicie o serviço
#   sudo systemctl restart onefarm-pi
#
# Lógica do relé: ATIVO-BAIXO. Nível ALTO (HIGH) = desligado/repouso;
# nível BAIXO (LOW) = acionado. Vale para a bomba e para a eletroválvula.
# ===========================================================================

# Relé da BOMBA de combustível.
PINO_RELAY    = int(os.environ.get("PINO_RELAY", "27"))

# Sensor de FLUXO (medidor de pulsos). Conta os pulsos para calcular litros.
PINO_PULSO    = int(os.environ.get("PINO_PULSO", "17"))

# Calibração do sensor de fluxo: pulsos por litro. Ajuste após aferição.
PPL           = float(os.environ.get("PPL", "109"))

# Porta TCP local do app (acessada apenas via 127.0.0.1 / túnel).
PORT          = int(os.environ.get("PORT", "8080"))

# Relé da ELETROVÁLVULA (opcional). Abre junto com a bomba e fecha junto.
# Deixe PINO_VALVULA vazio no .env se NÃO houver eletroválvula instalada;
# nesse caso o controle da válvula é totalmente ignorado.
# Para habilitar, defina PINO_VALVULA=<numero do GPIO> no .env.
_pino_valvula = os.environ.get("PINO_VALVULA", "").strip()
PINO_VALVULA  = int(_pino_valvula) if _pino_valvula else None
