"use client";

import { Fish as Whale, Users, TrendingUp } from "lucide-react";
import { WhaleTracker } from "@/components/alpha/WhaleTracker";
import { useWhaleActivity, useWhaleSignals } from "@/hooks/useAlphaApi";

export default function WhalesPage() {
  const { data: activityData } = useWhaleActivity(10000, 100);
  const { data: signalsData } = useWhaleSignals();

  const totalVolume = activityData?.activities.reduce((sum, a) => sum + a.position_value, 0) || 0;
  const uniqueWhales = new Set(activityData?.activities.map(a => a.address) || []).size;

  return (
    <div className="p-6 space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2">
            <Whale className="w-6 h-6 text-blue-400" />
            Whale Intelligence
          </h1>
          <p className="text-gray-400 text-sm">
            Track smart money movements and copy-trade signals
          </p>
        </div>
        <div className="flex items-center gap-2 px-3 py-1.5 bg-blue-400/10 border border-blue-400/20 rounded-lg">
          <div className="w-2 h-2 rounded-full bg-blue-400 animate-pulse" />
          <span className="text-sm text-blue-400 font-medium">TRACKING</span>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4">
          <div className="text-gray-400 text-sm mb-1">Whale Positions</div>
          <div className="text-2xl font-bold font-mono">
            {activityData?.activities.length || 0}
          </div>
        </div>
        <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4">
          <div className="text-gray-400 text-sm mb-1">Unique Whales</div>
          <div className="text-2xl font-bold font-mono text-blue-400">
            {uniqueWhales}
          </div>
        </div>
        <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4">
          <div className="text-gray-400 text-sm mb-1">Total Volume</div>
          <div className="text-2xl font-bold font-mono text-accent">
            ${(totalVolume / 1_000_000).toFixed(1)}M
          </div>
        </div>
        <div className="bg-terminal-surface border border-terminal-border rounded-lg p-4">
          <div className="text-gray-400 text-sm mb-1">Copy Signals</div>
          <div className="text-2xl font-bold font-mono text-positive">
            {signalsData?.signals.length || 0}
          </div>
        </div>
      </div>

      {/* Info Card */}
      <div className="bg-blue-500/5 border border-blue-500/20 rounded-lg p-4">
        <div className="flex items-start gap-3">
          <Users className="w-5 h-5 text-blue-400 mt-0.5" />
          <div>
            <h3 className="font-semibold text-blue-400 mb-1">What is Whale Intelligence?</h3>
            <p className="text-sm text-gray-400">
              We track wallets with $50K+ positions on Polymarket. These "whales" often have insider knowledge or superior analysis.
              When multiple whales align on a market, copy-trade signals are generated with confidence scores.
            </p>
          </div>
        </div>
      </div>

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Copy-Trade Signals */}
        <div className="bg-terminal-surface border border-terminal-border rounded-lg p-6">
          <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <TrendingUp className="w-5 h-5 text-accent" />
            Copy-Trade Signals
          </h2>
          <div className="space-y-3">
            {signalsData?.signals.map((signal) => (
              <div
                key={signal.market_id}
                className="p-4 bg-terminal-bg border border-terminal-border rounded-lg"
              >
                <div className="flex items-start justify-between gap-3 mb-3">
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-2">
                      <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${signal.direction === "BUY_YES"
                          ? "bg-positive/10 text-positive"
                          : signal.direction === "BUY_NO"
                            ? "bg-negative/10 text-negative"
                            : "bg-gray-400/10 text-gray-400"
                        }`}>
                        {signal.direction}
                      </span>
                      <span className="text-xs text-gray-500">
                        {signal.whale_count} whales aligned
                      </span>
                    </div>
                    <p className="text-sm font-medium mb-2">
                      {signal.market_question}
                    </p>
                    <div className="flex items-center gap-3 text-xs text-gray-400">
                      <span>Total: ${(signal.total_whale_volume / 1000).toFixed(0)}K</span>
                      <span>•</span>
                      <span>YES: ${(signal.yes_volume / 1000).toFixed(0)}K</span>
                      <span>•</span>
                      <span>NO: ${(signal.no_volume / 1000).toFixed(0)}K</span>
                    </div>
                  </div>
                  <div className="text-right">
                    <div className="text-2xl font-bold text-accent">
                      {signal.confidence}%
                    </div>
                    <div className="text-xs text-gray-400">confidence</div>
                  </div>
                </div>
              </div>
            )) || (
                <div className="text-center py-8 text-gray-400">
                  <p className="text-sm">No signals yet</p>
                </div>
              )}
          </div>
        </div>

        {/* Recent Activity */}
        <div className="bg-terminal-surface border border-terminal-border rounded-lg p-6">
          <h2 className="text-lg font-semibold mb-4 flex items-center gap-2">
            <Whale className="w-5 h-5 text-blue-400" />
            Recent Activity
          </h2>
          <WhaleTracker showSignals={false} />
        </div>
      </div>
    </div>
  );
}
