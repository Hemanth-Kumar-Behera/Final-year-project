import React, { useState, useEffect, useCallback } from 'react';
import NewsCards from './components/NewsCards';
import Scanner from './components/Scanner';
import { fetchClusteredNews } from './services/api';
import './App.css';

function App() {
  const [clusters, setClusters] = useState([]);
  const [activeCategory, setActiveCategory] = useState("All");
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selectedCluster, setSelectedCluster] = useState(null);

  // OCR STATE
  const [scannedText, setScannedText] = useState("");
  const [isProcessingFile, setIsProcessingFile] = useState(false);

  const loadNews = useCallback(async () => {
    try {
      setError(null);
      const data = await fetchClusteredNews();
      const incoming = data?.clusters || (Array.isArray(data) ? data : []);
      
      if (incoming.length > 0) {
        setClusters(incoming);
        setIsLoading(false);
      }
    } catch (err) {
      setError("Cannot connect to Beast Core (Port 8000)");
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    loadNews();
    const interval = setInterval(loadNews, 5000); 
    return () => clearInterval(interval);
  }, [loadNews]);

  // --- NEW: BACKEND DEPLOYMENT HANDLER ---
  const handleProcessIntel = async () => {
    if (!scannedText) return;
    
    setIsProcessingFile(true);
    try {
      const response = await fetch('http://localhost:8000/api/ingest-manual', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: scannedText })
      });

      if (response.ok) {
        setScannedText(""); // Clear the bar on success
        alert("Intel Deployed. Cluster generation in progress (est. 15s).");
      } else {
        throw new Error("Backend rejection");
      }
    } catch (err) {
      console.error("Inversion Error:", err);
      alert("Failed to send intel to Beast Core.");
    } finally {
      setIsProcessingFile(false);
    }
  };

  const handleUploadStart = () => {
    setIsProcessingFile(true);
    setScannedText(""); 
  };

  const handleScanComplete = (text) => {
    setScannedText(text);
    setIsProcessingFile(false);
  };

  // CATEGORY LOGIC
  const categories = ["All", ...new Set(clusters.map(c => 
    (c.display_type === "Politics" || c.category === "Politics") ? "Politics" : (c.category || "General")
  ))];

  const filteredClusters = activeCategory === "All" 
    ? clusters 
    : clusters.filter(c => {
        const cat = (c.display_type === "Politics" || c.category === "Politics") ? "Politics" : (c.category || "General");
        return cat.toLowerCase() === activeCategory.toLowerCase();
      });

  return (
    <div className="min-h-screen bg-black text-white font-sans">
      
      {/* --- NEW: INTEL DEPLOYMENT BAR --- */}
      {scannedText && (
        <div className="bg-blue-600/20 border-b border-blue-500/30 p-4 sticky top-0 z-[60] backdrop-blur-md flex items-center justify-between animate-in slide-in-from-top duration-300">
          <div className="flex items-center gap-4">
            <div className="w-2 h-2 bg-blue-500 rounded-full animate-ping"></div>
            <p className="text-[10px] font-mono uppercase tracking-widest text-blue-400">
              Intel Extracted: <span className="text-white italic">"{scannedText.substring(0, 60)}..."</span>
            </p>
          </div>
          <div className="flex gap-3">
            <button 
              onClick={handleProcessIntel}
              disabled={isProcessingFile}
              className="bg-blue-600 hover:bg-blue-500 disabled:bg-slate-700 px-5 py-2 rounded text-[10px] font-black uppercase tracking-tighter transition-all"
            >
              {isProcessingFile ? "Deploying..." : "Deploy to Beast Core"}
            </button>
            <button 
              onClick={() => setScannedText("")} 
              className="text-[10px] text-slate-500 hover:text-white uppercase font-bold px-2"
            >
              Clear
            </button>
          </div>
        </div>
      )}

      <header className="sticky top-0 z-50 bg-black/90 backdrop-blur-xl border-b border-white/5 p-6">
        <div className="flex justify-between items-center mb-6">
          <div className="flex items-center gap-3">
            <h1 className="text-2xl font-black tracking-tighter text-blue-500">NEWS-LENS PRO</h1>
            <span className="text-[10px] bg-blue-600 px-2 py-0.5 rounded font-bold uppercase animate-pulse">
              {isProcessingFile ? 'Syncing...' : 'Live Sync'}
            </span>
          </div>
          
          <Scanner 
            onUploadStart={handleUploadStart} 
            onScanComplete={handleScanComplete}
          />
        </div>

        <div className="flex gap-3 overflow-x-auto pb-2 no-scrollbar">
          {categories.map((cat) => (
            <button
              key={cat}
              onClick={() => setActiveCategory(cat)}
              className={`px-5 py-2 rounded-full text-xs font-bold transition-all duration-300 border ${
                activeCategory.toLowerCase() === cat.toLowerCase()
                  ? "bg-blue-600 border-blue-400 shadow-[0_0_15px_rgba(37,99,235,0.4)]"
                  : "bg-slate-900 text-slate-500 border-slate-800 hover:text-white"
              }`}
            >
              {cat.toUpperCase()}
            </button>
          ))}
        </div>
      </header>
      
      <main className="p-6">
        {error && (
          <div className="text-center py-20 bg-red-900/10 rounded-2xl border border-red-900/50">
            <p className="text-red-400 font-mono text-sm uppercase">{error}</p>
          </div>
        )}

        {isLoading && clusters.length === 0 && !error ? (
          <div className="flex flex-col items-center justify-center py-32">
             <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-blue-500 mb-4"></div>
             <p className="text-xs font-mono text-slate-500 uppercase tracking-widest">Syncing Beast Core...</p>
          </div>
        ) : (
          <NewsCards 
            clusters={filteredClusters} 
            onCardClick={(cluster) => setSelectedCluster(cluster)} 
          />
        )}
      </main>

      {/* FULL REPORT MODAL */}
      {selectedCluster && (
        <div className="fixed inset-0 z-[100] flex items-center justify-center p-4 md:p-10 bg-black/80 backdrop-blur-md animate-in fade-in duration-300">
          <div className="bg-slate-900 border border-white/10 w-full max-w-4xl max-h-[90vh] overflow-y-auto rounded-3xl shadow-2xl relative">
            <button 
              onClick={() => setSelectedCluster(null)}
              className="absolute top-6 right-6 text-slate-400 hover:text-white bg-white/5 w-10 h-10 rounded-full flex items-center justify-center"
            >✕</button>

            <div className="p-8 md:p-12">
              <span className="text-blue-500 font-black text-xs tracking-[0.3em] uppercase">Intelligence Report</span>
              <h2 className="text-3xl md:text-4xl font-bold mt-2 mb-6 leading-tight">{selectedCluster.title}</h2>
              
              <div className="grid grid-cols-1 md:grid-cols-3 gap-8 border-t border-white/5 pt-8">
                <div className="md:col-span-2 space-y-6">
                  <section>
                    <h4 className="text-slate-500 font-bold text-[10px] uppercase tracking-widest mb-3">Core Summary</h4>
                    <p className="text-slate-300 text-lg leading-relaxed font-light italic">"{selectedCluster.summary}"</p>
                  </section>
                  <section>
                    <h4 className="text-slate-500 font-bold text-[10px] uppercase tracking-widest mb-3">Key Articles</h4>
                    <div className="space-y-3">
                      {(selectedCluster.articles || []).slice(0, 10).map((art, i) => (
                        <div key={i} className="p-4 bg-white/5 rounded-xl border border-white/5 text-sm text-slate-400">
                          {art.title || art}
                        </div>
                      ))}
                    </div>
                  </section>
                </div>

                <div className="space-y-8">
                  <div className="p-6 bg-blue-600/10 rounded-2xl border border-blue-500/20">
                    <h4 className="text-blue-400 font-bold text-[10px] uppercase tracking-widest mb-4">ML Insights</h4>
                    <div className="space-y-4">
                      <div>
                        <p className="text-[10px] text-slate-500 uppercase">Mood</p>
                        <p className="font-mono text-white">{selectedCluster.mood || 'Neutral'}</p>
                      </div>
                      <div>
                        <p className="text-[10px] text-slate-500 uppercase">Reliability Score</p>
                        <p className="font-mono text-white">{(selectedCluster.sentiment_score * 100 || 85).toFixed(1)}%</p>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;