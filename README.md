# transcribe

音声ファイルをテキストに書き起こすCLIツールです。Apple Silicon Mac上で[mlx-whisper](https://github.com/ml-explore/mlx-examples/tree/main/whisper)（whisper-large-v3-turbo）を使って動作します。

## 動作環境

- Apple Silicon Mac (M1以降)
- macOS
- [uv](https://docs.astral.sh/uv/)

## インストール

### 1. uvをインストールする

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

### 2. このリポジトリをクローンする

```bash
git clone https://github.com/shikakun/transcribe.git
cd transcribe
```

### 3. コマンドをインストールする

```bash
uv tool install .
```

初回インストール時に Python 3.12 がダウンロードされます。

## 使い方

```bash
transcribe <音声ファイル> [オプション]
```

処理が完了すると、書き起こしたテキストがファイルに保存されます。  
なお、初回実行時には whisper-large-v3-turbo モデル（約1.5GB）がダウンロードされます。

### 出力先

デフォルトでは入力ファイルと同じディレクトリに、同名の `.txt` ファイルを出力します。

```bash
# example.mp3 → example.txt（同じディレクトリ）
transcribe example.mp3

# --dist で出力先を指定する
transcribe example.mp3 --dist ~/Documents/example.txt
```

### フィラー除去

デフォルトでは「あの、」「えっと、」「えー、」などの口語フィラーを自動で除去します。

```bash
# デフォルト：フィラーを除去して出力
transcribe example.mp3

# --strict：フィラーを除去せず原文に忠実に出力
transcribe example.mp3 --strict
```

## アップデート

このリポジトリを `git pull` したあと、以下のコマンドで再インストールしてください。

```bash
uv tool install . --reinstall
```
