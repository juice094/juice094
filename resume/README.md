# resume/ — 模块化简历

内容真源是可插拔模块，定向简历由拼装配置生成，不手写整份简历。

```
data/modules/    内容模块（项目一文件，含 _meta.provenance 来源标注）
configs/         拼装配置（启用模块 + 项目顺序 + 定向覆盖）
templates/       Jinja2 模板（resume.typ.j2 / resume.md.j2）
build.py         拼装器
output/          生成产物（gitignore，可一键重建）
keyword-arsenal.md  写作弹药库（数字如与模块冲突，以模块为准）
```

构建：

```bash
python resume/build.py --all --md --pdf   # 依赖 pyyaml、jinja2、typst
```

新增定向版本 = 在 `configs/` 加一个 yaml；新增经历 = 在 `data/modules/` 加一个模块并在配置登记。
最新 PDF 也可从 GitHub Actions「Build Resume PDF」的 artifact 下载。

数字口径：公开数字只取 GitHub API 可验值或仓库内实测值（规则见根 AGENTS.md「数据可信性规则」）。
