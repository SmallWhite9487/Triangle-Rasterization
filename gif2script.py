import argparse
import os
from pathlib import Path

from PIL import Image


def frame_to_triangles(frame, width, height, threshold, invert):
    image = frame.convert("RGBA")
    background_color = "black" if invert else "white"
    background = Image.new("RGBA", image.size, background_color)
    background.alpha_composite(image)
    canvas = background.convert("L").resize((width, height), Image.Resampling.LANCZOS)

    triangles = []
    for y in range(height):
        start = None
        for x in range(width + 1):
            is_black = x < width and (
                canvas.getpixel((x, y)) >= threshold if invert
                else canvas.getpixel((x, y)) < threshold
            )
            if is_black and start is None:
                start = x
            elif not is_black and start is not None:
                triangles.append([[start, y], [x - 1, y], [x - 1, y]])
                start = None
    return triangles


def main():
    parser = argparse.ArgumentParser(
        description="将 GIF 转为自动绘制脚本：每行一帧，每帧包含黑色像素组成的三角形。",
        epilog="脚本首行为宽, 高, GIF 路径；相对路径以脚本所在文件夹为基准。播放器使用统一的每帧时长。",
    )
    parser.add_argument("gif", nargs="?", help="输入 GIF 文件路径；省略时交互输入")
    parser.add_argument("-o", "--output", help="输出脚本路径，默认生成在 scripts 文件夹")
    parser.add_argument("--width", type=int, default=32, help="最大宽度（1–128，默认 32）")
    parser.add_argument("--height", type=int, default=32, help="最大高度（1–128，默认 32）")
    parser.add_argument("--threshold", type=int, default=128, help="黑白阈值（1–255，默认 128）")
    parser.add_argument("--invert", action="store_true", help="将浅色转换为黑色像素")
    args = parser.parse_args()

    if not (1 <= args.width <= 128 and 1 <= args.height <= 128):
        parser.error("宽度和高度必须在 1–128 之间。")
    if not 1 <= args.threshold <= 255:
        parser.error("阈值必须在 1–255 之间。")

    gif_input = args.gif or input("GIF 文件路径：").strip().strip('"')
    if not gif_input:
        parser.error("请输入 GIF 文件路径。")
    gif_path = Path(gif_input)
    script_dir = Path(__file__).resolve().parent / "scripts"
    output_path = Path(args.output) if args.output else script_dir / (gif_path.stem + "_script.txt")

    try:
        with Image.open(gif_path) as gif:
            if gif.format != "GIF":
                raise ValueError("输入文件不是 GIF。")
            scale = min(args.width / gif.width, args.height / gif.height)
            width = max(1, min(args.width, round(gif.width * scale)))
            height = max(1, min(args.height, round(gif.height * scale)))
            if not args.output:
                script_dir.mkdir(exist_ok=True)
            try:
                source_path = os.path.relpath(gif_path.resolve(), output_path.resolve().parent)
            except ValueError:
                source_path = str(gif_path.resolve())
            durations = set()
            frame_count = 0
            with output_path.open("x", encoding="utf-8", newline="\n") as output:
                output.write(f"{width}, {height}, {source_path}\n")
                for index in range(gif.n_frames):
                    gif.seek(index)
                    durations.add(gif.info.get("duration"))
                    triangles = frame_to_triangles(
                        gif, width, height, args.threshold, args.invert
                    )
                    output.write(repr(triangles) + "\n")
                    frame_count += 1
    except (OSError, ValueError) as error:
        parser.exit(1, f"转换失败：{error}\n")

    print(f"已转换 {frame_count} 帧（{width}×{height}）：{output_path}")
    if len(durations) == 1 and None not in durations:
        print(f"GIF 每帧时长：{next(iter(durations))} ms；请在播放器中设置此时长。")
    else:
        print("GIF 帧时长不统一或未提供；播放器目前只能设置统一的每帧时长。")


if __name__ == "__main__":
    main()