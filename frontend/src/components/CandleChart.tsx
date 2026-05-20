import { useEffect, useState } from 'react';
import { ComposedChart, Line, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from 'recharts';
import { useTradingStore } from '../store/tradingStore';

const API = process.env.REACT_APP_API_URL || 'http://localhost:8000';

export function CandleChart() {
  const selectedSymbol = useTradingStore((s) => s.selectedSymbol);
  const [data, setData] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  useEffect(() => {
    if (!selectedSymbol) return;
    setLoading(true);
    fetch(`${API}/screener/candles/${selectedSymbol}`).then((r) => r.json()).then(setData).finally(() => setLoading(false));
  }, [selectedSymbol]);
  if (!selectedSymbol) return <div style={{ height: 400, color: '#6B7280', display: 'grid', placeItems: 'center' }}>Select a signal</div>;
  if (loading) return <div style={{ height: 400, background: '#111827' }} />;
  return <ResponsiveContainer width="100%" height={400}>
    <ComposedChart data={data}>
      <XAxis dataKey="timestamp" stroke="#374151" /><YAxis yAxisId="price" stroke="#374151" /><YAxis yAxisId="volume" orientation="right" stroke="#374151" />
      <Tooltip contentStyle={{ background: '#111827', border: '1px solid #374151', color: '#fff' }} />
      <Bar yAxisId="price" dataKey="close" fill="#00FF9C" shape={(p: any) => <CandlestickBar {...p} />} />
      <Bar yAxisId="volume" dataKey="volume" fill="#1F2937" />
      <Line yAxisId="price" dataKey="ema_50" stroke="#3B82F6" dot={false} />
      <Line yAxisId="price" dataKey="ema_200" stroke="#F97316" dot={false} />
      <Line yAxisId="price" dataKey="vwap" stroke="#A855F7" dot={false} />
    </ComposedChart>
  </ResponsiveContainer>;
}

function CandlestickBar(props: any) {
  const { x, y, width, payload, yAxis } = props;
  const scale = yAxis.scale;
  const open = scale(payload.open);
  const close = scale(payload.close);
  const high = scale(payload.high);
  const low = scale(payload.low);
  const up = payload.close >= payload.open;
  return <g><line x1={x + width / 2} x2={x + width / 2} y1={high} y2={low} stroke={up ? '#00FF9C' : '#FF3E3E'} /><rect x={x + width * .25} y={Math.min(open, close)} width={width * .5} height={Math.max(1, Math.abs(open - close))} fill={up ? '#00FF9C' : '#FF3E3E'} /></g>;
}
