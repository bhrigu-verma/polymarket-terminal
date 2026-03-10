"use client";

import { Zap, TrendingUp, AlertCircle } from "lucide-react";
import { ArbitragePanel } from "@/components/alpha/ArbitragePanel";
import { useArbitrageOpportunities } from "@/hooks/useAlphaApi";

export default function ArbitragePage() {
  const { data } = useArbitrageOpportunities(0, 100); // Show all opportunities

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2">
            <Zap className="w-6 h-6 text-accent" />
            Arbitrage Scanner
          </h1>
          <p className="text-gray-400 text-sm">
            Vacuum detection and cross-exchange opportunities
          </p>
        </div>
        <div className="flex items-center gap-4">
          <div className="text-right">
            <div className="text-xs text-gray-400">Scan #{data?.scan_count || 0}</div>
            <div className="text-xs text-gray-500">
              {data?.last_scan ? new Date(data.last_scan).toLocaleTimeString() : "Waiting..."}
            </div>
          </div>
          <div className="flex items-center gap-2 px-3 py-1.5 bg-positive/10 border border-positive/20 rounded-lg">
            <div className="w-2 h-2 rounded-full bg-positive animate-pulse" />
            <span className="text-sm text-positive font-medium">SCANNING</span>
          </div>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4">
          <div className="text-gray-400 text-sm mb-1">Total Opportunities</div>
          <div className="text-2xl font-bold font-mono">
            {data?.opportunities.length || 0}
          </div>
        </div>
        <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4">
          <div className="text-gray-400 text-sm mb-1">Best Profit</div>
          <div className="text-2xl font-bold font-mono text-positive">
            +{data?.opportunities[0]?.expected_profit_pct.toFixed(1) || "0.0"}%
          </div>
        </div>
        <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4">
          <div className="text-gray-400 text-sm mb-1">Vacuum Gaps</div>
          <div className="text-2xl font-bold font-mono">
            {data?.opportunities.filter(o => o.type === "IMPLICATION_GAP").length || 0}
          </div>
        </div>
        <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4">
          <div className="text-gray-400 text-sm mb-1">Cross-Exchange</div>
          <div className="text-2xl font-bold font-mono">
            {data?.opportunities.filter(o => o.type === "CROSS_EXCHANGE").length || 0}
          </div>
        </div>
      </div>

      {/* Info Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="bg-blue-500/5 border border-blue-500/20 rounded-lg p-4">
          <div className="flex items-start gap-3">
            <TrendingUp className="w-5 h-5 text-blue-400 mt-0.5" />
            <div>
              <h3 className="font-semibold text-blue-400 mb-1">Vacuum Arbitrage</h3>
              <p className="text-sm text-gray-400">
                Detects logic gaps between related markets. If "BTC &gt; $150K" is at 2.5% but "BTC &gt; $85K" is at 0.5%, that's a guaranteed profit.
              </p>
            </div>
          </div>
        </div>
        <div className="bg-purple-500/5 border border-purple-500/20 rounded-lg p-4">
          <div className="flex items-start gap-3">
            <AlertCircle className="w-5 h-5 text-purple-400 mt-0.5" />
            <div>
              <h3 className="font-semibold text-purple-400 mb-1">Cross-Exchange</h3>
              <p className="text-sm text-gray-400">
                Compares prices across Polymarket and Kalshi. Buy YES on one exchange, buy NO on the other, lock in the spread.
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Opportunities List */}
      <div className="bg-terminal-surface border border-terminal-border rounded-lg p-6">
        <h2 className="text-lg font-semibold mb-4">All Opportunities</h2>
        <ArbitragePanel minProfit={0} limit={100} />
      </div>
    </div>
  );
}
