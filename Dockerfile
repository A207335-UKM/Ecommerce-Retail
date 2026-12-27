FROM apache/airflow:2.10.5-python3.11
USER root
RUN mkdir /opt/pilot && chown airflow:root /opt/pilot
USER airflow
COPY requirements.txt /tmp/pilot-requirements.txt
RUN python -m venv /opt/pilot/venv && /opt/pilot/venv/bin/pip install --no-user --no-cache-dir -r /tmp/pilot-requirements.txt
ENV DBT_SEND_ANONYMOUS_USAGE_STATS=false
ENV MODEL_DIR=/opt/pilot/model
COPY core.py pipeline.py /opt/pilot/
RUN /opt/pilot/venv/bin/python /opt/pilot/pipeline.py model
COPY dags/ /opt/airflow/dags/
COPY --chown=airflow:root transform/ /opt/pilot/transform/
COPY dashboard.py /opt/pilot/
WORKDIR /opt/pilot
