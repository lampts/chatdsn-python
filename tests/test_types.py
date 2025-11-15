"""Test core types."""

import sys
sys.path.insert(0, '/home/user/chatDSN')

from chatdsn.types import Position, AgentPositions, OrderRecord


def test_position_creation():
    """Test Position dataclass creation."""
    pos = Position(
        coin="BTCUSDT",
        side="LONG",
        entry_price=50000.0,
        quantity=0.1,
        leverage=10,
        margin=500.0,
        entry_oid="123456",
    )

    assert pos.coin == "BTCUSDT"
    assert pos.side == "LONG"
    assert pos.entry_price == 50000.0
    assert pos.leverage == 10


def test_agent_positions():
    """Test AgentPositions dataclass."""
    pos1 = Position(
        coin="BTCUSDT",
        side="LONG",
        entry_price=50000.0,
        quantity=0.1,
        leverage=10,
        margin=500.0,
        entry_oid="123",
    )

    agent_pos = AgentPositions(
        agent_name="gpt-5",
        positions=[pos1],
        total_balance=10000.0,
    )

    assert agent_pos.agent_name == "gpt-5"
    assert len(agent_pos.positions) == 1
    assert agent_pos.total_balance == 10000.0


def test_order_record():
    """Test OrderRecord dataclass."""
    order = OrderRecord(
        entry_oid="123",
        coin="BTCUSDT",
        side="LONG",
        entry_price=50000.0,
        quantity=0.1,
        leverage=10,
        margin=500.0,
        timestamp="2024-01-01T00:00:00",
    )

    assert order.entry_oid == "123"
    assert order.coin == "BTCUSDT"
    assert not order.profit_exit
    assert not order.manual_close


if __name__ == "__main__":
    test_position_creation()
    test_agent_positions()
    test_order_record()
    print("✅ All type tests passed!")
