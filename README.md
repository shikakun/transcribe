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

初回インストール時に Python 3.12 が自動でダウンロードされます。

## 使い方

```bash
transcribe <音声ファイル>
```

同じディレクトリに `.txt` ファイルが出力されます。

```bash
# example.mp3 → example.txt（同じディレクトリ）
transcribe example.mp3

# 出力先を指定する
transcribe example.mp3 --dist ~/Documents/example.txt
```

初回実行時に whisper-large-v3-turbo モデル（約1.5GB）が自動でダウンロードされます。

## アップデート

このリポジトリを `git pull` したあと、以下のコマンドで再インストールしてください。

```bash
uv tool install . --reinstall
```
