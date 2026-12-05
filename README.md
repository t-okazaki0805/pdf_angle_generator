# PDF回転・トリミング自動化ツール

## 概要
このプログラムは、指定したPDFファイルの各ページを0度から359度まで指定した角度刻みで回転し、周囲の余白をトリミングして元ページサイズの中央に配置したうえで、新しいPDFファイルとして一括保存するCLIツールです。

## 主な機能
- PDFページの画像化・回転（PyMuPDF）
- 画像の単色余白自動トリミング（Pillow）
- トリミング画像の元ページサイズ中央への配置
- 回転済み画像を新しいPDFページとして保存
- コマンドライン引数による入力ファイル・出力先・倍率・角度刻み幅の指定

## 必要な環境
- Python 3.x
- [PyMuPDF](https://pymupdf.readthedocs.io/)（`pymupdf==2.2`）
- [Pillow](https://python-pillow.org/)（`pillow==13.0.0`）

## 使い方
1. 必要なPythonパッケージをインストールします。
   ```powershell
   pip install -r requirements.txt
   ```
2. 入力PDFファイルのパスを指定してプログラムを実行します。
   ```powershell
   python main.py <入力PDFファイルのパス>
   ```
   実行例：
   ```powershell
   python main.py input/sample.pdf
   ```
3. 指定した出力先フォルダ（デフォルトは `output/`）に `rotated0_output.pdf`、`rotated15_output.pdf` のように角度ごとのPDFが生成されます。

## コマンドラインオプション
| 引数 / オプション | 必須 | デフォルト | 説明 |
| --- | --- | --- | --- |
| `input_pdf` | はい | - | 入力PDFファイルのパス |
| `-o`, `--output` | いいえ | `output` | 出力先フォルダのパス |
| `-z`, `--zoom` | いいえ | `3.0` | レンダリング倍率 |
| `-s`, `--step` | いいえ | `15` | 回転角度の刻み幅（1以上の整数・度） |

オプション指定例：
```powershell
python main.py input/sample.pdf -o custom_output -z 2.0 -s 30
```

## ファイル構成
- `main.py` : メインスクリプト
- `requirements.txt` : 必要なPythonパッケージ一覧
- `.gitignore` : Git管理対象外ファイルの指定
- `output/` : 回転済みPDFの出力先（デフォルト）
