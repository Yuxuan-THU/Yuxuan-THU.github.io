# 苏宇轩的博客

访问：<https://yuxuan-thu.github.io/blog/tomomo20261231>

参考 [Phoenix Rain 的文章页](https://blog.lhp-pku.top/2023/07/23/526/)的深蓝背景、浅蓝正文、衬线字体、居中标题与宽松行距，重新实现无侧栏的居中布局。示例文章为新写内容，可直接替换。页面采用本机中文宋体/衬线字体，不需要加载外部字体、框架或 CDN；不同系统字体外形会略有差别。

## 文件

博客根地址 `/blog/` 不生成首页，因此不会打开；每篇文章发布在 `/blog/<slug>/` 下。

- `content/*.md`：Markdown 文章源文件。
- `content/site.toml`：博客名称、作者、描述和站点地址。
- `tomomo20261231/index.html`：文章的固定链接（由构建脚本生成）。
- `assets/style.css`：所有页面的排版与手机适配。
- `assets/blog.js`：返回顶部和阅读进度；关闭 JavaScript 仍可阅读。
- `feed.xml`：RSS 订阅（由构建脚本生成）。
- `tools/build.py`：将 Markdown 生成静态页面。

## 新增或修改文章

需要 Python 3.11 或更新版本。先在仓库根目录运行：

```sh
python -m pip install -r blog/tools/requirements.txt
```

1. 复制 `blog/content/_template.md`，改名为如 `2026-12-30-notes.md`。
2. 修改顶部 `+++` 之间的配置：标题、唯一的英文 `slug`、日期、简介。日期格式为 `YYYY-MM-DD`。文章地址为 `/blog/<slug>/`。
3. 在配置下用 Markdown 写正文；发布时设为 `draft = false`。下划线开头的文件始终不发布。
4. 在仓库根目录运行：

```sh
python blog/tools/build.py
```

5. 把整个 `blog/` 目录的改动提交到 `main`。现有 GitHub Pages 将自动发布生成的 HTML。

修改 Markdown 后需要重新生成并一并提交 HTML。无需改变现有网站的 Pages 设置。文章可增加 `updated = "2026-12-31"` 显示更新日期。Markdown 支持标题、引用、列表、代码块、图片、表格和脚注。源文件仅供站点作者维护，请只使用可信内容。

本地预览（仓库根目录）：

```sh
python -m http.server 8000
```

然后打开 <http://localhost:8000/blog/tomomo20261231/>。不要直接通过 `file://` 打开。

## 版式

桌面正文卡片最大宽度 920px，文字约 808px；平板和手机按可用宽度自动收缩。手机保留细窄深蓝外边缘和正文内边距，允许页面缩放。正文图片自动缩放，表格与代码块在各自区域横向滚动。支持键盘访问、减少动态效果偏好与打印。

仅需静态文件即可运行。需要更换配色，可修改 `assets/style.css` 顶部的 CSS 变量。正文随浏览器与系统已有字体显示，避免因外部字体服务不可访问而拖慢阅读。
