import { create } from 'zustand';

export type Regime = 'NEUTRAL' | 'MOMENTUM' | 'DEFENSIVE';
export type Signal = { symbol: string; engine: string; tier: string; price: number; vol_ratio: number; conviction: number; sl: number; target: number; regime: Regime; timestamp: string };
export type Tick = { sym: string; ltp: number; vol: number; pct_change: number };

type TradingState = {
  regime: Regime;
  vaultNAV: number;
  dailyPnL: number;
  killSwitchActive: boolean;
  signals: Signal[];
  ticks: Record<string, Tick>;
  selectedSymbol: string | null;
  session: string;
  minutesToClose: number;
  setRegime: (regime: Regime) => void;
  addSignal: (signal: Signal) => void;
  updateTick: (tick: Tick) => void;
  setKillSwitch: (active: boolean) => void;
  setSelectedSymbol: (symbol: string | null) => void;
  initWebSockets: (apiUrl: string) => void;
};

const wsUrl = (apiUrl: string, path: string) => `${apiUrl.replace(/^http/, 'ws')}${path}`;

export const useTradingStore = create<TradingState>((set) => ({
  regime: 'NEUTRAL',
  vaultNAV: 3500,
  dailyPnL: 0,
  killSwitchActive: false,
  signals: [],
  ticks: {},
  selectedSymbol: null,
  session: 'CLOSED',
  minutesToClose: 0,
  setRegime: (regime) => set({ regime }),
  addSignal: (signal) => set((state) => ({ signals: [signal, ...state.signals].slice(0, 200) })),
  updateTick: (tick) => set((state) => ({ ticks: { ...state.ticks, [tick.sym]: tick } })),
  setKillSwitch: (killSwitchActive) => set({ killSwitchActive }),
  setSelectedSymbol: (selectedSymbol) => set({ selectedSymbol }),
  initWebSockets: (apiUrl) => {
    const signals = new WebSocket(wsUrl(apiUrl, '/screener/ws/signals'));
    signals.onmessage = (event) => {
      const data = JSON.parse(event.data);
      (Array.isArray(data) ? data : [data]).forEach((row) => set((state) => ({ signals: [{ symbol: row.SYMBOL || row.symbol, engine: row.ENGINE_ID || row.engine, tier: row.tier || row.TIER, price: row.price || row.close, vol_ratio: row.vol_ratio || row.VOL_RATIO, conviction: row.conviction || row.CONVICTION, sl: row.sl, target: row.target, regime: row.regime, timestamp: row.timestamp || new Date().toISOString() }, ...state.signals].slice(0, 200) })));
    };
    const ticks = new WebSocket(wsUrl(apiUrl, '/ws/ticks'));
    ticks.onmessage = (event) => set((state) => {
      const tick = JSON.parse(event.data);
      return { ticks: { ...state.ticks, [tick.sym]: tick } };
    });
    const vault = new WebSocket(wsUrl(apiUrl, '/vault/ws/vault'));
    vault.onmessage = (event) => {
      const data = JSON.parse(event.data);
      set({ vaultNAV: data.nav, dailyPnL: data.daily_pnl, killSwitchActive: data.kill_active, regime: data.regime, session: data.session, minutesToClose: data.minutes_to_close });
    };
  },
}));
