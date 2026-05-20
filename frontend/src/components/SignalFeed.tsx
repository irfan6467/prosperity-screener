import { FixedSizeList as List } from 'react-window';
import { useTradingStore } from '../store/tradingStore';

const tierColor: Record<string, string> = { TIER_1: 'gold', TIER_2: '#00FF9C', TIER_3: '#FFD700', TIER_4: '#6B7280' };

export function SignalFeed() {
  const { signals, setSelectedSymbol } = useTradingStore();
  const Row = ({ index, style }: any) => {
    const s = signals[index];
    return <div style={{ ...style, display: 'grid', gridTemplateColumns: '1fr .8fr .8fr .8fr .9fr .9fr .8fr .8fr 1fr', alignItems: 'center', color: '#E5E7EB', borderLeft: `3px solid ${tierColor[s.tier] || '#6B7280'}`, borderBottom: '1px solid #1F2937', padding: '0 8px', fontFamily: 'JetBrains Mono, monospace' }} onClick={() => setSelectedSymbol(s.symbol)}>
      <span><i style={{ display: 'inline-block', width: 7, height: 7, background: '#00FF9C', borderRadius: 999, animation: 'pulse 3s' }} /> {s.symbol}</span><span>{s.engine}</span><span>{s.tier}</span><span>{s.price}</span><span>{s.vol_ratio?.toFixed?.(2)}</span><span>{s.conviction}</span><span>{s.sl?.toFixed?.(2)}</span><span>{s.target?.toFixed?.(2)}</span><span>{new Date(s.timestamp).toLocaleTimeString()}</span>
    </div>;
  };
  return <section style={{ height: '100%', background: '#0A0E1A' }}>
    <div style={{ display: 'grid', gridTemplateColumns: '1fr .8fr .8fr .8fr .9fr .9fr .8fr .8fr 1fr', color: '#9CA3AF', padding: 8, fontSize: 12 }}>SYMBOL|ENGINE|TIER|PRICE|VOL_RATIO|CONVICTION|SL|TARGET|TIME</div>
    <List height={300} itemCount={signals.length} itemSize={36} width="100%">{Row}</List>
  </section>;
}
