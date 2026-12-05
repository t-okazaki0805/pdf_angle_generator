import argparse
import io
import sys
from pathlib import Path

import pymupdf
from PIL import Image, ImageChops


def trim_image_margins(image):
    """画像の周囲の単色余白を自動トリミングして返す"""
    background = Image.new(image.mode, image.size, image.getpixel((0, 0)))
    difference = ImageChops.difference(image, background)
    content_bbox = difference.getbbox()
    if content_bbox:
        return image.crop(content_bbox)
    return image


def center_image_on_canvas(canvas_size, image):
    """指定サイズの白いキャンバス中央に画像を配置して返す"""
    canvas = Image.new("RGB", canvas_size, (255, 255, 255))
    offset_x = (canvas_size[0] - image.width) // 2
    offset_y = (canvas_size[1] - image.height) // 2
    canvas.paste(image, (offset_x, offset_y))
    return canvas


def render_rotated_page_image(page, angle_degrees, zoom):
    """PDFページを指定角度で回転し、元ページサイズ中央に配置した画像を返す"""
    original_width = int(page.rect.width * zoom)
    original_height = int(page.rect.height * zoom)
    rotation_matrix = pymupdf.Matrix(zoom, zoom).prerotate(angle_degrees)
    pixmap = page.get_pixmap(matrix=rotation_matrix)
    if pixmap.width == 0 or pixmap.height == 0:
        return None, (original_width, original_height)
    image = pixmap.pil_image()
    trimmed_image = trim_image_margins(image)
    centered_image = center_image_on_canvas((original_width, original_height), trimmed_image)
    return centered_image, (original_width, original_height)


def image_to_png_bytes(image):
    """PILのImageをPNG形式のバイト列に変換して返す"""
    image_buffer = io.BytesIO()
    image.save(image_buffer, format="PNG")
    return image_buffer.getvalue()


def append_image_page(pdf_document, image, page_size):
    """PDFドキュメントに指定サイズの新規ページを追加し画像を埋め込む"""
    new_page = pdf_document.new_page(width=page_size[0], height=page_size[1])
    page_rect = pymupdf.Rect(0, 0, page_size[0], page_size[1])
    new_page.insert_image(page_rect, stream=image_to_png_bytes(image))


def save_rotated_pdf(input_pdf_path, output_pdf_path, angle_degrees, zoom):
    """入力PDFの全ページを指定角度で回転し、新しいPDFとして保存"""
    with pymupdf.open(input_pdf_path) as source_pdf, pymupdf.open() as output_pdf:
        for page in source_pdf:
            rotated_image, page_size = render_rotated_page_image(page, angle_degrees, zoom)
            if rotated_image is None:
                continue
            append_image_page(output_pdf, rotated_image, page_size)

        output_pdf.save(output_pdf_path)


def ensure_output_directory(directory_path):
    """出力先ディレクトリを作成してPathオブジェクトを返す"""
    output_directory = Path(directory_path)
    output_directory.mkdir(parents=True, exist_ok=True)
    return output_directory


def generate_rotated_pdfs_by_angle(input_pdf_path, output_directory, zoom=3.0, angle_step=15):
    """指定角度刻みで0〜360度未満の回転PDFを生成し、生成ファイル数を返す"""
    angles = range(0, 360, angle_step)
    for angle in angles:
        output_pdf_path = output_directory / f"rotated{angle}_output.pdf"
        save_rotated_pdf(input_pdf_path, output_pdf_path, angle, zoom=zoom)
    return len(angles)


def parse_arguments():
    """コマンドライン引数を解析して返す"""
    argument_parser = argparse.ArgumentParser(description='PDFを指定角度刻みで回転し、複数PDFとして出力するプログラム')
    argument_parser.add_argument('input_pdf', help='入力PDFファイルのパス')
    argument_parser.add_argument('-o', '--output', default="output", help='出力先フォルダのパス')
    argument_parser.add_argument('-z', '--zoom', type=float, default=3.0, help='レンダリング倍率')
    argument_parser.add_argument('-s', '--step', type=int, default=15, help='回転角度の刻み幅（度）')
    return argument_parser.parse_args()


def validate_arguments(parsed_args):
    """コマンドライン引数の妥当性を検証し、入力PDFのPathを返す"""
    input_pdf_path = Path(parsed_args.input_pdf)
    if not input_pdf_path.is_file():
        print(f"指定されたPDFファイルが見つかりませんでした: {input_pdf_path}")
        sys.exit(1)

    if parsed_args.step <= 0:
        print("回転角度の刻み幅（--step）は1以上の整数を指定してください。")
        sys.exit(1)

    return input_pdf_path


def main():
    """回転PDF生成処理のエントリーポイント"""
    parsed_args = parse_arguments()
    input_pdf_path = validate_arguments(parsed_args)

    output_directory = ensure_output_directory(parsed_args.output)
    generated_count = generate_rotated_pdfs_by_angle(
        input_pdf_path,
        output_directory,
        zoom=parsed_args.zoom,
        angle_step=parsed_args.step,
    )
    print(f"{generated_count}個のPDFを生成し、{output_directory}に保存しました。")


if __name__ == "__main__":
    main()