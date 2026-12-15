# Lessons

### 2026-12-06

- **类型：** verification was too thin
- **提交：** [84040640](https://github.com/9sunrise9/Manims/commit/84040640a0068587f77941263179f9bdcbed348b)（2026-12-06 11:42，上海时间）
- **内容：** Manim 在导入场景模块之前解析 `-ql` / `-qh` / `--resolution` / `--fps`。若场景在模块级赋值 `config.pixel_width`、`config.pixel_height` 或 `config.frame_rate`，这些命令行质量参数会被覆盖而失效。2026-10-24 对 LyapunovLevelSurface3D 使用 `manim -qh` 时，写出的仍是原先未改动的 1440×1080 文件。核验不能只看渲染命令是否带了质量旗标，必须核对成片的实际分辨率与帧率；固定场景的渲染配方也不应再传递会被丢弃的旗标。

本条与 2026-11-17 关于宽高比变更须在合入 main 前同步渲染的教训相关，但并不相同。它尚未在三个不同日期独立出现，因此不要提升进 `ANIMATION_STYLE_GUIDE.md` 或 `AGENTS.md`。
