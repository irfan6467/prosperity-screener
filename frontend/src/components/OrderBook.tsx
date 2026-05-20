import { useEffect, useState } from 'react';

const API = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export function OrderBook() {
  const [orders, setOrders] = useState<any[]>([]);
  useEffect(() => { fetch(`${API}/orders/history`).then((r) => r.json()).then((d) => setOrders(d.slice(-20))); }, []);
  return <div style={{ color: '#E5E7EB' }}><span style={{ float: 'right', color: '#FFD700' }}>PAPER</span><table><thead><tr>{['TIME', 'SYMBOL', 'SIDE', 'QTY', 'PRICE', 'STATUS', 'PNL'].map((h) => <th key={h}>{h}</th>)}</tr></thead><tbody>{orders.map((o) => <tr key={o.order_id}><td>{o.time}</td><td>{o.symbol}</td><td>{o.side}</td><td>{o.qty}</td><td>{o.price}</td><td>{o.status}</td><td>{o.pnl}</td></tr>)}</tbody></table></div>;
}
