/**
 * React Query hooks for data fetching.
 */

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import {
  marketsApi,
  portfolioApi,
  alertsApi,
  arbitrageApi,
  whalesApi,
  aiApi,
  newsApi,
} from '@/lib/api';

// Query keys
export const queryKeys = {
  markets: {
    all: ['markets'] as const,
    list: (params?: object) => [...queryKeys.markets.all, 'list', params] as const,
    detail: (id: string) => [...queryKeys.markets.all, 'detail', id] as const,
    trending: () => [...queryKeys.markets.all, 'trending'] as const,
    orderbook: (id: string) => [...queryKeys.markets.all, 'orderbook', id] as const,
  },
  portfolio: {
    all: ['portfolio'] as const,
    positions: (params?: object) => [...queryKeys.portfolio.all, 'positions', params] as const,
    pnl: (period: string) => [...queryKeys.portfolio.all, 'pnl', period] as const,
    trades: (params?: object) => [...queryKeys.portfolio.all, 'trades', params] as const,
  },
  alerts: {
    all: ['alerts'] as const,
    list: (params?: object) => [...queryKeys.alerts.all, 'list', params] as const,
  },
  arbitrage: {
    all: ['arbitrage'] as const,
    opportunities: (params?: object) => [...queryKeys.arbitrage.all, 'opportunities', params] as const,
    history: (params?: object) => [...queryKeys.arbitrage.all, 'history', params] as const,
    stats: () => [...queryKeys.arbitrage.all, 'stats'] as const,
  },
  whales: {
    all: ['whales'] as const,
    activity: (params?: object) => [...queryKeys.whales.all, 'activity', params] as const,
    topHolders: (params?: object) => [...queryKeys.whales.all, 'topHolders', params] as const,
    signals: () => [...queryKeys.whales.all, 'signals'] as const,
    stats: () => [...queryKeys.whales.all, 'stats'] as const,
  },
  ai: {
    all: ['ai'] as const,
    sentiment: (marketId: string) => [...queryKeys.ai.all, 'sentiment', marketId] as const,
    prediction: (marketId: string) => [...queryKeys.ai.all, 'prediction', marketId] as const,
    bonding: (params?: object) => [...queryKeys.ai.all, 'bonding', params] as const,
  },
  news: {
    all: ['news'] as const,
    signals: (params?: object) => [...queryKeys.news.all, 'signals', params] as const,
    articles: (params?: object) => [...queryKeys.news.all, 'articles', params] as const,
  },
};

// Markets hooks
export function useMarkets(params?: {
  platform?: string;
  status?: string;
  category?: string;
  min_volume?: number;
  limit?: number;
  offset?: number;
}) {
  return useQuery({
    queryKey: queryKeys.markets.list(params),
    queryFn: () => marketsApi.list(params),
    staleTime: 5000,
  });
}

export function useMarket(id: string) {
  return useQuery({
    queryKey: queryKeys.markets.detail(id),
    queryFn: () => marketsApi.get(id),
    enabled: !!id,
  });
}

export function useTrendingMarkets(limit?: number) {
  return useQuery({
    queryKey: queryKeys.markets.trending(),
    queryFn: () => marketsApi.trending(limit),
    staleTime: 30000,
  });
}

export function useMarketOrderbook(id: string) {
  return useQuery({
    queryKey: queryKeys.markets.orderbook(id),
    queryFn: () => marketsApi.orderbook(id),
    enabled: !!id,
    refetchInterval: 2000,
  });
}

// Portfolio hooks
export function usePositions(activeOnly?: boolean, limit?: number) {
  return useQuery({
    queryKey: queryKeys.portfolio.positions({ active_only: activeOnly, limit }),
    queryFn: () => portfolioApi.positions(activeOnly, limit),
  });
}

export function usePortfolioPnl(period?: string) {
  return useQuery({
    queryKey: queryKeys.portfolio.pnl(period || 'all'),
    queryFn: () => portfolioApi.pnl(period),
  });
}

export function usePortfolioTrades(params?: {
  market_id?: string;
  side?: string;
  limit?: number;
}) {
  return useQuery({
    queryKey: queryKeys.portfolio.trades(params),
    queryFn: () => portfolioApi.trades(params),
  });
}

