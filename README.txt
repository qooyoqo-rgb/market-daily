今日行情 · GitHub Pages 版本

这是纯静态网页，不依赖 chatgpt.site，不需要 API 密钥或额外服务器。

发布方法：
1. 创建 GitHub 仓库，将本目录的全部文件上传到 main 分支，包含隐藏的 .github 目录。
2. 打开仓库 Settings → Pages，将 Source 选为 GitHub Actions。
3. 打开 Actions → Update quotes and deploy Pages → Run workflow。
4. 等待成功后，Settings → Pages 会显示正式网址。

网页保留手机与电脑布局，行情由 GitHub Actions 约每 30 分钟获取并重新发布。
定时任务可能延迟。公开仓库长期没有活动时，GitHub 可能暂停定时任务。
数据来自 Yahoo Finance，可能延迟，黄金为 COMEX 黄金期货，并非金店零售价。
上游行情获取失败时，本次部署停止，线上保留上次版本。
页面会在数据快照超过 90 分钟时提示过期；无数据时显示错误，不生成模拟价格。

本地预览：在本目录运行 python3 -m http.server 4173，然后访问 http://localhost:4173。
刷新本地数据：python3 scripts/update_quotes.py。

GitHub Pages 的可访问性仍取决于访问者的网络，不能保证所有地区都能连接。
