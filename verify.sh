#!/usr/bin/env bash
set -euo pipefail
af() { docker compose exec -T airflow airflow "$@"; }
echo 'Waiting for the Airflow scheduler and shopee_my DAG'
ready=0
for attempt in {1..48}; do
  if af dags list 2>/dev/null | grep -w shopee_my >/dev/null; then ready=1; break; fi
  sleep 5
done
if [ "$ready" != 1 ]; then af dags list-import-errors; exit 1; fi
af dags unpause shopee_my
id="verify_$(date -u +%Y%m%dT%H%M%S)"
af dags trigger -r "$id" shopee_my >/dev/null
echo "Tracking $id"
state=unknown
for attempt in {1..80}; do
  state=$(af dags list-runs -d shopee_my -o json 2>/dev/null | python3 -c "import json,sys;print(next((v['state'] for v in json.load(sys.stdin) if v['run_id']=='$id'),'pending'))" || echo waiting)
  echo "Run $id: $state"
  case "$state" in success|failed) break;; esac
  sleep 8
done
af tasks states-for-dag-run shopee_my "$id" -o json | python3 -c "import json,sys; [print(v['task_id'].ljust(24),v['state']) for v in json.load(sys.stdin)]"
[ "$state" = success ] || { echo 'Open the task logs on port 8080.'; exit 1; }
docker compose exec -T db psql -U postgres -d pilot -v ON_ERROR_STOP=1 -c 'select count(*) as reviews, min(vector_dims(embedding)) as dimensions from silver.reviews' -c 'select count(*) as facts from gold.fct_review' -c "select segment,topic,sum(n) as reviews from gold.summary where segment in ('Negative','Near holiday') group by 1,2 order by 1,3 desc,2"
docker compose exec -T airflow /opt/pilot/venv/bin/python /opt/pilot/pipeline.py access
docker compose exec -T dashboard /opt/pilot/venv/bin/python -c '
from streamlit.testing.v1 import AppTest
app=AppTest.from_file("/opt/pilot/dashboard.py").run(timeout=45)
assert not app.exception
print("Streamlit metrics:",[x.value for x in app.metric])
assert [x.value for x in app.metric]==["86","20","3 / 8"]
assert app.title[0].value=="What should the seller fix first?"
assert not app.tabs
assert app.dataframe[0].value.n.sum()==3
assert len(app.dataframe[1].value)==2000
assert app.dataframe[1].value.comment_text.notna().all()
app.selectbox[1].set_value("Dresses").run(timeout=45)
assert not app.exception and len(app.dataframe[1].value)==245
app.selectbox[0].set_value("App · Original summaries").run(timeout=45)
assert not app.exception and len(app.dataframe[1].value)==8
app.selectbox[0].set_value("Products · Original phrases").run(timeout=45)
assert not app.exception and len(app.dataframe[1].value)==86
app.radio[0].set_value("Outside").run(timeout=45)
assert not app.exception and app.dataframe[0].value.n.sum()==5
print("Original dashboard and comment filters passed")'
curl -fsS http://localhost:8501/_stcore/health
echo
echo "Verified $id. Open private port 8501 to view the dashboard."