export function usePortfolioSummary() {
  return useQuery({
    queryKey: queryKeys.portfolio.all,
    queryFn: () => portfolioApi.summary(),
  });
}

// Alerts hooks
export function useAlerts(params?: {
  active_only?: boolean;
  alert_type?: string;
  limit?: number;
}) {
  return useQuery({
    queryKey: queryKeys.alerts.list(params),
    queryFn: () => alertsApi.list(params),
  });
}

export function useCreateAlert() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: Parameters<typeof alertsApi.create>[0]) =>
      alertsApi.create(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: queryKeys.alerts.all });
    },
  });
}

export function useUpdateAlert() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      id,
      data,
    }: {
      id: number;
      data: Parameters<typeof alertsApi.update>[1];
    }) => alertsApi.update(id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: queryKeys.alerts.all });
    },
  });
}

export function useDeleteAlert() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (id: number) => alertsApi.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: queryKeys.alerts.all });
    },
  });
}

// Arbitrage hooks
export function useArbitrageOpportunities(minProfit?: number, limit?: number) {
  return useQuery({
    queryKey: queryKeys.arbitrage.opportunities({ min_profit: minProfit, limit }),
    queryFn: () => arbitrageApi.opportunities(minProfit, limit),
    refetchInterval: 10000,
  });
}

export function useArbitrageHistory(limit?: number) {
  return useQuery({
    queryKey: queryKeys.arbitrage.history({ limit }),
    queryFn: () => arbitrageApi.history(limit),
  });
}

export function useArbitrageStats() {
  return useQuery({
    queryKey: queryKeys.arbitrage.stats(),
    queryFn: () => arbitrageApi.stats(),
    refetchInterval: 30000,
  });
}

export function useTriggerArbitrageScan() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: () => arbitrageApi.scan(),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: queryKeys.arbitrage.all });
    },
  });
}

// Whales hooks
export function useWhaleActivity(params?: { limit?: number; min_value?: number }) {
  return useQuery({
    queryKey: queryKeys.whales.activity(params),
    queryFn: () => whalesApi.activity(params),
    refetchInterval: 30000,
  });
}

export function useTopWhales(limit?: number) {
  return useQuery({
    queryKey: queryKeys.whales.topHolders({ limit }),
    queryFn: () => whalesApi.topHolders(limit),
  });
}

export function useWhaleSignals() {
  return useQuery({
    queryKey: queryKeys.whales.signals(),
    queryFn: () => whalesApi.signals(),
    refetchInterval: 60000,
  });
}

export function useWhaleStats() {
  return useQuery({
    queryKey: queryKeys.whales.stats(),
    queryFn: () => whalesApi.stats(),
  });
}

// AI hooks
export function useMarketSentiment(marketId: string) {
  return useQuery({
    queryKey: queryKeys.ai.sentiment(marketId),
    queryFn: () => aiApi.sentiment(marketId),
    enabled: !!marketId,
  });
}

export function usePricePrediction(marketId: string) {
  return useQuery({
    queryKey: queryKeys.ai.prediction(marketId),
    queryFn: () => aiApi.prediction(marketId),
    enabled: !!marketId,
  });
}

export function useBondingOpportunities(params?: {
  min_probability?: number;
  min_annualized?: number;
}) {
  return useQuery({
    queryKey: queryKeys.ai.bonding(params),
    queryFn: () => aiApi.bondingOpportunities(params),
  });
}

// News hooks
export function useNewsSignals(params?: {
  limit?: number;
  min_confidence?: number;
  market_id?: string;
  refetchInterval?: number;
}) {
  return useQuery({
    queryKey: queryKeys.news.signals(params),
    queryFn: () => newsApi.signals(params),
    refetchInterval: params?.refetchInterval || 10000,
  });
}

export function useNewsArticles(params?: {
  limit?: number;
  source?: string;
}) {
  return useQuery({
    queryKey: queryKeys.news.articles(params),
    queryFn: () => newsApi.articles(params),
    staleTime: 60000,
  });
}
