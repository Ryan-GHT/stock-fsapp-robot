# GitHub Actions 部署指南 - 股市资讯飞书机器人

## 概述

将飞书机器人部署到GitHub Actions，实现：
- 每天早上8点自动发送股市早报
- 每天下午16点自动发送股市简报（仅交易日）
- 无需本地电脑保持开机

---

## 准备工作

1. **GitHub账号** - 如果没有，访问 https://github.com 注册
2. **飞书机器人Webhook地址** - 已创建好的机器人地址
3. **Git工具** - 已安装（Windows系统）

---

## 详细步骤

### 第1步：创建GitHub仓库

1. 打开浏览器，访问 https://github.com
2. 点击右上角的 **"+"** 图标，选择 **"New repository"**

   ![创建仓库](https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=GitHub%20create%20new%20repository%20button%20screenshot&image_size=square)

3. 在创建页面填写信息：

   | 字段 | 值 |
   |------|-----|
   | Repository name | `stock-feishu-bot`（或自定义名称） |
   | Description | `股市资讯飞书机器人 - GitHub Actions部署` |
   | Public / Private | 选择 **Public**（免费） |
   | Initialize with a README | 取消勾选 |

   ![填写仓库信息](https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=GitHub%20new%20repository%20form%20screenshot&image_size=square)

4. 点击 **"Create repository"** 按钮创建仓库

---

### 第2步：添加Secrets（配置飞书Webhook）

1. 进入刚创建的仓库，点击顶部导航栏的 **"Settings"**

   ![Settings入口](https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=GitHub%20repository%20settings%20tab%20screenshot&image_size=square)

2. 在左侧菜单中找到 **"Secrets and variables"**，点击展开后选择 **"Actions"**

   ![Secrets入口](https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=GitHub%20secrets%20and%20variables%20menu%20screenshot&image_size=square)

3. 点击 **"New repository secret"** 添加第一个Secret

   ![添加Secret](https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=GitHub%20new%20repository%20secret%20button%20screenshot&image_size=square)

4. 添加以下两个Secrets：

   **Secret 1 - FEISHU_WEBHOOK_URL**
   - Name: `FEISHU_WEBHOOK_URL`
   - Secret: `https://open.feishu.cn/open-apis/bot/v2/hook/你的webhook地址`

   **Secret 2 - FEISHU_SECRET**（可选）
   - Name: `FEISHU_SECRET`
   - Secret: `你的签名密钥`

   ![填写Secret](https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=GitHub%20add%20secret%20form%20screenshot&image_size=square)

5. 添加完成后，在Secrets列表中可以看到：

   ```
   FEISHU_WEBHOOK_URL  ······  更新于今天
   FEISHU_SECRET       ······  更新于今天
   ```

---

### 第3步：安装Git并配置

**如果已安装Git，请跳过此步骤**

1. 下载Git：https://git-scm.com/download/win
2. 安装时选择默认选项
3. 打开PowerShell，验证安装：

   ```powershell
   git --version
   ```

   输出示例：`git version 2.45.1.windows.1`

4. 配置Git用户名和邮箱：

   ```powershell
   git config --global user.name "你的GitHub用户名"
   git config --global user.email "你的GitHub邮箱"
   ```

---

### 第4步：推送代码到GitHub

1. 打开PowerShell，切换到项目目录：

   ```powershell
   cd C:\Users\zhubi\Desktop\DataShaiXuan\Trea_dataAnalysis\stock_feishu_bot
   ```

2. 初始化Git仓库：

   ```powershell
   git init
   ```

   输出：`Initialized empty Git repository in ...`

3. 添加所有文件：

   ```powershell
   git add .
   ```

4. 提交代码：

   ```powershell
   git commit -m "Initial commit - 股市资讯飞书机器人"
   ```

5. 添加远程仓库地址（替换为你的仓库地址）：

   ```powershell
   git remote add origin https://github.com/你的用户名/stock-feishu-bot.git
   ```

6. 推送代码到GitHub：

   ```powershell
   git branch -M main
   git push -u origin main
   ```

   提示输入用户名和密码时，使用你的GitHub账号登录。

---

### 第5步：验证部署

1. 回到GitHub仓库页面，点击顶部导航栏的 **"Actions"**

   ![Actions入口](https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=GitHub%20actions%20tab%20screenshot&image_size=square)

2. 应该能看到工作流已创建：

   ```
   股市资讯飞书机器人
   No workflow runs yet.
   ```

3. **手动触发测试**（验证配置是否正确）：

   - 点击 **"Run workflow"** 按钮
   - 选择 `report_type` 为 `morning` 或 `afternoon`
   - 点击 **"Run workflow"**

   ![手动触发](https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=GitHub%20actions%20run%20workflow%20screenshot&image_size=square)

4. 查看运行结果：

   - 点击正在运行的工作流
   - 可以看到每一步的执行状态

   ![工作流执行](https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=GitHub%20actions%20workflow%20execution%20screenshot&image_size=square)

5. 检查飞书是否收到消息

---

### 第6步：确认定时任务

定时任务已在 `feishu_bot.yml` 中配置：

| 北京时间 | UTC时间 | Cron表达式 | 任务 |
|---------|--------|-----------|------|
| 早上8:00 | 00:00 | `0 0 * * *` | 发送股市早报 |
| 下午16:00 | 08:00 | `0 8 * * *` | 发送股市简报 |

**注意**：GitHub Actions使用UTC时间，已自动转换为北京时间。

---

## 文件结构

```
stock_feishu_bot/
├── .github/
│   └── workflows/
│       └── feishu_bot.yml    # GitHub Actions工作流配置
├── deploy_main.py            # GitHub Actions版主程序
├── main.py                   # 本地运行版主程序
├── config.ini                # 本地配置文件
└── requirements.txt          # 依赖文件
```

---

## 常见问题

### Q1: 推送代码时提示认证失败

**解决方案**：
1. 进入GitHub账号设置 → **"Developer settings"** → **"Personal access tokens"**
2. 点击 **"Generate new token"**
3. 勾选 `repo` 权限
4. 生成token后，在推送代码时使用token作为密码

### Q2: 工作流运行失败

**解决方案**：
1. 点击失败的工作流查看详细日志
2. 常见错误：
   - `FEISHU_WEBHOOK_URL` 未设置
   - 网络问题导致数据获取失败
   - 依赖安装超时

### Q3: 每天8点没有收到消息

**解决方案**：
1. 检查Actions页面是否有定时任务运行记录
2. 检查工作流日志是否有错误
3. 确认GitHub Actions的时区设置正确

---

## 注意事项

1. **免费额度**：GitHub Actions每月提供2000分钟免费运行时间，本项目每天运行2次，每次约1-2分钟，完全够用
2. **运行时间**：定时任务可能会有几分钟延迟，属于正常现象
3. **数据来源**：依赖AkShare和Yahoo Finance，如数据源接口变更可能导致获取失败
4. **工作日判断**：下午简报仅在交易日推送，周末和节假日自动跳过

---

## 完成

部署完成后，每天早上8点和下午16点，GitHub会自动运行程序并推送资讯到飞书，无需本地电脑开机！

如有问题，请查看GitHub Actions日志或联系开发者。