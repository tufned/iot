# Road Vision — Agent Module

Система моніторингу стану дорожнього покриття. Модуль Agent читає дані з CSV файлів (емуляція датчиків) та публікує їх через MQTT.

## Запуск

```bash
cd docker
docker-compose up --build
```

## Перевірка

Відкрити MQTT Explorer, підключитись до `localhost:1883`. Мають з'явитись топіки:
- `agent_data_topic` — дані акселерометра + GPS
- `parking_data_topic` — дані паркінгу

## Структура повідомлень

### agent_data_topic
```json
{
  "accelerometer": {"x": -1289, "y": 322, "z": 13771},
  "gps": {"longitude": 36.5149, "latitude": -36.4489},
  "time": "2026-05-16T12:00:00"
}
```

### parking_data_topic
```json
{
  "empty_count": 5,
  "gps": {"longitude": 36.5149, "latitude": 30.4489}
}
```
