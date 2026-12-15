#!/usr/bin/env python3
# version: 1.3.1
# author: harry.ran
"""把自包含 SVG 导出为 PNG、白底 JPEG 或逐帧 GIF。"""

import argparse
import base64
import io
import json
import math
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from xml.etree import ElementTree


MAX_BYTES = 4 * 1024 * 1024
MAX_TOTAL_BYTES = 16 * 1024 * 1024
MAX_FRAMES = 120
MAX_SIDE = 8192
MAX_PIXELS = 16_000_000
MAX_TOTAL_PIXELS = 32_000_000
NON_STATIC_ELEMENTS = {
    "script", "foreignobject", "style", "iframe", "embed", "object", "feimage",
    "animate", "animatemotion", "animatetransform", "animatecolor", "set", "discard",
}


def checked_inputs(paths, scale):
    """Validate once, then pass these same bytes to either local renderer."""
    if len(paths) > MAX_FRAMES:
        raise ValueError(f"最多 {MAX_FRAMES} 帧。")
    frames = []
    total_bytes = total_pixels = 0
    for path in paths:
        if not path.is_file():
            raise ValueError(f"{path} 不是常规文件。")
        with path.open("rb") as stream:
            data = stream.read(MAX_BYTES + 1)
        total_bytes += len(data)
        if len(data) > MAX_BYTES or total_bytes > MAX_TOTAL_BYTES:
            raise ValueError("SVG 大小超限（单帧 4 MiB，合计 16 MiB）。")
        text = data.decode("utf-8-sig")
        if "\0" in text or re.search(r"<!DOCTYPE|<!ENTITY|<\?xml-stylesheet", text, re.I):
            raise ValueError("仅接受无 DTD 和外部样式表的 UTF-8 SVG。")
        try:
            root = ElementTree.fromstring(text)
        except ElementTree.ParseError as exc:
            raise ValueError(f"{path} 不是有效的 SVG。") from exc
        if root.tag not in ("svg", "{http://www.w3.org/2000/svg}svg"):
            raise ValueError("输入根节点须为 svg。")
        for element in root.iter():
            if element.tag.rsplit("}", 1)[-1].lower() in NON_STATIC_ELEMENTS:
                raise ValueError("请用静态 SVG 和内联属性。")
            for key, value in element.items():
                name = key.split("}")[-1].lower()
                if name.startswith("on") or (name in {"href", "src"} and not value.startswith("#")):
                    raise ValueError("仅支持文档内片段引用，不支持事件和外部资源。")
                if re.search(r"""url\(\s*['"]?\s*(?![#'"\s])""", value, re.I):
                    raise ValueError("SVG 资源应使用文档内片段引用。")
        if re.search(r"(?:^|;)\s*(?:width|height)\s*:", root.get("style", ""), re.I):
            raise ValueError("请用 width 和 height 属性指定画布。")
        size = []
        for key in ("width", "height"):
            dim = re.fullmatch(r"(\d+(?:\.\d+)?)(?:px)?", root.get(key, "").strip())
            if not dim:
                raise ValueError("画布须明确指定像素宽高。")
            value = float(dim[1]) * scale
            if not 1 <= value <= MAX_SIDE:
                raise ValueError(f"位图边长须在 1 到 {MAX_SIDE} 像素之间。")
            size.append(math.ceil(value))
        pixels = math.prod(size)
        total_pixels += pixels
        if pixels > MAX_PIXELS or total_pixels > MAX_TOTAL_PIXELS:
            raise ValueError("像素超限（单帧 1600 万，合计 3200 万）。")
        frames.append(data)
    return frames


def require_pillow():
    try:
        from PIL import Image
    except ImportError as exc:
        raise ValueError("导出位图需要 Python 包 Pillow。") from exc
    return Image


def decoded_png(data):
    Image = require_pillow()
    with Image.open(io.BytesIO(data)) as im:
        if max(im.size) > MAX_SIDE or im.width * im.height > MAX_PIXELS:
            raise ValueError("渲染结果超出位图预算。")
        return im.convert("RGBA")


