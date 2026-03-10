import { motion } from "framer-motion";
import { ArrowRight, Terminal } from "lucide-react";
import Link from "next/link";
import { cn } from "@/lib/utils";

export const Hero = () => {
    return (
        <section className="relative overflow-hidden bg-terminal-bg pb-20 pt-32 lg:pt-48">
            {/* Background Grids */}
            <div className="absolute inset-0 z-0 opacity-20">
                <div className="absolute inset-0 bg-[linear-gradient(to_right,#4f4f4f2e_1px,transparent_1px),linear-gradient(to_bottom,#4f4f4f2e_1px,transparent_1px)] bg-[size:4rem_4rem] [mask-image:radial-gradient(ellipse_60%_50%_at_50%_0%,#000_70%,transparent_100%)]" />
            </div>

            <div className="container relative z-10 px-4">
                <div className="mx-auto max-w-4xl text-center">
                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.5 }}
                        className="mb-8 inline-flex items-center rounded-full border border-terminal-border bg-terminal-surface/50 px-3 py-1 text-sm text-gray-400 backdrop-blur-sm"
                    >
                        <span className="mr-2 flex h-2 w-2 relative">
                            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-positive/75 opacity-75"></span>
                            <span className="relative inline-flex rounded-full h-2 w-2 bg-positive"></span>
                        </span>
                        Live Alpha Mode Enabled
                    </motion.div>

                    <motion.h1
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.5, delay: 0.1 }}
                        className="mb-6 text-5xl font-bold tracking-tight text-white md:text-7xl lg:text-8xl"
                    >
                        Stop Gambling.{" "}
                        <span className="bg-gradient-to-r from-positive to-emerald-300 bg-clip-text text-transparent">
                            Start Trading.
                        </span>
                    </motion.h1>

                    <motion.p
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.5, delay: 0.2 }}
                        className="mb-10 text-lg text-gray-400 md:text-xl leading-relaxed max-w-2xl mx-auto"
                    >
                        The first institutional-grade terminal for Polymarket. Real-time news
                        scraping, whale wallet tracking, and arbitrage vacuums.
                    </motion.p>

                    <motion.div
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 0.5, delay: 0.3 }}
                        className="flex flex-col items-center gap-4 sm:flex-row sm:justify-center"
                    >
                        <Link
                            href="/dashboard"
                            className="group relative inline-flex h-12 items-center justify-center overflow-hidden rounded-md bg-white px-8 font-medium text-black transition-all hover:bg-gray-200"
                        >
                            <span className="mr-2">Launch Terminal</span>
                            <Terminal className="h-4 w-4 transition-transform group-hover:translate-x-1" />
                            <div className="absolute inset-0 -z-10 bg-gradient-to-r from-positive/20 to-emerald-300/20 opacity-0 transition-opacity group-hover:opacity-100" />
                        </Link>

                        <Link
                            href="/dashboard/arbitrage"
                            className="inline-flex h-12 items-center justify-center rounded-md border border-terminal-border bg-terminal-surface px-8 text-sm font-medium text-gray-300 transition-colors hover:bg-terminal-border hover:text-white"
                        >
                            View Live Arbitrage
                            <ArrowRight className="ml-2 h-4 w-4" />
                        </Link>
                    </motion.div>
                </div>

                {/* Product Visual Hook */}
                <motion.div
                    initial={{ opacity: 0, y: 40, rotateX: 10 }}
                    animate={{ opacity: 1, y: 0, rotateX: 0 }}
                    transition={{ duration: 0.8, delay: 0.4 }}
                    style={{ perspective: "1000px" }}
                    className="mt-20 relative mx-auto max-w-5xl"
                >
                    <div className="group relative rounded-xl border border-terminal-border bg-terminal-bg shadow-2xl transition-all hover:border-positive/50">
                        {/* Glow Effect */}
                        <div className="absolute -inset-1 rounded-xl bg-gradient-to-r from-positive/20 via-emerald-500/20 to-positive/20 opacity-20 blur-xl transition-opacity group-hover:opacity-40" />

                        {/* Terminal Window Header */}
                        <div className="flex h-8 items-center gap-2 border-b border-terminal-border bg-terminal-surface px-4">
                            <div className="h-3 w-3 rounded-full bg-red-500/20" />
                            <div className="h-3 w-3 rounded-full bg-yellow-500/20" />
                            <div className="h-3 w-3 rounded-full bg-green-500/20" />
                            <div className="ml-4 h-4 w-32 rounded bg-terminal-border/30" />
                        </div>

                        {/* Dashboard Mock Content */}
                        <div className="grid grid-cols-12 gap-4 p-4 lg:h-[600px] overflow-hidden bg-black/50">
                            {/* Sidebar Mock */}
                            <div className="hidden lg:block col-span-2 space-y-2 border-r border-terminal-border pr-4">
                                {[1, 2, 3, 4, 5].map((i) => (
                                    <div key={i} className="h-8 w-full rounded bg-terminal-surface/50" />
                                ))}
                            </div>

                            {/* Main Content Mock */}
                            <div className="col-span-12 lg:col-span-10 space-y-4">
                                <div className="grid grid-cols-3 gap-4">
                                    {[1, 2, 3].map((i) => (
                                        <div key={i} className="h-24 rounded border border-terminal-border bg-terminal-surface/30 p-4">
                                            <div className="h-4 w-20 rounded bg-terminal-border/50 mb-2" />
                                            <div className="h-8 w-32 rounded bg-terminal-border/30" />
                                        </div>
                                    ))}
                                </div>
                                <div className="h-96 rounded border border-terminal-border bg-terminal-surface/20 relative overflow-hidden">
                                    <div className="absolute inset-0 flex items-center justify-center text-gray-800 font-mono text-xl">
                                        [LIVE MARKET DATA STREAM]
                                    </div>
                                    {/* Simulated Graph Line */}
                                    <svg className="absolute bottom-0 left-0 right-0 h-48 w-full stroke-positive/30 fill-none" viewBox="0 0 100 20" preserveAspectRatio="none">
                                        <path d="M0 20 L0 15 Q10 10 20 12 T40 8 T60 14 T80 5 T100 10 V20 Z" className="fill-positive/5 stroke-none" />
                                        <path d="M0 15 Q10 10 20 12 T40 8 T60 14 T80 5 T100 10" strokeWidth="0.5" />
                                    </svg>
                                </div>
                            </div>
                        </div>
                    </div>
                </motion.div>
            </div>
        </section>
    );
};
