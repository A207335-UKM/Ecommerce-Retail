#!/usr/bin/env bash
set -eu
docker compose exec -T airflow airflow dags unpause shopee_my
docker compose exec -T airflow airflow dags trigger shopee_my
echo 'Open port 8080 and check each task. Refresh 8501 after verify_access.'
