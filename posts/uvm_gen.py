import os
import shutil
from jinja2 import Environment, FileSystemLoader

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

env = Environment(
    loader=FileSystemLoader(os.path.join(BASE_DIR, "template")),
    trim_blocks=True,
    lstrip_blocks=True
)

def generate_file(context, template_name, output_file):
    template = env.get_template(template_name)
    output = template.render(context)

    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(output)

    #print(f"✅ Generated {output_file}")


def parse_protocols(data, base_dir):
    protocols = data.get("protocols", [])


    sequence_dir = os.path.join(base_dir, "snr/sequence")
    for proto in protocols:
        module_name = proto.get("name")

        context = {
            "module_name": module_name,
            "scoboard_enable": proto.get("scoboard_enable", False),
            "clock": proto.get("clock", [])[0],
            "reset": proto.get("reset", [])[0],
            "ports": proto.get("ports", [])
        }

        agent_dir = os.path.join(base_dir, f"{module_name}_agent")

        # Generate agent files
        generate_file(context, "interface.j2", f"{agent_dir}/{module_name}_if.sv")
        generate_file(context, "sequence_item.j2", f"{agent_dir}/{module_name}_seq_item.sv")
        generate_file(context, "sequencer.j2", f"{agent_dir}/{module_name}_sequencer.sv")
        generate_file(context, "driver.j2", f"{agent_dir}/{module_name}_driver.sv")
        generate_file(context, "monitor.j2", f"{agent_dir}/{module_name}_monitor.sv")
        generate_file(context, "agent.j2", f"{agent_dir}/{module_name}_agent.sv")
        generate_file(context,"base_sequence.sv.j2", f"{sequence_dir}/{module_name}_base_sequence.sv")
        generate_file(context, "pkg.j2", f"{agent_dir}/{module_name}_pkg.sv")

    # ENV
    env_dir = os.path.join(base_dir, "env")

    context_env = {
        "module_name": data.get("project_name"),
        "agents": [p.get("name") for p in protocols],
        "scoreboard_enable": [p.get("scoboard_enable", False) for p in protocols],
    }

    generate_file(context_env, "scoboard.j2", f"{env_dir}/scoreboard.sv")
    generate_file(context_env, "env.j2", f"{env_dir}/env.sv")
    generate_file(context_env, "env_pkg.sv.j2", f"{env_dir}/env_pkg.sv")

    # TB TOP
    tb_dir = os.path.join(base_dir, "tb_top")

    context_tb = {
        "module_name": data.get("project_name"),
        "protocols": protocols
    }
    testcase_dir = os.path.join(base_dir, "snr/testcase")
    generate_file(context_env, "base_test.sv.j2", f"{testcase_dir}/base_test.sv")
    generate_file(context_env, "test_pkg.sv.j2", f"{testcase_dir}/test_pkg.sv")
    generate_file(context_env, "seq_pkg.sv.j2", f"{sequence_dir}/seq_pkg.sv")
    generate_file(context_tb, "tb_top.j2", f"{tb_dir}/tb_top.sv")

    sim_dir = os.path.join(base_dir, "sim")
    tb_list_dir = os.path.join(sim_dir, "tb_list")
    rtl_list_dir = os.path.join(sim_dir, "rtl_list")
    generate_file(context_tb, "Makefile.j2", f"{sim_dir}/Makefile")
    generate_file(context_tb, "run_sim.py.j2", f"{sim_dir}/run_sim.py")
    generate_file(context_tb, "config.yaml.j2", f"{sim_dir}/config.yaml")
    generate_file(context_tb, "tb_list.f.j2", f"{tb_list_dir}/tb_list.f")
    generate_file(context_tb, "rtl_list.f.j2", f"{rtl_list_dir}/rtl_list.f")


def generate_uvm_from_json(data):
    project_name = data.get("project_name", "my_dut")

    base_dir = os.path.join(BASE_DIR, "output", project_name)

    if os.path.exists(base_dir):
        shutil.rmtree(base_dir)
    os.makedirs(base_dir, exist_ok=True)


    parse_protocols(data, base_dir)
    return base_dir