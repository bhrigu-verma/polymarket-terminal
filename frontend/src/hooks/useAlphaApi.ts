"use client";

import { useQuery, UseQueryResult } from "@tanstack/react-query";
import { useSession } from "next-auth/react";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

// ============ News API ============

export interface NewsItem {
    id: string;
    source: string;
    headline: string;
    impact: string;
    time: string;
    actual: string;
    forecast: string;
    timestamp: string;
}

export interface NewsResponse {
    count: number;
    items: NewsItem[];
}

export function useLiveNews(count: number = 50): UseQueryResult<NewsResponse> {
    // News is public, no auth needed
    return useQuery({
        queryKey: ["news", "live", count],
        queryFn: async () => {
            const res = await fetch(`${API_BASE}/api/v1/alpha/news/live?count=${count}`);
            if (!res.ok) throw new Error("Failed to fetch news");
            return res.json();
        },
        refetchInterval: 10000, // Refetch every 10 seconds
    });
}

// ============ Arbitrage API ============

export interface ArbitrageOpportunity {
    type: string;
    expected_profit_pct: number;
    market_a_question?: string;
    market_b_question?: string;
    market_question?: string;
    description?: string;
    gap?: number;
    signal?: string;
    confidence?: number;
    detected_at: string;
}

export interface ArbitrageResponse {
    opportunities: ArbitrageOpportunity[];
    scan_count: number;
    last_scan: string;
}

export function useArbitrageOpportunities(
    minProfit: number = 2.0,
    limit: number = 20
): UseQueryResult<ArbitrageResponse> {
    const { data: session } = useSession();
    const token = session?.accessToken;

    return useQuery({
        queryKey: ["arbitrage", "opportunities", minProfit, limit, token],
        queryFn: async () => {
            const headers: HeadersInit = {};
            if (token) {
                headers["Authorization"] = `Bearer ${token}`;
            }

            const res = await fetch(
                `${API_BASE}/api/v1/arbitrage/opportunities?min_profit=${minProfit}&limit=${limit}`,
                { headers }
            );

            if (res.status === 401) throw new Error("Unauthorized");
            if (!res.ok) throw new Error("Failed to fetch arbitrage");
            return res.json();
        },
        refetchInterval: 30000,
        // Only run if we have a token (if auth is required), or always run if public fallback is available.
        // For AlphaTerminal, we want to show data right away if auth is disabled on backend, 
        // or rely on 401 handling if enabled.
        retry: 1,
    });
}

// ============ Whale API ============

export interface WhaleActivity {
    address: string;
    name: string;
    position_value: number;
    market_id: string;
    market_question: string;
    side: string;
    detected_at: string;
}

export interface WhaleSignal {
    market_id: string;
    market_question: string;
    direction: string;
    confidence: number;
    whale_count: number;
    total_whale_volume: number;
    yes_volume: number;
    no_volume: number;
    generated_at: string;
}

export interface WhaleActivityResponse {
    activities: WhaleActivity[];
}

export interface WhaleSignalsResponse {
    signals: WhaleSignal[];
}

export function useWhaleActivity(
    minValue: number = 10000,
    limit: number = 50
): UseQueryResult<WhaleActivityResponse> {
    const { data: session } = useSession();
    const token = session?.accessToken;

    return useQuery({
        queryKey: ["whales", "activity", minValue, limit, token],
        queryFn: async () => {
            const headers: HeadersInit = {};
            if (token) {
                headers["Authorization"] = `Bearer ${token}`;
            }

            const res = await fetch(
                `${API_BASE}/api/v1/whales/activity?min_value=${minValue}&limit=${limit}`,
                { headers }
            );
            if (!res.ok) throw new Error("Failed to fetch whale activity");
            return res.json();
        },
        refetchInterval: 60000,
    });
}

export function useWhaleSignals(): UseQueryResult<WhaleSignalsResponse> {
    const { data: session } = useSession();
    const token = session?.accessToken;

    return useQuery({
        queryKey: ["whales", "signals", token],
        queryFn: async () => {
            const headers: HeadersInit = {};
            if (token) {
                headers["Authorization"] = `Bearer ${token}`;
            }

            const res = await fetch(`${API_BASE}/api/v1/whales/signals`, { headers });
            if (!res.ok) throw new Error("Failed to fetch whale signals");
            return res.json();
        },
        refetchInterval: 60000,
    });
}
