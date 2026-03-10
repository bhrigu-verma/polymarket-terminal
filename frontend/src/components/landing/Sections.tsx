"use client";

import { Zap, Newspaper, Users, TrendingUp, ArrowRight, Check } from "lucide-react";
import Link from "next/link";

const features = [
    {
        icon: Newspaper,
        title: "Zero-Latency News Wire",
        description:
            "Scans 15+ sources every 10 seconds. Get breaking news before it hits the terminal — Walter Bloomberg, ForexFactory, FXStreet, and more.",
        color: "text-accent",
        bgColor: "bg-accent/10",
    },
    {
        icon: Zap,
        title: "AI Sentiment Engine",
        description:
            "Local LLM processes headlines in <200ms. No API costs. Get impact scores (-10 to +10) with specific market mappings instantly.",
        color: "text-yellow-400",
        bgColor: "bg-yellow-400/10",
    },
    {
        icon: Users,
        title: "Whale Intelligence",
        description:
            "Track 100+ verified smart money wallets. Win rates, position sizes, and Copy Confidence Scores when whales trade against the news.",
        color: "text-blue-400",
        bgColor: "bg-blue-400/10",
    },
    {
        icon: TrendingUp,
        title: "Vacuum Arbitrage",
        description:
            "Detect logical gaps between related markets. If BTC $100k by March is 80% but BTC $100k by 2025 is 50%, that's free money.",
        color: "text-positive",
        bgColor: "bg-positive/10",
    },
];

const pricingTiers = [
    {
        name: "Free",
        price: "$0",
        description: "Get started with basic features",
        features: [
            "3 news sources (5min delay)",
            "Basic whale tracking (top 5)",
            "1 active alert",
            "Community Discord",
        ],
        cta: "Start Free",
        popular: false,
    },
    {
        name: "Pro",
        price: "$50",
        period: "/month",
        description: "Everything you need to trade like a pro",
        features: [
            "All 15+ news sources (real-time)",
            "Full whale intelligence (100+ wallets)",
            "Unlimited alerts",
            "AI sentiment analysis",
            "Arbitrage scanner",
            "Priority support",
        ],
        cta: "Start 7-Day Trial",
        popular: true,
    },
    {
        name: "Alpha",
        price: "$150",
        period: "/month",
        description: "For serious traders who need everything",
        features: [
            "Everything in Pro",
            "Custom news sources",
            "API access",
            "WebSocket feeds",
            "Dedicated support",
            "Early access to new features",
        ],
        cta: "Contact Sales",
        popular: false,
    },
];

export function FeaturesSection() {
    return (
        <section className="py-20 px-6">
            <div className="max-w-7xl mx-auto">
                <div className="text-center mb-16">
                    <h2 className="text-4xl font-bold mb-4">
                        The Unfair Advantage for{" "}
                        <span className="text-accent">Prediction Markets</span>
                    </h2>
                    <p className="text-gray-400 text-lg max-w-2xl mx-auto">
                        While other traders refresh Polymarket and pray, AlphaTerminal users get the edge
                    </p>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                    {features.map((feature, index) => (
                        <div
                            key={feature.title}
                            className="p-6 bg-terminal-surface border border-terminal-border rounded-lg hover:border-accent/50 transition-all group"
                        >
                            <div className="flex items-start gap-4">
                                <div className={`p-3 rounded-lg ${feature.bgColor} group-hover:scale-110 transition-transform`}>
                                    <feature.icon className={`w-6 h-6 ${feature.color}`} />
                                </div>
                                <div className="flex-1">
                                    <h3 className="text-xl font-bold mb-2">{feature.title}</h3>
                                    <p className="text-gray-400 text-sm leading-relaxed">
                                        {feature.description}
                                    </p>
                                </div>
                            </div>
                        </div>
                    ))}
                </div>
            </div>
        </section>
    );
}

