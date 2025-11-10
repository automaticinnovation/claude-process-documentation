"""
Process Documentation Generator

An intelligent tool for interviewing clients about workflows
and generating comprehensive process documentation and maps.
"""

__version__ = "1.0.0"
__author__ = "Automatic Innovation"

from .models import Process, Step, Decision, Role
from .interviewer import ProcessInterviewer
from .generator import DocumentationGenerator
from .flowchart import FlowchartGenerator

__all__ = [
    "Process",
    "Step",
    "Decision",
    "Role",
    "ProcessInterviewer",
    "DocumentationGenerator",
    "FlowchartGenerator",
]
