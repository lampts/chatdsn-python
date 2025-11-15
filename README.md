# ChatDSN - AI Agent Copy Trading Bot (Python)

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A **minimal Python implementation** for automated cryptocurrency futures trading by copying signals from AI agents on Binance.

Inspired by **Karpathy's nanochat** (minimal, educational code) and **Simon Willison's llm library** (simple, composable CLI tools).

> **Note**: This is a Python rewrite of the original [chatDSN TypeScript implementation](https://github.com/lampts/chatDSN). This version prioritizes simplicity, readability, and minimal dependencies.

## ✨ Features

- 🤖 **AI Agent Following**: Copy trades from 7+ AI trading agents (GPT-5, Claude, Gemini, etc.)
- 📊 **Smart Capital Allocation**: Proportional or fixed-amount modes
- ⚠️ **Risk Management**: Directional price tolerance, position size limits, leverage controls
- 💾 **Persistent State**: Order history with automatic deduplication
- 📱 **Telegram Notifications**: Rich HTML alerts for all trading actions
- 🧪 **Testnet Support**: Test safely before going live
- 🔌 **Extensible**: Clean data provider abstraction for adding custom signal sources

## 🎯 Design Philosophy

- **Minimal Dependencies**: Only `requests` and `click` required (vs 20+ packages in TypeScript)
- **Clean Code**: Readable, self-documenting, educational (~2,500 lines vs ~16,700)
- **Standard Library First**: Uses dataclasses, pathlib, logging, hmac
- **Simple CLI**: Intuitive command-line interface
- **Type Hints**: Full type annotations for clarity

## 📦 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/lampts/chatdsn-python.git
cd chatdsn-python

# Install dependencies (only 2!)
pip install -r requirements.txt
```

### Configuration

1. Copy the example environment file:
```bash
cp .env.example .env
```

2. Edit `.env` with your settings:
```bash
# Binance API (REQUIRED)
BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_secret_here
BINANCE_TESTNET=true  # Start with testnet!

# Trading Settings
CAPITAL_MODE=proportional  # or fixed_amount
TOTAL_MARGIN=1000
DEFAULT_LEVERAGE=10
MARGIN_MODE=ISOLATED

# Risk Management
DEFAULT_PRICE_TOLERANCE_PCT=1.0

# Telegram (OPTIONAL)
TELEGRAM_ENABLED=false
TELEGRAM_API_TOKEN=
TELEGRAM_CHAT_ID=
```

### Usage

#### List Available Agents

```bash
python -m chatdsn.cli agents
```

Output:
```
📊 Available AI Agents (7):

  1. gpt-5
  2. gemini-2.5-pro
  3. claude-sonnet-4-5
  4. deepseek-chat-v3.1
  5. buynhold_btc
  6. grok-4
  7. qwen3-max
```

#### Follow an Agent (One-time Check)

```bash
python -m chatdsn.cli follow gpt-5
```

#### Continuous Monitoring

```bash
python -m chatdsn.cli follow gpt-5 --poll --interval 30
```

#### Dry Run (Test Without Trading)

```bash
python -m chatdsn.cli follow gpt-5 --poll --dry-run
```

#### Check System Status

```bash
python -m chatdsn.cli status
```

#### Analyze Profit/Loss

```bash
python -m chatdsn.cli profit
```

#### Test Telegram Notifications

```bash
python -m chatdsn.cli telegram-test
```

## 📁 Project Structure

```
chatdsn-python/
├── chatdsn/
│   ├── __init__.py       # Package metadata
│   ├── types.py          # Data types (dataclasses)
│   ├── config.py         # Configuration management
│   ├── api.py            # Data provider abstraction
│   ├── binance.py        # Binance API integration
│   ├── history.py        # Order history persistence
│   ├── capital.py        # Capital allocation
│   ├── risk.py           # Risk management
│   ├── trading.py        # Trade execution
│   ├── follow.py         # Copy trading logic
│   ├── telegram.py       # Telegram notifications
│   └── cli.py            # CLI interface
├── tests/                # Unit tests
├── docs/                 # Documentation
├── pyproject.toml        # Project metadata
├── requirements.txt      # Dependencies (2!)
├── .env.example          # Configuration template
└── README.md             # This file
```

## 🔧 Advanced Usage

### Install as CLI Tool

```bash
pip install -e .

# Now use directly:
chatdsn agents
chatdsn follow gpt-5 --poll
chatdsn status
```

### Custom Price Tolerance Per Symbol

```bash
# In .env
DEFAULT_PRICE_TOLERANCE_PCT=1.0
PRICE_TOLERANCE_BTCUSDT=0.5
PRICE_TOLERANCE_ETHUSDT=1.5
```

### Running as Background Service

**Using nohup:**
```bash
nohup python -m chatdsn.cli follow gpt-5 --poll > chatdsn.log 2>&1 &
```

**Using screen:**
```bash
screen -S chatdsn
python -m chatdsn.cli follow gpt-5 --poll
# Press Ctrl+A, D to detach
```

**Using systemd:**
```bash
# Create /etc/systemd/system/chatdsn.service
[Unit]
Description=ChatDSN Trading Bot
After=network.target

[Service]
Type=simple
User=your_user
WorkingDirectory=/path/to/chatdsn-python
ExecStart=/usr/bin/python3 -m chatdsn.cli follow gpt-5 --poll
Restart=always

[Install]
WantedBy=multi-user.target
```

## 🎓 How It Works

### 1. Data Provider Abstraction

The system uses a clean abstraction layer for fetching trading signals:

```python
from chatdsn.api import DataProvider, ApiClient

# Use default nof1.ai provider
api = ApiClient()

# Or create a custom provider
class MyCustomProvider(DataProvider):
    def get_agent_positions(self, agent_name):
        # Fetch from your API
        return AgentPositions(...)

    def list_available_agents(self):
        return ["agent1", "agent2"]

api = ApiClient(MyCustomProvider())
```

### 2. Capital Allocation Modes

**Proportional Mode**: Distributes capital based on agent's position weights
```bash
CAPITAL_MODE=proportional
TOTAL_MARGIN=1000  # Total capital to allocate
```

**Fixed Amount Mode**: Allocates fixed margin per position
```bash
CAPITAL_MODE=fixed_amount
FIXED_MARGIN_PER_COIN=100  # Fixed amount per coin
```

### 3. Copy Trading Logic

The bot detects and reacts to 6 types of position changes:

1. **New Position** → Opens same position
2. **Closed Position** → Closes our position
3. **Modified Position** (Entry OID changed) → Closes old + Opens new
4. **Profit Target Hit** → Closes position
5. **Manual Closure Detected** → Updates state
6. **Stop Loss Hit** → Closes position

### 4. Risk Management

- **Directional Price Tolerance**: Only executes when price is favorable
  - LONG: Buy when current price ≤ agent's entry price (buy low)
  - SHORT: Sell when current price ≥ agent's entry price (sell high)
- **Position Size Limits**: Configurable max position size % of balance
- **Leverage Controls**: Set maximum acceptable leverage
- **Risk Scoring**: Comprehensive risk assessment before execution

## 📚 Documentation

- [Architecture Overview](docs/architecture.md) - System design and patterns
- [API Integration Guide](docs/api-integration.md) - Adding custom data providers
- [Risk Management](docs/risk-management.md) - Understanding risk controls
- [Deployment Guide](docs/deployment.md) - Production deployment best practices

## 🧪 Development

### Running Tests

```bash
pip install -r requirements-dev.txt
pytest
```

### Code Quality

```bash
# Format code
black chatdsn/

# Lint code
flake8 chatdsn/

# Type checking
mypy chatdsn/
```

### Adding a Custom Data Provider

1. Create your provider class:

```python
from chatdsn.api import DataProvider
from chatdsn.types import AgentPositions, Position

class OKXProvider(DataProvider):
    def __init__(self, api_key: str):
        self.api_key = api_key

    def get_agent_positions(self, agent_name: str):
        # Fetch from OKX API
        positions = self._fetch_from_okx(agent_name)
        return AgentPositions(
            agent_name=agent_name,
            positions=positions,
            total_balance=10000,
        )

    def list_available_agents(self):
        return ["okx-agent-1", "okx-agent-2"]
```

2. Use it in your code:

```python
from chatdsn.api import ApiClient
from my_providers import OKXProvider

api = ApiClient(OKXProvider(api_key="your_key"))
```

## 🔒 Security Best Practices

1. **Always Start with Testnet**
   ```bash
   BINANCE_TESTNET=true
   ```

2. **Use API Key Restrictions**
   - Enable only Futures trading
   - Restrict to your IP address
   - Disable withdrawals

3. **Test with Dry Run First**
   ```bash
   python -m chatdsn.cli follow gpt-5 --dry-run
   ```

4. **Set Position Limits**
   ```bash
   MAX_POSITION_SIZE_PCT=50.0  # Max 50% of balance per position
   ```

5. **Never Commit Your `.env` File**
   - Already in `.gitignore`
   - Use `.env.example` as template

## 🐛 Troubleshooting

### Import Error: requests or click

```bash
pip install requests click
```

### Binance API Error: Timestamp

Server time synchronization issue. Check system time:

```bash
# Linux
sudo ntpdate -s time.nist.gov

# Or check manually
date
```

### No Positions Detected

1. Verify agent name: `python -m chatdsn.cli agents`
2. Check API access: `python -m chatdsn.cli status`
3. Review logs for detailed errors

### Connection Timeout

1. Check your internet connection
2. Verify Binance API is accessible
3. Try increasing timeout in `binance.py` if needed

## 📊 Performance

| Metric | Value |
|--------|-------|
| **Cold Start** | ~0.5s |
| **Memory Usage** | ~30MB |
| **Dependencies** | 2 packages |
| **Install Size** | ~5MB |

## 🔄 Migration from TypeScript

If you're migrating from the TypeScript version:

1. Your existing `.env` file works as-is
2. Order history format is compatible
3. Same trading logic and risk management
4. See full comparison in the [original repo](https://github.com/lampts/chatDSN)

## 🤝 Contributing

Contributions welcome! Please follow these principles:

1. **Keep dependencies minimal** - Only add if absolutely necessary
2. **Prioritize readability** - Code should be self-documenting
3. **Add type hints** - Full type annotations required
4. **Write tests** - Cover new functionality
5. **Update documentation** - Keep README and docs current

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details

## ⚠️ Disclaimer

**This software is for educational purposes only.**

Cryptocurrency trading carries substantial risk of loss. This software is provided "as is" without warranty of any kind. The authors are not responsible for any financial losses incurred through the use of this software.

**Important:**
- Always test on testnet first
- Never invest more than you can afford to lose
- Past performance does not guarantee future results
- Use at your own risk

## 🙏 Acknowledgments

- **Andrej Karpathy** - For the nanochat minimal philosophy
- **Simon Willison** - For the llm library's clean CLI design
- **Original TypeScript Implementation** - Foundation and inspiration
- **nof1.ai** - For providing AI trading agent data

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/lampts/chatdsn-python/issues)
- **Discussions**: [GitHub Discussions](https://github.com/lampts/chatdsn-python/discussions)
- **Original Project**: [chatDSN TypeScript](https://github.com/lampts/chatDSN)

## 🗺️ Roadmap

- [ ] Comprehensive pytest test suite
- [ ] Auto-refollow after profit exit
- [ ] Orphaned order cleanup automation
- [ ] Multiple exchange support (OKX, Bybit)
- [ ] Web dashboard for monitoring
- [ ] Docker containerization
- [ ] Portfolio rebalancing strategies

---

**Made with ❤️ using minimal dependencies**

*Ported from TypeScript with a focus on simplicity and education*
