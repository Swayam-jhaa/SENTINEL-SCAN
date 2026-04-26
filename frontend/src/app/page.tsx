"use client";

import dynamic from "next/dynamic";
const CyberScene = dynamic(() => import("@/components/CyberScene"), { ssr: false });
import { useState } from "react";
import { Terminal, ShieldAlert, Globe, Activity, Loader2 } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

export default function Home() {
  const [target, setTarget] = useState("");
  const [isScanning, setIsScanning] = useState(false);
  const [results, setResults] = useState<any>(null);

  const handleScan = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!target) return;
    setIsScanning(true);
    setResults(null);
    
    // Call our actual FastAPI backend
    try {
      const resp = await fetch("http://localhost:8000/api/scan", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ domain: target })
      });
      if (resp.ok) {
        // Poll for results after starting scan
        setTimeout(async () => {
          const res = await fetch("http://localhost:8000/api/results");
          const data = await res.json();
          setResults({
            assets: data.assets.length,
            vulns: data.vulnerabilities
          });
          setIsScanning(false);
        }, 3000);
      }
    } catch (e) {
      console.error(e);
      setIsScanning(false);
    }
  };

  return (
    <main className="min-h-screen relative font-mono text-slate-300 selection:bg-[#00ffcc] selection:text-black">
      <CyberScene />
      
      <div className="relative z-10 flex flex-col items-center justify-center min-h-screen p-6">
        <motion.div 
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.8, ease: "easeOut" }}
          className="w-full max-w-4xl"
        >
          <div className="text-center mb-12">
            <h1 className="text-5xl md:text-7xl font-bold tracking-tighter text-white mb-4 drop-shadow-[0_0_15px_rgba(0,255,204,0.3)]">
              SENTINEL<span className="text-[#00ffcc]">_SCAN</span>
            </h1>
            <p className="text-slate-400 text-lg md:text-xl max-w-xl mx-auto">
              Automated Attack Surface Management & Vulnerability Discovery.
            </p>
          </div>

          <form onSubmit={handleScan} className="relative group mb-12">
            <div className="absolute -inset-1 bg-gradient-to-r from-[#00ffcc] to-blue-600 rounded-lg blur opacity-20 group-hover:opacity-40 transition duration-1000 group-hover:duration-200" />
            <div className="relative flex items-center bg-[#0a0a0f]/80 backdrop-blur-xl border border-[#1a1a24] rounded-lg p-2">
              <Terminal suppressHydrationWarning className="w-6 h-6 text-slate-500 ml-3" />
              <input 
                type="text" 
                value={target}
                onChange={(e) => setTarget(e.target.value)}
                placeholder="Enter target domain (e.g., example.com)"
                className="w-full bg-transparent border-none outline-none text-white px-4 py-3 placeholder-slate-600 font-mono text-lg"
                disabled={isScanning}
              />
              <button 
                type="submit"
                disabled={isScanning || !target}
                className="px-6 py-3 bg-[#00ffcc]/10 hover:bg-[#00ffcc]/20 text-[#00ffcc] border border-[#00ffcc]/30 rounded transition-all duration-300 disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2 uppercase tracking-wider text-sm font-bold"
              >
                {isScanning ? <Loader2 suppressHydrationWarning className="w-4 h-4 animate-spin" /> : <Activity suppressHydrationWarning className="w-4 h-4" />}
                {isScanning ? "Scanning..." : "Initialize"}
              </button>
            </div>
          </form>

          <AnimatePresence>
            {results && (
              <motion.div 
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: "auto" }}
                exit={{ opacity: 0, height: 0 }}
                className="grid grid-cols-1 md:grid-cols-2 gap-6"
              >
                <div className="bg-[#0a0a0f]/80 backdrop-blur-xl border border-[#1a1a24] p-6 rounded-lg shadow-[0_0_30px_rgba(0,0,0,0.5)]">
                  <div className="flex items-center gap-3 text-[#00ffcc] mb-4">
                    <Globe suppressHydrationWarning className="w-5 h-5" />
                    <h3 className="font-bold uppercase tracking-wider">Attack Surface</h3>
                  </div>
                  <div className="text-5xl font-light text-white">{results.assets}</div>
                  <div className="text-sm text-slate-500 mt-2">Live Subdomains Discovered</div>
                </div>

                <div className="bg-[#0a0a0f]/80 backdrop-blur-xl border border-[#1a1a24] p-6 rounded-lg shadow-[0_0_30px_rgba(0,0,0,0.5)]">
                  <div className="flex items-center gap-3 text-[#ff0055] mb-4">
                    <ShieldAlert suppressHydrationWarning className="w-5 h-5" />
                    <h3 className="font-bold uppercase tracking-wider">Vulnerabilities</h3>
                  </div>
                  {results.vulns.length === 0 ? (
                    <div className="text-slate-500 italic mt-4">No vulnerabilities detected.</div>
                  ) : (
                    <div className="space-y-4 max-h-[300px] overflow-y-auto pr-2 custom-scrollbar">
                      {results.vulns.map((v: any, i: number) => (
                        <div key={i} className="flex items-start gap-3 border-b border-[#1a1a24] pb-4 last:border-0">
                          <span className={`text-[10px] uppercase tracking-wider px-2 py-1 rounded border mt-1 ${v.severity === 'High' || v.severity === 'Critical' ? 'text-[#ff0055] border-[#ff0055]/30 bg-[#ff0055]/10' : 'text-amber-500 border-amber-500/30 bg-amber-500/10'}`}>
                            {v.severity}
                          </span>
                          <div>
                            <div className="text-sm font-bold text-slate-200">{v.vuln_type}</div>
                            <div className="text-xs text-slate-500 font-mono mt-1">{v.details}</div>
                            <div className="text-[10px] text-slate-600 mt-1 uppercase">{v.domain}</div>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              </motion.div>
            )}
          </AnimatePresence>

        </motion.div>
      </div>
    </main>
  );
}