def chrome_dom(command, timeout=90):
    # 为这次渲染单独建进程组，超时后可一并停止仍持有 profile 的子进程。
    isolated = os.name == "posix"
    with subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, start_new_session=isolated) as browser:
        try:
            output, errors = browser.communicate(timeout=timeout)
            if browser.returncode:
                detail = errors.decode(errors="replace").strip().splitlines()
                raise ValueError(f"Chrome 异常退出（{browser.returncode}）：" +
                                 (detail[-1] if detail else "请检查浏览器启动权限。"))
            return output
        except BaseException:
            try:
                if isolated:
                    os.killpg(browser.pid, signal.SIGKILL)
                else:
                    browser.kill()
            except ProcessLookupError:
                pass
            raise


def chrome_frames(sources, scale, workspace):
    chrome = next((path for path in [
        shutil.which("chromium"), shutil.which("chromium-browser"),
        shutil.which("google-chrome"), "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    ] if path and Path(path).is_file()), None)
    if not chrome:
        raise ValueError("请安装 librsvg 的 rsvg-convert 或 Chrome/Chromium。")
    images = [base64.b64encode(data).decode("ascii") for data in sources]
    # SVG 作为 data: 图片解码。它不运行脚本，页面策略也不允许联网加载资源。
    page = workspace / "render.html"
    page.write_text("""<!doctype html><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; script-src 'unsafe-inline'">
<body><script>
async function render(inputs, scale) {
  const result = [];
  let total = 0;
  for (const svg of inputs) {
    const img = new Image();
    img.src = 'data:image/svg+xml;base64,' + svg;
    await img.decode();
    const canvas = document.createElement('canvas');
    const w = Math.round(img.naturalWidth * scale), h = Math.round(img.naturalHeight * scale);
    total += w * h;
    if (!w || !h || w > limits.side || h > limits.side ||
        w*h > limits.frame || total > limits.total) throw Error('位图尺寸超限');
    canvas.width = w;
    canvas.height = h;
    canvas.getContext('2d').drawImage(img, 0, 0, canvas.width, canvas.height);
    result.push(canvas.toDataURL('image/png').split(',')[1]);
  }
  const output = document.createElement('pre');
  output.id = 'frames';
  output.textContent = JSON.stringify(result);
  document.body.replaceChildren(output);
}
const limits = """ + json.dumps(dict(side=MAX_SIDE, frame=MAX_PIXELS, total=MAX_TOTAL_PIXELS)) + """;
render(""" + json.dumps(images) + ", " + json.dumps(float(scale), allow_nan=False) + """)
  .catch(error => {document.body.textContent = String(error);});
</script>""", encoding="utf-8")
    command = [
        chrome, "--headless=new", "--disable-gpu", "--disable-background-networking",
        "--disable-sync", "--disable-extensions", "--no-first-run", "--proxy-server=http://127.0.0.1:9",
        "--host-resolver-rules=MAP * ~NOTFOUND", f"--user-data-dir={workspace / 'profile'}",
        "--virtual-time-budget=20000", "--dump-dom", page.as_uri(),
    ]
    output = chrome_dom(command)
    match = re.search(rb'<pre id="frames">(\[.*?\])</pre>', output, re.DOTALL)
    if not match:
        raise ValueError("Chrome 未能渲染 SVG，请检查图像尺寸、内嵌资源和浏览器启动权限。")
    return [decoded_png(base64.b64decode(frame)) for frame in json.loads(match[1])]


def render_sources(sources, scale):
    rsvg = shutil.which("rsvg-convert")
    if not rsvg:
        workspace = Path(tempfile.mkdtemp(prefix="wuxi-fig-chrome-"))
        try:
            return chrome_frames(sources, scale, workspace)
        finally:
            # Chrome 刚退出时辅助进程可能仍在关闭文件，清理失败时保留原始渲染结果或异常。
            for delay in (0, 0.1, 0.3, 0.6):
                time.sleep(delay)
                try:
                    shutil.rmtree(workspace)
                    break
                except OSError as exc:
                    if not workspace.exists():
                        break
                    last_error = exc
            else:
                print(f"临时渲染目录未能清理 {workspace}（{last_error}）", file=sys.stderr)
    frames = []
    for index, data in enumerate(sources, 1):
        result = subprocess.run([rsvg, "--zoom", str(scale), "--format", "png"],
                                input=data, capture_output=True, timeout=90)
        if result.returncode:
            raise ValueError(f"第 {index} 帧渲染失败：{result.stderr.decode(errors='replace').strip()}")
        frames.append(decoded_png(result.stdout))
    return frames


def white_background(frame):
    from PIL import Image

    result = Image.new("RGB", frame.size, "white")
    result.paste(frame, mask=frame.getchannel("A"))
    return result


def write_gif(target, frames, duration, loop):
    from PIL import Image

    if len({frame.size for frame in frames}) != 1:
        raise ValueError("所有 GIF 帧应具有相同的画布尺寸。")
    # 使用完整的不透明帧，避免上一步骤的高亮、箭头或文字残留。
    frames = [white_background(frame) for frame in frames]
    options = {} if loop is None else {"loop": loop}
    frames[0].save(target, "GIF", save_all=True, append_images=frames[1:],
                   duration=duration, disposal=1, **options)
    with Image.open(target) as gif:
        if gif.n_frames < 2:
            raise ValueError("编码后只有一帧，请提供至少两张画面内容不同的 SVG。")


def export_diagram(sources, output, *, scale=1, duration=900, loop=None):
    """按输入顺序导出。scale 为像素倍率，duration 为每帧毫秒，loop 为 GIF 重复次数。"""
    sources = [Path(path) for path in sources]
    output = Path(output)
    suffix = output.suffix.lower()
    if suffix not in (".png", ".jpg", ".jpeg", ".gif"):
        raise ValueError("支持 .png、.jpg、.jpeg 和 .gif。")
    if any(path.suffix.lower() != ".svg" for path in sources):
        raise ValueError("输入文件应为 .svg。")
    if not math.isfinite(scale) or scale <= 0:
        raise ValueError("像素倍率须为正的有限数。")
    if suffix == ".gif":
        if len(sources) < 2:
            raise ValueError("GIF 需要至少两张画面内容不同的 SVG。")
        if not isinstance(duration, int) or not 10 <= duration <= 655350 or duration % 10:
            raise ValueError("GIF 每帧时长应为 10 到 655350 毫秒之间的 10 的倍数。")
        if loop is not None and (not isinstance(loop, int) or not 0 <= loop <= 65535):
            raise ValueError("GIF 重复次数应为 0 到 65535 的整数。")
    elif len(sources) != 1 or loop is not None or duration != 900:
        raise ValueError("PNG 和 JPEG 各接受一个输入，播放参数仅适用于 GIF。")

    inputs = checked_inputs(sources, scale)
    require_pillow()
    frames = render_sources(inputs, scale)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as directory:
        target = Path(directory) / output.name
        if suffix == ".gif":
            write_gif(target, frames, duration, loop)
        elif suffix == ".png":
            frames[0].save(target, "PNG")
        else:
            white_background(frames[0]).save(target, "JPEG", quality=95, subsampling=0)
        os.replace(target, output)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", metavar="FRAME.svg", nargs="+",
                        help="静态图一个输入；动图按播放顺序传入帧")
    parser.add_argument("-o", "--output", required=True, help="输出 .png、.jpg、.jpeg 或 .gif")
    parser.add_argument("--scale", type=float, default=1, help="输出像素倍率（默认 1）")
    parser.add_argument("--duration", type=int, default=900, help="GIF 每帧毫秒数，10 的倍数（默认 900）")
    parser.add_argument("--loop", type=int, help="GIF 重复次数，默认播放一次，0 为无限重复")
    args = parser.parse_args()
    try:
        export_diagram(args.inputs, args.output, scale=args.scale, duration=args.duration, loop=args.loop)
    except subprocess.TimeoutExpired as exc:
        parser.exit(1, f"SVG 渲染超时（{exc.timeout} 秒）。\n")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
