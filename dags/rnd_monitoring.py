"""
DAG: rnd_monitoring.py
Author: Noval (R&D Monitoring & Error Handling)
Kegunaan: Eksperimen Task Dependency, Success/Failure Callbacks, Retry Policy, dan Alerting
"""
from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.empty import EmptyOperator
from airflow.exceptions import AirflowFailException, AirflowException

# ========================================================
# 1. CALLBACK FUNCTIONS (Pusat Monitoring & Alerting)
# ========================================================
def notify_task_failure(context):
    """
    Dieksekusi otomatis ketika ada task yang berstatus FAILED.
    Menghasilkan log alert yang rapi untuk audit / screenshot laporan.
    """
    ti = context.get('task_instance')
    dag_id = context.get('dag').dag_id
    err = context.get('exception')
    execution_date = context.get('logical_date')
    
    alert_box = f"""
    ======================================================================
    🚨 [AIRFLOW MONITORING ALERT - TASK FAILED] 🚨
    ----------------------------------------------------------------------
    • DAG ID        : {dag_id}
    • Task ID       : {ti.task_id}
    • Execution Time: {execution_date}
    • Attempt Ke-   : {ti.try_number}
    • Exception     : {err}
    • Log URL       : {ti.log_url}
    ======================================================================
    """
    print(alert_box)

def notify_task_retry(context):
    """
    Dieksekusi setiap kali task mengalami kegagalan sementara
    dan Airflow mencoba melakukan RETRY secara otomatis.
    """
    ti = context.get('task_instance')
    print(f"\n⚠️ [MONITORING WARNING] Task '{ti.task_id}' gagal pada Attempt ke-{ti.try_number}. Menunggu retry otomatis...")

# ========================================================
# 2. DEFAULT ARGS
# ========================================================
default_args = {
    'owner': 'noval_monitoring',
    'depends_on_past': False,
    'retries': 2,                          # Maksimal coba ulang 2 kali
    'retry_delay': timedelta(seconds=15),  # Jeda 15 detik sebelum retry
    'on_failure_callback': notify_task_failure,
    'on_retry_callback': notify_task_retry,
}

# ========================================================
# 3. TASK LOGIC (Simulasi Kasus R&D)
# ========================================================
def simulate_normal_task():
    print("✅ Task normal berhasil dieksekusi dengan status SUCCESS.")

def simulate_retry_task(**kwargs):
    """
    Simulasi Transient Error (Error Sementara):
    Gagal di percobaan pertama (Attempt 1), lalu berhasil di percobaan kedua (Attempt 2).
    """
    ti = kwargs['ti']
    print(f"Sedang menjalankan simulasi retry (Attempt saat ini: {ti.try_number})...")
    if ti.try_number == 1:
        raise AirflowException("Simulasi error sementara: Gangguan koneksi database timeout!")
    print("🎉 Attempt ke-2 berhasil tersambung! Task berubah menjadi SUKSES.")

def simulate_fail_fast_task():
    """
    Simulasi Fatal Error / Data Quality Fail:
    Menggunakan AirflowFailException agar Airflow langsung menggagalkan task TANPA retry.
    """
    raise AirflowFailException("FATAL: Anomali kualitas data kritis terdeteksi! Pipeline dihentikan segera.")

# ========================================================
# 4. DEFINISI DAG & DEPENDENCY
# ========================================================
with DAG(
    dag_id='rnd_monitoring_pipeline',
    default_args=default_args,
    description='Eksperimen R&D Noval: Task Dependency, Failure & Retry Handling',
    start_date=datetime(2023, 1, 1),
    schedule_interval=None, # Trigger manual via UI
    catchup=False,
    tags=['rnd', 'monitoring', 'noval'],
) as dag:

    start_node = EmptyOperator(task_id='start_pipeline')

    # Task Sukses Biasa
    t_normal_a = PythonOperator(
        task_id='step_a_extract_sample',
        python_callable=simulate_normal_task,
    )

    t_normal_b = PythonOperator(
        task_id='step_b_check_schema',
        python_callable=simulate_normal_task,
    )

    # Task Uji Coba Retry Otomatis
    t_test_retry = PythonOperator(
        task_id='step_c_test_transient_retry',
        python_callable=simulate_retry_task,
    )

    # Task Uji Coba Gagal Fatal (Fail Fast)
    t_test_fail = PythonOperator(
        task_id='step_d_test_fail_fast_alert',
        python_callable=simulate_fail_fast_task,
    )

    # Downstream task (akan otomatis Upstream Failed jika step_d gagal)
    t_downstream = EmptyOperator(task_id='step_e_downstream_reporting')

    end_node = EmptyOperator(task_id='end_pipeline')

    # Struktur Dependensi:
    # start -> [normal_a, normal_b] -> test_retry -> test_fail -> downstream -> end
    start_node >> [t_normal_a, t_normal_b] >> t_test_retry >> t_test_fail >> t_downstream >> end_node