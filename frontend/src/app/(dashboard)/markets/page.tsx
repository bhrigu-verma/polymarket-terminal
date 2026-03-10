"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import { TrendingUp, TrendingDown, ExternalLink, Filter } from "lucide-react";
import { cn, formatPercent, formatCompactNumber } from "@/lib/utils";

// Mock market data
const mockMarkets = [
  { id: "1", question: "Will BTC reach $100K by end of 2025?", platform: "Polymarket", yes: 0.72, no: 0.28, volume_24h: 4200000, liquidity: 8500000, change_24h: 0.12 },
  { id: "2", question: "Will Trump win the 2024 election?", platform: "Polymarket", yes: 0.65, no: 0.35, volume_24h: 8900000, liquidity: 15000000, change_24h: 0.08 },
  { id: "3", question: "Fed cuts rates in Q1 2025?", platform: "Kalshi", yes: 0.68, no: 0.32, volume_24h: 2100000, liquidity: 4200000, change_24h: 0.05 },
  { id: "4", question: "Will AI pass Turing test by 2026?", platform: "Polymarket", yes: 0.45, no: 0.55, volume_24h: 450000, liquidity: 920000, change_24h: -0.03 },
  { id: "5", question: "ETH Flare token launch in 2025?", platform: "Kalshi", yes: 0.52, no: 0.48, volume_24h: 1200000, liquidity: 2100000, change_24h: 0.02 },
  { id: "6", question: "Bitcoin above $150K in 2025?", platform: "Polymarket", yes: 0.38, no: 0.62, volume_24h: 680000, liquidity: 1400000, change_24h: 0.15 },
  { id: "7", question: "Will SpaceX go public by 2026?", platform: "Polymarket", yes: 0.32, no: 0.68, volume_24h: 320000, liquidity: 680000, change_24h: -0.05 },
  { id: "8", question: "Major crypto regulation bill passes 2025?", platform: "Kalshi", yes: 0.78, no: 0.22, volume_24h: 950000, liquidity: 1800000, change_24h: 0.10 },
];

