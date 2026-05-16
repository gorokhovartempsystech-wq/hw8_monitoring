# HW8: Мониторинг ML-сервиса

Домашка по модулю 8 курса «Развертывание ML моделей» (МФТИ). Поднимаем наблюдаемость для рекомендательного ML-сервиса: метрики, дашборд, алерты, обнаружение дрифта и инцидентов качества данных.

## Стек

- ML-сервис: FastAPI заглушка movie-recsys с эндпоинтом `/predict` и `/metrics` (prometheus-fastapi-instrumentator)
- Мониторинг: Prometheus 2.54 + Grafana 11.2 в Docker
- Drift: Evidently на breast_cancer
- Data Quality: DQOps 1.7 + Postgres 16

## Структура

```
hw8_monitoring/
├── app/                       # FastAPI movie-recsys
├── prometheus/prometheus.yml  # конфиг скрейпа
├── grafana/provisioning/      # auto-provisioning datasource
├── dqops/                     # установка DQOps
└── docker-compose.yml         # prometheus, grafana, postgres
```

## SLO / SLI / SLA

Сервис рекомендаций фильмов, оценка под нагрузкой ~5 RPS на инстанс.

### SLI (что мерим)

- p95 latency на `/predict` (`recsys_request_latency_seconds`)
- error rate по 5xx (`http_requests_total{status=~"5.."}`)
- accuracy модели (offline-метрика, обновляется ежедневно)

### SLO (порог хорошего)

- p95 latency ≤ 300 мс
- error rate ≤ 1%
- accuracy ≥ 0.9

### SLA (что обещаем стейкхолдерам)

- При нарушении любого SLO дольше 5 минут — алерт в Slack дежурной смене
- Аптайм сервиса 99.5% месяцем

## Запуск

```bash
# зависимости приложения
pip install -r app/requirements.txt

# сервис
cd app && uvicorn server:app --host 0.0.0.0 --port 8000

# стек мониторинга
docker compose up -d
```

- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (admin/admin)
- DQOps: http://localhost:8888

Генератор нагрузки:

```bash
while true; do curl -s http://localhost:8000/predict > /dev/null; sleep 0.2; done
```