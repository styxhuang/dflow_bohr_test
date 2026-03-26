"""
dflow + Argo + Bohrium 测试
测试通过 dflow 提交工作流到 Argo，再由 Argo 调度到 Bohrium
"""

import os
from dflow import ShellOPTemplate, Workflow, DAG, Task

# ============== 配置 ==============
ACCESS_KEY = os.environ.get("ACCESS_KEY", "")
PROJECT_ID = "3824565"
IMAGE = "registry.dp.tech/dptech/prod-13629/orca-xtb:6.0.0_6.7.1"
MACHINE_TYPE = "c2_m8_cpu"

# ORCA 环境变量
ORCA_ENV = """export ORCA_ALLOW_ROOT=1
export OMPI_ALLOW_RUN_AS_ROOT=1
export OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1
export PRTE_ALLOW_RUN_AS_ROOT=1
export PRTE_ALLOW_RUN_AS_ROOT_CONFIRM=1"""


def create_orca_task(idx, mol_name):
    """创建一个 ORCA 计算任务"""
    
    # 清理名称，只保留字母和数字
    safe_name = f"orca-{idx}"
    
    script = f"""{ORCA_ENV}

# 运行 ORCA
cd /data
/root/orca600/orca {mol_name}.inp > {mol_name}.out 2>&1

# 输出完成信息
echo "=========================================="
echo "Task ID: {idx}"
echo "Task Name: {mol_name}"
echo "Completed at: $(date)"
echo "=========================================="
"""
    
    op = ShellOPTemplate(
        name=safe_name,
        script=script,
        image=IMAGE,
    )
    
    return Task(name=safe_name, template=op)


def create_parallel_orca_workflow(molecules):
    """创建并行 ORCA 计算工作流
    
    Args:
        molecules: List of molecule names
    """
    
    # 创建所有任务
    tasks = []
    for idx, mol_name in enumerate(molecules):
        task = create_orca_task(idx, mol_name)
        tasks.append(task)
    
    # 创建 DAG (并行执行)
    dag = DAG(
        name="orca-parallel-dag",
        tasks=tasks,
        parallelism=10  # 最多同时运行10个
    )
    
    # 创建工作流
    wf = Workflow(
        name="orca-hsp-workflow",
        dag=dag
    )
    
    return wf


if __name__ == "__main__":
    print("=" * 60)
    print("dflow + Argo + Bohrium 测试")
    print("=" * 60)
    print()
    print("配置:")
    print(f"  ACCESS_KEY: {'已设置' if ACCESS_KEY else '未设置!'}")
    print(f"  PROJECT_ID: {PROJECT_ID}")
    print(f"  IMAGE: {IMAGE}")
    print(f"  MACHINE_TYPE: {MACHINE_TYPE}")
    print()
    
    # 示例分子列表 (简化版，实际应该从文件读取)
    test_molecules = [
        "M2A-Dimer",
        "M1H-Dimer", 
        "M1I-Dimer",
        "M4A-Dimer",
        "M4I-Dimer",
    ]
    
    print("创建工作流...")
    wf = create_parallel_orca_workflow(test_molecules)
    
    print(f"  工作流名称: {wf.name}")
    print(f"  任务数量: {len(test_molecules)}")
    print(f"  并行度: 10")
    print()
    
    # 导出 YAML 查看
    print("生成 Argo YAML...")
    yaml_str = wf.to_yaml()
    print(f"  YAML 长度: {len(yaml_str)} 字符")
    print()
    
    # 保存 YAML 到文件
    yaml_path = "/root/dflow_bohr_test/workflow_yaml/orca_workflow.yaml"
    os.makedirs(os.path.dirname(yaml_path), exist_ok=True)
    with open(yaml_path, 'w') as f:
        f.write(yaml_str)
    print(f"  YAML 已保存: {yaml_path}")
    print()
    
    print("=" * 60)
    print("dflow + Argo + Bohrium 架构说明")
    print("=" * 60)
    print("""
1. dflow 提供 Python API 定义工作流
2. dflow 生成 Argo Workflow YAML
3. YAML 提交到 Argo Server
4. Argo Server 调度任务到 Kubernetes
5. DPDispatcher 将任务分发到 Bohrium 执行
    """)
    print()
    print("注意: 实际提交需要")
    print("  1. 启动 Argo Server")
    print("  2. 配置 dflow: dflow config")
    print("  3. 调用 wf.submit() 提交")
