'use client';

import { useState, useEffect } from 'react';

export default function Home() {
  const [lat, setLat] = useState(59.3293); // Stockholm
  const [lon, setLon] = useState(18.0686);
  const [simulationTime, setSimulationTime] = useState(0);
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const fetchData = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await fetch(`/api/simulate?lat=${lat}&lon=${lon}&time=${simulationTime}`);
      if (!res.ok) throw new Error('Failed to fetch data');
      const json = await res.json();
      setData(json);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleSimulate = (e) => {
    e.preventDefault();
    fetchData();
  };

  return (
    <main className="flex min-h-screen flex-col items-center justify-between p-24 bg-gray-900 text-white">
      <div className="z-10 max-w-5xl w-full items-center justify-between font-mono text-sm lg:flex">
        <h1 className="text-4xl font-bold mb-8 text-blue-400">GNSim</h1>
        <div className="fixed bottom-0 left-0 flex h-48 w-full items-end justify-center bg-gradient-to-t from-white via-white dark:from-black dark:via-black lg:static lg:h-auto lg:w-auto lg:bg-none">
          <a
            className="pointer-events-none flex place-items-center gap-2 p-8 lg:pointer-events-auto lg:p-0"
            href="https://kth.se"
            target="_blank"
            rel="noopener noreferrer"
          >
            Course AH2923 Project
          </a>
        </div>
      </div>

      <div className="w-full max-w-5xl grid grid-cols-1 md:grid-cols-3 gap-8 mb-12">
        {/* Controls */}
        <div className="bg-gray-800 p-6 rounded-lg shadow-lg">
          <h2 className="text-xl font-semibold mb-4">Simulation Parameters</h2>
          <form onSubmit={handleSimulate} className="space-y-4">
            <div>
              <label className="block text-sm font-medium mb-1">Latitude (deg)</label>
              <input
                type="number" step="0.0001"
                value={lat} onChange={(e) => setLat(parseFloat(e.target.value))}
                className="w-full p-2 bg-gray-700 rounded border border-gray-600 focus:border-blue-500 text-white"
              />
            </div>
            <div>
              <label className="block text-sm font-medium mb-1">Longitude (deg)</label>
              <input
                type="number" step="0.0001"
                value={lon} onChange={(e) => setLon(parseFloat(e.target.value))}
                className="w-full p-2 bg-gray-700 rounded border border-gray-600 focus:border-blue-500 text-white"
              />
            </div>
            <div>
              <label className="block text-sm font-medium mb-1">Time (s from epoch)</label>
              <input
                type="number" step="1"
                value={simulationTime} onChange={(e) => setSimulationTime(parseFloat(e.target.value))}
                className="w-full p-2 bg-gray-700 rounded border border-gray-600 focus:border-blue-500 text-white"
              />
            </div>
            <button
              type="submit"
              disabled={loading}
              className="w-full py-2 px-4 bg-blue-600 hover:bg-blue-700 rounded font-medium transition-colors disabled:opacity-50"
            >
              {loading ? 'Simulating...' : 'Run Simulation'}
            </button>
          </form>

          {data && !data.error && (
            <div className="mt-6 border-t border-gray-700 pt-4">
              <h3 className="text-lg font-medium mb-2">Results</h3>
              <div className="grid grid-cols-2 gap-2 text-sm">
                <span className="text-gray-400">Position Error:</span>
                <span className="font-mono text-green-400">{data.error_meters?.toFixed(2)} m</span>
                <span className="text-gray-400">GDOP:</span>
                <span className="font-mono">{data.dop?.gdop.toFixed(2)}</span>
                <span className="text-gray-400">PDOP:</span>
                <span className="font-mono">{data.dop?.pdop.toFixed(2)}</span>
                <span className="text-gray-400">HDOP:</span>
                <span className="font-mono">{data.dop?.hdop.toFixed(2)}</span>
                <span className="text-gray-400">VDOP:</span>
                <span className="font-mono">{data.dop?.vdop.toFixed(2)}</span>
                <span className="text-gray-400">Satellites:</span>
                <span className="font-mono">{data.satellites?.length}</span>
              </div>
            </div>
          )}
          {data && data.error && (
            <div className="mt-6 border-t border-gray-700 pt-4 text-yellow-400">
               {data.error}
            </div>
          )}
          {error && <div className="mt-4 text-red-500 text-sm">{error}</div>}
        </div>

        {/* Skyplot (SVG) */}
        <div className="bg-gray-800 p-6 rounded-lg shadow-lg md:col-span-2 flex flex-col">
          <h2 className="text-xl font-semibold mb-4">Satellite Skyplot</h2>
          <div className="flex-grow w-full h-64 bg-gray-900 rounded relative flex items-center justify-center">
            {data && data.satellites ? (
             <svg viewBox="0 0 200 200" className="w-64 h-64">
                {/* Polar Grid */}
                <circle cx="100" cy="100" r="90" fill="none" stroke="#444" strokeWidth="1" />
                <circle cx="100" cy="100" r="60" fill="none" stroke="#444" strokeWidth="1" strokeDasharray="4 4" />
                <circle cx="100" cy="100" r="30" fill="none" stroke="#444" strokeWidth="1" strokeDasharray="4 4" />
                <line x1="100" y1="10" x2="100" y2="190" stroke="#444" strokeWidth="1" />
                <line x1="10" y1="100" x2="190" y2="100" stroke="#444" strokeWidth="1" />

                {/* Satellites */}
                {data.satellites.map((s, i) => {
                    const r = (90 - s.el) * (90/90); // Scale 90 deg -> 90 units
                    const theta = (s.az - 90) * (Math.PI / 180);
                    const x = 100 + r * Math.cos(theta);
                    const y = 100 + r * Math.sin(theta);
                    return (
                        <g key={i}>
                            <circle cx={x} cy={y} r="4" fill="#60a5fa" />
                            <text x={x+5} y={y+5} fontSize="8" fill="#aaa">{s.id}</text>
                        </g>
                    );
                })}
             </svg>
            ) : (
                <div className="text-gray-500">
                   {data && data.error ? "No Visible Satellites" : "No Data"}
                </div>
            )}
          </div>
          <p className="text-xs text-center mt-2 text-gray-400">North is Up. Circles at 0°, 30°, 60°, 90° El.</p>
        </div>
      </div>

      <div className="w-full max-w-5xl bg-gray-800 p-6 rounded-lg shadow-lg mb-12">
        <h2 className="text-xl font-semibold mb-4">Residuals Analysis</h2>
        <div className="w-full overflow-x-auto">
            {data && data.satellites ? (
                <div className="flex items-end h-64 space-x-2 pb-4">
                    {data.satellites.map((s, i) => {
                        const maxRes = 10.0; // Assume max residual of 10m for scaling
                        const hPercent = Math.min(Math.abs(s.residual) / maxRes * 100, 100);
                        return (
                            <div key={i} className="flex flex-col items-center flex-1">
                                <div className="w-full bg-gray-700 h-full relative group">
                                    <div
                                        className={`absolute bottom-0 left-0 right-0 ${s.residual > 0 ? 'bg-green-500' : 'bg-red-500'}`}
                                        style={{ height: `${hPercent}%` }}
                                    ></div>
                                </div>
                                <span className="text-xs mt-1 text-gray-400 rotate-45 origin-left">{s.id}</span>
                                <span className="text-[10px] mt-4 text-gray-500">{s.residual.toFixed(2)}</span>
                            </div>
                        );
                    })}
                </div>
            ) : (
                <div className="flex items-center justify-center h-64 text-gray-500">No Data</div>
            )}
        </div>
      </div>
    </main>
  );
}
