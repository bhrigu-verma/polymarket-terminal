"use client";

import { motion } from "framer-motion";
import { Fish as Whale, TrendingUp, AlertCircle, ArrowRight } from "lucide-react";
import { useWhaleActivity, useWhaleSignals } from "@/hooks/useAlphaApi";
import { cn } from "@/lib/utils";
import { formatDistanceToNow } from "date-fns";

export function WhaleTracker({ showSignals = true }: { showSignals?: boolean }) {
    const { data: activityData, isLoading: activityLoading, isError: activityError } = useWhaleActivity();
    const { data: signalsData, isLoading: signalsLoading, isError: signalsError } = useWhaleSignals();

    if (activityLoading && signalsLoading) {
        return (
            <div className="space-y-3">
                {[...Array(5)].map((_, i) => (
                    <div key={i} className="h-24 bg-terminal-surface/50 animate-pulse rounded-lg" />
                ))}
            </div>
        );
    }

    if ((activityError && signalsError) || (!activityData && !signalsData)) {
        return (
            <div className="flex items-center justify-center py-8 text-gray-400">
                <AlertCircle className="w-5 h-5 mr-2" />
                Failed to load whale data
            </div>
        );
    }

    const activities = activityData?.activities || [];
    const signals = signalsData?.signals || [];

    return (
        <div className="space-y-6">
            {/* Whale Signals */}
            {showSignals && signals.length > 0 && (
                <div>
                    <h3 className="text-sm font-semibold mb-3 flex items-center gap-2">
                        <TrendingUp className="w-4 h-4 text-accent" />
                        Copy-Trade Signals
                    </h3>
                    <div className="space-y-2">
                        {signals.slice(0, 3).map((signal, index) => (
                            <motion.div
                                key={signal.market_id}
                                initial={{ opacity: 0, x: -20 }}
                                animate={{ opacity: 1, x: 0 }}
                                transition={{ delay: index * 0.05 }}
                                className="p-3 bg-terminal-surface border border-terminal-border rounded-lg hover:border-accent/50 transition-colors"
                            >
                                <div className="flex items-start justify-between gap-3">
                                    <div className="flex-1 min-w-0">
                                        <div className="flex items-center gap-2 mb-2">
                                            <span className={cn(
                                                "text-xs px-2 py-0.5 rounded-full font-medium",
                                                signal.direction === "BUY_YES"
                                                    ? "bg-positive/10 text-positive"
                                                    : signal.direction === "BUY_NO"
                                                        ? "bg-negative/10 text-negative"
                                                        : "bg-gray-400/10 text-gray-400"
                                            )}>
                                                {signal.direction}
                                            </span>
                                            <span className="text-xs text-gray-500">
                                                {signal.whale_count} whales
                                            </span>
                                        </div>
                                        <p className="text-sm font-medium mb-1 line-clamp-2">
                                            {signal.market_question}
                                        </p>
                                        <div className="flex items-center gap-3 text-xs text-gray-400">
                                            <span>Vol: ${(signal.total_whale_volume / 1000).toFixed(0)}K</span>
                                            <span>•</span>
                                            <span>Y: ${(signal.yes_volume / 1000).toFixed(0)}K</span>
                                            <span>N: ${(signal.no_volume / 1000).toFixed(0)}K</span>
                                        </div>
                                    </div>
                                    <div className="text-right flex-shrink-0">
                                        <div className="text-lg font-bold text-accent">
                                            {signal.confidence}%
                                        </div>
                                        <div className="text-xs text-gray-400">confidence</div>
                                    </div>
                                </div>
                            </motion.div>
                        ))}
                    </div>
                </div>
            )}

            {/* Recent Whale Activity */}
            <div>
                <h3 className="text-sm font-semibold mb-3 flex items-center gap-2">
                    <Whale className="w-4 h-4 text-blue-400" />
                    Recent Activity
                </h3>
                <div className="space-y-2">
                    {activities.slice(0, 10).map((activity, index) => (
                        <motion.div
                            key={`${activity.address}-${activity.market_id}`}
                            initial={{ opacity: 0, x: -20 }}
                            animate={{ opacity: 1, x: 0 }}
                            transition={{ delay: index * 0.03 }}
                            className="p-3 bg-terminal-surface border border-terminal-border rounded-lg hover:border-blue-400/30 transition-colors"
                        >
                            <div className="flex items-start gap-3">
                                <div className="w-8 h-8 rounded-lg bg-blue-400/10 flex items-center justify-center flex-shrink-0">
                                    <Whale className="w-4 h-4 text-blue-400" />
                                </div>

                                <div className="flex-1 min-w-0">
                                    <div className="flex items-center gap-2 mb-1">
                                        <span className="text-xs font-mono text-gray-400">
                                            {activity.name || `${activity.address.slice(0, 6)}...${activity.address.slice(-4)}`}
                                        </span>
                                        <ArrowRight className="w-3 h-3 text-gray-600" />
                                        <span className={cn(
                                            "text-xs px-2 py-0.5 rounded-full font-medium",
                                            activity.side === "Yes"
                                                ? "bg-positive/10 text-positive"
                                                : "bg-negative/10 text-negative"
                                        )}>
                                            {activity.side}
                                        </span>
                                    </div>

                                    <p className="text-sm mb-1 line-clamp-2">
                                        {activity.market_question}
                                    </p>

                                    <div className="flex items-center gap-3 text-xs text-gray-400">
                                        <span className="font-mono font-bold text-accent">
                                            ${(activity.position_value / 1000).toFixed(0)}K
                                        </span>
                                        <span>•</span>
                                        <span>
                                            {formatDistanceToNow(new Date(activity.detected_at), { addSuffix: true })}
                                        </span>
                                    </div>
                                </div>
                            </div>
                        </motion.div>
                    ))}
                </div>
            </div>

            {activities.length === 0 && signals.length === 0 && (
                <div className="text-center py-8 text-gray-400">
                    <Whale className="w-8 h-8 mx-auto mb-2 opacity-50" />
                    <p className="text-sm">No whale activity detected yet</p>
                    <p className="text-xs mt-1">Scan will run every minute</p>
                </div>
            )}
        </div>
    );
}
