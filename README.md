# OneFarm Pi — Controlador do Ponto de Abastecimento

API local (FastAPI) que controla a bomba e a eletroválvula de um ponto de abastecimento e
expõe a contagem do sensor de fluxo. É acionada pela nuvem do OneFarm.

## Arquivos

| Arquivo | Função |
|---------|--------|
| `api.py` | API HTTP: `/ligar`, `/desligar`, `/status` (auth `Bearer PI_SECRET`) |
| `gpio.py` | Acionamento dos pinos (bomba, eletroválvula, sensor de fluxo) |
| `config.py` | Leitura do `.env`, incluindo o mapeamento de GPIO |
| `.env.example` | Modelo de configuração |
| `onefarm-pi.service` | Unidade systemd |
| `requirements.txt` | Dependências Python |

## Instalação

O passo a passo completo (provisionamento por fazenda, túnel, GPIO e eletroválvula) está no
manual **Configuração do Ponto de Abastecimento** do projeto OneFarm.

```bash
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # preencher
sudo cp onefarm-pi.service /etc/systemd/system/
sudo systemctl daemon-reload && sudo systemctl enable --now onefarm-pi
```

## GPIO

Os pinos são definidos no `.env` (numeração BCM) e lidos por `config.py`. Para trocar um pino,
edite o `.env` e reinicie o serviço — não é necessário alterar o código. O relé é ativo-baixo
(HIGH = repouso, LOW = acionado). A eletroválvula (`PINO_VALVULA`) é opcional: vazia = ignorada.
