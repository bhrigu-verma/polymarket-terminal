"use client";

import { motion } from "framer-motion";
import { Wallet, TrendingUp, TrendingDown, ArrowUpRight, ArrowDownRight, PieChart, Activity } from "lucide-react";
import { cn, formatCurrency, formatPercent } from "@/lib/utils";

const mockPositions = [
  { id: "1", market: "BTC reaches $100K by 2025", outcome: "yes", shares: 500, avgPrice: 0.65, currentPrice: 0.72, totalCost: 325, currentValue: 360, pnl: 35, pnlPct: 0.107 },
  { id: "2", market: "Fed cuts rates Q1 2025", outcome: "yes", shares: 1000, avgPrice: 0.60, currentPrice: 0.68, totalCost: 600, currentValue: 680, pnl: 80, pnlPct: 0.133 },
  { id: "3", market: "Trump wins 2024", outcome: "yes", shares: 250, avgPrice: 0.55, currentPrice: 0.65, totalCost: 137.5, currentValue: 162.5, pnl: 25, pnlPct: 0.181 },
  { id: "4", market: "ETH Flare by March", outcome: "no", shares: 800, avgPrice: 0.45, currentPrice: 0.48, totalCost: 360, currentValue: 416, pnl: 56, pnlPct: 0.155 },
];

const pnlHistory = [
  { date: "Mon", value: 1200 },
  { date: "Tue", value: 1450 },
  { date: "Wed", value: 1300 },
  { date: "Thu", value: 1680 },
  { date: "Fri", value: 1920 },
  { date: "Sat", value: 1850 },
  { date: "Sun", value: 2100 },
];

export default function PortfolioPage() {
  const totalValue = mockPositions.reduce((a, b) => a + b.currentValue, 0);
  const totalCost = mockPositions.reduce((a, b) => a + b.totalCost, 0);
  const totalPnl = totalValue - totalCost;
  const totalPnlPct = (totalPnl / totalCost);

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">Portfolio</h1>
          <p className="text-gray-400 text-sm">Track your positions and P&L</p>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4">
          <div className="flex items-center gap-2 text-gray-400 text-sm">
            <Wallet className="w-4 h-4" />
            Total Value
          </div>
          <p className="text-2xl font-bold mt-1 font-mono-numbers">{formatCurrency(totalValue)}</p>
        </div>
        <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4">
          <div className="flex items-center gap-2 text-gray-400 text-sm">
            <TrendingUp className="w-4 h-4" />
            Total P&L
          </div>
          <p className={cn("text-2xl font-bold mt-1 font-mono-numbers", totalPnl >= 0 ? "text-positive" : "text-negative")}>
            {totalPnl >= 0 ? "+" : ""}{formatCurrency(totalPnl)}
          </p>
        </div>
        <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4">
          <div className="flex items-center gap-2 text-gray-400 text-sm">
            <Activity className="w-4 h-4" />
            Return
          </div>
          <p className={cn("text-2xl font-bold mt-1 font-mono-numbers", totalPnlPct >= 0 ? "text-positive" : "text-negative")}>
            {totalPnlPct >= 0 ? "+" : ""}{formatPercent(totalPnlPct)}
          </p>
        </div>
        <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4">
          <div className="flex items-center gap-2 text-gray-400 text-sm">
            <PieChart className="w-4 h-4" />
            Positions
          </div>
          <p className="text-2xl font-bold mt-1">{mockPositions.length}</p>
        </div>
      </div>

      {/* Main Content */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Positions */}
        <div className="lg:col-span-2 bg-terminal-surface border border-terminal-border rounded-lg overflow-hidden">
          <div className="px-4 py-3 border-b border-terminal-border">
            <h2 className="font-semibold">Open Positions</h2>
          </div>
          <table className="w-full">
            <thead>
              <tr className="text-left text-xs text-gray-400 border-b border-terminal-border">
                <th className="px-4 py-3 font-medium">Market</th>
                <th className="px-4 py-3 font-medium text-right">Shares</th>
                <th className="px-4 py-3 font-medium text-right">Avg Price</th>
                <th className="px-4 py-3 font-medium text-right">Current</th>
                <th className="px-4 py-3 font-medium text-right">P&L</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-terminal-border">
              {mockPositions.map((position, index) => (
                <motion.tr
                  key={position.id}
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  transition={{ delay: index * 0.05 }}
                  className="hover:bg-terminal-hover transition-colors"
                >
                  <td className="px-4 py-3">
                    <div>
                      <p className="font-medium text-sm">{position.market}</p>
                      <span className={cn(
                        "text-xs px-2 py-0.5 rounded",
                        position.outcome === "yes" ? "bg-positive/10 text-positive" : "bg-negative/10 text-negative"
                      )}>
                        {position.outcome.toUpperCase()}
                      </span>
                    </div>
                  </td>
                  <td className="px-4 py-3 text-right font-mono-numbers">{position.shares}</td>
                  <td className="px-4 py-3 text-right font-mono-numbers">{formatPercent(position.avgPrice)}</td>
                  <td className="px-4 py-3 text-right font-mono-numbers">{formatPercent(position.currentPrice)}</td>
                  <td className="px-4 py-3 text-right">
                    <div className={cn("font-mono-numbers font-medium", position.pnl >= 0 ? "text-positive" : "text-negative")}>
                      <div className="flex items-center justify-end gap-1">
                        {position.pnl >= 0 ? <ArrowUpRight className="w-3 h-3" /> : <ArrowDownRight className="w-3 h-3" />}
                        {formatCurrency(position.pnl)}
                      </div>
                      <span className="text-xs">{position.pnlPct >= 0 ? "+" : ""}{formatPercent(position.pnlPct)}</span>
                    </div>
                  </td>
                </motion.tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* P&L Chart */}
        <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4">
          <h2 className="font-semibold mb-4">P&L History</h2>
          <div className="h-48 flex items-end justify-between gap-2">
            {pnlHistory.map((day, i) => (
              <div key={day.date} className="flex-1 flex flex-col items-center gap-2">
                <div
                  className="w-full bg-accent/50 rounded-t hover:bg-accent transition-colors"
                  style={{ height: `${(day.value / 2500) * 100}%` }}
                />
                <span className="text-xs text-gray-500">{day.date}</span>
              </div>
            ))}
          </div>
          <div className="mt-4 pt-4 border-t border-terminal-border">
            <div className="flex items-center justify-between text-sm">
              <span className="text-gray-400">Best Day</span>
              <span className="text-positive font-mono-numbers">+{formatCurrency(Math.max(...pnlHistory.map(d => d.value)) - Math.min(...pnlHistory.map(d => d.value)))}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
