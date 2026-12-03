# mkdoc

## 语法

```bash
bash scripts/mkdoc [--port PORT]
bash scripts/mkdoc --build
```

## 描述

用 MkDocs 打开网页手册。默认地址为 `http://127.0.0.1:18762/`。命令会自动准备文档环境，启动后可在浏览器查看，按 `Ctrl+C` 关闭。

## 示例

```bash
bash scripts/mkdoc
bash scripts/mkdoc --port 18763
bash scripts/mkdoc --build
```

前两条命令启动预览，浏览器地址会显示在终端。最后一条生成 `.docs-site/` 下的静态网页，入口为 `.docs-site/index.html`。

## 参数

- **`--port PORT`** 设置预览的本机端口，默认 `18762`。
- **`--build`** 严格检查链接与配置并生成静态网页，输出到项目根目录的 `.docs-site/`。

## 注释

手册从 `docs/` 读取 Markdown。页面导航、主题和站点配置在 `mkdocs.yml`，依赖由 `common/docs-environment.yml` 和 `requirements-docs.txt` 声明。静态构建会重新生成 `.docs-site/`，手册内容直接在 `docs/` 中编辑。

如需使用自备的 MkDocs 环境，可设置 `BENCH_PYTHON` 指向对应的 Python 解释器。

## 相关链接

- [setup](setup.md)
- [自定义选项](../extend.md)
