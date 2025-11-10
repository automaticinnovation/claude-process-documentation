"""
Command-line interface for the Process Documentation Generator.
"""

import os
import sys
import yaml
import click
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from .models import Process
from .interviewer import ProcessInterviewer
from .generator import DocumentationGenerator
from .flowchart import FlowchartGenerator
from .validator import ProcessValidator

console = Console()


@click.group()
@click.version_option(version="1.0.0")
def main():
    """
    Process Documentation Generator

    Interview clients about workflows and auto-generate process documentation and maps.
    """
    pass


@main.command()
@click.option(
    "--output",
    "-o",
    default="process.yaml",
    help="Output file path for process data",
)
def interview(output):
    """
    Start an interactive interview to document a process.

    This will guide you through questions about your workflow and save
    the process data to a YAML file.
    """
    try:
        interviewer = ProcessInterviewer()
        process = interviewer.conduct_interview()

        if process:
            # Save process to YAML
            process_dict = process.to_dict()

            output_path = Path(output)
            output_path.parent.mkdir(parents=True, exist_ok=True)

            with open(output_path, "w", encoding="utf-8") as f:
                yaml.dump(
                    {"process": process_dict}, f, default_flow_style=False, sort_keys=False
                )

            console.print(
                f"\n[green]✓ Process data saved to: {output_path}[/green]"
            )
            console.print(
                "\n[cyan]Next steps:[/cyan]"
                f"\n  1. Review the YAML file: {output_path}"
                "\n  2. Generate documentation: process-doc generate -i "
                f"{output_path}"
            )
    except KeyboardInterrupt:
        console.print("\n\n[yellow]Interview cancelled.[/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        sys.exit(1)


@main.command()
@click.option(
    "--input",
    "-i",
    required=True,
    type=click.Path(exists=True),
    help="Input YAML file with process data",
)
@click.option(
    "--output",
    "-o",
    help="Output directory for generated files (default: current directory)",
)
@click.option(
    "--format",
    "-f",
    type=click.Choice(["markdown", "mermaid", "html", "all"], case_sensitive=False),
    default="all",
    help="Output format(s)",
)
@click.option(
    "--validate/--no-validate",
    default=True,
    help="Validate process before generating",
)
def generate(input, output, format, validate):
    """
    Generate documentation from a process YAML file.

    This will create markdown documentation, Mermaid flowcharts, and/or
    interactive HTML visualizations based on the specified format.
    """
    try:
        # Load process from YAML
        with open(input, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        if "process" not in data:
            console.print("[red]Error: Invalid YAML format. Missing 'process' key.[/red]")
            sys.exit(1)

        process = Process.from_dict(data["process"])

        # Validate if requested
        if validate:
            validator = ProcessValidator()
            errors = validator.validate(process)

            if errors:
                console.print("\n[yellow]⚠ Validation Results:[/yellow]\n")
                for error in errors:
                    color = {
                        "error": "red",
                        "warning": "yellow",
                        "info": "cyan",
                    }.get(error.severity, "white")
                    console.print(f"[{color}]{error}[/{color}]")

                if not validator.is_valid():
                    console.print(
                        "\n[red]✗ Validation failed. Fix errors before generating.[/red]"
                    )
                    sys.exit(1)

                console.print()

        # Determine output directory
        output_dir = Path(output) if output else Path.cwd()
        output_dir.mkdir(parents=True, exist_ok=True)

        # Generate base filename
        base_name = process.name.lower().replace(" ", "_")

        generated_files = []

        # Generate markdown documentation
        if format in ["markdown", "all"]:
            doc_gen = DocumentationGenerator()
            markdown_path = output_dir / f"{base_name}.md"
            doc_gen.generate(process, output_path=str(markdown_path))
            generated_files.append(markdown_path)
            console.print(f"[green]✓ Generated markdown: {markdown_path}[/green]")

        # Generate Mermaid flowchart
        if format in ["mermaid", "all"]:
            flowchart_gen = FlowchartGenerator()
            mermaid_path = output_dir / f"{base_name}_flowchart.mmd"
            flowchart_gen.generate_mermaid(process, output_path=str(mermaid_path))
            generated_files.append(mermaid_path)
            console.print(f"[green]✓ Generated Mermaid: {mermaid_path}[/green]")

        # Generate HTML visualization
        if format in ["html", "all"]:
            flowchart_gen = FlowchartGenerator()
            html_path = output_dir / f"{base_name}.html"
            flowchart_gen.generate_html_interactive(
                process, output_path=str(html_path)
            )
            generated_files.append(html_path)
            console.print(f"[green]✓ Generated HTML: {html_path}[/green]")

        # Display summary
        console.print(
            f"\n[bold green]✓ Successfully generated {len(generated_files)} file(s)![/bold green]"
        )

    except FileNotFoundError:
        console.print(f"[red]Error: File not found: {input}[/red]")
        sys.exit(1)
    except yaml.YAMLError as e:
        console.print(f"[red]Error parsing YAML: {e}[/red]")
        sys.exit(1)
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        sys.exit(1)


@main.command()
@click.option(
    "--name",
    "-n",
    prompt="Process name",
    help="Name of the process to document",
)
@click.option(
    "--output-dir",
    "-o",
    default=".",
    help="Output directory for all generated files",
)
def create(name, output_dir):
    """
    All-in-one: Interview and generate all documentation.

    This command runs the interview process and immediately generates
    all documentation formats.
    """
    try:
        # Run interview
        console.print(
            Panel(
                "[bold cyan]Creating Process Documentation[/bold cyan]\n\n"
                f"Process: {name}\n"
                f"Output: {output_dir}/",
                border_style="cyan",
            )
        )

        interviewer = ProcessInterviewer()
        process = interviewer.conduct_interview()

        if not process:
            console.print("[yellow]Process creation cancelled.[/yellow]")
            return

        # Update process name if different
        if name != process.name:
            process.name = name

        # Create output directory
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        base_name = process.name.lower().replace(" ", "_")

        # Save YAML
        yaml_path = output_path / f"{base_name}.yaml"
        with open(yaml_path, "w", encoding="utf-8") as f:
            yaml.dump(
                {"process": process.to_dict()},
                f,
                default_flow_style=False,
                sort_keys=False,
            )

        # Generate all formats
        doc_gen = DocumentationGenerator()
        flowchart_gen = FlowchartGenerator()

        markdown_path = output_path / f"{base_name}.md"
        doc_gen.generate(process, output_path=str(markdown_path))

        mermaid_path = output_path / f"{base_name}_flowchart.mmd"
        flowchart_gen.generate_mermaid(process, output_path=str(mermaid_path))

        html_path = output_path / f"{base_name}.html"
        flowchart_gen.generate_html_interactive(
            process, output_path=str(html_path)
        )

        # Display results
        console.print("\n[bold green]✓ Process documentation created![/bold green]\n")

        table = Table(title="Generated Files")
        table.add_column("Type", style="cyan")
        table.add_column("File Path", style="green")

        table.add_row("Process Data", str(yaml_path))
        table.add_row("Documentation", str(markdown_path))
        table.add_row("Flowchart", str(mermaid_path))
        table.add_row("HTML Viewer", str(html_path))

        console.print(table)

    except KeyboardInterrupt:
        console.print("\n\n[yellow]Process creation cancelled.[/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print(f"\n[red]Error: {e}[/red]")
        sys.exit(1)


@main.command()
@click.argument("input_file", type=click.Path(exists=True))
def validate(input_file):
    """
    Validate a process YAML file.

    This checks the process for logical consistency, completeness,
    and potential issues.
    """
    try:
        # Load process
        with open(input_file, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        if "process" not in data:
            console.print("[red]Error: Invalid YAML format. Missing 'process' key.[/red]")
            sys.exit(1)

        process = Process.from_dict(data["process"])

        # Validate
        validator = ProcessValidator()
        errors = validator.validate(process)

        # Display results
        console.print(
            Panel(
                f"[bold]Validation Results for: {process.name}[/bold]",
                border_style="cyan",
            )
        )

        if not errors:
            console.print("\n[bold green]✓ No validation issues found![/bold green]\n")
            return

        # Group by severity
        for severity in ["error", "warning", "info"]:
            severity_errors = [e for e in errors if e.severity == severity]
            if severity_errors:
                color = {
                    "error": "red",
                    "warning": "yellow",
                    "info": "cyan",
                }[severity]

                console.print(f"\n[bold {color}]{severity.upper()}S ({len(severity_errors)}):[/bold {color}]")
                for error in severity_errors:
                    console.print(f"  [{color}]• {error.message}[/{color}]")

        # Summary
        summary = validator.get_summary()
        console.print(
            f"\n[bold]Summary:[/bold] "
            f"[red]{summary['errors']} errors[/red], "
            f"[yellow]{summary['warnings']} warnings[/yellow], "
            f"[cyan]{summary['info']} info[/cyan]"
        )

        if not validator.is_valid():
            sys.exit(1)

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        sys.exit(1)


@main.command()
@click.argument("input_file", type=click.Path(exists=True))
def analyze(input_file):
    """
    Analyze a process for insights and metrics.

    This provides detailed analysis of the process including complexity,
    role distribution, and potential bottlenecks.
    """
    try:
        # Load process
        with open(input_file, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        process = Process.from_dict(data["process"])

        # Display analysis
        console.print(
            Panel(
                f"[bold cyan]Process Analysis: {process.name}[/bold cyan]",
                border_style="cyan",
            )
        )

        # Basic metrics
        metrics_table = Table(title="Process Metrics")
        metrics_table.add_column("Metric", style="cyan")
        metrics_table.add_column("Value", style="yellow")

        metrics_table.add_row("Total Steps", str(len(process.steps)))
        metrics_table.add_row("Roles Involved", str(len(process.roles)))
        metrics_table.add_row(
            "Decision Points",
            str(len([s for s in process.steps if s.decision])),
        )
        metrics_table.add_row("Process Triggers", str(len(process.triggers)))

        console.print(metrics_table)

        # Role distribution
        if process.roles:
            console.print("\n[bold]Role Distribution:[/bold]")
            role_table = Table()
            role_table.add_column("Role", style="green")
            role_table.add_column("Steps", style="yellow")

            for role in process.roles:
                steps = len(process.get_steps_by_role(role.name))
                role_table.add_row(role.name, str(steps))

            console.print(role_table)

    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        sys.exit(1)


if __name__ == "__main__":
    main()
