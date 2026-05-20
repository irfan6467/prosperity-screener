import { useEffect, useState } from 'react';
import { CandleChart } from './components/CandleChart';
import { EnginePanel } from './components/EnginePanel';
import { NewsPanel } from './components/NewsPanel';
import { OrderBook } from './components/OrderBook';
import { SignalFeed } from './components/SignalFeed';
import { TopBar } from './components/TopBar';
import { useTradingStore } from './store/tradingStore';

const API = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function GhostTable() {
  const [rows, setRows] = useState<any[]>([]);
  useEffect(() => { fetch(`${API}/orders/ghost`).then((r) => r.json()).then(setRows); }, []);
  return <table style={{ color: '#E5E7EB' }}><thead><tr>{['DATE', 'SYMBOL', 'ENGINE', 'ENTRY', 'OUTCOME%', 'ALPHA%'].map((h) => <th key={h}>{h}</th>)}</tr></thead><tbody>{rows.map((r, i) => <tr key={i}><td>{r.date}</td><td>{r.symbol}</td><td>{r.engine}</td><td>{r.entry}</td><td>{r.outcome_pct}</td><td>{r.alpha}</td></tr>)}</tbody></table>;
}

export default function App() {
  const initWebSockets = useTradingStore((s) => s.initWebSockets);
  const [tab, setTab] = useState('News');
  useEffect(() => { initWebSockets(API); }, [initWebSockets]);
  return <main style={{ background: '#0A0E1A', minHeight: '100vh', color: 'white' }}>
    <style>{`@keyframes pulse{0%,100%{opacity:1}50%{opacity:.35}} th,td{font-size:12px;padding:6px;border-bottom:1px solid #1F2937}`}</style>
    <TopBar />
    <div style={{ display: 'grid', gridTemplateColumns: '280px 1fr 320px', height: 'calc(100vh - 56px)' }}>
      <EnginePanel />
      <section style={{ display: 'grid', gridTemplateRows: '55% 45%', minWidth: 0 }}><SignalFeed /><CandleChart /></section>
      <aside style={{ padding: 12, borderLeft: '1px solid #1F2937', overflow: 'auto' }}>
        <div>{['News', 'Orders', 'Ghost'].map((t) => <button key={t} onClick={() => setTab(t)} style={{ background: tab === t ? '#1F2937' : '#111827', color: 'white', border: 0, padding: '8px 12px' }}>{t}</button>)}</div>
        {tab === 'News' && <NewsPanel />}{tab === 'Orders' && <OrderBook />}{tab === 'Ghost' && <GhostTable />}
      </aside>
    </div>
  </main>;
}
