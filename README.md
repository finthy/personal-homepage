# 个人主页（由简历 PDF 自动生成）

## 本地预览

在本目录下运行：

```bash
python3 -m http.server 5173
```

然后在浏览器打开 `http://localhost:5173/`。

> 说明：页面会通过 `fetch("./data/resume.json")` 读取数据，因此建议用本地服务器预览。

## 重新从 PDF 生成内容（可选）

1) 提取文字到 `data/resume.json`

```bash
python3 tools/extract_text_from_pdf.py --pdf "/path/to/你的简历.pdf"
```

2) 提取图片到 `assets/` 并生成头像 `avatar.*`

```bash
python3 tools/extract_images_from_pdf.py --pdf "/path/to/你的简历.pdf"
```

## 功能点

- Hero 区：头像 + 姓名 + 职位 + 简介
- 经历时间轴（支持“全部/实习/项目”筛选）
- 技能标签云（按熟练度分级）
- 教育背景卡片
- 联系方式栏（Email/GitHub/LinkedIn/电话）
- 一键复制当前页面链接用于分享
- 亮色/暗色模式切换（记忆用户选择）

