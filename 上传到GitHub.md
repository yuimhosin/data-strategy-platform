# 推送到 GitHub

本地已提交完成，按下面两步推到 GitHub。

## 1. 在 GitHub 新建仓库

- 打开 https://github.com/new
- **Repository name**：例如 `datadashboard-streamlit` 或 `data-strategy-platform`
- 选 **Public**，**不要**勾选 "Add a README file"
- 点击 **Create repository**

## 2. 添加远程并推送

在 PowerShell 或 CMD 中执行（把 `你的用户名` 和 `你的仓库名` 换成你的）：

```bash
cd f:\text2sql\datadashboard-streamlit-push
git remote add origin https://github.com/你的用户名/你的仓库名.git
git push -u origin main
```

推送时若提示登录，用 GitHub **用户名** + **Personal Access Token**（在 GitHub → Settings → Developer settings → Personal access tokens 创建）。
