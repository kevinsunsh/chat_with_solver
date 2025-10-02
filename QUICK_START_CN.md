# 🎲 德州扑克GTO分析器 - 快速开始指南

## 🚀 启动应用

### 方法1：使用启动脚本
```bash
./start.sh
```

### 方法2：直接运行
```bash
python3 main.py
```

服务器将在 **http://localhost:8000** 启动

## 💡 使用示例

### 1️⃣ 语音输入手牌

点击 **"🎙️ 开始录音"** 按钮，然后说：

**中文示例（需要说英文）：**
- "My hole cards are Ace of Spades King of Hearts" （我的底牌是黑桃A红桃K）
- "Board is Ace King Queen of diamonds" （公共牌是黑桃A红桃K方块Q）
- "Pot is 100, bet to call is 50" （底池100，需要跟注50）
- "Position is button, 2 opponents" （按钮位，2个对手）

**支持的位置：**
- UTG (Under the Gun / 枪口位)
- MP (Middle Position / 中间位置)
- CO (Cut Off / 关煞位)
- BTN/Button (按钮位)
- SB (Small Blind / 小盲位)
- BB (Big Blind / 大盲位)

### 2️⃣ 手动输入手牌

在右侧表单中填写：

**底牌格式：** AsKh
- A=Ace(A), K=King(K), Q=Queen(Q), J=Jack(J), T=Ten(10), 9-2=数字
- s=♠黑桃, h=♥红桃, d=♦方块, c=♣梅花

**示例手牌：**
- `AsKh` = 黑桃A 红桃K
- `QdJhTs` = 方块Q 红桃J 黑桃10

### 3️⃣ 提问与分析

设置好手牌后，在问题输入框中输入你的问题：

**推荐问题：**
- "What should I do?" - 我应该怎么做？
- "What's my equity?" - 我的胜率是多少？
- "Should I call or fold?" - 我应该跟注还是弃牌？
- "What are the pot odds?" - 底池赔率是多少？
- "What's my hand strength?" - 我的牌力如何？
- "Show me the GTO range for this position" - 显示这个位置的GTO范围

## 📊 系统功能

### GTO分析引擎
- ✅ 权益计算（蒙特卡洛模拟）
- ✅ 底池赔率分析
- ✅ 牌力评估（识别所有牌型）
- ✅ 行动建议（弃牌/跟注/加注）
- ✅ 下注大小建议

### 支持的牌型
1. 皇家同花顺 (Royal Flush)
2. 同花顺 (Straight Flush)
3. 四条 (Four of a Kind)
4. 葫芦 (Full House)
5. 同花 (Flush)
6. 顺子 (Straight)
7. 三条 (Three of a Kind)
8. 两对 (Two Pair)
9. 一对 (Pair)
10. 高牌 (High Card)

### 位置起手牌范围
系统内置各位置的GTO起手牌范围：
- **UTG**: 最紧（11手牌）
- **MP**: 较紧（15手牌）
- **CO**: 中等（21手牌）
- **BTN**: 最松（32手牌）
- **SB/BB**: 盲注位（30-42手牌）

## 🎯 使用场景

### 场景1：翻牌前决策
```
底牌: AsKh
位置: UTG
提问: "What should I do?"
```
系统会告诉你是否在UTG位置的开牌范围内。

### 场景2：翻牌后分析
```
底牌: AsKh
公共牌: AhKsQd
底池: 100
需跟注: 50
提问: "What's my equity and should I call?"
```
系统会计算你的胜率并比较底池赔率给出建议。

### 场景3：复杂决策
```
底牌: JhTh
公共牌: Qh9h2d
底池: 200
需跟注: 150
提问: "What should I do?"
```
系统会分析你的听牌并计算是否有足够的赔率跟注。

## 🔧 配置选项

### 启用OpenAI高级分析（可选）

1. 复制环境变量模板：
```bash
cp .env.example .env
```

2. 编辑 `.env` 文件，添加你的OpenAI API密钥：
```
OPENAI_API_KEY=sk-your-api-key-here
```

3. 重启服务器

这将启用更智能的自然语言理解和回复。

## 📱 浏览器要求

- 支持WebRTC（语音录制）
- 推荐使用：Chrome, Firefox, Edge, Safari
- 需要授予麦克风权限

## ⚠️ 注意事项

1. **语音识别**：使用Google Speech API，需要网络连接
2. **权益计算**：基于蒙特卡洛模拟，默认2000次，结果约±2%误差
3. **GTO建议**：基于简化模型，实际游戏需考虑对手倾向、桌面动态等
4. **仅供学习**：本工具用于学习GTO概念，不应作为唯一决策依据

## 🐛 常见问题

**Q: 语音识别不工作？**
A: 检查麦克风权限，确保使用HTTPS或localhost访问

**Q: 计算速度慢？**
A: 可以修改 `num_simulations` 参数减少模拟次数（准确度会降低）

**Q: 如何添加新的分析功能？**
A: 编辑 `poker_solver.py` 中的 `GTOSolver` 类

**Q: 支持中文语音输入吗？**
A: 目前只支持英文语音输入，但可以手动输入后用中文提问

## 📚 学习资源

### GTO基础概念
- **权益(Equity)**: 你的手牌在所有可能结果中获胜的概率
- **底池赔率(Pot Odds)**: 需要跟注的金额与底池大小的比例
- **期望值(EV)**: 如果权益高于底池赔率，跟注就是+EV的

### 决策逻辑
```
如果 权益 > 底池赔率:
    跟注或加注（正期望值）
否则:
    弃牌（负期望值）
```

### 位置的重要性
后位置（CO, BTN）可以玩更多手牌，因为：
- 信息优势（后行动）
- 可以控制底池大小
- 偷盲机会更多

## 🎓 测试模式

运行测试脚本查看系统能力：
```bash
python3 test_solver.py
```

这会展示：
- 手牌评估示例
- 权益计算演示
- GTO推荐示例
- 位置范围
- 语音处理测试

## 📞 技术支持

如遇问题，请查看：
1. `README.md` - 完整文档
2. `test_solver.py` - 测试示例
3. 日志输出 - 查看错误信息

---

**祝你在牌桌上好运！🍀**

记住：GTO是一个起点，而不是终点。真正的扑克高手会根据对手调整策略！
