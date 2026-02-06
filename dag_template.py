"""
ETL DAG Template for Airflow with Kubernetes.

This template provides a basic structure for ETL pipelines with three main steps:
- Extract: Extract data from source
- Transform: Transform extracted data
- Load: Load transformed data to destination

Replace placeholders and customize as needed for your specific use case.
"""
from datetime import datetime, timedelta
from enum import Enum

from airflow import DAG
from airflow.kubernetes.secret import Secret
from airflow.models.baseoperator import chain_linear
from airflow.providers.cncf.kubernetes.operators.kubernetes_pod import KubernetesPodOperator
from kubernetes.client import models as k8s


# ============================================================================
# CONFIGURATION
# ============================================================================

# Kubernetes secrets
secrets = Secret(
    "env",
    None,
    "%%SECRET_NAME%%"  # TODO: Тут путь из vault
)

# Docker image for the pipeline
IMAGE = '%%DAG_IMAGE%%'  # TODO: Тут путь путь до имаджа в harbor

# DAG configuration
DAG_TITLE = '%%DAG_TITLE%%'  # TODO: Тут название дага (будет отображаться в интерфейсе airflow)
SCHEDULE_INTERVAL = '0 0 * * *'  # TODO: Тут расписание в формате m h d M w (минута, час, день, месяц, день недели)
TAGS = ['etl', 'template']  # TODO: Тут тэги (будут отображаться в интерфейсе airflow)

# Default arguments for all tasks
default_args = {
    "owner": "airflow",
    "description": "ETL Pipeline Template",  # TODO: Тут описание дага
    "depend_on_past": False,
    "start_date": datetime(2024, 1, 1),  # TODO: Тут дата начала выполнения дага
    "email_on_failure": False,
    "email_on_retry": False,
    "retry_delay": timedelta(minutes=5),
    "retries": 1,
    "email": [],  # TODO: Тут email адреса для уведомлений (если email_on_failure или email_on_retry == True)
}

# Node affinity for Kubernetes pods
affinity = {
    "nodeAffinity": {
        "requiredDuringSchedulingIgnoredDuringExecution": {
            "nodeSelectorTerms": [
                {
                    "matchExpressions": [
                        {
                            "key": "component",
                            "operator": "In",
                            "values": [
                                "airflow-executor",
                            ],
                        }
                    ]
                }
            ]
        }
    }
}

# ============================================================================
# RESOURCE PRESETS
# ============================================================================

class ResourcePreset(Enum):
    """Resource presets for Kubernetes pods."""
    SMALL = {'memory': '2Gi', 'cpu': '0.5'}
    MEDIUM = {'memory': '4Gi', 'cpu': '1'}
    LARGE = {'memory': '8Gi', 'cpu': '2'}
    XLARGE = {'memory': '16Gi', 'cpu': '4'}
    XXLARGE = {'memory': '32Gi', 'cpu': '8'}


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def get_resources(
    preset: ResourcePreset = ResourcePreset.MEDIUM,
    memory: str = None,
    cpu: str = None,
    memory_limit: str = None,
    cpu_limit: str = None
) -> k8s.V1ResourceRequirements:
    """
    Get resource configuration for Kubernetes pod.
    
    Args:
        preset: Resource preset (ResourcePreset enum)
        memory: Custom memory request (e.g., '4Gi', '8Gi') - overrides preset
        cpu: Custom CPU request (e.g., '1', '2') - overrides preset
        memory_limit: Memory limit
        cpu_limit: CPU limit
        
    Returns:
        V1ResourceRequirements object
    """
    if not isinstance(preset, ResourcePreset):
        raise ValueError(f"preset must be a ResourcePreset enum, got {type(preset)}")
    
    requests = preset.value.copy()
    
    # Override with custom values if provided
    if memory:
        requests['memory'] = memory
    if cpu:
        requests['cpu'] = cpu
    
    limits = {}
    if memory_limit:
        limits['memory'] = memory_limit
    if cpu_limit:
        limits['cpu'] = cpu_limit
    
    return k8s.V1ResourceRequirements(
        requests=requests,
        limits=limits
    )


def create_k8s_task(
    task_id: str,
    module_path: str,
    resources: k8s.V1ResourceRequirements = None,
    resource_preset: ResourcePreset = ResourcePreset.MEDIUM,
    env_vars: dict = None
) -> KubernetesPodOperator:
    """
    Create KubernetesPodOperator with common configuration.
    
    Args:
        task_id: Task ID
        module_path: Python module path to execute
        resources: Custom resource requirements (overrides resource_preset)
        resource_preset: Resource preset (ResourcePreset enum)
        env_vars: Environment variables
        
    Returns:
        Configured KubernetesPodOperator
    """
    # Use custom resources if provided, otherwise use preset
    if resources is None:
        resources = get_resources(preset=resource_preset)
    
    return KubernetesPodOperator(
        task_id=task_id,
        name=f"{task_id}_pod",
        image=IMAGE,
        is_delete_operator_pod=True,
        do_xcom_push=True,
        startup_timeout_seconds=3600,
        cmds=["python", "-m", module_path],
        in_cluster=True,
        namespace="airflow",
        secrets=[secrets],
        affinity=affinity,
        container_resources=resources,
        env_vars=env_vars or {},
        image_pull_policy='Always',
        image_pull_secrets=[k8s.V1LocalObjectReference("harbor-auth")]
    )


# ============================================================================
# DAG DEFINITION
# ============================================================================

with DAG(
    DAG_TITLE,
    default_args=default_args,
    schedule_interval=SCHEDULE_INTERVAL,
    catchup=False,
    tags=TAGS
) as dag:

    # ========================================================================
    # EXTRACT STEP
    # ========================================================================
    # Use default ResourcePreset.MEDIUM (4Gi memory, 1 CPU)
    
    task_extract = create_k8s_task(
        task_id="step_extract",
        module_path="src.steps.extract.example_extract"
    )

    # ========================================================================
    # TRANSFORM STEP
    # ========================================================================
    # Example with ResourcePreset.LARGE (8Gi memory, 2 CPU)
    
    task_transform = create_k8s_task(
        task_id="step_transform",
        module_path="src.steps.transform.example_transform",
        resource_preset=ResourcePreset.LARGE
    )

    # ========================================================================
    # LOAD STEP
    # ========================================================================
    # Example with custom resources using get_resources helper
    
    task_load = create_k8s_task(
        task_id="step_load",
        module_path="src.steps.load.example_load",
        resources=get_resources(preset=ResourcePreset.MEDIUM, memory="6Gi")  # Override memory
    )

    # ========================================================================
    # TASK DEPENDENCIES
    # ========================================================================
    
    # Linear pipeline: Extract -> Transform -> Load
    chain_linear(
        task_extract,
        task_transform,
        task_load
    )
