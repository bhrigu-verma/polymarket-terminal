"use client";

import { motion } from "framer-motion";
import { Newspaper, TrendingUp, AlertCircle } from "lucide-react";
import { useLiveNews } from "@/hooks/useAlphaApi";
import { cn } from "@/lib/utils";
import { formatDistanceToNow } from "date-fns";

export function LiveNewsFeed({ maxItems = 10 }: { maxItems?: number }) {
    const { data, isLoading, isError } = useLiveNews(maxItems);

    if (isLoading) {
        return (
            <div className="space-y-2">
                {[...Array(5)].map((_, i) => (
                    <div key={i} className="h-16 bg-terminal-surface/50 animate-pulse rounded-lg" />
                ))}
            </div>
        );
    }

    if (isError || !data) {
        return (
            <div className="flex items-center justify-center py-8 text-gray-400">
                <AlertCircle className="w-5 h-5 mr-2" />
                Failed to load news feed
            </div>
        );
    }

    const getImpactColor = (impact: string) => {
        switch (impact.toLowerCase()) {
            case "high":
                return "text-red-400 bg-red-400/10";
            case "medium":
                return "text-yellow-400 bg-yellow-400/10";
            default:
                return "text-gray-400 bg-gray-400/10";
        }
    };

    return (
        <div className="space-y-2">
            {data.items.map((item, index) => (
                <motion.div
                    key={item.id}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: index * 0.05 }}
                    className="flex items-center gap-3 p-3 bg-terminal-surface border border-terminal-border rounded-lg hover:border-accent/50 transition-colors"
                >
                    <div className="flex-shrink-0">
                        <Newspaper className="w-4 h-4 text-accent" />
                    </div>

                    <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2 mb-1">
                            <span
                                className={cn(
                                    "text-xs px-2 py-0.5 rounded-full font-medium",
                                    getImpactColor(item.impact)
                                )}
                            >
                                {item.impact}
                            </span>
                            <span className="text-xs text-gray-500">{item.source}</span>
                        </div>
                        <p className="text-sm font-medium truncate">{item.headline}</p>
                        <div className="flex items-center gap-3 mt-1 text-xs text-gray-400">
                            <span>{item.time}</span>
                            {item.actual && <span>Actual: {item.actual}</span>}
                            {item.forecast && <span>Forecast: {item.forecast}</span>}
                        </div>
                    </div>

                    <div className="flex-shrink-0 text-xs text-gray-500">
                        {formatDistanceToNow(new Date(item.timestamp), { addSuffix: true })}
                    </div>
                </motion.div>
            ))}

            {data.items.length === 0 && (
                <div className="text-center py-8 text-gray-400">
                    <Newspaper className="w-8 h-8 mx-auto mb-2 opacity-50" />
                    <p className="text-sm">No news items yet</p>
                </div>
            )}
        </div>
    );
}
