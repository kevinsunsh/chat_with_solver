# 🎲 Poker GTO Solver - Voice-Enabled Texas Hold'em Analyzer

一个支持语音输入的德州扑克GTO（博弈论最优）分析工具，提供自然语言交互界面。

## ✨ 功能特点

- 🎤 **语音输入**: 通过语音记录手牌信息
- 🧠 **GTO分析**: 基于博弈论最优策略的决策建议
- 💬 **自然语言交互**: 使用日常语言查询和分析结果
- 📊 **权益计算**: 蒙特卡洛模拟计算手牌胜率
- 🎯 **行动建议**: 基于权益、底池赔率的GTO推荐
- 📍 **位置范围**: 各位置的GTO起手牌范围

## 🚀 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 启动服务器

```bash
python main.py
```

服务器将在 `http://localhost:8000` 启动

### 访问Web界面

在浏览器中打开 `http://localhost:8000`

## 📖 使用指南

### 语音输入示例

点击"开始录音"按钮，然后说：

- "我的底牌是黑桃A红桃K" / "My hole cards are Ace of Spades King of Hearts"
- "公共牌是黑桃A红桃K方块Q" / "Board is As Kh Qd"
- "底池100，跟注50" / "Pot is 100, bet to call is 50"
- "位置是按钮位，2个对手" / "Position is button, 2 opponents"

### 手动输入

在手动输入区域填写：
- **底牌**: AsKh (黑桃A红桃K)
- **公共牌**: QdJhTs (方块Q红桃J黑桃10)
- **位置**: BTN (按钮位)
- **底池大小**: 100
- **需要跟注**: 50
- **对手数量**: 1

### 自然语言查询示例

输入手牌信息后，可以问：

- "我应该怎么做？" / "What should I do?"
- "我的胜率是多少？" / "What's my equity?"
- "我应该跟注还是弃牌？" / "Should I call or fold?"
- "底池赔率是多少？" / "What are the pot odds?"
- "我的牌力如何？" / "What's my hand strength?"
- "显示这个位置的GTO范围" / "Show me the GTO range for this position"

## 🎮 功能详解

### 1. GTO策略引擎

基于博弈论最优原理的决策系统：
- 权益计算（Equity Calculation）
- 底池赔率分析（Pot Odds Analysis）
- 牌力评估（Hand Strength Evaluation）
- 行动建议（Action Recommendation）

### 2. 手牌评估器

支持识别所有德州扑克牌型：
- 皇家同花顺 (Royal Flush)
- 同花顺 (Straight Flush)
- 四条 (Four of a Kind)
- 葫芦 (Full House)
- 同花 (Flush)
- 顺子 (Straight)
- 三条 (Three of a Kind)
- 两对 (Two Pair)
- 一对 (Pair)
- 高牌 (High Card)

### 3. 位置范围

提供各位置的GTO起手牌范围：
- UTG (枪口位)
- MP (中间位置)
- CO (关煞位)
- BTN (按钮位)
- SB (小盲位)
- BB (大盲位)

## 🔧 API端点

### POST /api/voice-input
上传语音文件进行转录和解析

### POST /api/update-hand
手动更新手牌上下文

### POST /api/query
处理自然语言查询

### GET /api/hand-context
获取当前手牌上下文

### GET /api/health
健康检查

## 📝 牌符号表示

- **牌面**: A(Ace), K(King), Q(Queen), J(Jack), T(10), 9-2
- **花色**: s(♠黑桃), h(♥红桃), d(♦方块), c(♣梅花)
- **示例**: As = 黑桃A, Kh = 红桃K

## 🎯 GTO决策逻辑

系统基于以下原则提供建议：

1. **权益优势**: 当权益 > 70%，建议加注构建底池
2. **正期望值**: 当权益超过底池赔率，建议跟注
3. **成牌强度**: 强成牌（顺子及以上）建议加注获取价值
4. **底池赔率不足**: 权益低于底池赔率建议弃牌

## 🔬 技术栈

- **后端**: FastAPI
- **语音识别**: SpeechRecognition + Google Speech API
- **音频处理**: PyDub
- **数值计算**: NumPy, SciPy
- **前端**: Vanilla JavaScript + 现代CSS
- **AI集成**: OpenAI API (可选)

## 📊 算法说明

### 蒙特卡洛模拟
使用蒙特卡洛方法计算手牌权益：
- 默认运行2000次模拟
- 随机生成可能的公共牌
- 对比所有可能的对手底牌
- 计算胜率、平局率

### 手牌评估
使用组合算法评估7张牌（2张底牌+5张公共牌）中的最佳5张牌组合。

## 🌟 高级功能

### OpenAI集成（可选）

如需使用高级自然语言处理，请：

1. 创建 `.env` 文件
2. 添加你的OpenAI API密钥：
```
OPENAI_API_KEY=your_api_key_here
```

这将启用更智能的对话分析功能。

## 🛠️ 开发与扩展

### 添加新的分析功能

在 `poker_solver.py` 中扩展 `GTOSolver` 类：

```python
def your_new_analysis(self, ...):
    # 实现你的分析逻辑
    pass
```

### 自定义GTO范围

修改 `GTOSolver.analyze_range()` 方法中的范围字典。

## ⚠️ 注意事项

- 本工具仅供学习和娱乐使用
- GTO建议基于简化的模型，实际游戏需考虑更多因素
- 语音识别需要麦克风权限和网络连接
- 权益计算使用随机模拟，结果可能略有偏差

## 📄 许可证

MIT License

## 🤝 贡献

欢迎提交问题和拉取请求！

## 📧 联系方式

如有问题或建议，请在GitHub上提交Issue。

---

**祝你打牌顺利！Good luck at the tables! 🍀**
