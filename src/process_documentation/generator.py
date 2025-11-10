"""
Documentation generator for creating markdown documentation from process models.
"""

import os
from typing import Optional
from datetime import datetime
from jinja2 import Environment, FileSystemLoader, Template
from .models import Process


class DocumentationGenerator:
    """Generates comprehensive markdown documentation from process models."""

    DEFAULT_TEMPLATE = """# {{ process.name }}

**Last Updated:** {{ timestamp }}

## Overview

{{ process.description }}

{% if process.objective %}
### Objective
{{ process.objective }}
{% endif %}

{% if process.owner %}
**Process Owner:** {{ process.owner }}
{% endif %}

{% if process.department %}
**Department:** {{ process.department }}
{% endif %}

{% if process.triggers %}
### Triggers

This process is initiated by:
{% for trigger in process.triggers %}
- {{ trigger }}
{% endfor %}
{% endif %}

## Process Steps

{% for step in process.steps %}
### Step {{ step.id }}: {{ step.name }}

**Description:** {{ step.description }}

**Responsible Role:** {{ step.role }}

**Type:** {{ step.type.value }}

{% if step.inputs %}
**Inputs:**
{% for input in step.inputs %}
- {{ input }}
{% endfor %}
{% endif %}

{% if step.outputs %}
**Outputs:**
{% for output in step.outputs %}
- {{ output }}
{% endfor %}
{% endif %}

{% if step.duration_estimate %}
**Estimated Duration:** {{ step.duration_estimate }}
{% endif %}

{% if step.tools %}
**Tools/Systems:**
{% for tool in step.tools %}
- {{ tool }}
{% endfor %}
{% endif %}

{% if step.decision %}
**Decision Point:** {{ step.decision.condition }}
- If YES/TRUE: Proceed to next action
- If NO/FALSE: Follow alternative path
{% endif %}

{% if step.notes %}
**Notes:** {{ step.notes }}
{% endif %}

---

{% endfor %}

## Roles and Responsibilities

{% for role in process.roles %}
### {{ role.name }}

{% if role.department %}
**Department:** {{ role.department }}
{% endif %}

**Responsibilities in this process:**
{% for step in process.steps %}
{% if step.role == role.name %}
- {{ step.name }} (Step {{ step.id }})
{% endif %}
{% endfor %}

{% endfor %}

{% if process.success_criteria %}
## Success Criteria

This process is considered successful when:
{% for criterion in process.success_criteria %}
- {{ criterion }}
{% endfor %}
{% endif %}

{% if process.exceptions %}
## Exception Handling

Common exceptions and how to handle them:
{% for exception in process.exceptions %}
- {{ exception }}
{% endfor %}
{% endif %}

{% if process.frequency %}
## Process Frequency

This process runs: {{ process.frequency }}
{% endif %}

## Process Metrics

### Key Performance Indicators (KPIs)

- **Total Steps:** {{ process.steps|length }}
- **Roles Involved:** {{ process.roles|length }}
- **Decision Points:** {{ decision_count }}
{% if process.triggers %}
- **Trigger Events:** {{ process.triggers|length }}
{% endif %}

### Process Flow Summary

1. **Start:** {{ process.steps[0].name }}
2. **Key Decision Points:** {{ decision_count }} decisions
3. **End:** {{ process.steps[-1].name }}

---

## Appendix

### Process Metadata

- **Process Name:** {{ process.name }}
- **Version:** 1.0
- **Created:** {{ timestamp }}
{% if process.tags %}
- **Tags:** {{ process.tags|join(', ') }}
{% endif %}

### Revision History

| Date | Version | Changes | Author |
|------|---------|---------|--------|
| {{ timestamp }} | 1.0 | Initial documentation | {{ process.owner or 'Process Documentation Generator' }} |
"""

    def __init__(self, template_dir: Optional[str] = None):
        """
        Initialize the documentation generator.

        Args:
            template_dir: Optional directory containing custom templates
        """
        self.template_dir = template_dir
        if template_dir and os.path.exists(template_dir):
            self.env = Environment(loader=FileSystemLoader(template_dir))
        else:
            self.env = None

    def generate(
        self,
        process: Process,
        output_path: Optional[str] = None,
        template_name: Optional[str] = None,
    ) -> str:
        """
        Generate markdown documentation for a process.

        Args:
            process: Process model to document
            output_path: Optional file path to save documentation
            template_name: Optional custom template name

        Returns:
            Generated markdown documentation as string
        """
        # Prepare template context
        context = {
            "process": process,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "decision_count": len([s for s in process.steps if s.decision]),
        }

        # Load template
        if template_name and self.env:
            try:
                template = self.env.get_template(template_name)
            except Exception:
                template = Template(self.DEFAULT_TEMPLATE)
        else:
            template = Template(self.DEFAULT_TEMPLATE)

        # Render documentation
        documentation = template.render(**context)

        # Save to file if path provided
        if output_path:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(documentation)

        return documentation

    def generate_summary(self, process: Process) -> str:
        """
        Generate a brief summary of the process.

        Args:
            process: Process model to summarize

        Returns:
            Summary text
        """
        summary = f"""
Process Summary: {process.name}
{'=' * (17 + len(process.name))}

{process.description}

Steps: {len(process.steps)}
Roles: {len(process.roles)}
Decision Points: {len([s for s in process.steps if s.decision])}
"""
        return summary

    def generate_quick_reference(self, process: Process) -> str:
        """
        Generate a quick reference guide.

        Args:
            process: Process model

        Returns:
            Quick reference guide as markdown
        """
        quick_ref = f"""# {process.name} - Quick Reference

## Process Flow

"""
        for i, step in enumerate(process.steps, 1):
            arrow = "→" if i < len(process.steps) else "✓"
            quick_ref += f"{i}. **{step.name}** ({step.role}) {arrow}\n"

        quick_ref += "\n## Key Contacts\n\n"
        for role in process.roles:
            quick_ref += f"- **{role.name}**"
            if role.department:
                quick_ref += f" - {role.department}"
            quick_ref += "\n"

        return quick_ref
