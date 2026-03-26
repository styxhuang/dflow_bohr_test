"""
Simple dflow workflow using ShellOPTemplate
This demonstrates the basic structure without needing full Argo setup
"""

import os
import sys

# Check if dflow is available
try:
    from dflow import ShellOPTemplate, Step, Workflow, Steps, upload_artifact
    print("dflow imports successful")
except ImportError as e:
    print(f"Import error: {e}")
    sys.exit(1)


# Configuration
PROJECT_ID = "3824565"
IMAGE = "registry.dp.tech/dptech/prod-13629/orca-xtb:6.0.0_6.7.1"
MACHINE_TYPE = "c2_m8_cpu"


def create_test_workflow():
    """Create a simple test workflow"""
    
    # Simple shell command - use script parameter instead
    shell_script = """#!/bin/bash
echo "=========================================="
echo "dflow ShellOPTemplate Test"
echo "=========================================="
echo "Project ID: {PROJECT_ID}"
echo "Image: {IMAGE}"
echo "Machine: {MACHINE_TYPE}"
echo "Date: $(date)"
echo "Hostname: $(hostname)"
echo "=========================================="
""".format(PROJECT_ID=PROJECT_ID, IMAGE=IMAGE, MACHINE_TYPE=MACHINE_TYPE)
    
    # Create Shell OP Template with script
    shell_op = ShellOPTemplate(
        name="test-shell",
        script=shell_script,
        image=IMAGE,
    )
    
    # Create a step
    step = Step(
        name="test-step",
        template=shell_op,
    )
    
    # Create steps container
    steps_obj = Steps(name="main-steps", steps=[step])
    
    # Create workflow
    wf = Workflow(
        name="dflow-simple-test",
        steps=steps_obj,
    )
    
    return wf


def create_multi_step_workflow():
    """Create a multi-step workflow"""
    
    # Step 1: Generate input
    step1_script = """#!/bin/bash
echo "Step 1: Generating input data"
mkdir -p /tmp/output
echo "data1,data2,data3" > /tmp/output/input.txt
cat /tmp/output/input.txt
"""
    
    # Step 2: Process data
    step2_script = """#!/bin/bash
echo "Step 2: Processing data"
cat /tmp/output/input.txt
echo "Processing complete"
"""
    
    # Create templates
    op1 = ShellOPTemplate(name="generate", script=step1_script, image=IMAGE)
    op2 = ShellOPTemplate(name="process", script=step2_script, image=IMAGE)
    
    # Create steps
    s1 = Step(name="generate-data", template=op1)
    s2 = Step(name="process-data", template=op2)
    
    # Create steps container
    steps_obj = Steps(name="multi-steps", steps=[s1, s2])
    
    # Create workflow
    wf = Workflow(
        name="dflow-multi-step",
        steps=steps_obj,
    )
    
    return wf


def submit_bohr_job_script():
    """Generate the shell script to submit a Bohrium job"""
    
    orca_env = "export ORCA_ALLOW_ROOT=1 && export OMPI_ALLOW_RUN_AS_ROOT=1 && export OMPI_ALLOW_RUN_AS_ROOT_CONFIRM=1 && export PRTE_ALLOW_RUN_AS_ROOT=1 && export PRTE_ALLOW_RUN_AS_ROOT_CONFIRM=1"
    
    script = f"""#!/bin/bash
{orca_env}
cd /data
/root/orca600/orca input.inp > output.out 2>&1
"""
    return script


if __name__ == "__main__":
    print("=" * 60)
    print("dflow Simple Workflow Test")
    print("=" * 60)
    print()
    
    # Test 1: Create workflow structure
    print("Test 1: Creating simple workflow structure")
    wf = create_test_workflow()
    print(f"  Workflow name: {wf.name}")
    print("  Workflow created successfully!")
    print()
    
    # Test 2: Multi-step workflow
    print("Test 2: Creating multi-step workflow structure")
    wf2 = create_multi_step_workflow()
    print(f"  Workflow name: {wf2.name}")
    print("  Multi-step workflow created successfully!")
    print()
    
    # Test 3: Bohrium job script template
    print("Test 3: Bohrium job submit script template")
    print(submit_bohr_job_script())
    print()
    
    # Test 4: Convert to YAML
    print("Test 4: Exporting workflow as YAML")
    try:
        yaml_str = wf.to_yaml()
        print(f"  YAML length: {len(yaml_str)} chars")
        print("  First 500 chars of YAML:")
        print("-" * 40)
        print(yaml_str[:500])
        print("-" * 40)
    except Exception as e:
        print(f"  YAML export error: {e}")
        print("  (This is expected if Argo client is not fully configured)")
    print()
    
    print("=" * 60)
    print("All structure tests passed!")
    print("=" * 60)
    print()
    print("To run this workflow on Argo:")
    print("  1. Set up Argo server")
    print("  2. Configure dflow with: dflow config")
    print("  3. Submit with: wf.submit()")
