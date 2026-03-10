"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import {
    Zap,
    Search,
    Filter,
    MoreHorizontal,
    ArrowUpRight,
    Newspaper,
    RefreshCw
} from "lucide-react";
import { useNewsSignals, useNewsArticles } from "@/hooks/useQueries";
import { SignalCard } from "@/components/news/SignalCard";
import { NewsArticleCard } from "@/components/news/NewsArticleCard";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
    Select,
    SelectContent,
    SelectItem,
    SelectTrigger,
    SelectValue,
} from "@/components/ui/select";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";

export default function NewsPage() {
    const [activeTab, setActiveTab] = useState("all");
    const [minConfidence, setMinConfidence] = useState(0.6);
    const [searchTerm, setSearchTerm] = useState("");

    const {
        data: signals,
        isLoading: signalsLoading,
        isError: signalsError,
        refetch: refetchSignals
    } = useNewsSignals({
        min_confidence: minConfidence,
        limit: 20
    });

    const {
        data: articles,
        isLoading: articlesLoading,
        isError: articlesError,
        refetch: refetchArticles
    } = useNewsArticles({
        limit: 50
    });

    const filteredSignals = signals?.filter(signal => {
        if (searchTerm && !signal.headline.toLowerCase().includes(searchTerm.toLowerCase()) &&
            !signal.market_question.toLowerCase().includes(searchTerm.toLowerCase())) {
            return false;
        }
        if (activeTab === "bullish" && signal.impact_direction !== "bullish") return false;
        if (activeTab === "bearish" && signal.impact_direction !== "bearish") return false;
        return true;
    });

    return (
        <div className="flex flex-col h-full bg-terminal-bg p-6 space-y-6 overflow-hidden">
            {/* Header */}
            <div className="flex justify-between items-center">
                <div>
                    <h1 className="text-2xl font-bold flex items-center gap-2">
                        <Newspaper className="w-6 h-6 text-accent" />
                        News Intelligence
                    </h1>
                    <p className="text-muted-foreground text-sm">
                        AI-powered news analysis and trade signals
                    </p>
                </div>
                <div className="flex items-center gap-2">
                    <Button variant="outline" size="sm" onClick={() => { refetchSignals(); refetchArticles(); }}>
                        <RefreshCw className="w-4 h-4 mr-2" />
                        Refresh
                    </Button>
                    <Button className="bg-accent hover:bg-accent/90 text-white">
                        <Zap className="w-4 h-4 mr-2" />
                        Auto-Execute Disabled
                    </Button>
                </div>
            </div>

            <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 h-full overflow-hidden">
                {/* Left Column: Signals (2/3 width) */}
                <div className="lg:col-span-2 flex flex-col space-y-4 h-full overflow-hidden">
                    <div className="flex items-center justify-between gap-4 bg-terminal-card p-3 rounded-lg border border-terminal-border">
                        <div className="flex items-center gap-2 flex-1">
                            <Search className="w-4 h-4 text-muted-foreground" />
                            <Input
                                placeholder="Search signals..."
                                value={searchTerm}
                                onChange={(e) => setSearchTerm(e.target.value)}
                                className="bg-transparent border-none focus-visible:ring-0 h-8 placeholder:text-muted-foreground/50"
                            />
                        </div>
                        <div className="flex items-center gap-2">
                            <Select value={String(minConfidence)} onValueChange={(v) => setMinConfidence(Number(v))}>
                                <SelectTrigger className="w-[140px] h-8 text-sm">
                                    <SelectValue placeholder="Confidence" />
                                </SelectTrigger>
                                <SelectContent>
                                    <SelectItem value="0">All Confidence</SelectItem>
                                    <SelectItem value="0.5">Min 50%</SelectItem>
                                    <SelectItem value="0.7">Min 70%</SelectItem>
                                    <SelectItem value="0.8">Min 80%</SelectItem>
                                    <SelectItem value="0.9">Min 90%</SelectItem>
                                </SelectContent>
                            </Select>

                            <Tabs value={activeTab} onValueChange={setActiveTab} className="h-8">
                                <TabsList className="h-8">
                                    <TabsTrigger value="all" className="text-xs px-3">All</TabsTrigger>
                                    <TabsTrigger value="bullish" className="text-xs px-3">Bullish</TabsTrigger>
                                    <TabsTrigger value="bearish" className="text-xs px-3">Bearish</TabsTrigger>
                                </TabsList>
                            </Tabs>
                        </div>
                    </div>

                    <div className="flex-1 overflow-y-auto pr-2 custom-scrollbar">
                        {signalsLoading ? (
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                                {[1, 2, 3, 4].map((i) => (
                                    <Skeleton key={i} className="h-48 w-full rounded-xl bg-muted/20" />
                                ))}
                            </div>
                        ) : signalsError ? (
                            <div className="flex flex-col items-center justify-center h-full text-muted-foreground">
                                <p>Error loading signals</p>
                                <Button variant="link" onClick={() => refetchSignals()}>Retry</Button>
                            </div>
                        ) : filteredSignals?.length === 0 ? (
                            <div className="flex flex-col items-center justify-center h-full text-muted-foreground bg-muted/5 rounded-lg border-2 border-dashed border-muted p-12">
                                <Zap className="w-12 h-12 mb-4 opacity-20" />
                                <p className="font-medium">No signals found</p>
                                <p className="text-sm opacity-70">Try adjusting filters or checking back later</p>
                            </div>
                        ) : (
                            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 auto-rows-min">
                                {filteredSignals?.map((signal) => (
                                    <SignalCard key={signal.id} signal={signal} />
                                ))}
                            </div>
                        )}
                    </div>
                </div>

                {/* Right Column: News Wire (1/3 width) */}
                <div className="flex flex-col space-y-4 h-full overflow-hidden border-l pl-6 border-terminal-border/50">
                    <div className="flex items-center justify-between pb-2 border-b border-terminal-border">
                        <h2 className="font-semibold flex items-center gap-2">
                            <span className="w-2 h-2 rounded-full bg-green-500 animate-pulse" />
                            Live Wire
                        </h2>
                        <Badge variant="secondary" className="text-xs px-1.5 h-5">
                            {articles?.length || 0} New
                        </Badge>
                    </div>

                    <ScrollArea className="flex-1 pr-4 -mr-4">
                        <div className="space-y-4">
                            {articlesLoading ? (
                                Array.from({ length: 6 }).map((_, i) => (
                                    <Skeleton key={i} className="h-24 w-full rounded bg-muted/20" />
                                ))
                            ) : articlesError ? (
                                <div className="text-center py-8 text-muted-foreground text-sm">
                                    Failed to load news feed.
                                </div>
                            ) : (
                                articles?.map((article) => (
                                    <NewsArticleCard key={article.id} article={article} />
                                ))
                            )}
                        </div>
                    </ScrollArea>
                </div>
            </div>
        </div>
    );
}
