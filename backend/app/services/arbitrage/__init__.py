"""
Arbitrage Service Module
"""
from app.services.arbitrage.scanner import arb_scanner
from app.services.arbitrage.vacuum_detector import vacuum_detector

__all__ = ["arb_scanner", "vacuum_detector"]
