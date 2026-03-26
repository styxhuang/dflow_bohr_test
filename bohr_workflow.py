"""
dflow workflow with Bohrium DPDispatcher integration
"""

import os
import sys
from pathlib import Path

# Add venv to path
sys.path.insert(0, str(Path(__file__).parent / "venv" / "lib"))

try:
    from dflow import ShellOPTemplate, Step, Workflow
    from dflow.executor import BohriumExecutor
    from dflow.slurm import SlurmJobTemplate
except ImportError as e:
    print(f"Import error: {e}")
    print("Please activate venv: source venv/bin/activate")
    sys.exit(1)


# Bohrium Configuration
ACCESS_KEY = os.environ.get("ACCESS_KEY", "")
PROJECT_ID = "3824565"

# Machine config
IMAGE = "registry.dp.tech/dptech/prod-13629/orca-xtb:6.0.0_6.7.1"
MACHINE_TYPE = "c2_m8_cpu"


def create_bohr_executor():
    """Create Bohrium executor for dflow"""
    
    bohrium_executor = BohriumExecutor(
        project_id=PROJECT_ID,
        machine_type=MACHINE_TYPE,
        image=IMAGE,
        # Custom environment variables for ORCA
        env_vars={
            "ORCA_ALLOW_ROOT": "1",
            "OMPI_ALLOW_RUN_AS_ROOT": "1",
            "OMPI_ALLOW_RUN_AS_ROOT_CONFIRM": "1",
            "PRTE_ALLOW_RUN_AS_ROOT": "1",
            "PRTE_ALLOW_RUN_AS_ROOT_CONFIRM": "1",
        },
        command_template=[
            "/bin/bash", "-c",
            "{{command}}"  # command will be substituted
        ],
    )
    
    return bohrium_executor


def create_simple_workflow():
    """Create a simple workflow that runs a shell command via Bohrium"""
    
    # Shell command to run
    shell_cmd = """
echo "=== Bohrium Job Started ==="
echo "Hostname: $(hostname)"
echo "Date: $(date)"
echo "Project ID: {PROJECT_ID}"
echo "Working directory: $(pwd)"
echo "ORCA check:"
/root/orca600/orca --version 2>&1 || echo "ORCA not found at expected path"
echo "=== Job Completed ==="
""".format(PROJECT_ID=PROJECT_ID)
    
    # Create Shell OP Template
    shell_op = ShellOPTemplate(
        name="bohr-shell",
        command=shell_cmd,
        image=IMAGE,
    )
    
    # Create executor
    bohrium_executor = create_bohr_executor()
    
    # Create step with executor
    step = Step(
        name="run-on-bohrium",
        template=shell_op,
        executor=bohrium_executor,
    )
    
    # Create workflow
    wf = Workflow(
        name="dflow-bohrium-test",
        steps=[step],
    )
    
    return wf


def submit_workflow():
    """Submit the workflow to Argo"""
    wf = create_simple_workflow()
    print(f"Workflow created: {wf.name}")
    print("Submitting to Argo server...")
    
    # Note: This requires Argo server to be configured
    # wf.submit()
    
    return wf


def debug_mode_test():
    """Run in debug mode (no Argo required)"""
    print("=" * 60)
    print("Debug Mode Test")
    print("=" * 60)
    print()
    
    wf = create_simple_workflow()
    
    print(f"Workflow: {wf.name}")
    print(f"Number of steps: {len(wf.steps)}")
    print()
    
    print("Step details:")
    for step in wf.steps:
        print(f"  - {step.name}")
        print(f"    Template: {step.template.name if hasattr(step.template, 'name') else type(step.template)}")
        if hasattr(step, 'executor'):
            print(f"    Executor: BohriumExecutor")
    
    print()
    print("=" * 60)
    print("Debug mode completed successfully!")
    print("=" * 60)
    
    return wf


if __name__ == "__main__":
    print()
    print("dflow + Bohrium DPDispatcher Integration Test")
    print("=" * 60)
    print()
    
    if len(sys.argv) > 1 and sys.argv[1] == "--submit":
        # Submit to Argo
        print("Mode: Submit to Argo")
        submit_workflow()
    else:
        # Debug mode
        print("Mode: Debug (no Argo)")
        debug_mode_test()
    
    print()
    print("Configuration used:")
    print(f"  Project ID: {PROJECT_ID}")
    print(f"  Image: {IMAGE}")
    print(f"  Machine: {MACHINE_TYPE}")
