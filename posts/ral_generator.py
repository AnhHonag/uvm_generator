"""
ral_generator.py
─────────────────────────────────────────────────────────────────────────────
Generate ONE single SystemVerilog UVM RAL file from JSON input.
"""

import logging
import json
from typing import List, Dict, Any
from jinja2 import Environment, FileSystemLoader, TemplateNotFound
import os

# Configuration constants
TEMPLATE_DIR = "./posts/template"
BLOCK_TEMPLATE = "template_uvm_blk.j2"
REGISTER_TEMPLATE = "template_uvm_reg.j2"

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)


def setup_jinja_env(template_dir: str = TEMPLATE_DIR) -> Environment:
    """Set up the Jinja2 environment."""
    return Environment(
        loader=FileSystemLoader(template_dir),
        trim_blocks=True,
        lstrip_blocks=True
    )


def render_template(template_name: str, env: Environment, **kwargs) -> str:
    """Render a Jinja2 template."""
    try:
        template = env.get_template(template_name)
        return template.render(**kwargs)
    except TemplateNotFound:
        logger.error(f"Template '{template_name}' not found")
        raise
    except Exception as e:
        logger.error(f"Error rendering template '{template_name}': {e}")
        raise


def process_register_field(field: Dict[str, Any]) -> Dict[str, Any]:
    """Process field from JSON to UVM register format."""
    bit_pos = str(field.get("bit_pos", "0")).strip().upper()

    # Support both "D0" and "0"
    lsb_pos = bit_pos[1:] if bit_pos.startswith("D") else bit_pos

    return {
        "field_name": field.get("name", "").replace(" ", ""),
        "size": field.get("width", 1),
        "lsb_pos": lsb_pos,
        "access": field.get("access", "RW").replace(" ", ""),
        "volatile": 0,
        "reset": field.get("reset_value", 0),
        "has_reset": 1,
        "is_rand": 0,
        "individually_accessible": 1,
        "description": field.get("description", "")
    }


def process_register(reg: Dict[str, Any]) -> Dict[str, Any]:
    """Process one register from JSON."""
    fields = reg.get("fields", [])

    return {
        "reg_address": reg.get("offset", "0x000").replace(" ", ""),
        "reg_name": reg.get("name", "").replace(" ", ""),
        "reg_width": 32,
        "field": [process_register_field(f) for f in fields if f.get("name")]
    }


def generate_ral_single_file(block_data: Dict[str, Any],
                            reg_data_list: List[Dict[str, Any]],
                            env: Environment,
                            output_dir: str = "./output_RAL") -> str:
    """Generate ONE single SystemVerilog file (block + all registers)."""

    block_name = block_data["block_name"]

    # Render all registers
    reg_outputs = []
    for reg in reg_data_list:
        reg_sv = render_template(REGISTER_TEMPLATE, env, reg_data=reg)
        reg_outputs.append(reg_sv)

    # Render block
    block_sv = render_template(
        BLOCK_TEMPLATE,
        env,
        name_blk=block_name,
        address_blk=block_data["base_address"],
        reg_data=reg_data_list
    )

    # Combine all
    final_output = "\n\n".join(reg_outputs) + "\n\n" + block_sv

    # Write to single file
    filename = f"{block_name.lower()}_ral.sv"
    filepath = os.path.join(output_dir, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(final_output)

    logger.info(f"Generated single RAL file: {filename}")
    return filename


def generate_ral_from_json(json_input: str | Dict[str, Any], output_dir: str = "./output_RAL") -> None:
    """
    Main function to generate UVM register model from JSON.

    Args:
        json_input: JSON string or dict
        output_dir: output directory
    """
    try:
        # Parse JSON
        if isinstance(json_input, str):
            block_data = json.loads(json_input)
        else:
            block_data = json_input

        # Create output directory
        os.makedirs(output_dir, exist_ok=True)
        print(f"DEBUG: RAL generated at {output_dir}")

        # Setup Jinja2
        env = setup_jinja_env()

        # Process registers
        processed_reg_data = [
            process_register(reg)
            for reg in block_data.get("registers", [])
        ]

        # Generate ONE FILE ONLY
        generate_ral_single_file(block_data, processed_reg_data, env, output_dir)

        logger.info(f"Successfully generated UVM RAL file in: {output_dir}")

    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON format: {e}")
        raise
    except Exception as e:
        logger.error(f"Error during generation: {e}")
        raise
    return output_dir


# Optional: test run
if __name__ == "__main__":
    sample_json = {
        "block_name": "mem_i2c_blk",
        "base_address": "0x0000_0000",
        "registers": [
            {
                "name": "CONFIG",
                "offset": "0x000",
                "fields": [
                    {
                        "name": "DTL_EN",
                        "bit_pos": "D0",
                        "width": 1,
                        "access": "RW",
                        "reset_value": 0
                    }
                ]
            }
        ]
    }

    generate_ral_from_json(sample_json, output_dir="./output")