export function PricingSection() {
    return (
        <section className="py-20 px-6 bg-terminal-bg/50">
            <div className="max-w-7xl mx-auto">
                <div className="text-center mb-16">
                    <h2 className="text-4xl font-bold mb-4">Simple, Transparent Pricing</h2>
                    <p className="text-gray-400 text-lg">
                        Choose the plan that's right for you. Cancel anytime.
                    </p>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-8 max-w-6xl mx-auto">
                    {pricingTiers.map((tier) => (
                        <div
                            key={tier.name}
                            className={`p-8 rounded-lg border-2 transition-all ${tier.popular
                                    ? "border-accent bg-accent/5 scale-105"
                                    : "border-terminal-border bg-terminal-surface hover:border-accent/50"
                                }`}
                        >
                            {tier.popular && (
                                <div className="inline-block px-3 py-1 bg-accent text-black text-xs font-bold rounded-full mb-4">
                                    MOST POPULAR
                                </div>
                            )}

                            <h3 className="text-2xl font-bold mb-2">{tier.name}</h3>
                            <div className="mb-4">
                                <span className="text-5xl font-bold">{tier.price}</span>
                                {tier.period && <span className="text-gray-400">{tier.period}</span>}
                            </div>
                            <p className="text-gray-400 text-sm mb-6">{tier.description}</p>

                            <ul className="space-y-3 mb-8">
                                {tier.features.map((feature) => (
                                    <li key={feature} className="flex items-start gap-2">
                                        <Check className="w-5 h-5 text-positive flex-shrink-0 mt-0.5" />
                                        <span className="text-sm">{feature}</span>
                                    </li>
                                ))}
                            </ul>

                            <Link
                                href={tier.name === "Free" ? "/dashboard" : "/signup"}
                                className={`block w-full py-3 px-4 rounded-lg font-semibold text-center transition-all ${tier.popular
                                        ? "bg-accent text-black hover:bg-accent/90"
                                        : "bg-terminal-border text-white hover:bg-terminal-border/80"
                                    }`}
                            >
                                {tier.cta}
                            </Link>
                        </div>
                    ))}
                </div>
            </div>
        </section>
    );
}

export function SocialProof() {
    const stats = [
        { value: "1,953+", label: "News Items Analyzed" },
        { value: "137", label: "Whale Positions Tracked" },
        { value: "$73M+", label: "Whale Volume Monitored" },
        { value: "31%", label: "Best Arbitrage Found" },
    ];

    return (
        <section className="py-16 px-6 border-y border-terminal-border">
            <div className="max-w-7xl mx-auto">
                <div className="grid grid-cols-2 md:grid-cols-4 gap-8">
                    {stats.map((stat) => (
                        <div key={stat.label} className="text-center">
                            <div className="text-4xl font-bold text-accent mb-2">{stat.value}</div>
                            <div className="text-sm text-gray-400">{stat.label}</div>
                        </div>
                    ))}
                </div>
            </div>
        </section>
    );
}

export function CTASection() {
    return (
        <section className="py-20 px-6">
            <div className="max-w-4xl mx-auto text-center">
                <h2 className="text-5xl font-bold mb-6">
                    Ready to Get the{" "}
                    <span className="text-accent">Unfair Advantage?</span>
                </h2>
                <p className="text-xl text-gray-400 mb-8">
                    Join traders who are already beating the market with real-time intelligence
                </p>
                <div className="flex flex-col sm:flex-row gap-4 justify-center">
                    <Link
                        href="/signup"
                        className="px-8 py-4 bg-accent text-black font-bold rounded-lg hover:bg-accent/90 transition-all flex items-center justify-center gap-2 text-lg"
                    >
                        Start 7-Day Free Trial
                        <ArrowRight className="w-5 h-5" />
                    </Link>
                    <Link
                        href="/dashboard"
                        className="px-8 py-4 bg-terminal-surface border-2 border-accent text-accent font-bold rounded-lg hover:bg-accent/10 transition-all text-lg"
                    >
                        View Live Demo
                    </Link>
                </div>
                <p className="text-sm text-gray-500 mt-4">
                    No credit card required. Cancel anytime.
                </p>
            </div>
        </section>
    );
}
