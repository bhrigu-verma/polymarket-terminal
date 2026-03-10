"use client";

import { motion } from "framer-motion";
import { ArrowUpRight, ArrowDownRight, Activity, Percent, ExternalLink } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { formatDistanceToNow } from "date-fns";

interface SignalCardProps {
    signal: {
        id: number;
        market_id: string;
        market_question: string;
        headline: string;
        impact_direction: "bullish" | "bearish" | "neutral";
        impact_magnitude: number;
        confidence: number;
        created_at: string;
        suggested_action: string;
    };
}

export function SignalCard({ signal }: SignalCardProps) {
    const isBullish = signal.impact_direction === "bullish";
    const isNeutral = signal.impact_direction === "neutral";

    return (
        <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            className="group"
        >
            <Card className="bg-terminal-card border-terminal-border hover:border-terminal-border-active transition-colors">
                <CardHeader className="pb-2">
                    <div className="flex justify-between items-start gap-4">
                        <div className="space-y-1">
                            <div className="flex items-center gap-2">
                                <Badge
                                    variant={isBullish ? "default" : isNeutral ? "secondary" : "destructive"}
                                    className={`capitalize ${isBullish ? "bg-green-500/10 text-green-500 hover:bg-green-500/20" : isNeutral ? "bg-gray-500/10 text-gray-400 hover:bg-gray-500/20" : "bg-red-500/10 text-red-500 hover:bg-red-500/20"}`}
                                >
                                    {signal.impact_direction} Impact
                                </Badge>
                                <span className="text-xs text-muted-foreground flex items-center gap-1">
                                    <Activity className="w-3 h-3" />
                                    {(signal.confidence * 100).toFixed(0)}% Confidence
                                </span>
                            </div>
                            <CardTitle className="text-base font-medium line-clamp-2">
                                {signal.market_question}
                            </CardTitle>
                        </div>
                        <Button size="icon" variant="ghost" className="h-8 w-8 text-muted-foreground opacity-50 group-hover:opacity-100 transition-opacity">
                            <ExternalLink className="h-4 w-4" />
                        </Button>
                    </div>
                </CardHeader>
                <CardContent>
                    <div className="space-y-4">
                        <div className="space-y-2">
                            <div className="flex items-start gap-2 text-sm text-muted-foreground bg-muted/30 p-2 rounded">
                                <div className="min-w-[4px] h-full bg-accent rounded-full mr-1" />
                                <p className="line-clamp-2 italic">"{signal.headline}"</p>
                            </div>
                        </div>

                        <div className="flex items-center justify-between pt-2 border-t border-border/50">
                            <div className="flex flex-col">
                                <span className="text-xs text-muted-foreground">Suggested Action</span>
                                <span className={`text-sm font-bold flex items-center gap-1 ${signal.suggested_action.includes('buy') ? 'text-green-500' : 'text-red-500'}`}>
                                    {signal.suggested_action.replace('_', ' ').toUpperCase()}
                                    {signal.suggested_action.includes('buy') ? <ArrowUpRight className="h-3 w-3" /> : <ArrowDownRight className="h-3 w-3" />}
                                </span>
                            </div>

                            <div className="text-right">
                                <span className="text-xs text-muted-foreground block">Signal Time</span>
                                <span className="text-xs font-mono">
                                    {formatDistanceToNow(new Date(signal.created_at), { addSuffix: true })}
                                </span>
                            </div>
                        </div>

                        <Button className="w-full bg-accent hover:bg-accent/90 text-white font-medium">
                            Execute Trade
                        </Button>
                    </div>
                </CardContent>
            </Card>
        </motion.div>
    );
}
