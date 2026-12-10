# GitHub 上传与课程提交（Windows PowerShell）

正式要求见 FINAL_CHECKLIST_ZH.md。现在可以上传开发版。最终提交还要完成留出评价、报告和复现验收。以下仓库名和文件名为建议。

## 1 创建仓库并登录

在 https://github.com/new 创建空仓库，例如 retail-repurchase。不要预建 README、许可证或 gitignore。可先用 Private，最终确保老师和助教能访问。复制 Code 菜单的 HTTPS 地址。如果已有仓库，先核对远端和历史，不要强推。

在资源管理器打开 retail-repurchase-pilot 文件夹，右键在终端打开。确认当前目录直接包含 run_validation.py 和 data。只上传该目录。以下命令用于新空仓库。

    pwd
    git --version
    git init -b main
    git status
    git remote -v

若未设置署名，在本仓库执行 git config user.name "你的署名" 和 git config user.email "你的 GitHub 验证邮箱或隐私邮箱"。首次 push 时按浏览器提示授权 Git Credential Manager。不要分享令牌、密码或验证码。无需把账号密码交给 Codex。

## 2 上传当前开发版

    git add development.py networks.py scoring.py run_validation.py verify_validation.py figures.py METHODS_ZH.md requirements-lock.txt
    git add .gitignore README.md LEARN_ZH.md GITHUB_ZH.md FINAL_CHECKLIST_ZH.md requirements.txt model.py draw.py checks.py proposal_pilot.py plot_pilot.py data/online-retail.zip results summary.tex summary.pdf IEEEtran.cls
    git diff --cached --stat
    git status --short

确认没有个人文件、凭据、虚拟环境或编译日志。保留原始 ZIP 和 README 里的 UCI 署名、许可、哈希。将下一段的地址替换成真实仓库地址。

    git commit -m "Record development models, validation selection and reproducibility checks"
    git remote add origin https://github.com/YOUR-NAME/retail-repurchase.git
    git push -u origin main

刷新仓库首页，确认文件可见。若 origin 已存在，先检查 git remote -v，跳过添加步骤。远端已有提交时先协调历史，不能直接覆盖。上传开发版并不等于交作业。

## 3 本地运行与后续提交

安装 Python 3.12。若 python 打开商店，请用实际 python.exe 路径或 py -3.12 创建虚拟环境。

    python -m venv .venv
    $py = ".\.venv\Scripts\python.exe"
    & $py -m pip install -r requirements-lock.txt
    & $py run_validation.py --refresh
    & $py verify_validation.py

以上复现正式开发阶段。应看到两种清洗口径均通过核算，主结果 Network Brier 约 0.182363。核对 results/development/main/scores.csv 和 state.json。CPU 时间会变化。现阶段不要执行最终测试。提交验证版本后用 git rev-parse HEAD 保存提交号。以后增加测试入口时同步更新 README。

## 4 正式验收

完成清单中的验证工作后保存选模版本和参数。可以用 git rev-parse HEAD 记录版本。正式测试后更新报告、图表和 README 的阶段说明。清除过期说明并保留真实 AI 披露。编辑 summary.tex 后在项目目录执行两次以下命令，或在 Overleaf 保持相同目录结构编译。

    pdflatex -halt-on-error summary.tex

检查署名、页数、六条引用、测试数字和图。把所有正式脚本、依赖、结果、说明及最终 PDF 加入 Git，检查暂存列表，再提交。

    git status
    git diff --cached --stat
    git commit -m "Complete held-out evaluation and IEEE report"
    git push
    git status
    git rev-parse HEAD
    git ls-remote origin refs/heads/main

最后两个哈希应一致。在另一空目录执行 git clone 加实际 HTTPS 地址。进入克隆目录，新建虚拟环境，完全照 README 重跑，核对表格、图和 PDF。若发现遗漏，修复并再次 push。私有仓库通过 Settings → Collaborators 邀请教师和助教，确认已获访问权限。公开仓库可退出登录检查。

## 5 生成并提交两个文件

回到项目目录。以下命令只适用于标准 GitHub HTTPS 远端，且会拒绝示例用户名。若使用 SSH，手动将网页仓库首页 HTTPS 地址单独一行保存为纯文本。不要放密钥、克隆命令或本地路径。

    $url = (git remote get-url origin) -replace '\.git$',''
    if ($url -notmatch '^https://github\.com/[\w-]+/[\w.-]+$' -or $url -match 'YOUR-NAME') { throw '请核对实际 GitHub 首页链接' }
    $url | Set-Content -Encoding ascii ..\github_link.txt
    Get-Content ..\github_link.txt

打开输出链接，检查远端主分支确实包含最终代码和报告。到课程提交入口上传项目目录的 summary.pdf 和上一级目录的 github_link.txt。提交后重新打开两份附件确认内容，保留回执。正式指南未规定仓库名、文件名、具体截止时刻或必须公开。

