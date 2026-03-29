@echo off
echo ========================================
echo  推送到 GitHub
echo ========================================
echo.

REM 替换为你的 GitHub 用户名
set GITHUB_USERNAME=YOUR_USERNAME
set REPO_NAME=my_order_agent

echo 步骤 1: 在 GitHub 上创建仓库
echo 访问：https://github.com/new
echo 仓库名：%REPO_NAME%
echo 可见性：Public
echo.

echo 步骤 2: 添加远程仓库（替换 YOUR_USERNAME 为你的 GitHub 用户名）
echo git remote add origin https://github.com/%GITHUB_USERNAME%/%REPO_NAME%.git
echo.

echo 步骤 3: 推送到 GitHub
echo git branch -M main
echo git push -u origin main
echo.

echo ========================================
echo  请按以下步骤操作：
echo ========================================
echo.
echo 1. 在 GitHub 创建新仓库（不要初始化）
echo 2. 运行以下命令（替换 YOUR_USERNAME）：
echo.
echo    git remote add origin https://github.com/YOUR_USERNAME/my_order_agent.git
echo    git branch -M main
echo    git push -u origin main
echo.
echo ========================================

pause
