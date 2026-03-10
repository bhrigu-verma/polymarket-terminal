"use client";

import { motion } from "framer-motion";
import { TrendingUp, Zap, Users, Newspaper } from "lucide-react";
import { LiveNewsFeed } from "@/components/alpha/LiveNewsFeed";
import { ArbitragePanel } from "@/components/alpha/ArbitragePanel";
import { WhaleTracker } from "@/components/alpha/WhaleTracker";
import { useArbitrageOpportunities, useWhaleActivity, useLiveNews } from "@/hooks/useAlphaApi";

export default function DashboardPage() {
  // Fetch real-time stats
  const { data: arbData } = useArbitrageOpportunities(2.0, 10);
  const { data: whaleData } = useWhaleActivity();
  const { data: newsData } = useLiveNews(5);

  const stats = [
    {
      label: "Live News Items",
      value: newsData?.count || 0,
      change: "Real-time",
      positive: true,
      icon: Newspaper,
    },
    {
      label: "Active Arbitrage",
      value: arbData?.opportunities.length || 0,
      change: arbData?.opportunities[0]
        ? `+${arbData.opportunities[0].expected_profit_pct.toFixed(1)}% best`
        : "No opps",
      positive: true,
      icon: Zap,
    },
    {
      label: "Whale Positions",
      value: whaleData?.activities.length || 0,
      change: "Last scan",
      positive: true,
      icon: Users,
    },
    {
      label: "Scanner Status",
      value: "LIVE",
      change: "30s refresh",
      positive: true,
      icon: TrendingUp,
    },
  ];

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold">AlphaTerminal Dashboard</h1>
          <p className="text-gray-400 text-sm">Real-time market intelligence</p>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-2 h-2 rounded-full bg-green-500 animate-pulse" />
          <span className="text-sm text-gray-400">All systems operational</span>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {stats.map((stat, index) => (
          <motion.div
            key={stat.label}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.1 }}
            className="bg-terminal-surface border border-terminal-border rounded-lg p-4"
          >
            <div className="flex items-start justify-between">
              <div>
                <p className="text-gray-400 text-sm">{stat.label}</p>
                <p className="text-2xl font-bold mt-1 font-mono-numbers">{stat.value}</p>
              </div>
              <div className="p-2 rounded-lg bg-positive/10">
                <stat.icon className="w-5 h-5 text-positive" />
              </div>
            </div>
            <div className="flex items-center gap-1 mt-2 text-sm text-gray-400">
              <span>{stat.change}</span>
            </div>
          </motion.div>
        ))}
      </div>

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Arbitrage Opportunities */}
        <div className="lg:col-span-2 bg-terminal-surface border border-terminal-border rounded-lg p-4">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold flex items-center gap-2">
              <Zap className="w-5 h-5 text-accent" />
              Live Arbitrage Opportunities
            </h2>
            <span className="text-xs text-gray-400">
              Auto-refresh: 30s
            </span>
          </div>
          <ArbitragePanel minProfit={2.0} limit={10} />
        </div>

        {/* Whale Activity */}
        <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold flex items-center gap-2">
              <Users className="w-5 h-5 text-blue-400" />
              Whale Intelligence
            </h2>
          </div>
          <WhaleTracker showSignals={true} />
        </div>
      </div>

      {/* News Feed */}
      <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold flex items-center gap-2">
            <Newspaper className="w-5 h-5 text-accent" />
            Live Economic News Wire
          </h2>
          <div className="flex items-center gap-2">
            <div className="w-2 h-2 rounded-full bg-green-500 animate-pulse" />
            <span className="text-xs text-gray-400">ForexFactory</span>
          </div>
        </div>
        <LiveNewsFeed maxItems={10} />
      </div>
    </div>
  );
}
