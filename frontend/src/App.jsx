import React, { useState, useEffect, useCallback } from 'react';
import axios from 'axios';
import {
  Brain, Clock, Car, MapPin, AlertTriangle,
  TrendingUp, Thermometer, CloudRain, Activity,
  Navigation, CheckCircle2, ArrowRight, Wifi, WifiOff, RotateCcw
} from 'lucide-react';
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid,
  Tooltip, ResponsiveContainer
} from 'recharts';
import { MapContainer, TileLayer, CircleMarker, Polyline, Popup, useMap } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';

const API_BASE = 'http://localhost:8080';

const STATUS = {
  clear:    { dot: '#10b981', text: 'text-emerald-400', bg: 'bg-emerald-500/10 border-emerald-500/20', label: 'CLEAR',    color: '#10b981' },
  moderate: { dot: '#f59e0b', text: 'text-amber-400',   bg: 'bg-amber-500/10  border-amber-500/20',   label: 'MODERATE', color: '#f59e0b' },
  heavy:    { dot: '#ef4444', text: 'text-rose-400',    bg: 'bg-rose-500/10   border-rose-500/20',    label: 'CONGESTED',color: '#ef4444' },
};

function MapFlyTo({ positions }) {
  const map = useMap();
  useEffect(() => {
    if (positions.length === 0) return;
    if (positions.length === 1) { map.flyTo(positions[0], 13, { duration: 1.2 }); return; }
    map.flyToBounds(positions, { padding: [60, 60], duration: 1.4 });
  }, [JSON.stringify(positions)]);
  return null;
}

function StepBadge({ step }) {
  const colors = { 'START': 'bg-emerald-500 text-white', 'END': 'bg-rose-500 text-white' };
  return (
    <span className={`text-[9px] font-black px-2 py-0.5 rounded-full ${colors[step]}`}>{step}</span>
  );
}

