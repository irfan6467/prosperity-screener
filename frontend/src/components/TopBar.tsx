import { useEffect, useState } from 'react';
import { useTradingStore } from '../store/tradingStore';

const colors = { MOMENTUM: '#00FF9C', NEUTRAL: '#FFD700', DEFENSIVE: '#FF3E3E' };

export function TopBar() {
  const { regime, vaultNAV, dailyPnL, killSwitchActive, session, minutesToClose } = useTradingStore();
  const [clock, setClock] = useState('');
  useEffect(() => {
    const id = setInterval(() => setClock(new Date().toLocaleTimeString('en-IN', { timeZone: 'Asia/Kolkata' })), 1000);
    return () => clearInterval(id);
  }, []);
  return <div style={{ background: '#0A0E1A', color: 'white', fontFamily: 'Inter, sans-serif', borderBottom: '1px solid #1F2937' }}>
    {killSwitchActive && <div style={{ background: '#7F1D1D', padding: 8, textAlign: 'center', animation: 'pulse 1s infinite' }}>KILL SWITCH ACTIVE</div>}
    <div style={{ height: 56, display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0 16px' }}>
      <span style={{ color: colors[regime], border: `1px solid ${colors[regime]}`, borderRadius: 999, padding: '6px 12px', animation: regime === 'DEFENSIVE' ? 'pulse 1s infinite' : undefined }}>{regime}</span>
      <span style={{ fontFamily: 'JetBrains Mono, monospace' }}>₹{vaultNAV.toFixed(0)} <b style={{ color: dailyPnL >= 0 ? '#00FF9C' : '#FF3E3E' }}>{dailyPnL.toFixed(2)}</b></span>
      <span style={{ fontFamily: 'JetBrains Mono, monospace' }}>{clock} IST | {session} | {minutesToClose}m</span>
    </div>
  </div>;
}
