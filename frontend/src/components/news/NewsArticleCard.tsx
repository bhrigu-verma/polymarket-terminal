"use client";

import { motion } from "framer-motion";
import { Clock, Globe, ExternalLink, Hash } from "lucide-react";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { formatDistanceToNow } from "date-fns";

interface NewsArticleProps {
    article: {
        id: number;
        source: string;
        title: string;
        summary: string;
        published_at: string;
        url: string;
    };
}

export function NewsArticleCard({ article }: NewsArticleProps) {
    return (
        <motion.div
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            layout
        >
            <Card className="hover:bg-accent/5 transition-colors border-l-4 border-l-transparent hover:border-l-accent">
                <CardHeader className="py-3 px-4 pb-0">
                    <div className="flex justify-between items-start gap-2">
                        <Badge variant="outline" className="text-xs font-mono uppercase tracking-wide opacity-70">
                            {article.source}
                        </Badge>
                        <span className="text-xs text-muted-foreground whitespace-nowrap flex items-center gap-1">
                            <Clock className="w-3 h-3" />
                            {formatDistanceToNow(new Date(article.published_at), { addSuffix: true })}
                        </span>
                    </div>
                    <CardTitle className="text-sm font-semibold leading-tight pt-1 line-clamp-2">
                        <a href={article.url} target="_blank" rel="noopener noreferrer" className="hover:underline decoration-accent underline-offset-2">
                            {article.title}
                        </a>
                    </CardTitle>
                </CardHeader>
                <CardContent className="py-2 px-4 pb-4">
                    <p className="text-xs text-muted-foreground line-clamp-3">
                        {article.summary}
                    </p>
                    <div className="flex justify-end mt-2">
                        <Button variant="ghost" size="sm" className="h-6 text-xs px-2" asChild>
                            <a href={article.url} target="_blank" rel="noopener noreferrer">
                                Original source <ExternalLink className="ml-1 w-3 h-3" />
                            </a>
                        </Button>
                    </div>
                </CardContent>
            </Card>
        </motion.div>
    );
}
