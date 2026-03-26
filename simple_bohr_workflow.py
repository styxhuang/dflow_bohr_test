"""
Simple dflow workflow to submit Bohrium jobs
"""

import os
from dflow.python import (
    PythonOPTemplate,
    Step,
    Steps,
    Workflow,
    upload_artifact,
    download_artifact,
)

# Configure Bohrium access
os.environ["ACCESS_KEY"] = os.environ.get("ACCESS_KEY", "")
os.environ["PROJECT_ID"] = "3824565"  # Your project ID

# Simple shell command OP
def hello_world():
    print("Hello from Bohrium job!")

# For dflow debug mode, we can use shell commands directly
if __name__ == "__main__":
    # This is a simplified example showing dflow structure
    # In production, you would configure Argo server and use proper OPs
    
    print("dflow Bohrium workflow example")
    print("=" * 50)
    print("This demonstrates the dflow structure for submitting Bohrium jobs")
    print()
    print("To run this workflow:")
    print("1. Set up Argo server (see dflow documentation)")
    print("2. Configure Bohrium credentials")
    print("3. Use ShellOP or custom OPs to submit bohr jobs")
    print()
    print("Example bohr job submit command:")
    print("  bohr job submit \\")
    print("    -m 'registry.dp.tech/dptech/prod-13629/orca-xtb:6.0.0_6.7.1' \\")
    print("    -t 'c2_m8_cpu' \\")
    print("    -c 'export ORCA_ALLOW_ROOT=1 && /root/orca600/orca input.inp > out.out' \\")
    print("    -p ./input_dir/ \\")
    print("    --project_id 3824565 \\")
    print("    -n 'job-name'")
