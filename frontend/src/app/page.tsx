"use client";

import { Hero } from "@/components/landing/Hero";
import { LiveTicker } from "@/components/landing/LiveTicker";
import {
    FeaturesSection,
    PricingSection,
    SocialProof,
    CTASection,
} from "@/components/landing/Sections";

export default function LandingPage() {
    return (
        <div className="flex w-full flex-col min-h-screen bg-terminal-bg font-sans antialiased text-white selection:bg-positive/30">
            {/* Hero Section */}
            <Hero />

            {/* Live News Ticker */}
            <LiveTicker />

            {/* Social Proof Stats */}
            <SocialProof />

            {/* Features Section */}
            <FeaturesSection />

            {/* Pricing Section */}
            <PricingSection />

            {/* Final CTA */}
            <CTASection />

            {/* Footer */}
            <footer className="border-t border-terminal-border py-12 text-center text-gray-500 text-sm">
                <div className="container px-4 mx-auto">
                    <p>&copy; {new Date().getFullYear()} AlphaTerminal. The Unfair Advantage.</p>
                    <div className="flex justify-center gap-6 mt-4 text-xs">
                        <a href="/terms" className="hover:text-accent transition-colors">
                            Terms of Service
                        </a>
                        <a href="/privacy" className="hover:text-accent transition-colors">
                            Privacy Policy
                        </a>
                        <a href="mailto:support@alphaterminal.com" className="hover:text-accent transition-colors">
                            Contact
                        </a>
                    </div>
                </div>
            </footer>
        </div>
    );
}
