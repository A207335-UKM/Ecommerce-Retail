from airflow import DAG
from airflow.operators.bash import BashOperator
from datetime import timedelta
import pendulum

with DAG('shopee_my', start_date=pendulum.datetime(2025,1,1,tz='Asia/Kuala_Lumpur'),
         schedule='0 6 * * *', catchup=False, max_active_runs=1,
         default_args={'retries':2,'retry_delay':timedelta(minutes=2)}) as dag:
    def step(name, command):
        return BashOperator(task_id=name, cwd='/opt/pilot',
            bash_command='set -eu; export PATH=/opt/pilot/venv/bin:$PATH; '+command,
            env={'BATCH':'{{ run_id }}'},append_env=True)
    collect=step('collect_bronze','python pipeline.py collect')
    clean=step('profile_and_clean','python pipeline.py prepare')
    vectors=step('embed_all','python pipeline.py embed')
    gold=step('build_and_test','cd transform && dbt build --profiles-dir .')
    access=step('verify_access','python pipeline.py access')
    collect >> clean >> vectors >> gold >> access
