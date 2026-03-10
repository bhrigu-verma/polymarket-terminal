"use client";

import { motion } from "framer-motion";

const TRADES = [
    "User 0x8f... bought $14k YES on BTC @ 45¢ (Whale Alert 🐋)",
    "New Arbitrage: Polymarket (62%) vs Kalshi (58%) [EV +4.2%]",
    "Breaking: Trump announces new crypto policy (Bullish 🟢)",
    "User 0x2a... sold $50k NO on Fed Rate Cut",
    "Whale Watch: 0x99... accumulated 450k shares on 'ETH ETF Approval'",
    "Market Alert: 'Will Taylor Swift break up?' volume spike +200%",
    "Arb Bot: Executed 3 legs on 'US Election' for $450 profit",
];

export const LiveTicker = () => {
    // Quadruple content to ensure it fills wide screens
    const SCROLL_CONTENT = [...TRADES, ...TRADES, ...TRADES, ...TRADES];

    return (
        <div className="w-full overflow-hidden border-y border-terminal-border bg-black py-3">
            <div className="relative flex whitespace-nowrap">
                <motion.div
                    animate={{ x: "-50%" }}
                    transition={{
                        repeat: Infinity,
                        ease: "linear",
                        duration: 40,
                    }}
                    className="flex min-w-full gap-16 font-mono text-sm uppercase tracking-widest text-positive px-4 will-change-transform"
                >
                    {SCROLL_CONTENT.map((trade, i) => (
                        <span key={i} className="flex items-center gap-2 whitespace-nowrap">
                            <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-positive" />
                            {trade}
                        </span>
                    ))}
                </motion.div>
            </div>
        </div>
    );
};
