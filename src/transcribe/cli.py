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


def _srt_timestamp(seconds: float) -> str:
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = int(seconds % 60)
    ms = int(round((seconds % 1) * 1000))
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_srt(
    segments: list[dict],
    strict: bool,
    max_chars: int = 25,
    max_duration: float | None = None,
) -> str:
    """Repack word-level timestamps into subtitle blocks and format as SRT."""
    words = [w for seg in segments for w in seg.get("words", [])]
    if not words:
        return ""

    blocks: list[dict] = []
    current: list[dict] = []
    block_start: float = words[0]["start"]

    for word in words:
        if current:
            prospective_text = "".join(w["word"] for w in current + [word]).strip()
            prospective_duration = word["end"] - block_start
            current_text = "".join(w["word"] for w in current).strip()
            ends_sentence = current_text.endswith(("。", "？", "！"))
            time_exceeded = max_duration is not None and prospective_duration > max_duration

            if ends_sentence or len(prospective_text) > max_chars or time_exceeded:
                blocks.append({
                    "start": block_start,
                    "end": current[-1]["end"],
                    "text": current_text,
                })
                current = []
                block_start = word["start"]

        current.append(word)

    if current:
        text = "".join(w["word"] for w in current).strip()
        blocks.append({
            "start": block_start,
            "end": current[-1]["end"],
            "text": text,
        })

    lines = []
    for i, block in enumerate(blocks, 1):
        text = block["text"]
        if not strict:
            text = remove_fillers(text)
        text = text.replace("。", "").replace("！", "").replace("？", "")
        text = text.strip("、").strip()
        if not text:
            continue
        start = _srt_timestamp(block["start"])
        end = _srt_timestamp(block["end"])
        lines.append(f"{i}\n{start} --> {end}\n{text}")

    return "\n\n".join(lines) + "\n"


@click.command()
@click.argument("input_file", type=click.Path(exists=True, path_type=Path))
@click.option(
    "--dist",
    "output_path",
    type=click.Path(path_type=Path),
    default=None,
    help="Output file path. Defaults to <stem>.txt or <stem>.srt in the same directory.",
)
@click.option(
    "--format", "fmt",
    type=click.Choice(["txt", "srt"], case_sensitive=False),
    default="txt",
    show_default=True,
    help="Output format.",
)
@click.option(
    "--strict",
    is_flag=True,
    default=False,
    help="Disable filler word removal. Output verbatim transcription.",
)
@click.option(
    "--max-chars",
    type=int,
    default=None,
    help="[SRT] Max characters per subtitle block. Default: 25.",
)
@click.option(
    "--max-duration",
    type=float,
    default=None,
    help="[SRT] Max seconds per subtitle block. Default: no limit.",
)
def main(
    input_file: Path,
    output_path: Path | None,
    fmt: str,
    strict: bool,
    max_chars: int | None,
    max_duration: float | None,
) -> None:
    """Transcribe an audio file to text using mlx-whisper."""
    if output_path is None:
        output_path = input_file.with_suffix(f".{fmt}")

    click.echo(f"Transcribing: {input_file}")

    result = mlx_whisper.transcribe(
        str(input_file),
        path_or_hf_repo=MODEL,
        initial_prompt="以下は日本語の音声書き起こしです。",
        language="ja",
        verbose=True,
        word_timestamps=(fmt == "srt"),
    )

    if fmt == "srt":
        output = build_srt(
            result.get("segments", []),
            strict=strict,
            max_chars=max_chars if max_chars is not None else 25,
            max_duration=max_duration,
        )
    else:
        text = result.get("text", "").strip()
        if not strict:
            text = remove_fillers(text)
        output = text + "\n"

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(output, encoding="utf-8")

    click.echo(f"Saved: {output_path}")
