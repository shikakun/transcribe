import re
from pathlib import Path

import click
import mlx_whisper


MODEL = "mlx-community/whisper-large-v3-turbo"

_FILLER_RE = re.compile(
    r'あの[ーー～]*、'
    r'|えっと、'
    r'|えーと、'
    r'|えー[ーー～]*、'
    r'|うーん、'
)


def remove_fillers(text: str) -> str:
    text = _FILLER_RE.sub('', text)
    # 連続する読点を1つに
    text = re.sub(r'、{2,}', '、', text)
    # 句点・感嘆符・疑問符の直後の読点を除去
    text = re.sub(r'([。！？])、', r'\1', text)
    # 読点の直後の句点類を除去（「、。」→「。」）
    text = re.sub(r'、([。！？])', r'\1', text)
    return text.strip()


@click.command()
@click.argument("input_file", type=click.Path(exists=True, path_type=Path))
@click.option(
    "--dist",
    "output_path",
    type=click.Path(path_type=Path),
    default=None,
    help="Output file path. Defaults to <input_file_stem>.txt in the same directory.",
)
@click.option(
    "--strict",
    is_flag=True,
    default=False,
    help="Disable filler word removal. Output verbatim transcription.",
)
def main(input_file: Path, output_path: Path | None, strict: bool) -> None:
    """Transcribe an audio file to text using mlx-whisper."""
    if output_path is None:
        output_path = input_file.with_suffix(".txt")

    click.echo(f"Transcribing: {input_file}")

    result = mlx_whisper.transcribe(
        str(input_file),
        path_or_hf_repo=MODEL,
        initial_prompt="以下は日本語の音声書き起こしです。",
        language="ja",
        verbose=True,
    )

    text = result.get("text", "").strip()
    if not strict:
        text = remove_fillers(text)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(text + "\n", encoding="utf-8")

    click.echo(f"Saved: {output_path}")
