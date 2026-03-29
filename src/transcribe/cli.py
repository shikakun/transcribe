import sys
from pathlib import Path

import click
import mlx_whisper


MODEL = "mlx-community/whisper-large-v3-turbo"


@click.command()
@click.argument("input_file", type=click.Path(exists=True, path_type=Path))
@click.option(
    "--dist",
    "output_path",
    type=click.Path(path_type=Path),
    default=None,
    help="Output file path. Defaults to <input_file_stem>.txt in the same directory.",
)
def main(input_file: Path, output_path: Path | None) -> None:
    """Transcribe an audio file to text using mlx-whisper."""
    if output_path is None:
        output_path = input_file.with_suffix(".txt")

    click.echo(f"Transcribing: {input_file}")

    result = mlx_whisper.transcribe(
        str(input_file),
        path_or_hf_repo=MODEL,
    )

    text = result.get("text", "").strip()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(text + "\n", encoding="utf-8")

    click.echo(f"Saved: {output_path}")
