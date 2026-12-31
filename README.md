# 雾城档案

基于本地大模型的 AI NPC 互动解谜游戏。玩家调查地点、收集线索，并向守夜人提问，NPC 回答由 Ollama 的 `deepseek-r1:1.5b` 生成。Ollama 不可用时，系统自动切换到规则化回复，保证游戏仍可运行。

## 运行

```powershell
python server.py
```

浏览器打开 `http://127.0.0.1:8000`。本地 Ollama 需要运行并安装 `deepseek-r1:1.5b`。

## 项目验收

- 地图调查和线索收集
- NPC 对话接口
- 任务状态和多结局
- Ollama 真实调用与离线回退
- 自动健康检查

## 目录

- `server.py` 后端与 Ollama 调用
- `static/index.html` 游戏界面和逻辑
- `tests/test_project.py` 自动化测试
- `docs/` 总体设计、详细设计和过程记录
