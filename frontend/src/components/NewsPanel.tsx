import { useEffect, useState } from 'react';
import { useTradingStore } from '../store/tradingStore';

const API = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export function NewsPanel() {
  const selectedSymbol = useTradingStore((s) => s.selectedSymbol);
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  useEffect(() => {
    if (!selectedSymbol) return;
    setLoading(true);
    fetch(`${API}/perplexity/signal/${selectedSymbol}`).then((r) => r.json()).then(setData).finally(() => setLoading(false));
  }, [selectedSymbol]);
  if (!selectedSymbol) return <div style={{ color: '#6B7280' }}>Select a signal</div>;
  if (loading) return <div style={{ color: '#E5E7EB' }}>Loading...</div>;
  const parts = String(data?.summary || '').split('\n').filter(Boolean).slice(0, 3);
  return <div>{data?.cached && <span style={{ color: '#FFD700' }}>Cached</span>}{['📰 News', '🏭 Sector', '⚠️ Risk'].map((label, i) => <div key={label} style={{ background: '#111827', color: '#E5E7EB', marginBottom: 8, padding: 12, borderRadius: 8 }}><b>{label}</b><p>{parts[i] || '-'}</p></div>)}</div>;
}
