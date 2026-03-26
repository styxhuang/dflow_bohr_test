"""
dflow workflow to submit Bohrium jobs via ShellOPTemplate
"""

import os
import sys
from dflow import ShellOPTemplate, Step, Workflow, upload_artifact
from dflow.python import PythonOPTemplate

# Bohrium configuration
ACCESS_KEY = os.environ.get("ACCESS_KEY", "")
PROJECT_ID = "3824565"  # Your project ID

# Image and machine config
IMAGE = "registry.dp.tech/dptech/prod-13629/orca-xtb:6.0.0_6.7.1"
MACHINE_TYPE = "c2_m8_cpu"

# ORCA environment variables
ORCA_ENV = "export ORCA_ALLOW_ROOT=1 && export OMPI_ALLOW_RUN_AS_ROOT=1 && export OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1 && export PRTE_ALLOW_RUN_AS_ROOT=1 && export PRTE_ALLOW_RUN_AS_ROOT_CONFIRM=1"


def create_test_workflow():
    """Create a simple dflow workflow that submits a Bohrium job"""
    
    # Shell command to submit Bohrium job
    # This creates a simple test job
    shell_cmd = f"""
echo "Testing Bohrium job submission via dflow"
echo "Project ID: {PROJECT_ID}"
echo "Image: {IMAGE}"
echo "Machine: {MACHINE_TYPE}"
echo "ACCESS_KEY length: {len(ACCESS_KEY)}"
which bohr
bohr version || echo "bohr not found"
"""
    
    # Create Shell OP Template
    shell_op = ShellOPTemplate(
        name="test-bohr",
        command=shell_cmd,
        image=IMAGE,
    )
    
    # Create a step
    test_step = Step(
        name="test-step",
        template=shell_op,
    )
    
    # Create workflow with just this step
    wf = Workflow(name="dflow-bohr-test", steps=[test_step])
    
    return wf


def submit_job_via_shell():
    """Submit a Bohrium job directly via shell (for comparison)"""
    
    job_name = "dflow-test-job"
    
    # Simple test command
    cmd = f"""
{ORCA_ENV} && /root/orca600/orca --version || echo "ORCA check"
"""
    
    return cmd


if __name__ == "__main__":
    print("=" * 60)
    print("dflow Bohrium Job Submission Test")
    print("=" * 60)
    
    # Check if we have Argo configured (for non-debug mode)
    if len(sys.argv) > 1 and sys.argv[1] == "--submit":
        # Actually submit via dflow workflow
        print("\n1. Creating dflow workflow...")
        wf = create_test_workflow()
        print(f"   Workflow: {wf.name}")
        print("   Note: This requires Argo server to be configured")
        print()
        print("2. To submit the workflow, configure Argo and use:")
        print("   from dflow import upload_artifact")
        print("   wf.submit()")
    else:
        # Debug mode or direct submission
        print("\nDebug mode - showing what would be submitted:")
        print()
        print("Job command that would run:")
        print(submit_job_via_shell())
        print()
        print("To actually submit a dflow workflow:")
        print("  python run_bohr_job.py --submit")
