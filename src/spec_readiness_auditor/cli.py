"""Command line interface."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated, Optional

import typer

from .auditor import Auditor
from .reports import result_to_json, result_to_markdown, write_output
from .rules import rulebook

app = typer.Typer(
    help="Audit libp2p-style Markdown specs for lifecycle readiness.",
    no_args_is_help=True,
)


@app.command()
def audit(
    target: Annotated[Path, typer.Argument(exists=True, help="Markdown file or specs checkout.")],
    output: Annotated[Optional[Path], typer.Option(help="Optional output report path.")] = None,
    markdown: Annotated[bool, typer.Option(help="Render Markdown output.")] = False,
    json_output: Annotated[bool, typer.Option("--json", help="Render JSON output.")] = False,
) -> None:
    """Audit one Markdown file or a repository tree."""
    result = Auditor(target).run()
    rendered = result_to_json(result) if json_output and not markdown else result_to_markdown(result)
    if output:
        write_output(output, rendered)
        typer.echo(f"wrote {output}")
    else:
        typer.echo(rendered)


@app.command()
def explain() -> None:
    """Print the built-in rulebook."""
    lines = ["# libp2p SpecReadiness Rulebook", ""]
    for rule_id, description in rulebook():
        lines.append(f"- `{rule_id}`: {description}")
    typer.echo("\n".join(lines))