export default function MarketsPage() {
  const [selectedPlatform, setSelectedPlatform] = useState<string | null>(null);
  const [sortBy, setSortBy] = useState<"volume" | "change">("volume");

  const filteredMarkets = mockMarkets
    .filter(m => !selectedPlatform || m.platform.toLowerCase() === selectedPlatform)
    .sort((a, b) => sortBy === "volume" ? b.volume_24h - a.volume_24h : b.change_24h - a.change_24h);

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Markets</h1>
          <p className="text-gray-400 text-sm">Browse and analyze prediction markets</p>
        </div>
        <div className="flex items-center gap-2">
          <button className="flex items-center gap-2 px-3 py-2 bg-terminal-surface border border-terminal-border rounded-lg text-sm hover:bg-terminal-hover transition-colors">
            <Filter className="w-4 h-4" />
            Filter
          </button>
        </div>
      </div>

      {/* Platform Filter */}
      <div className="flex items-center gap-2">
        <button
          onClick={() => setSelectedPlatform(null)}
          className={cn(
            "px-4 py-2 rounded-lg text-sm font-medium transition-colors",
            !selectedPlatform
              ? "bg-accent text-white"
              : "bg-terminal-surface border border-terminal-border hover:bg-terminal-hover"
          )}
        >
          All
        </button>
        <button
          onClick={() => setSelectedPlatform("polymarket")}
          className={cn(
            "px-4 py-2 rounded-lg text-sm font-medium transition-colors",
            selectedPlatform === "polymarket"
              ? "bg-accent text-white"
              : "bg-terminal-surface border border-terminal-border hover:bg-terminal-hover"
          )}
        >
          Polymarket
        </button>
        <button
          onClick={() => setSelectedPlatform("kalshi")}
          className={cn(
            "px-4 py-2 rounded-lg text-sm font-medium transition-colors",
            selectedPlatform === "kalshi"
              ? "bg-accent text-white"
              : "bg-terminal-surface border border-terminal-border hover:bg-terminal-hover"
          )}
        >
          Kalshi
        </button>
        <div className="flex-1" />
        <select
          value={sortBy}
          onChange={(e) => setSortBy(e.target.value as "volume" | "change")}
          className="px-3 py-2 bg-terminal-surface border border-terminal-border rounded-lg text-sm"
        >
          <option value="volume">Sort by Volume</option>
          <option value="change">Sort by 24h Change</option>
        </select>
      </div>

      {/* Markets Table */}
      <div className="bg-terminal-surface border border-terminal-border rounded-lg overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="text-left text-xs text-gray-400 border-b border-terminal-border bg-terminal-elevated">
                <th className="px-4 py-3 font-medium">Market</th>
                <th className="px-4 py-3 font-medium">Platform</th>
                <th className="px-4 py-3 font-medium text-right">Yes</th>
                <th className="px-4 py-3 font-medium text-right">No</th>
                <th className="px-4 py-3 font-medium text-right">Volume (24h)</th>
                <th className="px-4 py-3 font-medium text-right">Liquidity</th>
                <th className="px-4 py-3 font-medium text-right">24h</th>
                <th className="px-4 py-3 font-medium"></th>
              </tr>
            </thead>
            <tbody className="divide-y divide-terminal-border">
              {filteredMarkets.map((market, index) => (
                <motion.tr
                  key={market.id}
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ delay: index * 0.05 }}
                  className="hover:bg-terminal-hover transition-colors cursor-pointer"
                >
                  <td className="px-4 py-3">
                    <p className="font-medium text-sm max-w-md truncate">{market.question}</p>
                  </td>
                  <td className="px-4 py-3">
                    <span className={cn(
                      "px-2 py-1 rounded text-xs font-medium",
                      market.platform === "Polymarket" ? "bg-accent/10 text-accent" : "bg-purple-500/10 text-purple-400"
                    )}>
                      {market.platform}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-right">
                    <div className="flex items-center justify-end gap-1">
                      {market.change_24h > 0 ? (
                        <TrendingUp className="w-3 h-3 text-positive" />
                      ) : (
                        <TrendingDown className="w-3 h-3 text-negative" />
                      )}
                      <span className={cn(
                        "font-mono-numbers font-medium",
                        market.yes > 0.5 ? "text-positive" : "text-negative"
                      )}>
                        {formatPercent(market.yes)}
                      </span>
                    </div>
                  </td>
                  <td className="px-4 py-3 text-right font-mono-numbers text-gray-400">
                    {formatPercent(market.no)}
                  </td>
                  <td className="px-4 py-3 text-right font-mono-numbers">
                    ${formatCompactNumber(market.volume_24h)}
                  </td>
                  <td className="px-4 py-3 text-right font-mono-numbers text-gray-400">
                    ${formatCompactNumber(market.liquidity)}
                  </td>
                  <td className="px-4 py-3 text-right">
                    <span className={cn(
                      "font-mono-numbers font-medium",
                      market.change_24h > 0 ? "text-positive" : "text-negative"
                    )}>
                      {market.change_24h > 0 ? "+" : ""}{formatPercent(market.change_24h)}
                    </span>
                  </td>
                  <td className="px-4 py-3">
                    <button className="p-1 rounded hover:bg-terminal-border transition-colors">
                      <ExternalLink className="w-4 h-4 text-gray-400" />
                    </button>
                  </td>
                </motion.tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4">
          <p className="text-gray-400 text-sm">Total Markets</p>
          <p className="text-2xl font-bold mt-1">{mockMarkets.length}</p>
        </div>
        <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4">
          <p className="text-gray-400 text-sm">24h Volume</p>
          <p className="text-2xl font-bold mt-1 font-mono-numbers">${formatCompactNumber(mockMarkets.reduce((a, b) => a + b.volume_24h, 0))}</p>
        </div>
        <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4">
          <p className="text-gray-400 text-sm">Active Traders</p>
          <p className="text-2xl font-bold mt-1">2,847</p>
        </div>
      </div>
    </div>
  );
}
