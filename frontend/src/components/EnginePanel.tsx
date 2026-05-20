import { useTradingStore } from '../store/tradingStore';

const engines = Array.from({ length: 12 }, (_, i) => `E${i + 1}`);
const meta: any = { E1: ['Macro Floor', 'NEUTRAL'], E2: ['Kinetic Squeeze', 'MOMENTUM'], E3: ['Stealth Accum', 'NEUTRAL'], E4: ['BTST', 'MOMENTUM'], E5: ['VCP', 'NEUTRAL'], E6: ['Gap Up', 'MOMENTUM'], E7: ['Volume Climax', 'MOMENTUM'], E8: ['Tightening', 'NEUTRAL'], E9: ['EMA21 Bounce', 'NEUTRAL'], E10: ['Breakout Retest', 'NEUTRAL'], E11: ['MACD Cross', 'NEUTRAL'], E12: ['RSI Surge', 'MOMENTUM'] };

export function EnginePanel() {
  const signals = useTradingStore((s) => s.signals);
  return <aside style={{ width: 280, padding: 12, background: '#0A0E1A', borderRight: '1px solid #1F2937' }}>
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: 8 }}>
      {engines.map((id) => {
        const fired = signals.some((s) => s.engine === id);
        return <button key={id} style={{ height: 78, background: '#111827', color: '#E5E7EB', border: '1px solid #243244', borderRadius: 8, boxShadow: fired ? '0 0 12px #00FF9C' : undefined }}>
          <b>{id}</b><br /><small>{meta[id][0]}</small><br /><small>{meta[id][1]}</small> {['E2', 'E4', 'E6', 'E7'].includes(id) && <i style={{ color: '#00FF9C' }}>●</i>} {['E3', 'E4', 'E5', 'E8'].includes(id) && <small>EOD</small>}
        </button>;
      })}
    </div>
  </aside>;
}