export default function App() {
  const [stations, setStations]       = useState([]);
  const [startStation, setStart]      = useState(null);
  const [endStation, setEnd]          = useState(null);
  const [routeResult, setRouteResult] = useState(null);
  const [history, setHistory]         = useState([]);
  const [computing, setComputing]     = useState(false);
  const [refreshing, setRefreshing]   = useState(false);
  const [connected, setConnected]     = useState(true);

  // Load all station live data
  const loadStations = useCallback(async () => {
    setRefreshing(true);
    try {
      const { data } = await axios.get(`${API_BASE}/api/stations`);
      setStations(data);
      setConnected(true);
    } catch { setConnected(false); }
    setRefreshing(false);
  }, []);

  useEffect(() => {
    loadStations();
    const iv = setInterval(loadStations, 30000);
    return () => clearInterval(iv);
  }, []);

  // Station click handler — two-step: first = start, second = end
  const handleStationClick = (station) => {
    if (!startStation) {
      setStart(station);
      setEnd(null);
      setRouteResult(null);
      // Load history for start station
      axios.get(`${API_BASE}/api/traffic-history?station_id=${station.id}&limit=48`)
        .then(r => setHistory(r.data)).catch(() => {});
      return;
    }
    if (station.id === startStation.id) {
      // Re-clicking start → reset
      setStart(null); setEnd(null); setRouteResult(null); setHistory([]);
      return;
    }
    setEnd(station);
  };

  const resetRoute = () => {
    setStart(null); setEnd(null); setRouteResult(null); setHistory([]);
  };

  // Run route prediction
  const runRoutePrediction = async () => {
    if (!startStation || !endStation) return;
    setComputing(true);
    try {
      const { data } = await axios.get(
        `${API_BASE}/api/route-prediction?start_id=${startStation.id}&end_id=${endStation.id}`
      );
      setRouteResult(data);
    } catch (e) { console.error(e); }
    setComputing(false);
  };

  // Map positions for flyTo
  const flyPositions = (() => {
    if (startStation && endStation) return [[startStation.lat, startStation.lng], [endStation.lat, endStation.lng]];
    if (startStation) return [[startStation.lat, startStation.lng]];
    return [];
  })();

  // Polyline points for the route
  const polylinePoints = routeResult
    ? routeResult.stations.map(s => [s.lat, s.lng])
    : (startStation && endStation ? [[startStation.lat, startStation.lng], [endStation.lat, endStation.lng]] : []);

  const polylineColor = routeResult ? STATUS[routeResult.overall_status]?.color : '#64748b';

  const selectionStep = !startStation ? 'pick-start' : !endStation ? 'pick-end' : 'ready';

  return (
    <div className="h-screen w-screen bg-[#06080f] text-slate-100 flex flex-col overflow-hidden font-sans">

      {/* ── HEADER ─────────────────────────────────── */}
      <header className="flex items-center justify-between px-6 py-3.5 bg-[#0a0f1e]/95 backdrop-blur-2xl border-b border-white/5 shrink-0 z-50">
        <div className="flex items-center gap-3.5">
          <div className="p-2.5 bg-emerald-500 rounded-2xl shadow-[0_0_20px_rgba(16,185,129,0.5)]">
            <TrendingUp className="w-5 h-5 text-white" />
          </div>
          <div>
            <h1 className="text-base font-black leading-none">TrafficFlow <span className="text-emerald-400">AI</span></h1>
            <p className="text-[9px] font-black text-slate-500 uppercase tracking-widest">Real-Time Traffic Flow Prediction • I-94 Minnesota</p>
          </div>
        </div>

        {/* Route builder progress */}
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2 bg-white/4 rounded-2xl px-4 py-2 border border-white/8">
            <div className={`flex items-center gap-2 text-xs font-bold ${startStation ? 'text-emerald-400' : 'text-slate-500'}`}>
              <div className={`w-2 h-2 rounded-full ${startStation ? 'bg-emerald-500' : 'bg-slate-700'}`}></div>
              {startStation ? startStation.name.split(' ').slice(-2).join(' ') : 'Select Start'}
            </div>
            <ArrowRight className="w-3.5 h-3.5 text-slate-600" />
            <div className={`flex items-center gap-2 text-xs font-bold ${endStation ? 'text-rose-400' : 'text-slate-500'}`}>
              <div className={`w-2 h-2 rounded-full ${endStation ? 'bg-rose-500' : 'bg-slate-700'}`}></div>
              {endStation ? endStation.name.split(' ').slice(-2).join(' ') : 'Select End'}
            </div>
          </div>

          <button onClick={resetRoute} className="p-2.5 bg-white/5 hover:bg-white/10 rounded-xl border border-white/8 transition-all" title="Reset route">
            <RotateCcw className="w-4 h-4 text-slate-400" />
          </button>
          <button onClick={loadStations} disabled={refreshing} className="p-2.5 bg-white/5 hover:bg-white/10 rounded-xl border border-white/8 transition-all disabled:opacity-40">
            <Clock className={`w-4 h-4 text-slate-400 ${refreshing ? 'animate-spin' : ''}`} />
          </button>
          <button
            onClick={runRoutePrediction}
            disabled={selectionStep !== 'ready' || computing}
            className="flex items-center gap-2 px-5 py-2.5 bg-emerald-500 hover:bg-emerald-400 text-[#06080f] rounded-2xl font-black text-sm transition-all shadow-[0_0_20px_rgba(16,185,129,0.3)] disabled:opacity-40 disabled:cursor-not-allowed"
          >
            <Brain className={`w-4 h-4 ${computing ? 'animate-pulse' : ''}`} />
            {computing ? 'Predicting…' : 'Predict This Route'}
          </button>

          <div className={`hidden lg:flex items-center gap-1.5 px-3 py-1.5 rounded-xl border text-[9px] font-black uppercase tracking-widest ${connected ? 'bg-emerald-500/10 border-emerald-500/20 text-emerald-400' : 'bg-rose-500/10 border-rose-500/20 text-rose-400'}`}>
            {connected ? <Wifi className="w-3 h-3" /> : <WifiOff className="w-3 h-3" />}
            {connected ? 'Live' : 'Offline'}
          </div>
        </div>
      </header>

      <div className="flex flex-1 min-h-0">

        {/* ── LEFT SIDEBAR — STATION LIST ───────────── */}
        <aside className="w-72 shrink-0 flex flex-col bg-[#0a0f1e]/60 backdrop-blur-xl border-r border-white/5 overflow-y-auto">
          
          {/* Instruction banner */}
          <div className={`mx-3 mt-3 p-3 rounded-2xl border text-[10px] font-bold text-center transition-all ${
            selectionStep === 'pick-start' ? 'bg-emerald-500/10 border-emerald-500/20 text-emerald-400' :
            selectionStep === 'pick-end'   ? 'bg-amber-500/10 border-amber-500/20 text-amber-400' :
                                             'bg-blue-500/10 border-blue-500/20 text-blue-400'
          }`}>
            {selectionStep === 'pick-start' && '① Click a station to set your START point'}
            {selectionStep === 'pick-end'   && '② Now click another station to set your END point'}
            {selectionStep === 'ready'      && '✓ Route ready! Click "Predict This Route"'}
          </div>

          <div className="p-3 space-y-2 mt-2">
            {stations.map(station => {
              const st = STATUS[station.status] || STATUS.clear;
              const isStart = startStation?.id === station.id;
              const isEnd   = endStation?.id   === station.id;
              const onRoute = routeResult?.stations?.some(s => s.id === station.id);
              const pred    = routeResult?.stations?.find(s => s.id === station.id);

              return (
                <button
                  key={station.id}
                  onClick={() => handleStationClick(station)}
                  className={`w-full text-left p-4 rounded-2xl border transition-all duration-200 ${
                    isStart ? 'bg-emerald-500/15 border-emerald-500/40 shadow-md shadow-emerald-900/20' :
                    isEnd   ? 'bg-rose-500/15    border-rose-500/40    shadow-md shadow-rose-900/20'    :
                    onRoute ? 'bg-blue-500/10    border-blue-500/20'   :
                              'bg-white/3 border-white/5 hover:bg-white/7 hover:border-white/10'
                  }`}
                >
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center gap-2">
                      <div className="w-2 h-2 rounded-full shrink-0" style={{ backgroundColor: st.dot, boxShadow: `0 0 5px ${st.dot}` }}></div>
                      <span className="text-[9px] font-black text-slate-500 uppercase tracking-wider">{st.label}</span>
                    </div>
                    <div className="flex gap-1">
                      {isStart && <StepBadge step="START" />}
                      {isEnd   && <StepBadge step="END"   />}
                    </div>
                  </div>
                  <p className="text-xs font-bold text-slate-100 leading-tight mb-0.5">{station.name}</p>
                  <p className="text-[9px] text-slate-500 flex items-center gap-1 mb-2">
                    <MapPin className="w-2.5 h-2.5" />{station.location}
                  </p>
                  <div className="flex items-end justify-between">
                    <div>
                      <p className="text-[9px] text-slate-600 uppercase tracking-widest">Now</p>
                      <span className={`text-xl font-black ${st.text}`}>{station.traffic_volume.toLocaleString()}</span>
                      <span className="text-[9px] text-slate-600 ml-1">VPH</span>
                    </div>
                    {pred && (
                      <div className="text-right">
                        <p className="text-[9px] text-slate-600 uppercase tracking-widest">Predicted</p>
                        <span className={`text-xl font-black ${STATUS[pred.status]?.text}`}>{pred.predicted_volume.toLocaleString()}</span>
                        <span className="text-[9px] text-slate-600 ml-1">VPH</span>
                      </div>
                    )}
                  </div>
                </button>
              );
            })}
          </div>

          <div className="mt-auto p-4 border-t border-white/5">
            <div className="bg-white/3 rounded-2xl p-3 border border-white/5">
              <p className="text-[9px] font-black text-slate-600 uppercase tracking-widest mb-1">SDG 12 Mission</p>
              <p className="text-[10px] text-slate-500 leading-relaxed">Reducing fuel waste through AI-powered route congestion prediction.</p>
            </div>
          </div>
        </aside>

        {/* ── MAP ──────────────────────────────────── */}
        <main className="flex-1 flex flex-col min-w-0 relative">
          <div className="flex-1 relative">
            <MapContainer center={[44.97, -93.27]} zoom={11} style={{ height: '100%', width: '100%' }} zoomControl={true}>
              <TileLayer
                url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                attribution='&copy; OpenStreetMap contributors'
              />
              
              {flyPositions.length > 0 && <MapFlyTo positions={flyPositions} />}

              {/* Route polyline */}
              {polylinePoints.length >= 2 && (
                <Polyline
                  positions={polylinePoints}
                  pathOptions={{ color: polylineColor, weight: 8, opacity: 0.85, dashArray: routeResult ? null : '10 6' }}
                />
              )}

              {/* Station markers */}
              {stations.map(station => {
                const st = STATUS[station.status] || STATUS.clear;
                const isStart  = startStation?.id === station.id;
                const isEnd    = endStation?.id   === station.id;
                const isActive = isStart || isEnd;
                const pred     = routeResult?.stations?.find(s => s.id === station.id);

                return (
                  <CircleMarker
                    key={station.id}
                    center={[station.lat, station.lng]}
                    radius={isActive ? 22 : 14}
                    pathOptions={{
                      fillColor: isStart ? '#10b981' : isEnd ? '#ef4444' : st.color,
                      color: 'white',
                      weight: isActive ? 4 : 2,
                      fillOpacity: 0.9,
                    }}
                    eventHandlers={{ click: () => handleStationClick(station) }}
                  >
                    <Popup>
                      <div className="p-2 min-w-[160px]">
                        <div className="flex items-center gap-2 mb-2">
                          {isStart && <span className="text-[9px] font-black bg-emerald-100 text-emerald-700 px-2 py-0.5 rounded-full">START</span>}
                          {isEnd   && <span className="text-[9px] font-black bg-rose-100    text-rose-700    px-2 py-0.5 rounded-full">END</span>}
                        </div>
                        <p className="font-black text-slate-800 text-sm mb-1">{station.name}</p>
                        <p className="text-xs text-slate-500 mb-2">{station.description}</p>
                        <div className="flex justify-between items-end">
                          <div>
                            <p className="text-[9px] text-slate-400">Now</p>
                            <p className="font-black text-slate-700">{station.traffic_volume.toLocaleString()} VPH</p>
                          </div>
                          {pred && (
                            <div className="text-right">
                              <p className="text-[9px] text-slate-400">Next Hr</p>
                              <p className="font-black" style={{ color: STATUS[pred.status]?.color }}>{pred.predicted_volume.toLocaleString()} VPH</p>
                            </div>
                          )}
                        </div>
                      </div>
                    </Popup>
                  </CircleMarker>
                );
              })}
            </MapContainer>

            {/* Legend overlay */}
            <div className="absolute bottom-5 left-5 z-[1000] bg-[#06080f]/88 backdrop-blur-xl rounded-2xl p-4 border border-white/8 shadow-2xl">
              <p className="text-[8px] font-black text-slate-600 uppercase tracking-widest mb-2.5">Congestion</p>
              <div className="space-y-2">
                {[['#10b981','Clear (< 2,000 VPH)'],['#f59e0b','Moderate (2K–4.5K)'],['#ef4444','Heavy (> 4,500 VPH)']].map(([c,l]) => (
                  <div key={l} className="flex items-center gap-2">
                    <div className="w-3 h-3 rounded-full shrink-0" style={{ backgroundColor: c }}></div>
                    <span className="text-[9px] text-slate-400">{l}</span>
                  </div>
                ))}
              </div>
              <div className="mt-3 pt-3 border-t border-white/8 space-y-1.5">
                <div className="flex items-center gap-2"><div className="w-3 h-3 rounded-full bg-emerald-500 shrink-0"></div><span className="text-[9px] text-slate-400">Start Station</span></div>
                <div className="flex items-center gap-2"><div className="w-3 h-3 rounded-full bg-rose-500 shrink-0"></div><span className="text-[9px] text-slate-400">End Station</span></div>
              </div>
            </div>
          </div>

          {/* History chart */}
          {history.length > 0 && (
            <div className="h-40 shrink-0 bg-[#0a0f1e]/80 backdrop-blur-xl border-t border-white/5 px-6 py-4">
              <div className="flex items-center gap-2 mb-2">
                <Activity className="w-3 h-3 text-emerald-400" />
                <p className="text-[9px] font-black text-slate-500 uppercase tracking-widest">
                  Historical Flow — {startStation?.name}
                </p>
              </div>
              <ResponsiveContainer width="100%" height="70%">
                <AreaChart data={history}>
                  <defs>
                    <linearGradient id="grad" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%"  stopColor="#10b981" stopOpacity={0.4} />
                      <stop offset="95%" stopColor="#10b981" stopOpacity={0}   />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" vertical={false} />
                  <XAxis dataKey="date_time" hide />
                  <YAxis stroke="rgba(255,255,255,0.15)" fontSize={9} axisLine={false} tickLine={false} />
                  <Tooltip
                    contentStyle={{ background: 'rgba(6,8,15,0.95)', border: '1px solid rgba(255,255,255,0.1)', borderRadius: '12px', fontSize: '11px' }}
                    formatter={v => [`${v.toLocaleString()} VPH`, 'Volume']}
                  />
                  <Area type="monotone" dataKey="traffic_volume" stroke="#10b981" strokeWidth={3} fill="url(#grad)" />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          )}
        </main>

        {/* ── RIGHT PANEL — ROUTE RESULT ───────────── */}
        <aside className="w-80 shrink-0 flex flex-col bg-[#0a0f1e]/60 backdrop-blur-xl border-l border-white/5 overflow-y-auto">
          {!routeResult ? (
            <div className="flex-1 flex flex-col items-center justify-center p-8 text-center gap-4">
              <div className="p-5 bg-white/3 rounded-3xl border border-white/5">
                <Navigation className="w-10 h-10 text-slate-700 mx-auto mb-4" />
                <p className="text-sm font-bold text-slate-400">Route Prediction</p>
                <p className="text-xs text-slate-600 mt-2 leading-relaxed">
                  {selectionStep === 'pick-start' && 'Select a START station from the map or sidebar to begin.'}
                  {selectionStep === 'pick-end'   && 'Now select your END station.'}
                  {selectionStep === 'ready'      && 'Route selected! Click "Predict This Route" to run the AI.'}
                </p>
              </div>
              {selectionStep === 'pick-end' && (
                <div className="bg-emerald-500/10 border border-emerald-500/20 rounded-2xl p-4 w-full">
                  <p className="text-[9px] font-black text-emerald-500 uppercase tracking-widest mb-1">Start Set</p>
                  <p className="text-sm font-bold text-emerald-300">{startStation?.name}</p>
                </div>
              )}
            </div>
          ) : (
            <>
              {/* Overall route summary */}
              <div className={`p-6 border-b border-white/5 ${STATUS[routeResult.overall_status]?.bg} border-b`}>
                <p className="text-[9px] font-black uppercase tracking-widest mb-3 opacity-60">Route Forecast (Next Hour)</p>
                <div className="flex items-center gap-2 mb-2">
                  <div className="w-2.5 h-2.5 rounded-full animate-pulse" style={{ backgroundColor: STATUS[routeResult.overall_status]?.dot }}></div>
                  <span className={`text-xs font-black ${STATUS[routeResult.overall_status]?.text} uppercase tracking-widest`}>{STATUS[routeResult.overall_status]?.label}</span>
                </div>
                <div className="flex items-baseline gap-2 mb-4">
                  <span className={`text-5xl font-black ${STATUS[routeResult.overall_status]?.text}`}>
                    {routeResult.avg_predicted_volume.toLocaleString()}
                  </span>
                  <span className="text-slate-500 text-sm">avg VPH</span>
                </div>
                <div className="flex items-start gap-2 bg-black/20 rounded-xl p-3">
                  <AlertTriangle className={`w-4 h-4 shrink-0 mt-0.5 ${STATUS[routeResult.overall_status]?.text}`} />
                  <p className={`text-xs font-semibold leading-tight ${STATUS[routeResult.overall_status]?.text}`}>
                    {routeResult.overall_status === 'clear'    && 'Route is clear. Safe to drive without delay.'}
                    {routeResult.overall_status === 'moderate' && 'Moderate traffic. Allow extra 10–15 minutes.'}
                    {routeResult.overall_status === 'heavy'    && 'Heavy congestion expected. Consider an alternate route.'}
                  </p>
                </div>
              </div>

              {/* Route path */}
              <div className="p-5 border-b border-white/5">
                <p className="text-[9px] font-black text-slate-600 uppercase tracking-widest mb-4">Route Path</p>
                <div className="flex items-center gap-2 mb-3">
                  <div className="p-2 bg-emerald-500/15 rounded-xl border border-emerald-500/25">
                    <MapPin className="w-3.5 h-3.5 text-emerald-400" />
                  </div>
                  <div>
                    <p className="text-[9px] text-slate-500 uppercase tracking-widest">From</p>
                    <p className="text-xs font-bold text-slate-200">{routeResult.start_station.name}</p>
                  </div>
                </div>
                <div className="ml-4 w-0.5 h-4 bg-white/10 mb-3"></div>
                <div className="flex items-center gap-2">
                  <div className="p-2 bg-rose-500/15 rounded-xl border border-rose-500/25">
                    <MapPin className="w-3.5 h-3.5 text-rose-400" />
                  </div>
                  <div>
                    <p className="text-[9px] text-slate-500 uppercase tracking-widest">To</p>
                    <p className="text-xs font-bold text-slate-200">{routeResult.end_station.name}</p>
                  </div>
                </div>
              </div>

              {/* Per-station breakdown */}
              <div className="p-5 flex-1">
                <p className="text-[9px] font-black text-slate-600 uppercase tracking-widest mb-4">Station Breakdown</p>
                <div className="space-y-3">
                  {routeResult.stations.map((st, i) => {
                    const s = STATUS[st.status] || STATUS.clear;
                    return (
                      <div key={st.id} className={`p-4 rounded-2xl border ${s.bg}`}>
                        <div className="flex items-center justify-between mb-2">
                          <div className="flex items-center gap-2">
                            <div className="w-5 h-5 rounded-full bg-white/10 flex items-center justify-center text-[9px] font-black text-slate-400">{i + 1}</div>
                            <p className="text-xs font-bold text-slate-200 leading-tight">{st.name}</p>
                          </div>
                          <span className={`text-[8px] font-black uppercase ${s.text}`}>{s.label}</span>
                        </div>
                        <div className="flex justify-between">
                          <div>
                            <p className="text-[8px] text-slate-600 uppercase tracking-widest">Current</p>
                            <p className="text-sm font-black text-slate-300">{st.current_volume.toLocaleString()}</p>
                          </div>
                          <div className="text-right">
                            <p className="text-[8px] text-slate-600 uppercase tracking-widest">Next Hour</p>
                            <p className={`text-sm font-black ${s.text}`}>{st.predicted_volume.toLocaleString()}</p>
                          </div>
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>

              <div className="p-4">
                <button onClick={resetRoute} className="w-full py-3 bg-white/5 hover:bg-white/10 rounded-2xl border border-white/8 text-xs font-bold text-slate-400 transition-all flex items-center justify-center gap-2">
                  <RotateCcw className="w-3.5 h-3.5" /> Plan a New Route
                </button>
              </div>
            </>
          )}
        </aside>
      </div>
    </div>
  );
}
