"use client";

import { motion } from "framer-motion";
import { Zap, TrendingUp, AlertTriangle } from "lucide-react";
import { useArbitrageOpportunities } from "@/hooks/useAlphaApi";
import { cn } from "@/lib/utils";
import { formatDistanceToNow } from "date-fns";

export function ArbitragePanel({ minProfit = 2.0, limit = 10 }: { minProfit?: number; limit?: number }) {
    const { data, isLoading, isError } = useArbitrageOpportunities(minProfit, limit);

    if (isLoading) {
        return (
            <div className="space-y-3">
                {[...Array(3)].map((_, i) => (
                    <div key={i} className="h-20 bg-terminal-surface/50 animate-pulse rounded-lg" />
                ))}
            </div>
        );
    }

    if (isError || !data) {
        return (
            <div className="flex items-center justify-center py-8 text-gray-400">
                <AlertTriangle className="w-5 h-5 mr-2" />
                Failed to load arbitrage opportunities
            </div>
        );
    }

    return (
        <div className="space-y-3">
            <div className="flex items-center justify-between text-sm text-gray-400 mb-2">
                <span>
                    {data.opportunities.length} opportunities found
                </span>
                <span>
                    Scan #{data.scan_count}
                </span>
            </div>

            {data.opportunities.map((opp, index) => (
                <motion.div
                    key={`${opp.type}-${index}`}
                    initial={{ opacity: 0, y: 20 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: index * 0.1 }}
                    className="p-4 bg-terminal-surface border border-terminal-border rounded-lg hover:border-positive/50 transition-colors"
                >
                    <div className="flex items-start justify-between gap-3">
                        <div className="flex items-start gap-3 flex-1 min-w-0">
                            <div className="w-10 h-10 rounded-lg bg-positive/10 flex items-center justify-center flex-shrink-0">
                                <Zap className="w-5 h-5 text-positive" />
                            </div>

                            <div className="flex-1 min-w-0">
                                <div className="flex items-center gap-2 mb-1">
                                    <span className="text-xs px-2 py-0.5 rounded-full bg-purple-500/10 text-purple-400 font-medium">
                                        {opp.type === "IMPLICATION_GAP" ? "VACUUM" : opp.type}
                                    </span>
                                    <span className="text-xs text-gray-500">
                                        {formatDistanceToNow(new Date(opp.detected_at), { addSuffix: true })}
                                    </span>
                                </div>

                                {opp.type === "IMPLICATION_GAP" ? (
                                    <>
                                        <p className="text-sm font-medium mb-1 line-clamp-2">
                                            {opp.market_a_question}
                                        </p>
                                        <p className="text-xs text-gray-400 line-clamp-1">
                                            vs. {opp.market_b_question}
                                        </p>
                                        {opp.description && (
                                            <p className="text-xs text-gray-500 mt-1 line-clamp-2">
                                                {opp.description}
                                            </p>
                                        )}
                                    </>
                                ) : (
                                    <p className="text-sm font-medium line-clamp-2">
                                        {opp.market_question || "Cross-exchange arbitrage"}
                                    </p>
                                )}

                                {opp.signal && (
                                    <div className="mt-2 text-xs">
                                        <span className="text-gray-400">Signal: </span>
                                        <span className={cn(
                                            "font-medium",
                                            opp.signal.includes("BUY") ? "text-positive" : "text-negative"
                                        )}>
                                            {opp.signal}
                                        </span>
                                    </div>
                                )}
                            </div>
                        </div>

                        <div className="text-right flex-shrink-0">
                            <div className="text-2xl font-bold font-mono text-positive">
                                +{opp.expected_profit_pct.toFixed(1)}%
                            </div>
                            {opp.gap && (
                                <div className="text-xs text-gray-400 mt-1">
                                    Gap: {(opp.gap * 100).toFixed(1)}%
                                </div>
                            )}
                            {opp.confidence && (
                                <div className="text-xs text-gray-400">
                                    Confidence: {opp.confidence}%
                                </div>
                            )}
                        </div>
                    </div>
                </motion.div>
            ))}

            {data.opportunities.length === 0 && (
                <div className="text-center py-8 text-gray-400">
                    <TrendingUp className="w-8 h-8 mx-auto mb-2 opacity-50" />
                    <p className="text-sm">No arbitrage opportunities detected</p>
                    <p className="text-xs mt-1">Check back in 30 seconds</p>
                </div>
            )}
        </div>
    );
}
